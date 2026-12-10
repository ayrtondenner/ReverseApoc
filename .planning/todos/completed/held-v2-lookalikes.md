---
title: held-v2, a held set with power, and the look-alike test on it
created: 2026-11-25
area: evaluation
files: config/benchmarks/held-v2.txt, config/benchmarks/held-v2b.txt, config/benchmarks/reserved.txt, docs/benchmarks/held-v2-lookalikes.md, tests/test_stats.py
source: held-v1c ablations (docs/model-comparison.md, 2026-11-25): 0 exact in all four conditions, 0 discordant, p = 1.0
---

# held-v2, a held set with power, and the look-alike test on it

**Why.** held-v1c answered nothing. Its picks had already resisted earlier sessions, so no
condition matched anything, and a factor needs about 6 discordant picks to reach p < 0.05.
held-v2 draws from never-attempted small rows, where Haiku matches often.

**Do.** Freeze held-v2 with tests, reserve it from normal nights, pre-register the look-alike
pair (docs/benchmarks/held-v2-lookalikes.md), run it after the owner approves, land, release.

**Done when.** A dated section in docs/model-comparison.md gives the paired result and the
look-alike decision, the exact picks are landed, and held-v2 is out of reserved.txt.

## Owner rulings (2026-11-25)

| Choice | Ruling |
|---|---|
| Pool | Every never-attempted row under 256 B that the tier queue serves (a member with a member item, or a hub; no held asm row, not on the board; no status.csv row, no attempt record): a census of 274. The first ruling, never-attempted rows under 128 B including closure rows, was refused by the dry run (no night queues closure rows) |
| Count | 274 (34 under 64 B, 118 at 64-127 B, 122 at 128-255 B); the first ruling of 200 (120 + 80) is superseded |
| Seed | 20261125 was ruled for the draw; the census needs none |
| Rows matched after the freeze | Tooling: a reserved list (config/benchmarks/reserved.txt) keeps every night off the set |
| Who may queue reserved picks | Only a `--hold` night whose `--picks` file is the reserved file; a non-hold night over it is refused |
| Factor | Look-alikes only (carry can't be tested on never-attempted rows) |
| Analysed picks | Only the picks with a look-alike at the run commit (147 of 274 at 6e55ae16), listed before the base run; all 274 as description |
| k | 1 |
| Arm | `claude-haiku-5-5`, 8 workers, `--hold` |
| Budget | 2.8%week per run, 5.6% cap for the pair, `--max-sessions 274`; after the reset of Fri 2026-11-27 16:00, on the owner's go and a fresh bar reading |
| After the pair | `--land-held` the exact picks, then release held-v2; effort gets its own pair |

Design: docs/superpowers/specs/2026-11-25-held-v2-design.md.

## Status

- 2026-11-25: designed, rulings taken; reservation tooling, freeze and pre-registration in this
  batch. Runs not launched (waiting for the reset and the owner's go).
- 2026-12-08: the dry run refused held-v2.txt (tacp 0x0003A760, ufo2p 0x000B76D0, 0x000B76F0
  matched on 2026-11-28 by the F-0093 flags landing and two twins landings). Per the
  pre-registration both runs now use config/benchmarks/held-v2b.txt (271 picks: 31 / 118 / 122),
  frozen at d45a03d5 and reserved; ids and list path unchanged (owner ruling 2026-12-08);
  amendment in docs/benchmarks/held-v2-lookalikes.md. Run commands:
  `uv run reverseapoc drive --hold --picks config/benchmarks/held-v2b.txt --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=2.8%week --attempts 1 --max-sessions 274 --run 20261127-v2-base`
  and the same with `--pack-variant no-lookalikes --run 20261127-v2-lookalike-off`. Landing gap:
  todo reserved-rows-in-landings.

## Status (2026-12-09): dry runs done, the analysed list written

Both held-v2b commands dry-run with all 271 picks accepted (reserved rows left out: 3, the
dropped held-v2 picks). The pre-registered analysed list is written before any run:
`build/gate/20261127-v2/with-lookalike.txt`, from `drive --picks config/benchmarks/held-v2b.txt
--order similarity --dry-run` at 9464928a: the picks whose best look-alike ratio reaches the
pack's floor (0.6). 154 of 271: under 64 B 29 of 31, 64-127 B 91 of 118, 128-255 B 34 of 122.
Waiting on the owner's go and a Claude bar reading; then the base run, then look-alike-off.

## Results (2026-12-10): done

Both runs ran from one commit back to back with no stop (20261127-v2-base at 450db094,
20261127-v2-lookalike-off at 7d046019, the base run's own log commit). Primary test on the 154
analysed picks: 41 vs 44 exact, discordant 3 vs 6, McNemar p = 0.5078, no difference shown; the
look-alike section stays. The similarity-order replication (held-v2-order-replication.md) gave
T = +3.50, p = 0.0384, support for similarity order. `--land-held` landed 47 of 60 (13 refused,
todo held-v2-hand-landings); held-v2 and held-v2b left reserved.txt (3137e886). Results:
docs/model-comparison.md "Look-alikes on held-v2b (2026-12-09/10, Haiku 5.5)".
