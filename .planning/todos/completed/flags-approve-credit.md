---
title: flags approve drops a co-author without a word after a hand merge
created: 2026-12-31
area: flags
files: tools/reverseapoc/flags.py, tools/reverseapoc/contextpack.py
source: review of the 2026-12-30/31 session
---

# flags approve can miss a credit

**Why.** `_hitting_attempts` credits an attempt only when the landed definition equals its C byte for byte. F-0075's
cast edited func_0004D270, so Haiku 5.5 dropped out of the commit; it was added by hand before the push.

**Do.**
1. In approve, name every function of the proposal that has evidence but no matching attempt, and refuse until the
   credit is given.
2. `_hitting_attempts` decodes each snapshot with a bare `.decode("utf-8")`: a non-UTF-8 hit is a traceback there,
   though propose now fails it alone. Use `_hit_text`.
3. `contextpack._carried`, multi-name pragmas only: moving `#pragma intrinsic(sqrt, abs)` above the spliced function can
   leave `int abs(int);` below it, and wcc386 then ignores the pragma for abs. It fails closed at the gate.

**Done when** each has a test that failed first.
