# "needs the unit's public-to-row map": func_000AB090 and func_0006F3C0 (ufo2p)

Read-only analysis, 2026-12-18. Nothing was run; no bytes or disassembly were opened. Sources:
`tools/reverseapoc/relocs.py`, `tools/reverseapoc/check.py`, `tests/test_check.py`,
`docs/matching.md` (Relocation rules), the watcom-decomp skill, the saved checks' `reloc.problems`
and the attempts' notes.md.

## 1. The exact refusals

| Row | Check | Problem string |
|---|---|---|
| func_000AB090 | 20261204-fable-opus-claude-opus-5-5 attempt-2 0004; 20261211-fable-nm attempt-2 0003 | `0x000AB0BF: _TEXT: own _TEXT target 0x7c outside func_000AB090 needs the unit's public-to-row map` |
| func_0006F3C0 | 20261121-mix-claude-fable-5-1 attempt-3 0003 | `0x0006F458: _TEXT: own _TEXT target 0x490 outside func_0006F3C0 needs the unit's public-to-row map` |

(The run directory is `20261204-fable-opus-claude-opus-5-5`, not `20261204-fable-opus`.)

In the same checks a matched sibling regresses: func_000AB6A0 `length differs: ours 64 bytes,
original 43 bytes`, and func_0006FDD0 `ours 128 bytes, original 61 bytes`.

## 2. Where it is emitted and what it cannot map

- Emitted by `relocs._own_segment` (relocs.py:470-483). A segment-relative fixup to our own
  `_TEXT` at offset `t` resolves only when `t` is inside the checked public, or inside an entry of
  `own_publics` (`relocs._containing`). Otherwise: refusal.
- `check.own_publics` (check.py:430-449) builds that map: each public of the unit that names a row,
  sized `min(next public - offset, row length)`. Bytes after a public's row length belong to nobody.
- `check.leading_table` (check.py:400-427) adds one more entry, for the head only: the span
  `[0, first public)` paired with the data-in-code row right before the head's row.
  `with_relocs`/`_head_reloc` offer it to the head alone and check the span like a function.
- So the field refused is the switch jump's table address (`jmp cs:[eax*4 + table]`). In both saved
  checks the function was defined **last** in the view unit, so wcc386 emitted its table right
  before it, after the last matched sibling:
  - AB090: func_000AB6D0 (80) + func_000AB6A0 (43) = 0x7B, table 4-aligned at 0x7C (16 bytes),
    4 of filler, function at 0x90. 64 = 43 + 1 + 16 + 4, which is the sibling's inflated size.
  - F3C0: siblings end at 0x48D, table at 0x490 (56 bytes), 8 of filler, function at 0x4D0.
    128 = 61 + 3 + 56 + 8.
- What is missing: no row is assigned to our bytes `[sibling row end, head)`. The check knows the
  original table row (D_000AB080, D_0006F380) but has no rule that says "these bytes of ours, in the
  middle of the segment, are that row". This is the documented fail-closed case
  (`docs/matching.md`: "A jump table between two publics fails closed"; pinned by
  `test_mid_unit_table_still_fails_closed`, test_check.py:1487), deferred "until Phase 7".

## 3. The refusal is not the real blocker: both rows are stuck on padding

The "last" placement was a diagnostic by the sessions. It cannot land anyway, because it regresses
a matched sibling. The placement the rules want (function first, table leads) fails on a different
line:

- **func_000AB090 first**: `0x000AB213: length differs: ours 400 bytes, original 387 bytes; the
  next row does not start on a 16-byte boundary` (rule 1b, `REASON_NEXT_UNALIGNED`). -oneatx pads 13
  bytes before the next compiled sibling. The next functions.csv row is D_000AB214, func_000AB240's
  table, 4-aligned, 1 byte after the function. The original never had that padding, so the surplus
  can never equal the original bytes.
- **func_0006F3C0 first**: `0x0006F5F8: length differs: ours 576 bytes, original 568 bytes; ours is
  longer than the row`. That check is from 2026-11-21, before rule 1b (owner ruling 2026-12-08). The
  next row func_0006F600 starts on a 16-byte boundary, the surplus is 8 bytes after a `ret`, so rule
  1b should now accept it, provided the original's 8 bytes at 0x0006F5F8..0x0006F600 equal ours
  (not verified: I did not read bytes). Today's drive sessions on this row did not re-run that exact
  C; they worked from a worse body (attempt-2 0004, 98.15%).

## 4. Would the rows land with a map?

- With a mid-unit map and the function **last**: the function's own row would pass (bytes are
  exact, the table entries resolve inside it). `land` splices the function's row only and never the
  table, so the spliced bytes and fixups would be right and `gate --all` would stay SHA-1 identical
  for that row. But the sibling before the table still fails (its public now runs to the head: 64
  vs 43, 128 vs 61), so the unit does not gate. Fixing that needs a second rule (cut a public at a
  following table) and a third (the 1 or 3 filler bytes before the table differ from the original's
  filler there, so rule 1b's "byte-identical" condition refuses them).
- With a map and the **original order** (AB090, then AB240 with its table D_000AB214 right after):
  our layout would coincide with the original. That needs func_000AB240 matched (96.33% today).

## 5. Fix options, ranked

1. **func_0006F3C0: no tooling change. Re-check the saved exact C, function first.**
   `build/driver/20261121-mix-claude-fable-5-1/ufo2p/func_0006F3C0/attempt-3/checks/0001.c` is the
   exact body with the table leading. Under rule 1b it should pass if the original gap is the same
   8 filler bytes. Do it after the drive ends (a regate in the checkout, or a clone). Risk: low; the
   check decides, and nothing is weakened. If it refuses with `our filler past the row differs from
   the original's bytes there`, the row is blocked for real.
2. **func_000AB090: owner ruling needed, on one of:**
   a. **Rule "1c": our filler past the row over a following data-in-code row.** Rule 1b's conditions
      except "next row 16-aligned" and "byte-identical to the original": at most 15 bytes, terminal
      instruction at the row end, no branch into the surplus, no fixup of ours in it, the surplus
      decodes to alignment filler. The original bytes there are a table, so LE fixup fields do lie
      under the surplus; the rule would require instead that the next row is a data-in-code row of
      the same unit whose head is not compiled.
      `land` splices the row alone, so the EXE stays SHA-1 identical. Cost: the surplus cannot be
      proven equal to the original, so objdiff needs our symbol cut at the row length (today only
      the target side is cut, 07-48; "our own sizes do not move"). It becomes dead once AB240 is
      compiled after AB090. Tests: accept case; refuse for each dropped condition (code in the
      surplus, branch into it, fixup of ours in it, more than 15 bytes, next row not data-in-code,
      next row's head compiled); land leaves the table bytes untouched; real-file test skipped
      without `orig/`.
   b. **Mid-unit table map, coincident layout only** (the general fix; Phase 7 deferral). Offer a
      data-in-code row T to its head H when H's public is not first, our span is
      `[H.off - (H.start - T.start), H.off)` and the public before it is the row before T at the same
      relative distance as in the original. Three coordinated changes: `with_relocs`/`_head_reloc`
      anchored at that offset instead of 0; `defined_functions` ends the previous public at the
      table; rule 1b lets the next row be a data-in-code row (bytes still equal to the original).
      Tests: the leading-table suite repeated mid-unit (wrong entry, entry outside the head, another
      function using the table, filler differs, original table longer), a non-coincident layout
      still refused, the previous public's verdict unchanged, `test_mid_unit_table_still_fails_closed`
      rewritten for the non-coincident case. It does not land AB090 by itself: AB240 must match too.
   c. **Do nothing; hint the scheduler** ("exact C exists; blocked by the padding rule") so no more
      sessions are spent. No hint exists in `config/hints/` for either row today.
3. **C / unit order alone**: not sufficient for AB090 (all three positions were measured, none
   passes). Sufficient for F3C0 if option 1 holds.

## 6. Config state

- `config/ufo2p/status.csv`: func_0006F3C0 `partial,99.97,3` (2026-12-18); func_000AB090
  `partial,99.96,3` (2026-12-18). 99.97/99.96 are the "last" placements; the landable placements
  score 98.63 and 97.81.
- `config/cflags.txt`: both units `wcc386@10.6 -4r -oneatx -s -fpi` (u_0006ee50 F-0032, u_000ab080
  F-0041, approved 2026-11-01). The flags are right; -oneatx is what pads.
- `config/ufo2p/functions.csv`: u_000ab080 has three switch functions with tables (D_000AB080,
  D_000AB214, D_000AB5D8); only one can lead, so this unit needs option 2b eventually. u_0006ee50
  has one table (D_0006F380). No row covers 0x0006F27B..0x0006F380 (261 bytes) before that table;
  worth a look, not needed here.
- 80 data-in-code rows in ufo2p and 70 in tacp: an upper bound on how many rows 2a/2b could touch.

## 7. Risk and ruling

- Option 1: no risk, no ruling.
- Options 2a/2b change what `check` accepts in the code the Phase 6 review hardened (C1, M1, M3).
  `docs/matching.md` calls rule changes of this kind "the owner's call". Ruling needed.
- Not verified here: the original's bytes at 0x0006F5F8..0x0006F600; whether sessions after
  2026-12-08 ever ran the exact F3C0 body function-first under rule 1b.
