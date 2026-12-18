---
spike: 016
idea: night-economics
name: near-miss-region-stitching
type: standard
validates: "Given the saved checks of Tier 1 near-miss rows of 256 B and up, when each 0x100 region's exact C is taken from the check that got it exact and stitched into one function, then rows whose every region is exact somewhere compile to an exact function"
verdict: INVALIDATED
related: [010, 011, 015]
tags: [256b, near-miss, regions, stitching, length-shift, register-allocation, no-quota]
---

# Spike 016: near-miss region stitching (first experiment, no model calls)

## What This Validates

Spike 015 ended with sessions on rows of 256 B and up stalling exactly on their earlier best C.
Owner option A (2026-12-18): start from rows that already have partial attempts. The first
question costs no quota: do the exact 0x100 regions of a near-miss row live in different checks,
so that stitching each region's C gives an exact function?

## Rows

- Set A: the 15 picks of spike 015's `picks-r2.txt`, 345 checks from runs `20261215-s015*` and
  `20261216-s015r*`.
- Set B: Tier 1 must-match near-miss rows of 256-1023 B at 80% and up (spike 015 `picks.py`'s
  selection; 62 rows after tacp 0x0005CA80 landed), 4,111 checks from every run.
- The causes pass (`causes/`) read 68 rows (A and B, 9 shared), each row's best check with a
  `diff.json` (66 rows).

## Decomposition (Given/When/Then, risk order)

| # | Given | When | Then | Status |
|---|---|---|---|---|
| 016a | every saved check's 0x100 region board | regions exact in some check are counted per row | most near-miss rows are coverable (every region exact somewhere) | INVALIDATED: 4 of 62 B rows, 0 of 15 A rows |
| 016b | a coverable row whose regions are exact in different checks | each region's statements are taken from its owner check and checked for real | the stitch is exact | INVALIDATED on the one candidate (tacp 0x000A87C0): all 8 combinations reproduce a source check or worse |
| 016c | every exact check ever saved | compared with status.csv | exact C that never landed is found | done: 6 found in 33,079 checks, 2 landed by hand (below) |
| 016d | the remaining differences of each row's best check | sorted by cause | the dominant cause names the next tool | done: length shifts (below) |
| 016e | length-delta per region shown before register detail | a held A/B on set B | more rows convert than with the current check | proposed, needs quota (CHECKPOINT) |
| 016f | the 18 wrong-C rows (control-flow shape differs) | sessions get the shape line as the target | block/branch counts reach the original | proposed, needs quota (CHECKPOINT) |

## How to Run

From the clone or checkout root (stdlib only; reads `build/driver/**` of the checkout given):

```
uv run --no-project python -I .planning/spikes/016-near-miss-region-stitching/coverage.py <checkout>
uv run --no-project python -I .planning/spikes/016-near-miss-region-stitching/causes/causes.py <checkout>
uv run --no-project python -I .planning/spikes/016-near-miss-region-stitching/unlanded.py <checkout>
```

`inspect_row.py` prints one line per check of a row; `summarize_check.py` one line per
`check --json` file. The stitch variants of 016b were built by hand and checked with
`docker compose run --rm -T build uv run --frozen reverseapoc check tacp/u_000a87c0 --json`
(67-112 s each); their C and check JSON stay outside the repo (the JSON's window holds
instruction listings).

## Results

### 016a: coverage (`coverage.py`, `coverage.csv`)

- Set A: 0 rows coverable; 1 row (ufo2p 0x000AB090) misses one region; 2 exact regions in all
  345 checks. Coverage (exact/regions: rows): 0/2: 6, 0/3: 6, 0/4: 1, 0/5: 1, 1/2: 1.
- Set B: 4 rows coverable, 6 miss one region (always region 0, closest 6 to 68 bytes off).
  Coverage: 0/2: 27, 0/3: 21, 0/4: 3, 1/2: 6, 1/4: 1, 2/2: 2, 3/3: 2. **51 of 62 rows have no
  exact region in any check.**
- The 0x100 grid rarely lines up across checks: only 12 of 345 A checks (3.5%) and 414 of
  3,416 B checks (12%) have the original's code length, so after the first length change every
  grid region reads as differing. An instruction-aligned board from `diff.json` finds 16 (A) and
  85 (B) more clean regions but the same 4 coverable rows and 0 in A.
- Three of the four coverable rows need no stitch at all, because one check has every region exact:
  - ufo2p 0x00047D70: `20261202-terra-nm256` attempt-3 check 0006 is exact (objdiff 100, bytes
    and relocations ok, 570 of 570 B, -4r -oneatx -s -fpi, the unit's rule). The session
    ended PARTIAL with abort_reason `lint`, so it never landed; status.csv reads partial 100.00.
  - ufo2p 0x000AB090 and ufo2p 0x0006F3C0: bytes exact, but the relocation check refuses an own
    _TEXT target outside the row ("needs the unit's public-to-row map"): the jump-table
    placement limit in docs/matching.md, a tooling limit, not a C problem.

### 016b: the one real stitch (tacp 0x000A87C0, 464 B, 2 regions)

Region 0 is exact in one check and region 1 in another of the same run (each 9 bytes off in the
other region). The two C sources differ in three places: the prototype's pointer type and the
pointer form at two calls. All 8 combinations compiled and checked: 99.4068% (56 B), 99.3220%
(52 B), 99.7458% (9 B, the literal stitch, the same as a source check), 99.3644% (156 B); the
prototype changed nothing. The form of a call in region 1 decides the registers of a call in
region 0: Watcom allocates registers across the whole function, so regions are not independent
and stitching cannot combine them. No stitcher is kept.

### 016c: exact checks that never landed (`unlanded.py`, `unlanded.csv`)

`unlanded.py` scanned 33,079 saved checks under `build/driver/` and found 6 functions with a fully
exact check (objdiff 100, bytes and relocations ok) whose status.csv row is not matched:

| Function | Size | Unit rule | Outcome (2026-12-18) |
|---|---|---|---|
| ufo2p 0x00047D70 | 576 | -oneatx (F-0056) | landed 5dc1d48f. The session stopped on lint (an unprototyped call clang refuses); fixed with a full prototype and a cast call, bytes unchanged |
| ufo2p 0x00051BE0 | 134 | -oneatx (F-0086) | landed 66434014. The session's three exact checks ended PARTIAL |
| ufo2p 0x00050A20, 0x00050A80 | 87 each | -ox (F-0071) | not landable: under -ox, wcc386 compiles one of three identical tails (with matched 0x000509C0) in full and turns the others into jumps into it. Each check was exact only by breaking 0x000509C0 |
| ufo2p 0x0005CCF0 | 16 | -oneatx (F-0136) | waits for 0x0005CD00: its exact check needed a non-matching C placeholder for that neighbour |
| tacp 0x000AB650 | 31 | -ot (F-0020, since 2026-12-04) | exact only as a sibling, under the earlier default rule; needs a check under -ot |

After both landings, `ninja verify` and `gate --all` exit 0 in the container. UFO2P 222 and TACP
242 functions are landed, and the SHA-1s are identical. The shared-tail effect under `-ox` also
blocks F-0114 (tacp 0x000A1610 and 0x000A1760). In both cases the original does not share the
code, so the unit boundary is suspect: those units probably were separate files.

### 016d: causes (`causes/summary.md`, `causes/rows.csv`)

66 rows, 1,484 differing runs in each row's best check:

| Class | Runs | Rows with >= 1 | Primary cause of |
|---|---|---|---|
| Length shift (inserted or missing instruction) | 605 (41%) | 64 | 37 |
| Reloc/data reference (same opcodes, another number) | 307 (21%) | 57 | 2 |
| Register allocation only | 261 (18%) | 50 | 2 |
| Stack frame, prologue or epilogue | 175 (12%) | 41 | 2 |
| Instruction choice or order | 136 (9%) | 43 | 0 |
| Wrong C (block or branch counts differ) | - | 18 | 18 |
| Flags (C exact under other flags) | - | 6 | 5 |

- No row is last-mile (one run left); 3 rows have 2-3 runs; the median is 20.
- The code length differs in 55 of 66 rows (1-4 B: 14, 5-16 B: 21, 17 B and up: 20).
- Give-ups (770) blame register allocation 55% of the time; the diffs show register-only runs
  at 18% and length shifts at 41%. A give-up quotes the first differing instruction, which after
  a shift usually looks like a register difference. Sessions misread a length problem as a
  register problem.
- Flags rows (no model needed, owner's `flags approve`): tacp 0x000A1610 and 0x000A1760 (F-0114:
  its 3 conflicting declarations were merged by hand on 2026-12-18, and `flags adopt` plus
  `regate` still failed at 79.47% and 53.74%. Under `-ox`, wcc386 shares the two functions'
  common tail inside one unit, which the original does not, so the unit boundary is the likely
  blocker), tacp 0x0004DAA0 (F-0075, a parameter type), and
  sweep hits with no live proposal for tacp 0x000A37A0, ufo2p 0x00049A80, ufo2p 0x000A8970.

## Verdict

**INVALIDATED** for region stitching: exact regions rarely exist (51 of 62 near-miss rows have
none in any check), the 0x100 grid does not survive a length change, and where two regions are
exact in different checks, function-wide register allocation couples them. A block-wise tool
must re-check the whole function after each region edit; it cannot combine regions.

What the measurement found instead: **length shifts are the main wall at 256 B and up**, and
sessions misattribute them to register allocation. One exact match (ufo2p 0x00047D70) is sitting
unlanded behind a lint failure, and two byte-exact rows are blocked by the relocation map limit.

## CHECKPOINT (owner, before any tooling or quota)

Proposed next steps, cheapest first:
1. Done 2026-12-18: ufo2p 0x00047D70 and 0x00051BE0 landed by hand. An owner ruling is wanted on
   the -ox shared-tail units (u_000502b0, and F-0114's u_000a1610): split them?
2. The flags rows: F-0114 needs a unit-boundary ruling (a shared tail under -ox); repair F-0075, propose the three sweep hits; owner approves.
3. The relocation-map limit for ufo2p 0x000AB090 and 0x0006F3C0 (tooling, docs/matching.md).
4. 016e: `attempt check` leads with the length delta per region and the first count-changing
   run, and the skill tells sessions to fix length before registers (skill change through
   writing-skills); then a held A/B on set B, which needs quota.
5. 016f: shape-targeted sessions for the 18 wrong-C rows.
