---
title: Mẫu writeup
description: Khung Markdown chuẩn để viết một writeup CTF.
---

# Mẫu writeup

Copy khung dưới đây cho mỗi challenge, hoặc chạy `scripts/new-writeup.sh` để tạo file tự động.
Giữ bài ngắn gọn, đủ để người khác tái hiện trong vài phút.

````markdown
---
title: CHALLENGE_NAME
description: "<1 câu mô tả ngắn gọn>"
date: YYYY-MM-DD
ctf: "CTF_NAME"
category: web        # web | pwn | crypto | reverse | forensics | osint | misc | ai-ml
difficulty: easy     # easy | medium | hard
points: 0
flag_format: "<CTF{...}>"
author: "Quangtd719"
---

# CHALLENGE_NAME

## Tóm tắt

<1–2 câu: đề cho gì, lỗi / ý tưởng cốt lõi là gì.>

## Khai thác

### Bước 1: <Quan sát đầu tiên>

<Mô tả ngắn gọn quan sát/dữ kiện dẫn tới hướng giải.>

```python
# Script hoàn chỉnh: từ dữ liệu đề bài → in ra flag
```

### Bước 2: <Khai thác> (nếu cần)

<Chỉ thêm bước khi thật sự giúp người đọc kiểm chứng nhanh.>

## Flag

```text
<flag thật>
```

## Bài học (tuỳ chọn)

- <Điều đáng nhớ>
````
