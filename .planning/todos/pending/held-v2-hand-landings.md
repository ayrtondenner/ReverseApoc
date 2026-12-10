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
