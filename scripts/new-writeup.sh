#!/usr/bin/env bash
# Tạo writeup mới từ mẫu.
# Dùng: scripts/new-writeup.sh <năm>/<ctf-slug> <challenge-slug>
# Ví dụ: scripts/new-writeup.sh 2026/tuctf-2026 medgraph
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Dùng: $0 <năm>/<ctf-slug> <challenge-slug>" >&2
  echo "Ví dụ: $0 2026/tuctf-2026 medgraph" >&2
  exit 1
fi

root="$(cd "$(dirname "$0")/.." && pwd)"
event="$1"
slug="$2"

if [[ ! "$event" =~ ^[0-9]{4}/[a-z0-9][a-z0-9._-]*$ ]]; then
  echo "Lỗi: event phải có dạng <năm>/<ctf-slug>, ví dụ 2026/tuctf-2026" >&2
  exit 1
fi
if [[ ! "$slug" =~ ^[a-z0-9][a-z0-9._-]*$ ]]; then
  echo "Lỗi: challenge-slug chỉ gồm a-z, 0-9, '.', '_', '-'" >&2
  exit 1
fi

dest="$root/docs/writeups/$event/$slug.md"

if [[ -e "$dest" ]]; then
  echo "Đã tồn tại: $dest" >&2
  exit 1
fi

mkdir -p "$(dirname "$dest")"
# Lấy đúng khối ````markdown bên trong trang mẫu (bỏ phần giải thích).
awk '
  /^````markdown$/ { inside = 1; next }
  inside && /^````$/ { inside = 0; next }
  inside { print }
' "$root/docs/guides/writeup-template.md" | sed \
  -e "s|CHALLENGE_NAME|$slug|g" \
  -e "s|CTF_NAME|$event|g" \
  -e "s|YYYY-MM-DD|$(date +%F)|g" > "$dest"

echo "Đã tạo $dest"
echo "Sửa nội dung rồi:"
echo "  git add docs/writeups/$event/$slug.md"
echo "  git commit -m \"writeup: $event — $slug\""
echo "  git push"
