# Quang's CTF Writeups

Writeup CTF của **Quangtd719** — web, crypto, reverse, pwn, forensics, OSINT, misc.

- **Đọc online:** <https://quangtd719.github.io/writeups/>
- **Trang cá nhân:** <https://quangtd719.pages.dev>

## Thêm writeup mới

```bash
scripts/new-writeup.sh 2026/tuctf-2026 medgraph   # tạo file từ mẫu
$EDITOR docs/writeups/2026/tuctf-2026/medgraph.md
git add . && git commit -m "writeup: TUCTF 2026 — MedGraph" && git push
```

Push lên `main` → GitHub Actions build MkDocs Material và deploy lên GitHub Pages.
Chi tiết: [`docs/guides/how-to-add.md`](docs/guides/how-to-add.md).

## Cấu trúc

- `docs/writeups/<năm>/<ctf-slug>/<challenge-slug>.md` — mỗi writeup một file (sidebar tự sinh)
- `docs/guides/writeup-template.md` — mẫu writeup
- `mkdocs.yml` + `requirements.txt` — cấu hình site
- `.github/workflows/pages.yml` — CI build + deploy

## Preview local

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
mkdocs serve
```
