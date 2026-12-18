# Spike 016, causes: what is left in near-miss rows of 256 B and up

Question: why do near-miss sessions on Tier 1 rows of 256 B and up stall at their earlier best?
This sorts what still differs in each row's best check by cause.

Source: `causes.py` (stdlib, read only against the main checkout, 2026-12-18), `rows.csv` (one
row per function). Counts, addresses and class names only: no bytes, mnemonics or operands.

## Rows

68 rows: the 15 picks of spike 015's `picks-r2.txt`, plus every Tier 1 must-match row of
256-1023 B with a partial status.csv row at >= 80% (picks.py's near-miss selection, read from
the current status.csv). 9 rows are in both sets, 53 only in the near-miss set and 6 only in
the picks (the picks below 80% and the 1 KB+ row).

Best check: the highest objdiff percent, then the fewest differing bytes, over every check of
every attempt dir in every run under `build/driver/`. Older checks have no `diff.json`, so a row
is classed from its best check that has one. That holds for 66 rows. For 5 of them that check
sits below the row's overall best (for example, ufo2p 0x00047D70 has an older 100.00% objdiff
check without a diff.json). 2 rows (tacp 0x0003D540, tacp 0x00098010) have no diff.json at all.

## Method

- Runs come from `classify.diff_runs` (the check's `diff.json`). Each run's classify class maps
  to one of this spike's classes: `register` gives register allocation; `size` and `tail` give a
  length shift; `mixed` and `branch` give instruction choice or order; `slot` gives the stack
  frame. Two overrides:
  - a run holding prologue or epilogue code (leave or ret, sub or add esp, or a push or pop
    within 12 B of either end) is frame;
  - a `mixed` run whose mnemonics agree and that touches a relocated field is reloc/data.
- Wrong C (per row): the check's shape line has different block or branch counts.
- Flags (per row): a record's `sweep_hit` (the C was exact under other flags) or a cflags
  proposal that is not rejected.
- Relocation-check problems are not counted as differences. 63 of 68 rows carry some, mostly
  "the original has no LE fixup here" and "the original has an off32 LE fixup here and ours has
  none" (310 of about 450). Those are fixups at displaced offsets, echoes of runs the diff already
  holds. 53 more are "length differs".
- Primary cause, one per row, in this order: wrong C, then flags, then a length shift (the code
  length differs), then the class with the most runs.
- Give-up reasons: the `category` field of every giveup.json across all attempts of these rows
  (770 give-ups), plus keyword counts over the give-up and note texts.

## Results

Classes (66 rows with a diff, 1,484 differing runs):

| Class | Runs | Rows with >= 1 | Primary cause of |
|---|---|---|---|
| Length shift (an inserted or deleted instruction, or a different count) | 605 (41%) | 64 | 37 |
| Reloc/data reference (same opcodes, another displacement, immediate or address) | 307 (21%) | 57 | 2 |
| Register allocation only | 261 (18%) | 50 | 2 |
| Stack frame, prologue or epilogue (incl. stack slots) | 175 (12%) | 41 | 2 |
| Instruction choice or order (same count) | 136 (9%) | 43 | 0 |
| Wrong C (block or branch count differs) | n/a | 18 | 18 |
| Flags (C exact under other flags) | n/a | 6 | 5 |
| No diff.json | | | 2 |

- classify's function-level verdict: `size` 56, `mixed` 9, `slot` 1 (ufo2p 0x00047D70, the one
  row whose runs are all frame or register: 14 slot runs, routed to `search`), none.
- Code length (ours minus the original): equal in 11 rows, off by 1-4 B in 14, by 5-16 B in 21
  and by 17 B or more in 20. 321 of the 1,484 runs are pure insertions or deletions.
- Reloc/data run pairs: 149 differ only in a number (a displacement, immediate or address), 94
  in numbers and registers, 86 in more than that. Only 6 are call or jump targets.

Last mile: **0 rows have exactly one differing run.** 3 have 2-3 (tacp 0x000A87C0 at 99.75%
with 2, and tacp 0x000A1610 and 0x000A1760 at 95.68% with 3 each, both flags rows). 63 have 4
or more. Differing runs per row: min 2, median 20, max 63.

By size (rows; runs per class):

| Size | Rows | Primary causes | Length | Reloc | Register | Frame | Choice |
|---|---|---|---|---|---|---|---|
| 256-383 | 20 | length 12, wrong C 5, flags 2, register 1 | 139 | 54 | 63 | 22 | 26 |
| 384-511 | 16 | length 9, wrong C 5, register 1, flags 1 | 135 | 70 | 86 | 31 | 39 |
| 512-767 | 27 | length 14, wrong C 7, flags 2, frame 2, reloc 1, none 1 | 264 | 129 | 83 | 115 | 55 |
| 768-1023 | 4 | length 2, reloc 1, none 1 | 28 | 45 | 24 | 3 | 10 |
| 1024+ | 1 | wrong C 1 | 39 | 9 | 5 | 4 | 6 |

Flags rows: 6 rows whose C was exact under other flags in some session, 3,065 B in all:
- tacp 0x000A1610 and 0x000A1760 (`-ox`): proposal F-0114: the 3 differing declarations
  were merged by hand on 2026-12-18, and the regate still failed (79.47% and 53.74%). Under `-ox`
  the compiler shares the two functions' common tail inside one unit, so the unit boundary is suspect.
- tacp 0x0004DAA0 (`-oneatx`): F-0075 failed to compile, a parameter type disagrees in the merge.
- tacp 0x000A37A0, ufo2p 0x00049A80 and ufo2p 0x000A8970 (`-oneatx`): a sweep hit in a record,
  but no live proposal names the function.

## Stated reasons (give-ups)

By `category` (770 give-ups): register_allocation 421 (55%), stack_layout 120, instruction_idiom
93, block_layout 66, flags 34, then other 21 and call_convention 15.

By keyword in the give-up texts: register allocation 568, types/struct/cast 429, length/size
397, branch/block layout 389, stack/frame layout 381. The note texts put branch/block layout
(2,202) just ahead of register allocation (2,192).

The stated and measured causes disagree. Sessions name register allocation in 55% of give-ups,
while register-only runs are 18% of what differs. Length shifts are 41% of runs and the primary
cause in 37 of 68 rows, yet no give-up category names them. A give-up's `still_differs` usually
quotes the first differing instruction, and with a shift that is often a register difference.

## What this implies

1. **Flags first. This needs no model.** 6 rows (3,065 B) already have C that is exact under
   other flags. F-0075 needs a declaration repair; F-0114 needs a unit-boundary ruling. The
   other 3 need a proposal. All of it goes through the owner's `flags approve`.
2. **A register-allocation search alone converts nothing here.** Only 1 row has no length,
   choice or data runs (ufo2p 0x00047D70, stack slots only), and 0 rows are last-mile. Register
   runs are spread across 50 rows, alongside other classes.
3. **The main lever is a length-fix loop, region by region.** 64 of 66 rows hold at least one
   run that changes the instruction count, and 55 differ in code length. One local insertion
   moves every later offset and fixup, and the relocation check then reports the moved fixups
   as problems. That matches the stall: a session fixes one region and the shift elsewhere keeps
   the percent flat. The tool should show a session the runs that change the count (321 pure
   insertions or deletions) and the length delta per region, before any register noise. Stitch
   regions whose length already matches.
4. **18 rows need a different control-flow shape** (the block or branch count differs). That
   is model work. The shape line is the target to give the model. Register or length tools
   will not converge on these rows.
5. Reloc/data runs (21%) are mostly one number in an operand: a struct offset, a constant or a
   global. They suit a model with the types or struct shapes in front of it, not a search.

Caveats: the frame and reloc/data overrides are heuristics on mnemonics. Runs are difflib
spans, so a single shift can split into several runs. Keyword counts are noisy, and the
`category` field is the cleaner source.
