---
title: Land by hand the 13 held-v2b exact picks --land-held refused
created: 2026-12-10
area: matching
files: src/tacp/u_000a6100.c, src/tacp/u_000aee40.c, src/ufo2p/u_00051d00.c, src/ufo2p/u_000629e0.c, src/ufo2p/u_00081a60.c
source: drive --land-held '20261127-v2-*' (2026-12-10): 47 of 60 exact functions landed
---

# 13 exact held picks wait for a hand landing

**Why.** `--land-held` refuses a candidate whose C declares a symbol differently from the committed
unit ("land it by hand"). The sessions ran on the unit as committed but wrote their own extern or
prototype. All 13 are exact in their attempt's check.

- tacp `u_000a6100` (`D_000E4D6E` declared differently): func_000A62C0, func_000A6300,
  func_000A6340, func_000A6380, func_000A63C0, func_000A6400, func_000A6440, func_000A6480
- tacp `u_000aee40` (func_00077DF0, func_000AE470, func_000404E0): func_000AEEA0, func_000AEF00
- ufo2p `u_00051d00` (func_000734F0): func_00051D40
- ufo2p `u_000629e0` (func_0005CD00): func_00062F80
- ufo2p `u_00081a60` (D_0016EF76, D_0016EF86): func_000827B0

The attempts are under build/driver/20261127-v2-base/ and build/driver/20261127-v2-lookalike-off/
(each refusal line in the landing log names its checks/NNNN.c).

**Do.** For each unit, reconcile the declaration with the committed one (keeping every matched
function byte-identical), land through `reverseapoc land`/gate, and commit with the session's
co-author.

**Done when.** All 13 are matched with `ninja verify` SHA-1 identical, or each one left is named
here with why.

## Status (2026-12-11): 12 of 13 landed by hand, func_000827B0 needs a flags rule

Each unit took the session's function body unchanged under the committed declarations, then
lint and `gate EXE/UNIT --attempts START=1` in the container (every matched function of the
unit still OK, splice SHA-1s unchanged). Then `ninja verify` and `gate --all` passed with UFO2P
e7488bf3 and TACP 48ef0096.

- ecd29661 tacp u_000a6100: func_000A62C0, 000A6300, 000A6340, 000A6380, 000A63C0, 000A6400,
  000A6440, 000A6480. The unit keeps `extern short D_000E4D6E;` (func_000A61D0 reads it), so
  the sessions' `*(short *)D_000E4D6E = N` became `D_000E4D6E = N`.
- 388c85bd tacp u_000aee40: func_000AEEA0, func_000AEF00 under the committed prototypes
  (`func_000404E0(int)`, as func_000AEE40 uses; the sessions' versions differed in `extern`,
  parameter names and in one case a `short` parameter).
- 805b0c59 ufo2p u_00051d00: func_00051D40 (the prototypes differed only in parameter names).
- 5821fc28 ufo2p u_000629e0: func_00062F80 (the prototypes differed only in `extern`).
- **Not landed: ufo2p func_000827B0 (u_00081a60).** The declarations are not the cause: the
  committed `signed char` and the session's `unsigned char` produce the same store. The session
  was exact only because func_00082780 was still an INCLUDE_ASM stub in its view. With both
  functions defined, the unit's rule `wcc386@10.6 -4r -s -fpi` cross-jumps the shared tail
  (`xor edx,edx; mov [D_000F5ABC],edx; call ...; ret`). The function defined second becomes
  12 B and jumps into the first, whichever order the two are in (26.15% for 827B0, or 20% for
  82780 when the order is swapped). A sweep with both defined
  (`check --sweep func_000827B0` on a scratch copy) is exact only under `-ot` and `-oneatx`,
  at 10.5, 10.6 and 11.0. A scratch check of the unit under `wcc386@10.6 -4r -oneatx -s -fpi`
  has func_00082780 and func_000827B0 both OK and the splice OK. So it needs a unit rule,
  which only goes through `flags` (owner approval); no C change can reach it under the current
  rule. The exact C is in build/driver/20261127-v2-base/ufo2p/func_000827B0/attempt-1/
  checks/0001.c (also exact in 20261127-v2-lookalike-off attempt 1).

Not written: no landing record went into progress/attempts.jsonl for the 12 hand landings.
The driver writes those records and no tool writes one for a hand landing. The commits carry
the attempts' model (Claude Haiku 5.5) as first co-author plus `Matched-By: reverseapoc
drive`, as a flags landing of driver-written C does.

## Done (2026-12-11): func_000827B0 under F-0142

Owner instruction 2026-12-11: Claude Code filed and approved the unit rule. F-0142 (owner
proposal, ufo2p u_00081a60 under wcc386@10.6 -4r -oneatx -s -fpi, evidence the exact attempt of
20261127-v2-base) regated exit 0 as written and landed in e28a005e. All 13 functions refused by
`--land-held` are now matched.
