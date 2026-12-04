---
title: 16 flag proposals blocked at regate (2026-12-03 batch)
created: 2026-12-04
area: flags
files: config/cflags-proposals.toml, build/flags/<id>/, src/<exe>/<unit>.c
source: flags propose + regate of runs 20261201-terra-256 to 20261203-haiku-terra (7ed9a2e9); the 19 that regated were approved and landed on 2026-12-04 (4dec886f to 3c53e5f4)
---

# 16 flag proposals that cannot land yet

**Why.** Each is a sweep hit (a session's C exact under other flags), so each is a likely match,
but the regate refused it. Regate log per proposal: `build/flags/<id>/regate.json`; queue entry:
`uv run reverseapoc flags list`.

## The rule breaks an already-matched sibling (8)

The proposed flags make the hit exact but drop a matched function of the same unit below 100%,
so the EXE stops being SHA-1 identical.

| ID | Unit | Matched sibling that breaks |
|---|---|---|
| F-0116 | tacp/u_000b9ba0 | func_000B9F40, func_000B9F60 |
| F-0073 | tacp/u_000414d0 | func_00041720 (98.79%, 6 bytes) |
| F-0013 | tacp/u_00079e00 | func_0007A0A0 (86.67%, 5 bytes) |
| F-0119 | ufo2p/u_000383f0 | func_00038510 (90.43%, 28 bytes) |
| F-0121 | ufo2p/u_0004e1c0 | func_0004E2F0 (81.46%, 147 bytes) |
| F-0124 | ufo2p/u_0005e910 | func_0005F3B0 (41.18%, 39 bytes) |
| F-0127 | ufo2p/u_000ab080 | func_000AB6D0 (94.29%, 41 bytes) |
| F-0085 | ufo2p/u_00050c60 | func_00050D00 (95.38%, 15 bytes) |

Options per unit: rewrite the sibling's C so it is exact under the new flags too, find a rule
both accept, or check whether the unit is really two units (todo suspected-bad-splits).

## Hits that declare things differently: merge by hand (5)

`flags propose` refused to merge a later hit into the candidate because the two files declare
one name differently. Merge the declarations, then `flags rebuild <ID>` and re-gate.

| ID | Unit | Conflict |
|---|---|---|
| F-0010 | tacp/u_0005b360 | `unk_015E` (hit: 20261204-haiku-terra-gpt-6.1-terra func_0005CA10 attempt-1 checks/0001.c) |
| F-0112 | tacp/u_000a0c60 | a `func_000...` prototype (hit: func_000A10A0 attempt-1 checks/0002.c) |
| F-0114 | tacp/u_000a1610 | `unk_0016`, `D_00109EF4` and more (hit: 20261201-terra-256 func_000A1760 attempt-1 checks/0002.c) |
| F-0079 | tacp/u_00093bb0 | a `unk_0...` struct (hit: func_00094F30 attempt-1 checks/0002.c) |
| F-0042 | ufo2p/u_000b3400 | a `unk_...` struct (hit: func_000B3400 attempt-2 checks/0003.c) |

## The merged candidate does not compile (2)

| ID | Unit | Error |
|---|---|---|
| F-0075 | tacp/u_0004d220 | line 59, E1071: type of parameter 1 does not agree with the previous definition |
| F-0020 | tacp/u_000aa940 | line 51, E1031: name `be` not found in struct/union `unk_00C0` |

Likely the same root cause as the merges above (two hits with different struct or prototype
shapes); fix the candidate, then `flags rebuild` and re-gate.

## No single rule fits the unit (1)

F-0026 (ufo2p/u_00050d30): func_00050EA0 and func_00051110 share no rule that gives 100%
for every function; func_000510D0 is exact under `-4r -oneatx -s -fpi` and a 10.5 rule. Either
the functions need different C, or the unit split is wrong.

**Done when.** Each proposal is approved and landed, or closed with its reason in the queue.

## Status (2026-12-04, after 20acbb5e)

The 15 sweep hits of the 2026-12-04 runs gave 9 new pieces of evidence, all on proposals already
in the queue. Their regate passed F-0074 and F-0109, which the owner approved and which landed
(1dddb86f, d841007c); the other 7 regated stay blocked for the reasons above. Queue by status
(`flags list`): 75 landed, 13 proposed, 40 failed.
