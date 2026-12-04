---
title: First matching night at 256 B and up
created: 2026-11-06
area: evaluation
files: .planning/phases/07-mechanics-first-decompilation/07-39-NIGHTS.md
source: owner ruling 1 at Phase 7.1's close
---

# First matching night at 256 B and up

This job holds Phase 7.1's outcome. The phase delivered the tools and their measurements: at point 6, 0 exact and 0 near at 256 B and up, on 445 rows.

**What it is.** A measured result at 256 B and up, from two sources:
- `search` over agent C near misses of that size, such as spike 011's tacp 0x000A19D0 (90.54, one slot pair swapped);
- a matching session run on the updated skill and the `attempt asm` notes.

**What the number is set against.** Spike 011's 2 of 5 at 256-1023 B and 0 of 3 at 1 KB and up.

**When.** D-11 keeps this off until Phase 7.1 closes.

**How to measure it.** Use the Phase 7.1 curve gate, `.planning/phases/07.1-matching-tooling/measure_curve.py`, with the matched-row control over the exact rows.

## Result of run 20261107-030004 (2026-11-07): still open

No number at 256 B and up exists yet, so this todo stays open.

- **Sessions:** the night was sized to reach no 256 B row, and it stopped at 57 of 100 sessions on a docker removal race. It ran 29 functions, all under 256 B, and no session ran at 256 B or up.
- **Search:** run before the night on spike 011's near misses, 0 of 3 at 256-1023 B and 0 of 3 at 1 KB and up came out exact. Those rows are the ones spike 011's agents failed on, so this is not comparable to its 2 of 5.
- **Slots notes:** the night's 10 notes that name `slots only?` all deny it, so it gave the search no new row.

**What closes this.** The queue's first 256 B row sat at pick 88 before the night, and the first 1 KB row at pick 289. Spike 011's 2 of 5 and 0 of 3 stay the numbers to beat. The per-night record is `.planning/phases/07-mechanics-first-decompilation/07-39-NIGHTS.md`.

## Result (2026-11-18): 0 of 14 at 256-1023 B, still open

Run `20261118-256`: one GPT-6.1 Terra arm, 5 workers, frozen list `build/driver/20261118-256-picks.txt`, 45 near-miss rows of 256-1023 B and 5 of 1 KB and up. The run ENDED `queue exhausted` after 36 sessions on 14 functions, all 256-1023 B, and 0 came out exact. Six rows raised their best percent (tacp func_0001E660 86.67 to 93.89, func_0003D160 85.62 to 91.95, func_000677E0 89.48 to 91.31, three by under a point). Tables: docs/model-comparison.md, "The 256 B night and a held Codex-tier comparison (2026-11-18/19)"; night record: 07-39-NIGHTS.md.

Why 0:
- **The stop rule, not the budget.** Every session used exactly 3 of its 15 checks and stopped on the watcom-decomp rule "three different C shapes leave objdiff below 100". No session got far enough to test what more checks would buy at this size.
- **The pack cap.** The tier queue could not supply the rows: 38 of its first 40 unattempted rows at 256 B and up had context packs over the 24,576-byte cap, so the night ran on near-miss rows that earlier sessions had already failed. The 5 rows of 1 KB and up got no session: the arm's 36-session budget cap ran out after 14 functions at up to 3 attempts each (the driver labels that `queue exhausted`). A rerun that wants the 1 KB rows should put them first in the picks file or cap attempts per function at 1.
- **One arm.** Terra only, at 1.10M input tokens and about 0.41% of the Codex week a session.

Spike 011's 2 of 5 at 256-1023 B stays the number to beat, and this result does not compare like for like with it: spike 011 sampled 5 fresh rows for Claude agents, this night gave Terra near-miss rows at 3 checks each.

**Next.** Two owner rulings: how the three-shapes rule counts shapes at 256 B and up (todo `three-shapes-rule-256b`), and what to do with packs over the cap at 1 KB and up. Then run this night again.

## Rerun prepared: run 20261125-256h on Haiku 5.5 (2026-11-24)

**Owner ruling (2026-11-24).** Run the rows whose packs fit, 1 KB rows first, at most 1 attempt
per 1 KB function. Arm claude-haiku-5-5, budget about 1-1.5% of the Claude week (about 0.01% a
session, so about 100-150 sessions).

**Picks.** `build/driver/20261125-256h-picks.txt` (gitignored; built in a clone at 9b98ecc7).
Each row carries a comment with its size, best percent, bytes left and pack size.
- Source: every row of 256 B and up that a `--picks` night can queue (`picks_queue_keys`), not
  matched and not on the hand-off board: 828 rows. No over-cap verdicts existed yet (the
  checkout has no build/driver/over-cap.json), so each row's pack was built with the driver's
  own `ExeWorld.pack` (listings regenerated, the checkout's Ghidra drafts copied): 661 fit,
  167 are over the 24,576-byte cap (163 of 1 KB and up, 4 of 256-1023 B) and are left out.
- 1 KB and up: all 77 rows that fit, 1 attempt each (29 near misses), 93,648 bytes, 72,579
  bytes left.
- 256-1023 B: the first 24 of 584 that fit, by bytes left (size * (100 - best_percent) / 100),
  3 attempts each; all 24 are near misses (best 86.99 to 99.97), 9,459 bytes, 606 bytes left.
  The band is cut where 77 + 3 * 24 = 149 sessions fills the budget (the next row has 43.5
  bytes left).
- 27 of the 50 rows of 20261118-256 are in it (its 5 rows of 1 KB and up among them).
- Order: a `--picks` night queues the picks in the tier queue's order, not the file's (the
  file lists 1 KB rows first, for reading). With `--max-sessions` at the picks' demand,
  every pick gets its pass, so the order only matters if the budget meter stops the arm early.

**The cap.** New flag `drive --attempts-1k N` (1 to 3; default off, so 3 as for every row):
the pass of a function of `driver.ATTEMPTS_1K_MIN` (1024) bytes and up runs at most N
sessions (`DriveConfig.attempts_1k`, `_Night._attempts(pick)`); the console label and a match
commit read `attempt 1/1`. Tests: `test_attempts_1k_caps_the_pass_of_a_function_of_1_kb_and_up`,
`test_attempts_1k_off_keeps_every_pass_at_attempts_per_function` (tests/test_driver.py),
`test_attempts_1k_reaches_the_options`, `test_attempts_1k_outside_1_to_3_is_refused`
(tests/test_cli.py), `test_run_drive_hands_attempts_1k_to_the_night` (tests/test_drive.py).

**The command** (5 workers, within Haiku's max_workers 10; 150 sessions = the budget's cap and
the picks' 149 with one to spare for a transient launch):

```
uv run reverseapoc drive --run 20261125-256h --picks build/driver/20261125-256h-picks.txt --arm claude-haiku-5-5=5 --arm-budget claude-haiku-5-5=1.5%week --max-sessions 150 --attempts-1k 1
```

Checked with the same arguments under `--dry-run` in the clone, through `cli.main` with only
the docker steps stubbed (the preflight's container `uv sync` and the container's Ghidra
drafts): exit 0, the budget line reads 150 sessions and about 10.6 expected matches, and all
101 picks are listed with packs that fit (no over-cap line). The real `--dry-run` in the
checkout runs the full preflight; run it there before the night.

## Result of run 20261201-terra-256 (2026-12-01/02, Terra): 0 exact, 5 sweep hits, still open

The 20261125-256h picks ran on gpt-6.1-terra (Codex, 5 workers) instead of Haiku:
`drive --picks build/driver/20261125-256h-picks.txt --arm gpt-6.1-terra=5 --max-sessions 150
--attempts-1k 1`. 98 of 101 picks fit the cap at launch.

- **Sessions (T):** 91 over three Codex 5-hour windows (about 30 a window), on 50 distinct
  functions; 0 matched, 3 GAVE_UP, the rest PARTIAL. STOPPED error at 01:48:20 (todo
  attempt-dir-held-open), after the driver committed its attempt log (cc7acdd7); status.csv
  committed by hand (a9071f99); `ninja verify` and `gate --all` green after it.
- **Sweep hits (5, parked for `flags propose`):** tacp func_000677E0 (`-4r -oneatx -s -fpi`),
  func_000BAC50 (`-4r -ot -s -fpi`), func_00050050, func_000A1610, func_000A1760 (each
  `-4r -ox -s -fpi`). Each is an attempt that matches under other flags, so each can land after
  `flags propose` and the owner's `flags approve`.
- **Best percent:** 18 rows improved, among them ufo2p func_000764C0 (1 KB+) 84.34 -> 96.03,
  func_00088210 55.71 -> 78.94, func_000AB090 97.81 -> 98.50, tacp func_0004C060 88.61 -> 94.90.
- **Queue starvation:** from about 00:47 the tier queue served capped members again (D-08,
  review I1: tier and member-before-hub come before passes), and 48 picks never started (5 at
  256-1023 B, 43 of 1 KB+, the hubs and tiers 2-4). Owner ruling 2026-12-02: a fixed-list queue
  (`TierQueue.only`) orders passes first. Follow-up run 20261202-terra-256b on those 48
  (`build/driver/20261202-terra-256b-picks.txt`).

## Runs 20261202-terra-256b and 20261202-terra-nm256 (2026-12-02/03, Terra): first match at 256 B+

- **20261202-terra-256b** (the 48 picks the first run never started): ENDED at max sessions, 60
  sessions, 0 matched, 5 over the pack cap. Its --picks queue counted passes over every night, so
  the 5 rows at 256-1023 B never started (fixed in 206017da).
- **20261202-terra-nm256**: the near-miss rows of 256 B and up at 80% or more, by bytes left, not
  tried since 2026-12-01 (49 of 50 fit): 127 sessions, **1 matched: tacp func_00023AA0, 272 B, best
  84.00 before, attempt 1 (e276a718)**, 3 sweep hits parked (ufo2p func_0004A1E0 `-4r -ox -s -fpi`,
  tacp func_0008F2F0 and func_0004DAA0 `-4r -oneatx -s -fpi`). STOPPED interrupted by the owner
  while paused on the Codex 5-hour limit (5d94f1e0).
- **Across the three Terra runs (278 sessions):** 1 exact at 256-1023 B, 8 sweep hits waiting on
  `flags propose` and the owner's `flags approve`, 0 at 1 KB and up (43 rows of 1 KB+ tried once).
  Spike 011's 2 of 5 at 256-1023 B is from fresh rows; these were rows earlier sessions failed.

## Closed 2026-12-04 (owner ruling)

The question this todo held, a measured result at 256 B and up, has its first answer: run
20261202-terra-nm256 matched tacp func_00023AA0 (272 B, best 84.00 before, attempt 1, e276a718),
1 exact over 278 Terra sessions at 256 B and up on rows earlier sessions had failed. 1 KB and up
stays at 0 (43 rows tried once). The owner closed the todo on 2026-12-04; later nights at this
size report in docs/model-comparison.md, and the open tooling at this size lives in
structure-first-large-functions and attempt-check-full-diff.
