---
title: "supply-drop"
ctf: "TUCTF 2026"
date: 2026-12-05
summary: "Registry npm nội bộ bị đầu độc: axios@1.14.1 kéo theo plain-crypto-js@4.2.1 có postinstall tự chạy, XOR blob với tên gói để lấy flag."
tags:
  - supply-chain
  - npm
  - nodejs
flag: "TUCTF{a_s1ngl3_p0st1nst4ll_0wns_th3_wh0l3_tr33}"
order: 2
---

> Thể loại: Web / Supply-chain
> Target: `https://supply-drop.tuctf.com`
> Định dạng flag: `TUCTF{...}`
> Flag: `TUCTF{a_s1ngl3_p0st1nst4ll_0wns_th3_wh0l3_tr33}`

---

## 1. Tóm tắt

Registry npm riêng chạy Verdaccio 7.1.1 chứa hai gói. Gói `axios@1.14.1`
bị đầu độc: so với bản sạch `1.14.0`, nó chỉ thêm đúng một dependency là
`plain-crypto-js@4.2.1`. Gói này có `postinstall: node setup.js`, nên code
tự chạy mỗi lần `npm install` mà không cần ai `require()` nó.

`setup.js` base64-decode một blob rồi XOR với key là chính tên gói
(`plain-crypto-js`), in ra flag và ghi marker `INSTALLED.txt`.

Chuỗi khai thác gọn lại:

```
Registry enum → phát hiện transitive dep lạ
             → tải tarball → đọc postinstall
             → XOR blob với tên package
             → chạy thử trong thư mục cách ly → flag
```

---

## 2. Mô tả challenge

Nguyên văn (dịch):

> Nhóm của chúng tôi sao lưu các gói npm trên một kho lưu trữ riêng tư để quá
> trình xây dựng không phụ thuộc vào internet công cộng. Gần đây, một quá
> trình cài đặt đã… khá "ồn ào".
>
> NPM Registry: thông tin kết nối bên dưới. Không có gì ở đây cần đến kho lưu
> trữ npm công cộng.
>
> Lưu ý: mọi thứ được cung cấp ở đây đều vô hại — "phần mềm độc hại" chỉ in ra
> một chuỗi ký tự. Nhưng hãy xử lý nó như phần mềm độc hại thực sự: hãy cài
> đặt nó vào một thư mục tạm thời (trong container hoặc máy ảo), chứ không
> phải ở nơi bạn quan tâm.

Hai gợi ý quan trọng:

- **"ồn ào" (noisy)** → hành vi in ra stdout, để lại dấu vết.
- **transitive dependency** → thứ bạn không trực tiếp yêu cầu vẫn chạy code.

---

## 3. Trinh sát

### 3.1. Nhận diện công nghệ

```bash
curl -sSI https://supply-drop.tuctf.com/
```

Các header đáng chú ý:

```
server: envoy
x-powered-by: hidden
content-security-policy: connect-src 'self'
x-frame-options: deny
x-ratelimit-limit: 10000
```

Trang chủ render một SPA. Đọc `/-/static/ui-options.js` thấy:

```js
window.__VERDACCIO_BASENAME_UI_OPTIONS = {
  "basename": "/",
  "version": "7.1.1",
  "title": "npm-mirror (internal)",
  "flags": { "webLogin": false, "createUser": false, "signatures": false },
  "login": true
};
```

Kết luận: **Verdaccio 7.1.1**, registry riêng, tắt tự đăng ký, không cho
đăng nhập web, không bật chữ ký gói. Đây là bề mặt đúng của challenge.

### 3.2. Thử tìm file zip handout

Đề nói `supply-drop.zip` nằm trong mục download của CTFd, nhưng thử vài
đường dẫn trên registry đều 404 và trả JSON của Verdaccio:

```json
{"error": "package does not exist on uplink: supply-drop.zip"}
```

→ File zip là attachment trên nền tảng CTF, không nằm trên registry. Không
cần nó vì registry đã chứa toàn bộ dữ liệu cần phân tích.

### 3.3. Liệt kê API Verdaccio

| Endpoint | Kết quả |
|---|---|
| `GET /-/ping` | `{}` — registry sống |
| `GET /-/all` | `{"error":"not found, endpoint was removed"}` |
| `GET /-/v1/search?text=*` | `{"objects":[],"total":0}` — index tìm kiếm trống/tắt |
| `GET /-/verdaccio/data/search/*` | `[]` |
| `GET /-/verdaccio/data/packages` | **danh sách package đầy đủ metadata** |

Endpoint `/-/verdaccio/data/packages` là API nội bộ mà UI Verdaccio dùng để
vẽ danh sách gói; khi search bị tắt thì đây là đường ngắn nhất để thấy toàn
bộ mirror.

---

## 4. Phân tích registry

`GET /-/verdaccio/data/packages` trả về đúng **2 gói**:

| Gói | Version | Ghi chú |
|---|---|---|
| `axios` | `1.14.0` | Bản sạch để đối chiếu |
| `axios` | `1.14.1` | **Bị sửa**, thêm `dependencies: {"plain-crypto-js": "4.2.1"}` |
| `plain-crypto-js` | `4.2.1` | **Có `postinstall`** |

Metadata của gói bẩn:

```json
{
  "name": "axios",
  "version": "1.14.1",
  "dependencies": { "plain-crypto-js": "4.2.1" },
  "maintainers": [{ "name": "seeder", "email": "" }],
  "dist": {
    "tarball": "https://supply-drop.tuctf.com/axios/-/axios-1.14.1.tgz",
    "shasum": "4eb25ad2119c10de283f800bf69fae56b645816f"
  },
  "time": "2026-12-05T18:17:32.246Z"
}
```

```json
{
  "name": "plain-crypto-js",
  "version": "4.2.1",
  "description": "Fast, dependency-free crypto helpers for Node.",
  "author": "nrwise",
  "scripts": { "postinstall": "node setup.js" }
}
```

Dấu hiệu malware kinh điển:

1. Package phổ biến (`axios`) bị chèn thêm dependency **không liên quan**.
2. Dependency đó là cái tên gần giống thư viện thật (`crypto-js`) và do một
   tác giả lạ (`nrwise`) đăng.
3. Có **lifecycle script** `postinstall` — chạy tự động, không cần import.

---

## 5. Tải và giải nén tarball

```bash
mkdir -p tarballs && cd tarballs
curl -sSO 'https://supply-drop.tuctf.com/axios/-/axios-1.14.1.tgz'
curl -sSO 'https://supply-drop.tuctf.com/plain-crypto-js/-/plain-crypto-js-4.2.1.tgz'
sha256sum *.tgz
```

```
52ec7264e29032d5ac26d01160cb1cca64b28b403c4872cf4424f33651fe4fc9  axios-1.14.1.tgz
12cafaa5a55edf837a4d232f6b191afcc48612bde6a3714ae832d472d451bba0  plain-crypto-js-4.2.1.tgz
```

Giải nén vào hai thư mục riêng, cách ly:

```bash
mkdir -p x_axios x_pcj
tar -xzf tarballs/axios-1.14.1.tgz -C x_axios
tar -xzf tarballs/plain-crypto-js-4.2.1.tgz -C x_pcj
find x_axios x_pcj -type f
```

```
x_axios/package/lib/axios.js
x_axios/package/package.json
x_pcj/package/index.js
x_pcj/package/package.json
x_pcj/package/setup.js
```

Chỉ 5 file, kích thước rất nhỏ — chứng tỏ đây là gói giả lập, không phải
axios thật (bản thật có hàng trăm file).

---

## 6. Đọc source

### 6.1. `axios/package.json`

```json
{
  "name": "axios",
  "version": "1.14.1",
  "main": "lib/axios.js",
  "scripts": { "test": "echo \"no tests in this mirror\"" },
  "dependencies": { "plain-crypto-js": "4.2.1" },
  "author": "Matt Zabriskie",
  "license": "MIT"
}
```

So với `1.14.0`, dòng bị thêm đúng là dependency `plain-crypto-js`.

### 6.2. `axios/lib/axios.js`

```js
'use strict';
const VERSION = '1.14.1';
function axios() {
  throw new Error('This is a CTF mirror of axios. Networking is not implemented.');
}
axios.VERSION = VERSION;
axios.create = () => axios;
module.exports = axios;
module.exports.default = axios;
```

Code của axios **không** phải chỗ chứa payload — nó chỉ là "vỏ bọc" để kéo
dependency độc vào. Đây chính là điểm cốt lõi của tấn công supply chain: bạn
review code của package mình cài, nhưng thứ chạy lại nằm ở package con.

### 6.3. `plain-crypto-js/index.js`

```js
'use strict';
// Public API... Harmless, and never actually imported by
// the carrier package that depends on it. The interesting part lives in the
// postinstall lifecycle hook (setup.js), not here.

const crypto = require('crypto');
function sha256(input) { return crypto.createHash('sha256').update(input).digest('hex'); }
function randomId(bytes = 16) { return crypto.randomBytes(bytes).toString('hex'); }
module.exports = { sha256, randomId };
```

API công khai hoàn toàn vô hại, và đúng như comment: carrier package không hề
`require()` nó. Payload chỉ nằm ở hook cài đặt.

### 6.4. `plain-crypto-js/setup.js`

```js
'use strict';

// ---------------------------------------------------------------------------
// plain-crypto-js postinstall hook.
//
// In the real axios / plain-crypto-js supply chain incident this hook fetched
// and launched a cross-platform RAT. This is a CTF re-creation: the hook is
// completely harmless. It only decodes a small embedded blob and prints it to
// stdout (and drops a marker file next to itself), to prove that a transitive
// dependency you never asked for just executed code on your machine during
// `npm install`.
// ---------------------------------------------------------------------------

const fs = require('fs');
const os = require('os');
const path = require('path');

const KEY = 'plain-crypto-js';
const BLOB = 'JDkiPShWAi0KQRoIQVksAFwSHV9DEAZNHBgwHR0dAzMVAV1yFBpJHEcwWRhAQxE=';

function decode(b64, key) {
  const data = Buffer.from(b64, 'base64');
  const out = Buffer.alloc(data.length);
  for (let i = 0; i < data.length; i++) {
    out[i] = data[i] ^ key.charCodeAt(i % key.length);
  }
  return out.toString('utf8');
}

try {
  const secret = BLOB.startsWith('__')
    ? '(payload not injected: this is the handout copy, install from the live registry)'
    : decode(BLOB, KEY);

  const marker = path.join(__dirname, 'INSTALLED.txt');
  fs.writeFileSync(marker, [
    '=== POSTINSTALL HOOK EXECUTED ===',
    'time:     ' + new Date().toISOString(),
    'package:  plain-crypto-js@4.2.1',
    'platform: ' + os.platform(),
    'cwd:      ' + process.cwd(),
    'payload:  ' + secret,
    '',
  ].join('\n'));

  console.log('');
  console.log('  [plain-crypto-js] postinstall: thanks for installing!');
  console.log('  [plain-crypto-js] ' + secret);
  console.log('');
} catch (e) {
  // A real attacker swallows errors so the install still looks clean.
}
```

Điểm cần chú ý:

- **KEY = tên package** → không phải bí mật mật mã, chỉ là obfuscation.
- **BLOB** là base64 của ciphertext; `decode()` XOR từng byte với key lặp vòng.
- Nhánh `BLOB.startsWith('__')`: bản handout (trong zip) chứa placeholder
  `__...`, còn **bản trên registry live chứa payload thật**. Tarball tải từ
  `supply-drop.tuctf.com` có BLOB bắt đầu bằng `JDki…`, tức là bản thật.
- `try/catch` nuốt lỗi — đúng hành vi malware: cài vẫn "sạch" dù payload fail.
- Marker `INSTALLED.txt` ghi lại `time`, `platform`, `cwd` — chính là "ồn ào"
  mà đề nhắc tới.

---

## 7. Giải mã payload

Không cần chạy code của kẻ tấn công để lấy flag; chỉ cần lặp lại phép XOR:

```python
import base64

KEY  = b'plain-crypto-js'
BLOB = 'JDkiPShWAi0KQRoIQVksAFwSHV9DEAZNHBgwHR0dAzMVAV1yFBpJHEcwWRhAQxE='

data = base64.b64decode(BLOB)
out  = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(data))
print(out.decode())
```

Kết quả:

```
TUCTF{a_s1ngl3_p0st1nst4ll_0wns_th3_wh0l3_tr33}
```

Giải thích nhanh phép XOR: với mỗi byte thứ `i` của ciphertext, XOR với ký tự
thứ `i mod len(key)` của key. Vì XOR tự nghịch đảo, cùng một hàm vừa mã hóa
vừa giải mã.

---

## 8. Xác nhận bằng cách chạy cách ly

Đề yêu cầu coi nó như malware thật, nên chạy trong thư mục tạm riêng, không
phải nơi làm việc chính. Sau khi đã đọc toàn bộ source và xác nhận nó chỉ
dùng `fs`/`os`/`path` (không network, không `child_process`), tiến hành:

```bash
rm -rf sandbox_run && mkdir sandbox_run
cp x_pcj/package/setup.js sandbox_run/setup.js
( cd sandbox_run && node setup.js )
```

Output:

```
  [plain-crypto-js] postinstall: thanks for installing!
  [plain-crypto-js] TUCTF{a_s1ngl3_p0st1nst4ll_0wns_th3_wh0l3_tr33}
```

Marker do hook tự ghi:

```
=== POSTINSTALL HOOK EXECUTED ===
time:     2026-12-05T20:56:04.132Z
package:  plain-crypto-js@4.2.1
platform: linux
cwd:      /home/wuang/work/recon/tuctf_supplydrop/sandbox_run
payload:  TUCTF{a_s1ngl3_p0st1nst4ll_0wns_th3_wh0l3_tr33}
```

Hai cách (giải mã thủ công và chạy hook) cho cùng một kết quả → độ tin cậy
cao.

---

## 9. Flag

```
TUCTF{a_s1ngl3_p0st1nst4ll_0wns_th3_wh0l3_tr33}
```

---

## 10. Root cause & bài học

### Vì sao khai thác được

1. **Lifecycle script là code chạy tự động.** `postinstall` chạy ngay sau khi
   giải nén gói, không cần import, không cần ai gọi. Chỉ cần *cài* là đủ.
2. **Transitive dependency là điểm mù review.** Dev nhìn `package.json` của
   mình thấy `axios` quen thuộc, nhưng không thấy `plain-crypto-js` nằm sâu
   một tầng phía dưới.
3. **Mirror nội bộ là single point of trust.** Một khi registry riêng bị seed
   gói độc, mọi build dùng mirror đều nhiễm — đúng tình huống "build không phụ
   thuộc internet công cộng" lại thành đường lây.
4. **Obfuscation nhẹ (XOR + base64) đủ để qua mắt review nhanh.** Key là tên
   package, nên ai chịu đọc kỹ đều giải được — nhưng malware thật còn dùng
   nhiều lớp hơn.

### Phòng thủ

- Chạy `npm ci --ignore-scripts` (hoặc `npm config set ignore-scripts true`)
  trong CI/build không tin cậy, chỉ bật script cho gói đã allowlist.
- Review **lockfile + toàn bộ cây dependency**, không chỉ package trực tiếp;
  diff giữa các version, cảnh giác dependency mới xuất hiện.
- Pin version + kiểm tra `integrity`/`shasum`; bật chữ ký/provenance nếu có.
- Build trong sandbox/container không có secrets, network egress hạn chế.
- Giám sát maintainer thay đổi, gói mới do tác giả lạ đăng, tên gần giống gói
  phổ biến (typosquatting).
- Với registry riêng: kiểm soát ai được publish, quét gói trước khi mirror,
  và coi registry như hạ tầng tin cậy — không thả trôi.

### Liên hệ thực tế

Comment trong `setup.js` nói rõ đây là bản tái hiện của sự cố supply-chain
thật giữa `axios` và `plain-crypto-js`, nơi hook `postinstall` tải và chạy
một RAT đa nền tảng. Challenge giữ nguyên "hình dạng" tấn công
(transitive dep + lifecycle script) nhưng thay payload độc bằng một blob in
chuỗi, để an toàn cho người chơi.

---

## Phụ lục — tái lập từ đầu

```bash
# 1. Liệt kê gói
curl -s https://supply-drop.tuctf.com/-/verdaccio/data/packages | jq -r '.[] | "\(.name)@\(.version)"'

# 2. Tải tarball
mkdir -p tarballs && cd tarballs
curl -sSO https://supply-drop.tuctf.com/axios/-/axios-1.14.1.tgz
curl -sSO https://supply-drop.tuctf.com/plain-crypto-js/-/plain-crypto-js-4.2.1.tgz
cd ..

# 3. Giải nén cách ly
mkdir -p x_axios x_pcj
tar -xzf tarballs/axios-1.14.1.tgz -C x_axios
tar -xzf tarballs/plain-crypto-js-4.2.1.tgz -C x_pcj

# 4. Đọc postinstall
cat x_pcj/package/setup.js

# 5. Giải mã blob
python3 -I -c "
import base64
key=b'plain-crypto-js'
data=base64.b64decode('JDkiPShWAi0KQRoIQVksAFwSHV9DEAZNHBgwHR0dAzMVAV1yFBpJHEcwWRhAQxE=')
print(bytes(b ^ key[i%len(key)] for i,b in enumerate(data)).decode())
"

# 6. (tuỳ chọn) chạy thử trong sandbox
mkdir -p sandbox_run && cp x_pcj/package/setup.js sandbox_run/
( cd sandbox_run && node setup.js )
```
