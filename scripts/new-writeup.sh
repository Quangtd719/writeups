#!/usr/bin/env bash
# Tạo writeup mới từ mẫu.
# Dùng: scripts/new-writeup.sh <ctf-slug> <challenge-slug> [tên CTF hiển thị]
# Ví dụ: scripts/new-writeup.sh tuctf-2026 medgraph "TUCTF 2026"
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "Dùng: $0 <ctf-slug> <challenge-slug> [tên CTF hiển thị]" >&2
  echo "Ví dụ: $0 tuctf-2026 medgraph \"TUCTF 2026\"" >&2
  exit 1
fi

root="$(cd "$(dirname "$0")/.." && pwd)"
event="$1"
slug="$2"
ctf_name="${3:-$event}"

if [[ ! "$event" =~ ^[a-z0-9][a-z0-9._-]*$ ]]; then
  echo "Lỗi: ctf-slug chỉ gồm a-z, 0-9, '.', '_', '-'" >&2
  exit 1
fi
if [[ ! "$slug" =~ ^[a-z0-9][a-z0-9._-]*$ ]]; then
  echo "Lỗi: challenge-slug chỉ gồm a-z, 0-9, '.', '_', '-'" >&2
  exit 1
fi

dest="$root/writeups/$event/$slug.md"

if [[ -e "$dest" ]]; then
  echo "Đã tồn tại: $dest" >&2
  exit 1
fi

mkdir -p "$(dirname "$dest")"
sed \
  -e "s|CHALLENGE_NAME|$slug|g" \
  -e "s|CTF_NAME|$ctf_name|g" \
  -e "s|YYYY-MM-DD|$(date +%F)|g" \
  "$root/scripts/writeup-template.md" > "$dest"

echo "Đã tạo $dest"
echo "Sửa nội dung rồi:"
echo "  git add writeups/$event/$slug.md"
echo "  git commit -m \"writeup: $ctf_name — $slug\""
echo "  git push"
