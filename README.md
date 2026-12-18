# Quang's Web CTF Writeups

Writeup CTF **web** của **Quangtd719** — recon, khai thác và ghi chú từ những challenge đã giải.

- **Đọc online:** <https://quangtd719.github.io/writeups/>
- **Trang cá nhân:** <https://quangtd719.pages.dev>

## Thêm writeup mới

```bash
scripts/new-writeup.sh tuctf-2026 medgraph "TUCTF 2026"   # tạo file từ mẫu
$EDITOR writeups/tuctf-2026/medgraph.md
git add . && git commit -m "writeup: TUCTF 2026 — MedGraph" && git push
```

Push lên `main` → GitHub Actions chạy `python build.py` và deploy `site/` lên GitHub Pages.

## Cấu trúc

- `writeups/<ctf-slug>/<challenge-slug>.md` — mỗi writeup một file (frontmatter YAML + Markdown)
- `pages/about.md` — trang Giới thiệu
- `build.py` — static site generator (Markdown → HTML, RSS, sitemap)
- `templates/` — Jinja2 templates
- `static/` — CSS, JS, favicon (copy thẳng vào `site/`)
- `scripts/writeup-template.md` — mẫu writeup
- `.github/workflows/pages.yml` — CI build + deploy

## Preview local

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
SITE_BASE="" python build.py
python3 -m http.server -d site 8000
```

Mở <http://localhost:8000/>. Bỏ `SITE_BASE=""` để build đúng đường dẫn `/writeups` như trên GitHub Pages.
