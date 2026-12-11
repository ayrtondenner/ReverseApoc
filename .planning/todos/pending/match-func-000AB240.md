---
title: Match ufo2p func_000AB240, the likely cause of u_000ab080's 8-byte table offset (F-0127)
created: 2026-12-11
area: matching
files: src/ufo2p/u_000ab080.c, config/ufo2p/status.csv
source: owner ruling 2026-12-09 on F-0127 (todo flags-blocked-proposals-1203, spike 014)
---

# Match func_000AB240 before F-0127 is looked at again

**Why.** Owner ruling 2026-12-09: F-0127 gets no new gate rule. Under the unit's own `-4r -oneatx`,
func_000AB5F0 is at 95.83% with two length problems: the leading table span is 32 bytes against 24,
and the body 176 against 171 (spike 014 README). func_000AB240, a partial row of the same unit at
96.33% (config/ufo2p/status.csv, best on 2026-12-04, 3 attempts), is the likely cause of the 8-byte
offset, so matching it comes first.

**Do.** Queue it on the next Haiku or Fable night as a pick:

```
ufo2p 0x000AB240
```

(a picks file with that line, `drive --picks FILE`). It is also eligible for the near-miss lane at
60% and up. Once it is matched, regate F-0127 (`flags regate F-0127` in the container) and report
whether AB5F0's table span moved.

**Done when.** func_000AB240 is matched and F-0127 is regated, or a night's notes say why it cannot be.
