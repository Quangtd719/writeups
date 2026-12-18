---
title: Thêm writeup mới
description: Quy trình viết và publish một writeup lên blog.
---

# Thêm writeup mới

## Cách nhanh

```bash
# 1. Tạo file từ mẫu (thay 2026/tuctf-2026 và medgraph bằng tên thật)
scripts/new-writeup.sh 2026/tuctf-2026 medgraph

# 2. Viết nội dung
$EDITOR docs/writeups/2026/tuctf-2026/medgraph.md

# 3. Commit & push — GitHub Actions tự build và deploy
git add docs/writeups/2026/tuctf-2026/medgraph.md
git commit -m "writeup: TUCTF 2026 — MedGraph"
git push
```

Sau 1–2 phút bài sẽ có tại <https://quangtd719.github.io/writeups/> (sidebar tự sinh theo thư mục, không cần sửa `mkdocs.yml`).

## Quy ước

| Mục | Quy ước |
|---|---|
| Đường dẫn | `docs/writeups/<năm>/<ctf-slug>/<challenge-slug>.md` |
| Slug | chữ thường, số, `-`, `_` — ví dụ `tuctf-2026`, `supply-drop` |
| Nội dung | theo [mẫu writeup](writeup-template.md) |
| Ảnh | để cạnh file `.md`, chèn `![](ten-anh.png)` |
| Bí mật | không đưa credential/token thật; flag chung của CTF giữ nguyên |
| Ngôn ngữ | tiếng Việt hoặc tiếng Anh, thống nhất trong một bài |

## Preview local (tuỳ chọn)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
# Mở http://127.0.0.1:8000/
```

## Cấu trúc repo

```text
.
├── docs/
│   ├── index.md                  # trang chủ
│   ├── writeups/                 # ← writeup nằm ở đây
│   │   └── <năm>/<ctf>/<challenge>.md
│   ├── guides/
│   │   ├── writeup-template.md   # mẫu
│   │   └── how-to-add.md         # trang này
│   └── stylesheets/extra.css     # theme midnight
├── scripts/new-writeup.sh        # tạo file mới từ mẫu
├── mkdocs.yml                    # cấu hình site
├── requirements.txt
└── .github/workflows/pages.yml   # CI build + deploy Pages
```
