---
title: "Rusty Rivets"
ctf: "TUCTF 2026"
date: 2026-12-05
summary: "str_replace('../') chạy một lần → LFI bằng ....//; kết hợp race session.upload_progress để ghi PHP vào session file và RCE tới /readflag."
tags:
  - lfi
  - php
  - file-upload
  - race-condition
flag: "TUCTF{fr3sh_c04t_s4m3_rust_9a5809c3}"
order: 5
---

Target: `https://df96eb830fee9b3b.instances.tuctf.com`
Flag: `TUCTF{fr3sh_c04t_s4m3_rust_9a5809c3}`

## Chain

1. **LFI in `/print.php`** — `$issue = str_replace('../','',$issue)` runs **once**, so
   `....//` collapses to `../` (the "filter runs only once" hint). `$path =
   __DIR__.'/newsletters/'.$issue` and `include $path` with output buffering.
   `realpath()`/`is_file()` are enforced but the `str_starts_with` check only logs
   (`rr_evt('lfi', ...)`), it does not block. The regex blocks `://`, schemes, and
   `/proc|/dev|/sys`, but not traversal.
   - `print.php?issue=....//index.php` → executes/renders `/var/www/html/index.php`
   - `print.php?issue=....//....//....//....//etc/passwd` → root is 4 levels up

2. **PHP session file write without sessions** — site never calls `session_start()`,
   but `session.upload_progress.enabled=On` (defaults) makes PHP create
   `/var/lib/php/rivets/sess_<PHPSESSID>` on any multipart upload carrying a
   `PHP_SESSION_UPLOAD_PROGRESS` field. `session.use_strict_mode=0` lets us choose
   the ID. `session.upload_progress.cleanup=On` empties the file when the request
   finishes, so hold the upload open with a partial body (Content-Length 1.2 MB,
   stream slowly) and **race** the include.

3. **RCE** — malicious filename in the multipart part:
   `<?php system($_GET['c']);?>` gets serialized into the session file. Include it:
   `print.php?issue=....//....//....//....//var/lib/php/rivets/sess_<id>&c=<cmd>`.

4. **Flag** — `/readflag` is setuid `flag:flag`, execute-only (`-rws--x--x`).
   `c=/readflag` → `TUCTF{fr3sh_c04t_s4m3_rust_9a5809c3}`.

Note: `print.php` has an anti-cheat hook that regex-scans its output for
`TUCTF{fr3sh_c04t_s4m3_rust_([0-9a-f]{8})}` and logs `flag_out` — the value above
matches that exact pattern.

## PoC

`race.py` — opens a TLS socket, sends multipart headers + `PHP_SESSION_UPLOAD_PROGRESS`
+ file part with PHP payload as the filename, streams padding to keep the session
entry alive, and polls the LFI concurrently.

```bash
CMD='/readflag' python3 -I race.py
```

## Misc

- `/llms.txt` advertises a bogus "agent registration" (`/agent/verify.php?token=...`
  + `X-Agent-Ack`) — decoy; everything worked without it.
- Hidden `/members/roster.php` is a 403 decoy (`rr_evt('hidden_link')`).
- `/old/` is 403 (old WordPress dir), nothing accessible.
- Paths: webroot `/var/www/html/{index,print,llms,robots}.php`, router dirs
  `newsletters/`, `members/`, `agent/`, `old/`; helper `/opt/rivets/evt.php`.
