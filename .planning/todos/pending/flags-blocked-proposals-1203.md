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

## Status (2026-12-04 evening): 28 landed, `flags adopt`, what is left

Run 20261204-fable-opus's 50 sweep hits went through `flags propose` (8 new, F-0132 to F-0139)
and container regates; the owner approved every proposal that regated. 28 landed in three
rounds: 11 (F-0006, F-0099 to F-0110, F-0132, F-0133), 8 (F-0102, F-0105, F-0129, F-0130,
F-0135, F-0137 to F-0139) and 9 repaired by hand (below). Queue after: 103 landed, 35 failed,
1 proposed; UFO2P 186 and TACP 199 landed, SHA-1s unchanged.

**Hand repairs.** New verb `flags adopt` (a0229384) pins a candidate merged by hand. Five agents
merged 18 "does not compile / declare differently / cannot splice" candidates under
build/flags/<id>/ (bodies verbatim from hits, declarations reconciled, compile-checked with
`reverseapoc cc`); adopted and regated: F-0010, F-0020, F-0022, F-0027, F-0040, F-0042, F-0079,
F-0107 and F-0112 landed; F-0021 and F-0098 regated to a broken committed sibling under
`-oneatx` (debug_log_printf; func_0001F1F0) and move to the sibling group.

**Left, by kind (owner rulings where marked):**
- Already matched, nothing to land: F-0014, F-0019, F-0028, F-0030 (every function matched under
  the base rule). Closed by the owner with the new `flags reject` (2026-12-04).
- Needs a body rewrite and a new match: F-0034 (the committed C declares D_000F3DC6 an array, the
  hit uses it as an s16), F-0114 (under `-ox` wcc386 merges the two functions' identical code,
  which the original does not: likely a wrong unit boundary).
- Owner call: F-0075 compiles only with a `#define` casting func_0004DAA0's argument, which
  would land in committed source; or drop DAA0 from the proposal.
- Lint: F-0134 (func_00030500) needs Watcom's `<stdlib.h>` for the abs() intrinsic under `-ox`;
  the C89 lint runs clang `-nostdlibinc` and refuses it. Decide a compat declaration or a lint
  allowance.
- Batch proposal F-0047: `adopt` takes sweep proposals only.
- The rule breaks a matched sibling (now 22, F-0021 and F-0098 included) or no rule fits the
  unit (3): design pending, re-match the sibling under the new rule first, a unit split second.
- F-0131 failed its first regate; F-0005's candidate changed (`flags propose` again).
- 2026-12-08: spike 014's two tooling fixes are in (owner ruling 2026-12-08): `flags regate` tries a proposal's alternatives in order when its rule fails and keeps the one that passes as the rule (F-0085), and propose, rebuild, adopt and the regate keep a candidate's functions in address order (F-0021's sibling). Re-gate F-0085 and F-0021 next; the gate rule 1b and the sibling re-match lane stay open.

## Status (2026-12-08/09): spike 014, owner rulings, 8 more landed

Spike 014 (.planning/spikes/014-flag-neighbours) sorted the 25 neighbour-blocked proposals.
Owner rulings of 2026-12-08: close the stale ones; gate rule 1b (our own alignment filler past
the row, byte-identical to the original); a matched sibling's C may change in a flags landing
when exact under both rules (`flags adopt --rewrites`); regate tries alternatives in order.
- Rejected (stale, every function matched since): F-0002, F-0004, F-0011, F-0016, F-0017,
  F-0025, F-0037, F-0038, F-0039, F-0072.
- Landed: F-0013, F-0095, F-0097, F-0116 (rule 1b), F-0085 (its alternative), F-0073, F-0119,
  F-0136 (sibling rewrites). UFO2P 189, TACP 205 landed after.
- Still blocked, each with its reason in the spike: F-0021 (the hit fails once in address
  order), F-0098 (sibling func_0001F1F0, about 75 shapes), F-0121 (best 85.50% with the old
  rule kept), F-0124 (needs matched F3B0 changed in a way the old rule refuses: owner ruling),
  F-0127 (the padded-table span, rule 1b's case d cannot hold: owner ruling), F-0026 (function
  boundaries around 50EA0-50EF0: a functions.csv review), F-0131 and F-0005 (failed regate / no
  common rule), F-0007 (exact under -4r -ox, a rule not in its evidence: needs an owner-sourced
  proposal), F-0034, F-0114, F-0075, F-0134, F-0047 (as above).

## Status (2026-12-09): tooling for F-0124 and F-0007 built, landings pending

Owner rulings of 2026-12-09, tooling on branch d34-flags (landings after the held-v2b runs):
- F-0124 (named one-off): `flags adopt ID --rewrites func_0005F3B0 --waive-old-rule
  func_0005F3B0 --ruling "TEXT"` records the waiver (`old_rule_waived`, `old_rule_ruling`); the
  regate skips the old-rule proof for the waived name only (other rewrites are still proven;
  the whole unit under the new rule and SHA-1 identity are unchanged), and the approval commit
  says the name was accepted without the old-rule proof, quoting the ruling. F-0124's own
  evidence shares no rule (5F3E0 hit only under 11.0), so it lands as an owner proposal under
  `wcc386@10.6 -4r -oneatx -s -fpi`, which `adopt` now takes (it keeps an owner proposal's rule).
- F-0007: `flags propose --owner --exe --unit --function --rule --candidate --evidence` files
  an owner proposal (source owner, no author; evidence the driver attempts whose C it holds, so
  approve credits their models; refused in a matching session). Rule `wcc386@10.6 -4r -ox -s
  -fpi`, candidate .planning/spikes/014-flag-neighbours/rematch/F-0007/u_0001f9e0.c.
- Both units hold an open sweep proposal (F-0007, F-0124), so the owner rejects it first
  (`flags reject`), naming the owner proposal that replaces it.
- F-0127 gets no new gate rule: func_000AB240 is queued for matching instead.
- The rest stay blocked as listed above.

## 2026-12-11: F-0007 and F-0124 landed as owner proposals

On the owner's instruction Claude Code ran the owner-only verbs (signed `ayrtondenner via Claude
Code`): F-0007 and F-0124 rejected and replaced by owner proposals F-0140 (tacp u_0001f9e0, -4r
-ox, func_000213A0, landed 3c13e800) and F-0141 (ufo2p u_0005e910, -4r -oneatx, func_0005F110 and
func_0005F3E0 plus the waived rewrite of func_0005F3B0 quoting the 2026-12-09 ruling, landed
6fa62aca). Nit: F-0141's commit lists func_0005F3B0 under both "keeps" and "rewrites". F-0127:
func_000AB240 queued (todo match-func-000AB240). The rest stay blocked as listed.

## Status (2026-12-18, spike 016 follow-ups, in a clone during run 20261218-claude-spend)

Nothing regated, so the queue is unchanged (it still ends at F-0142). Regate logs stayed in the
clone's build/flags/.

- **F-0114** (tacp u_000a1610): the 3 conflicting declarations were merged by hand, then
  `flags adopt` and `regate` were run. func_000A1610 came out at 79.47% and func_000A1760 at
  53.74%. Under `-ox`, wcc386 shares the two functions' identical tail inside one unit, so ours
  is 189 B against 329. The original does not share it: the unit boundary is suspect (todo
  suspected-bad-splits). Owner ruling: split the unit?
- **ufo2p func_00050A20 and func_00050A80** (u_000502b0, `-ox` F-0071): the same effect. Each
  saved exact check was exact only because it broke the matched func_000509C0 (three identical
  tails, so only one can match in this unit). The same ruling applies.
- **F-0075** (tacp func_0004DAA0): no repair that only changes declarations exists. The callers
  pass an int and the hit takes a struct pointer, and wcc386 refuses that under any prototype.
  The 2026-12-04 `#define` cast merge gets func_0004D220, func_0004D270 and func_0004DAA0 to
  100% in a unit check. func_0004D2D0 is 112 B against 106 (data-in-code row D_0004D33C follows
  it) and passes only when it is the last function in the file. With func_0004D2D0 left as
  INCLUDE_ASM the unit passes, but `flags adopt` cannot express that. Owner ruling: may the cast
  form land, and may func_0004D2D0 be dropped for now?
- **F-0143** (new, tacp func_000A37A0 from run 20261119-3s-new): the hit is 100%, but under
  `-oneatx` the unit's matched func_000A3460 falls to 98.85% (its last byte). The unit's landed
  rule is `-ox` (F-0081). This joins the "rule breaks a matched sibling" group.
- **F-0144** (new, ufo2p func_00049A80): 88.96% in the whole-unit build (624 B against 576), and
  the matched func_0004A1E0 fails its relocation check. The landed rule is `-ox` (F-0120).
  Same group.
- **ufo2p func_000A8970**: `flags propose --from-attempts 20261215-s015-sol` aborts with
  `error: func_000A8D70`, an uncaught SpliceConflict in contextpack.in_address_order. The hit
  declares func_000A8D70 as an extern prototype and also defines it. That is a tool defect;
  the only other route is `--owner`.

## Status (2026-12-31): the splits were not needed, F-0075 and F-0134 landed

- **F-0134:** landed on 2026-12-30 with `#pragma intrinsic(abs)` (ufo2p func_00030500).
- **F-0075:** landed with the cast at the two call sites, func_0004D2D0 left as assembly (`flags adopt
  --leave-asm`) and the old-rule proof of func_0004D220 waived (owner, 2026-12-31): the changed prototype
  clashes with the committed one, so the regate cannot rebuild the old unit; `judge` has it exact alone
  under both rules.
- **The three identical tails (func_00050A20, func_00050A80) and F-0114: no unit split.** `-ox` merges equal
  tails inside a unit, `-oneatx` does not. Under `-4r -oneatx -s -fpi` all eight functions of u_000502b0
  are exact together (F-0214, was `-ox`), and so are func_000A1610 and func_000A1760 (F-0215). The unit
  lines stand; spike 016's "the boundary is suspect" does not follow from the merged tails.
- **func_000A8970:** `flags propose` no longer aborts on it; landed as F-0206.
- **func_000AB650** (todo flag-blocked-rows Q4) and **func_0006F3C0** landed by hand.
- **Still open from held-v4:** F-0188 (tacp u_00087ff0, three functions differ in the unit), F-0193 (tacp
  u_000b9ba0, breaks matched func_000BAC50 by 1 byte), func_000BFB90 of F-0194 (its table sits mid-unit),
  func_0009E0C0 and func_0009FB60 of F-0204 (exact under `-5r -oneatx`, 9 and 6 bytes of filler off
  under `-4r`, where the unit's func_000A1990 landed), and ufo2p func_0005CCF0 (exact only with the
  unmatched func_0005CD00 compiled after it).

## Status (2027-01-01): after run 20261231-spend, what stays blocked and why

81 new or reopened proposals were re-gated; the landed ones are in config/cflags-proposals.toml. Thirteen blocked
proposals were checked as whole units under nine rules (10.5, 10.6 and 11.0; `-oneatx`, `-ox`, `-ot`, none; `-5r`):
no rule keeps every function of any of them.

- **A matched function's own code changes under the rule** (needs that function rewritten so it is exact under
  both, `flags adopt --rewrites`, or a unit split): F-0026 (ufo2p 00050D30, 00050F50), F-0098 (tacp 0001F1F0),
  F-0121, F-0127, F-0131 (00087090), F-0146 (00023C40), F-0149 (00041530, 000415F0), F-0193 (000BAC50), F-0216
  (00017400), F-0226 (000443F0), F-0234 (00056D70), F-0248 (0008E3A0), F-0253 (0009C960, two registers
  swapped, 4 bytes), F-0272 (00034FE0), F-0277 (0004A1E0: its jump table and filler are 48 bytes against 44).
- **Two exact functions with no rule to land under** (run 20261231-spend, no proposal): tacp `func_0004D160` in
  u_0004c350 merges its tail with 0004D090 under `-ox`; under `-oneatx` both are exact and the matched
  0004C530 is off by a register swap of 4 bytes. tacp `func_000A1150` in u_000a0c60 merges its tail with
  the matched 000A10A0 under both rules.
- **A function of the original that has no row:** F-0284 is exact once functions.csv has
  `0x00060470,0x000604B0,func_00060470,game,u_000602e0,call`; F-0026's 00050EA0 also defines 00050ED0 and
  00050EF0. Row changes are the owner's.
- **The C89 lint cannot parse Watcom's `:>`** (base operator): F-0258 and F-0305 are exact and fail only there.
- **Open, not looked at again:** F-0021 (needs a matched function between 00012310 and debug_log_printf),
  F-0166, F-0188, F-0260, F-0262, F-0283.
- **Exact only out of address order**, which `flags adopt` and the re-gate undo (owner ruling 2026-12-08): F-0158
  (tacp 000A3510 last in its unit), F-0265 (tacp 000B3380 after 000B3D20, with it 871 bytes), F-0173 (ufo2p
  000970F0, 00096A20, 00096B80). `flags adopt` has no way to keep a placement.
- **Left out of F-0308** (F-0005 refiled, landed 2390fed6): ufo2p 00061F30 and 00061F50, exact under the rule, but
  with 00061F50 as C the matched 00061FC0 compiles its tail branch differently.
- F-0309 (F-0047 refiled) landed as 1e653bf7.
