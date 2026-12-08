---
spike: 014
idea: flags
name: flag-neighbours
type: standard
validates: "Given the 25 failed flag proposals whose hit is exact only under a rule that breaks an already-matched function of the same unit (22) or that share no rule (3), when each regate log is tabulated, the broken siblings are recompiled under the new rule and their bytes compared with the original, and the row gaps of each unit are classified, then we know which blocks are real codegen conflicts, which are tooling or gate artefacts, whether the C of a sibling can move to the new rule cheaply, and whether a unit split is supported by the bytes"
verdict: PARTIAL
related: [011, 008]
tags: [flags, siblings, regate, filler, check-length-rule, unit-split, cflags, d-12, flag-blocked-rows]
---

# Spike 014: flag proposals blocked by a matched neighbour

## What This Validates

A unit compiles under one cflags rule. 25 proposals in `config/cflags-proposals.toml` (status
`failed`) hold a sweep hit that is exact only under another rule, and the regate refused them:
under the new rule a matched sibling breaks (22: F-0002, F-0004, F-0011, F-0013, F-0016, F-0017,
F-0021, F-0025, F-0037, F-0038, F-0039, F-0072, F-0073, F-0085, F-0095, F-0097, F-0098, F-0116,
F-0119, F-0121, F-0127, F-0136), or no rule fits every hit (3: F-0007, F-0026, F-0124). Todo
`flags-blocked-proposals-1203` left the design open: "re-match the sibling under the new rule
first, a unit split second". This spike measures which of the two the bytes support.

## Verdict

**PARTIAL.** Of the 25, only 8 are the conflict the todo describes, a matched sibling (or a
hit) whose code changes under every rule that fits the other. The rest split into stale
proposals (10), a gate artefact (5 proposals: our trailing alignment filler, F-0127 with a
leading table too), a splice-order artefact (1) and a proposal whose own first alternative
already fits (1). The cheap route works where it was tried: two siblings
became exact under both rules with a 1- and a 2-line C change. The bytes support no unit split
for 14 of the 15 live proposals: only in F-0021's unit can a possible object end (uncovered code
with a zero run) fall between hit and sibling, and its sibling matches without a split. Recommendation:
**(a), preceded by three cheap tooling and gate steps; (b) is not supported now** (below).
It is partial because the experiments were judged with `reverseapoc judge` (relocation check
and byte compare on the host) and not by a container `check`/`gate` with objdiff, and the
10.5/11.0 alternatives were not compiled.

## How it was measured

Clone at d45a03d5, a drive running in the checkout, so only reads there (the hook allows
`uv run --no-project python -I` scripts; the two scripts below put `tools/` and the clone's
`.venv` on `sys.path` by hand for that reason). orig/ and the 10.6 tree were copied into the
clone (gitignored); regate sources were copied from `build/flags/<id>/src/` into the clone's
`src/` for the compiles and restored with `git checkout` afterwards. A cflags file in the
scratchpad held the proposal rules; `reverseapoc cc --cflags` and `reverseapoc judge --cell`
compiled, never `config/cflags.txt`.

- `table.py CHECKOUT CLONE`: one row per failing function in every regate log, status looked up
  by start address (readability renames change status.csv names), row sizes from functions.csv.
- `filler_tail.py EXE OBJ FUNCS NAME...`: for a public of a compiled unit, is "ours is longer than
  the row" only our trailing alignment filler, byte-identical to the original's bytes after the
  row and ending at the next 16-aligned row? Prints booleans and lengths only.
- `gaps.py`: the kind of every gap between consecutive rows of the 15 live units (`none`,
  Watcom `filler`, all-`zero` = linker padding between objects, `code+zero` = uncovered code
  with a zero run, `other`), and whether a possible object end separates a hit from its broken
  sibling.

## 1. The table

`B` is bytes. "Tiny" is a row of 32 B or less. objdiff % and bytes differing are the regate
log's, under the proposal's rule. "matched" is status.csv by address.

| ID | Unit | Base -> rule | Hit(s), row B | Broken function, row B (status) | objdiff % | B differ | Tiny | Class |
|---|---|---|---|---|---|---|---|---|
| F-0002 | tacp/u_000778d0 | -4r -> -4r -ot | 779C0 (32) | the hit itself (matched) | 66.67 | 11 | yes | stale |
| F-0004 | ufo2p/u_0004dfd0 | -4r -> -4r -ot | 4DFD0 (32) | the hit itself (matched) | 66.67 | 13 | yes | stale |
| F-0011 | tacp/u_0006bcb0 | -4r -> -4r -ot | 6BEE0 (80) | the hit itself (matched) | 89.66 | 15 | no | stale |
| F-0016 | tacp/u_00093080 | -4r -> -4r -ot | 93A60 (64) | the hit itself (matched) | 86.96 | 15 | no | stale |
| F-0017 | tacp/u_0009b0e0 | -4r -> -4r -ot | 9BE20 (48) | the hit itself (matched) | 84.21 | 13 | no | stale |
| F-0025 | ufo2p/u_00034fe0 | -4r -> -4r -oneatx | 34FE0 (64) | the hit itself (matched) | 92.86 | 9 | no | stale |
| F-0037 | ufo2p/u_00089980 | -4r -> -4r -ot | 8A0C0 (32, matched) | 7 pager_open_section_* rows, 27 each (matched) | 75.00 | 5 each | yes | stale (siblings: filler) |
| F-0038 | ufo2p/u_000940e0 | -4r -> -4r -ot | 940E0 (64) | the hit itself (matched) | 95.83 | 6 | no | stale |
| F-0039 | ufo2p/u_0009a420 | -4r -> -4r -ot | 9A5A0 (16, matched) | none: "public func_0009A5B0_ is not a function of the unit" | - | - | - | stale |
| F-0072 | ufo2p/u_000b4470 | -4r -oneatx -> -5r -oneatx | B4B80 (96, matched) | B4470 (51, matched) | 92.00 | 39 | no | stale (Q2-B) |
| F-0013 | tacp/u_00079e00 | -4r -> -4r -oneatx | 79FE0, 7A010, 7A040, 7A070 (32 each), 7A0D0 (16), 7A0A0 (43) | the hit 7A0A0 (partial), no sibling | 86.67 | 5 | no | filler |
| F-0095 | tacp/u_000afdd0 | -4r -> -4r -oneatx | B01D0 (48) | AFDD0 (11), AFDE0 (11) | 0.00, 60.00 | 5, 5 | yes | filler |
| F-0097 | tacp/u_00010010 | -4r -> -4r -oneatx | 10DB0 (159) | 10D80 (11) | 0.00 | 5 | yes | filler |
| F-0116 | tacp/u_000b9ba0 | -4r -> -4r -ot | BAC50 (336) | B9F40 (11), B9F60 (11) | 0.00, 0.00 | 5, 5 | yes | filler |
| F-0021 | ufo2p/u_000120a0 | -4r -> -4r -oneatx | 12310 (43) | debug_log_printf_ 126E0 (1) | 0.00 | 15 | yes | splice order |
| F-0085 | ufo2p/u_00050c60 | -4r -ot -> -4r -ox | 50C90 (112) | 50D00 (45) | 95.38 | 15 | no | alternative fits |
| F-0073 | tacp/u_000414d0 | -4r -> -4r -ot | 41660 (96) | 41720 (93) | 98.79 | 6 | no | codegen, C moved |
| F-0119 | ufo2p/u_000383f0 | -4r -> -4r -oneatx | 383F0 (160) | 38510 (61) | 90.43 | 28 | no | codegen, C moved |
| F-0098 | tacp/u_0001eb30 | -4r -> -4r -oneatx | 1EC70 (75), 1EC20 (75) | 1F1F0 (126); also the hit 1EC20 (filler) | 49.61 | 38 | no | codegen |
| F-0121 | ufo2p/u_0004e1c0 | -4r -> -4r -oneatx | 4E3B0 (112) | 4E2F0 (192) | 81.46 | 147 | no | codegen, large |
| F-0127 | ufo2p/u_000ab080 | -4r -oneatx -> -5r -oneatx | AB5F0 (171) | AB6D0 (78) | 94.29 | 41 | no | filler + table: -5r not needed (E6) |
| F-0136 | ufo2p/u_0005c940 | -4r -> -4r -oneatx | 5D1B0 (96) | 5C940 (64) | 65.25 | 33 | no | codegen |
| F-0007 | tacp/u_0001f9e0 | -4r -> none in common | 21370 (48, matched), 213A0 (112) | 21370 under -oneatx: 64 B against 48, an extra `push ebx` (judge) | - | - | no | no-common = codegen |
| F-0026 | ufo2p/u_00050d30 | -4r -> none in common | 50EA0 (16), 51110 (62), 510D0 (64) | 50EA0 and 51110 have no rule in common; matched 50F50 kept | - | - | mixed | no-common |
| F-0124 | ufo2p/u_0005e910 | -4r -ox -> none in common | 5F110 (112), 5F3E0 (48) | under -oneatx: EDA0, EDB0 stay exact, F3B0 (48) breaks (extra `push ebx`); F3E0 only under 11.0 -oneatx | - | - | no | no-common = codegen + version |

All rules are wcc386@10.6 `... -s -fpi`; F-0002..F-0038 also failed their "as-written" variant
on an unmatched function (`table.py` prints both variants).

**Counts.**
- **Stale, 10** (F-0002, F-0004, F-0011, F-0016, F-0017, F-0025, F-0037, F-0038, F-0039, F-0072):
  every hit is already `matched` in status.csv under the unit's current rule. The "broken
  sibling" in their reduced regate is the hit's own committed C under the new rule. Nothing to
  land: `flags reject` like F-0014/F-0019/F-0028/F-0030 (owner). F-0072 was already found
  rejectable by the Q2-B ruling.
- **Live, 15**: 12 sibling cases plus the 3 no-common cases. They break **13 matched siblings**
  (6 tiny: 11 B x5, 1 B x1; 7 from 45 to 192 B) plus F-0007's 21370 and F-0124's F3B0.

## 2. Experiments

### E1. "Ours is longer than the row" is only our alignment filler (5 siblings, 2 hits)

Every tiny 11 B sibling is `mov dword [D_x], 1; ret`. Under `-ot`/`-oneatx` wcc386 pads the next
function to 16, so our public runs 16 B against an 11 B row and check's rule 1 refuses it
(`ours is longer than the row`; the 07-48 rule accepts only ours *shorter*). `filler_tail.py`
on the regate sources, compiled under the proposal rule:

```
PASS func_000B9F40 row=11 ours=16 code_equal=True surplus=5 surplus_filler=True gap_equal=True ends_at_next_row=True aligned=True
PASS func_000B9F60 ... (same)          F-0116
PASS func_000AFDD0 ... (same)          F-0095
PASS func_000AFDE0 ... (same)          F-0095
PASS func_00010D80 ... (same)          F-0097
PASS func_0007A0A0 row=43 ours=48 ... (same)   F-0013's own hit
PASS func_0001EC20 row=75 ours=80 ... (same)   F-0098's own hit
```

The code bytes equal the row outside fixup fields, and the 5 bytes of our filler are
byte-identical to the original's bytes between the row and the next row, which starts at our
16-aligned end. So the original object had wcc386's own inter-function filler there: the units
*were* compiled under an alignment-emitting rule, and the base-rule match of these siblings
worked only because the row stops at the `ret`. The checker can fail: the committed
u_000b9ba0 (B9F60 last in the file, no function after it) gives `FAIL func_000B9F60 ours=11
surplus=0`, and F-0021 below fails on `gap_equal`. F-0037's seven 27 B pager siblings show the
same signature (27 to 32) but F-0037 is stale.

No C change can remove this filler (it is emitted before the next function, whatever the body).
It needs a gate rule: the mirror of 07-48 option A, accepting ours longer than the row when
(1) the surplus is at most 15 B, (2) our end is 16-aligned and is the next row's start, (3) the
surplus decodes exactly to alignment filler, (4) no fixup of either side lies in it, and (5) it
equals the original's bytes there. Land would patch the row only (as now) or the row plus the
identical surplus; the whole-EXE SHA-1 still decides. That is an owner ruling, like 07-48 A
and Q2-B. With it, F-0095, F-0097 and F-0116 lose their only sibling break, F-0013's
`func_0007A0A0` stops failing, and F-0098 is left with only 1F1F0.

### E2. F-0021: the splice put the hit after its sibling

debug_log_printf_ (a lone `ret` at 0x126E0, the unit's last row) runs 16 B against 1 because
the regate source defines `func_00012310` *after* it (spliced at the end, not at its
`INCLUDE_ASM` position), so -oneatx pads the empty function to align 12310. The original's 15
bytes after 0x126E1 are zeros (`filler_tail.py`: `gap_filler=False`, all `add` = `00 00`): the
end of an object, not filler. With the C in address order (12310 at its marker, before
debug_log_printf), `judge UFO2P 0x126E0 --cell "-4r -oneatx -s -fpi"`: **exact, 1/1**. The hit
then fails instead: 12310 under -oneatx in place is 48 against 43 with different code (the
regate passed it only as the file's last function). So F-0021 is blocked by its hit, and by a
tooling bug: candidates and the R2 splice must keep functions in address order.

### E3. F-0085: its own first alternative fits

The proposal's rule is `-4r -ox`; its alternatives start with `-4r -oneatx`. Under -ox the
sibling 50D00 gets `shl eax, 2` for the original's `lea eax, [eax*4]` (41 against 45 B), a
codegen choice no C rewrite reaches. Under `-4r -oneatx`, `judge`: 50D00 **exact 45/45**, hit
50C90 **exact 112/112**. The regate tries only the first-listed rule; trying the alternatives
in order would have regated F-0085 with no C change.

### E4. F-0073: the cheap route, 1 line (C89, no asm, same meaning)

Under -ot, func_00041720 differs only in register allocation: `i` and `j` swap EBX and EDX.
Declaring `int j;` before `int i;` (nothing else) gives, on the regate source:
`judge TACP 0x41720`: committed rule **exact**, `-4r -ot` **exact** (93/93); the hit 41660
`-4r -ot` **exact** 96/96; matched sibling 415F0 `-4r -ot` **exact** 112/112. The committed C
under `-4r -oneatx` (an alternative) does not help (84.85, the same swap).

### E5. F-0119: the cheap route, 2 lines

Under -oneatx, func_00038510 kept `sVar1` in EDX where the original uses ESI beside DX.
`int sVar1` changes other bytes (91.3 under both rules). Reading `p->f_66` once into a local
(`s16 n; n = p->f_66; if (n < 8 && ...) sVar1 = n + 0x72;`): `judge UFO2P 0x38510`: committed
rule **exact 61/61**, `-4r -oneatx` **exact 61/61**; the hit 383F0 `-4r -oneatx` **exact
160/160**. The unit's third row (38490) is INCLUDE_ASM.

### E6. Siblings that do not move cheaply (judge, regate sources)

- F-0121 4E2F0 (192 B): under -oneatx it saves EDI too, 206 B (64.18); `-5r -oneatx` 221 B.
- F-0136 5C940 (64 B): -oneatx keeps a loaded value in a register where the original reloads
  it (55.0).
- F-0127 AB6D0 (78 B): `-5r -oneatx` 80/78 (91.23, `mov` for `movsx`). But the hit does not
  need `-5r`. Container `check ufo2p/u_000ab080` on the regate source under the unit's own
  `-4r -oneatx`: AB6A0 and AB6D0 `OK 100%`; the hit AB5F0 `MISMATCH objdiff 95.83%, bytes 5
  differ from 0x000AB69B` with exactly two problems, both length rules: its leading table span
  is 32 against 24 ("the original's span holds filler after its table", the case Q2-B
  refuses), and its body is 176 against 171 ("ours is longer than the row": E1's 5 B of
  trailing filler). Every code byte before the trailing surplus is equal. So F-0127 is the
  F-0072 shape again: the sibling conflict comes from choosing `-5r`, and the hit lands under
  the existing rule once the two length rules accept our filler.
- F-0098 1F1F0 (126 B, 38 B differ), F-0007 21370 (extra `push ebx`, 64/48), F-0124 F3B0
  (extra `push ebx`, 48/48 at 66.67): not tried; each needs a session.

## 3. Unit boundaries

`gaps.py` over the 15 live units (150 rows, 135 gaps): 102 `none`, 28 `filler`, **0 pure
`zero`**, 4 `code+zero` (uncovered code holding a run of 4+ zero bytes, a possible object end
inside it) and 1 `other`. The 5 non-filler gaps are code that no row covers (u_000120a0: 90 B
after 120D0, 21 B after 12310 holding a lone `ret`, 885 B after 12350; u_0001f9e0: 417 B after
20420; u_00050d30: 69 B after 50EE0): missing rows first, a `mechanics interior`/boundary-fixes
question. Splitting at every possible object end:

- **F-0021 is the one case where hit and sibling may sit in different objects** (u_000120a0
  becomes 4 pieces; 12310 in piece 1, debug_log_printf_ in piece 3, and the 15 bytes after
  debug_log_printf_ are zeros, E2). With the C in address order the sibling already matches
  under the new rule, so the split is not needed for the sibling; it may matter for the hit.
- F-0007: one possible object end, after 20420; hit 213A0 and sibling 21370 are on the same side.
- The other 13 units have no possible object end at all, and their inter-row filler is the
  compiler's own (E1).

So the bytes give no support for splitting the units of 14 of the 15 live proposals, including
F-0026 and F-0124 of the no-common ones (F-0026's 69 B gap has zero bytes but no run of 4). F-0124 is the one hint of a different object: 5F3E0 matches only under
11.0, which a unit cut would not explain either (one EXE, one compiler per object; nothing else
in UFO2P is known to be 11.0-built).

A split would also not go through `boundary-fixes.csv`: that file moves *function* starts
(`split`/`merge` of functions.csv rows) and refuses any fix touching a matched row. A unit cut
is a hand re-cut of `config/<exe>/units.csv` (`reason=hand`), plus a new src file and a cflags
line, and an owner ruling per cut.

## Recommendation

**(a), in this order; (b) only on new evidence.**

1. **Close the 10 stale proposals** with `flags reject` (owner): their functions are matched.
2. **Two tooling fixes and one gate rule, no session needed:**
   - regate tries the proposal's `alternatives` in order before it fails (F-0085);
   - `flags propose`/`rebuild` and the R2 splice keep definitions in address order, at the
     `INCLUDE_ASM` marker (F-0021's sibling; also guards every future -ot/-oneatx regate);
   - gate rule 1b (owner ruling, TDD in `relocs.py` like Q2-B): ours longer than the row by our
     own alignment filler that equals the original's bytes up to a 16-aligned next row (E1),
     and the same for a leading table span whose original already holds some filler (the
     `_padded_table` refusal, F-0127). Unblocks F-0095, F-0097, F-0116, F-0013, F-0127 (under
     its unit's existing rule, F-0127 then rejected like F-0072) and half of F-0098.
   Then re-gate all live proposals.
3. **A sibling re-match lane** for what is left (F-0073, F-0119 proven by hand here; F-0098,
   F-0121, F-0136, F-0007, F-0124 F3B0, F-0021's hit; F-0026's hits need sessions of their own
   first). Tooling it needs:
   - a pick source: the failed proposals' regate logs (unit, rule, broken siblings);
   - a per-session rule override for the unit, a temporary rules file as `check --sweep` uses,
     never `config/cflags.txt`;
   - the session's claim is the whole unit: the hit's C taken from the candidate, the
     sibling's C editable, and the attempt check passes only when every matched function of the
     unit is exact under the pinned rule (the regate's `keeps`), and the committed rule's result
     is reported beside it;
   - a held landing that commits the unit file and the cflags line together through `flags
     approve`, so a sibling's new C never lands under the old rule alone (E4 and E5 C was exact
     under both, but that is not guaranteed).
   Expected cost is low for small siblings: both tries here were 1-2 line rewrites.
4. **(b) unit splits: not now.** Revisit only for a unit where step 3 fails *and* the bytes show
   an object boundary between hit and sibling (a zero gap, a second set of statics, a different
   compiler version as in F-0124), with a `units.csv` re-cut ruled by the owner per unit.

## Open

- Container `check`/`gate` (objdiff + whole-EXE SHA-1) ran only for F-0127; E2 to E5 are judge
  verdicts (the relocation check and byte compare, no objdiff, no landing).
- 10.5 and 11.0 alternatives were not compiled (trees not copied into the clone).
- The leading-table half of rule 1b rests on one case (F-0127); its surplus bytes were not
  decoded here.
