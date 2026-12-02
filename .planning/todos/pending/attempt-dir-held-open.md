---
title: Find what holds an attempt directory open after a LIMIT launch
created: 2026-12-02
area: driver
files: tools/reverseapoc/driver.py
source: run 20261201-terra-256 (STOPPED error at 01:48:20)
---

# An attempt directory stayed held open for minutes after its session

**Why.** Run 20261201-terra-256 (gpt-6.1-terra, 5 workers) stopped with `PermissionError:
[WinError 5]` renaming `tacp/func_00093630/attempt-1` to `attempt-1-uncounted-2`. That session
hit the Codex 5-hour limit at 01:42:17. The probe relaunch about 6 minutes later could not move
its directory aside, so something (a Codex child, its sandbox, a container bind mount, Defender
or the indexer) still held a handle. `attempt-1-uncounted-1` had moved aside earlier in the
night without trouble.

**Done 2026-12-02.** `_move_aside` retries the rename after each of
`MOVE_ASIDE_RETRY_SECONDS` (1 to 30 s, about a minute in all) before it gives up as before
(test `test_a_held_attempt_dir_is_moved_aside_after_a_retry`).

**Left.** Name the holder the next time it happens (Sysinternals `handle.exe <dir>` or
Resource Monitor while the drive retries; the log shows `held open; moving it aside again`).
If a minute is not enough, the relaunch should go back to the queue as a transient launch
rather than stop the night.

**Done when.** The holder is named and either closed by the driver or outlasted by the retry.
