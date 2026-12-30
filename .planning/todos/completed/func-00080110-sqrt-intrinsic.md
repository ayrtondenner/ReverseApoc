---
title: Land tacp func_00080110 (508 B, exact) - needs a ruling on `#pragma intrinsic`
created: 2026-12-26
area: matching
files: src/tacp/u_0007e3c0.c, docs/coding-style.md, .claude/rules/src.md
source: run 20261226-copilot (Copilot Haiku 5.5), attempt 1, checks/0003.c; found with spike 016's unlanded.py
---

# tacp func_00080110 is exact but cannot pass the lint

- **What happened.** The session's check 0003 is exact (508 B, objdiff 100%, reloc ok, bytes ok) under
  the unit's own rule, `-4r -oneatx -s -fpi` (F-0154). The attempt ended PARTIAL, abort_reason `lint`,
  because the C includes Watcom's `<math.h>`, which src.md does not allow.
- **What was tried.** Replacing the include with `double sqrt(double);` passes the lint but compiles to
  517 bytes, 97.89%, reloc failed. Reverted.
- **Why.** Watcom 10.6's MATH.H also holds `#pragma intrinsic(...sqrt...)`, which places the square root
  inline. So the original source was built with that header or that pragma.
- **Decision for the owner.** Agents write no `#pragma` (src.md, D-18). Either allow
  `#pragma intrinsic(<name>)` as a named exception (in the unit, or once in a project header), or leave
  the row a stub. It is no calling-convention pragma and no inline assembly. The same question blocks
  F-0134 (ufo2p func_00030500, `abs` from `<stdlib.h>`).
- **Done when** the ruling is recorded in src.md and docs/coding-style.md, and the function is landed
  through the gate or marked as waiting on it.

## Done (2026-12-30)

- **Ruling (owner, 2026-12-30):** `#pragma intrinsic(<names>)` for compiler library functions is allowed in
  matched C, a named exception to D-18 (src.md, docs/coding-style.md, `hooks.INTRINSICS`).
- **Landed:** checks/0003.c with `double sqrt(double);` and `#pragma intrinsic(sqrt)` in place of the
  include: 508 B, objdiff 100%, reloc ok, under the unit's `-4r -oneatx -s -fpi`. TACP 264.
