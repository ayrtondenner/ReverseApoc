# Pre-registration: Opus and Sonnet 5.5 against 5.6 on fresh rows (held-v4)

Drafted 2026-12-25, frozen 2026-12-30, committed with the frozen pick list and the analysis script
before the first session. It is not edited after that; a deviation goes into the results with its
reason.

## Question

On the same rows, packs, tools and limits, does the 5.6 model get closer to a match than the 5.5
model? Two pairs: Opus 5.5 / 5.6 and Sonnet 5.5 / 5.6. Fable 5.1 / 5.2 is left out: by rough estimate
it would cost more than both pairs together, and most of a Weekly Fable bar.

## Picks

- **Population:** tier-queue rows (`member` or `hub`) of 256 to 1023 B with no attempt record and no
  status row, less the signed asm list's held rows and the hand-off board: 273 rows at `4cf01e57` (275
  on 2026-12-25; the 2026-12-30 jump-table fix moved row sizes).
- **Why this size:** only 1 never-attempted row of 64 to 255 B is left and none under 64 B. Rows of
  1 KB and up have never matched (143 sessions to 2026-11-18, 53 on 2026-12-18).
- **Draw:** the sorted population shuffled with seed 20261226, the first 120 rows whose pack fits its cap,
  frozen in `config/benchmarks/held-v4.txt` and named in `reserved.txt` in the same commit. One row was
  over the cap (tacp 0x00022670) and the next took its place. 58 rows are under 512 B and 62 from 512 B
  up, before that swap.
- **Side effect:** held-v3's draft draws its larger rows from the same population. This leaves 153.

## Conditions

One drive, four arms side by side, 6 workers each (24; the 2026-12-25 run was steady at 30):

    uv run reverseapoc drive --hold --detach --log <log> --run 20261230-v4-models \
      --picks config/benchmarks/held-v4.txt --attempts 1 --session-minutes 45 \
      --pack-variant effort-medium --max-sessions 480 \
      --arm claude-opus-5-5=6 --arm claude-opus-5-6=6 \
      --arm claude-sonnet-5-5=6 --arm claude-sonnet-5-6=6

A launch after midnight keeps its own date in the run id.

- **Effort is pinned to medium.** The API defaults differ: Sonnet 5.5 defaults to high, the other three
  to medium. What Claude Code sends when no effort is given is not verified, so the run sets it.
- Same commit, image, skill and matched set for every arm. A hold run lands nothing, and no arm sees
  another arm's work.
- Packs are built with the listings, signature tables and struct shapes regenerated on 2026-12-30. Until
  then `build/signatures/` did not match functions.csv, so recent packs had no callee signatures: a
  score here is not comparable with an earlier run's.
- Claude arms only: an effort variant refuses other harnesses, and nothing goes to OpenAI or GitHub.

## Analysis (fixed before the run)

- **Script:** `reverseapoc.pairedpct`, committed with this file, run once and unchanged:
  `python -m reverseapoc.pairedpct --pair <run>-claude-opus-5-5 <run>-claude-opus-5-6 --pair
  <run>-claude-sonnet-5-5 <run>-claude-sonnet-5-6`.
- **Score of a row:** the best objdiff percent of the finished record's checks (`check.best_percent`); an
  exact match counts as 100. A session cut short by a tool fault or a guardrail is not finished. A
  finished session with no measured check has no score.
- **Unit:** a row where both models of a pair have a score. A row where only one has one, or neither, is
  listed and counted, never imputed.
- **Primary, per pair:** 5.6 minus 5.5, Wilcoxon signed-rank, two-sided. Zero differences are dropped, tied
  sizes take their mean rank, and p is exact over all sign assignments.
- **Two tests, Holm-adjusted, alpha 0.05.** A pair at or above it reads "no difference shown".
- **Secondary:** exact matches (exact McNemar, `stats --compare`), sweep hits under other flags, cost
  per session, minutes per session, checks per session. These decide nothing.
- **Why percent and not matches:** matches will be few at this size, and McNemar needs at least 6
  discordant rows to reach p < 0.05.
- **Power (assumption):** if paired differences have a standard deviation of about 15 points, 120 rows
  detect a mean difference of about 4 points with 80% power. Smaller gaps will read "no difference shown".

## Cost

| Arm | Sessions | Per session (basis) | Total |
|---|---|---|---|
| Opus 5.5 | 120 | $0.91 (7 first attempts at this size) | about $110 |
| Opus 5.6 | 120 | assumed equal | about $110 |
| Sonnet 5.5 | 120 | $0.35 to $0.45 (6 first attempts, mostly smaller rows) | about $50 |
| Sonnet 5.6 | 120 | assumed equal | about $50 |

About $320: up to 17% of a Claude week at the holiday half-count ($19.2 a point, itself an estimate), or
up to 33% after it ends (2027-01-03, 16:00 PT). About 7 to 9 hours.

## Steps

1. Freeze: this file, the list, its reservation, its tests and the script in one commit. Done before any
   session.
2. Dry-run the command without `--hold` (the driver refuses the two together); it must list the 120 rows
   on every arm.
3. Launch. The owner allowed drive launches in this session without a further question (2026-12-30). Only
   the owner stops it.
4. If the run dies for a tool reason, it restarts under a new run id, and the results name the dead run.
5. Run the script, then `stats --compare`. Land the exact matches, release held-v4 from `reserved.txt`,
   propose the flag hits, write up in `docs/model-comparison.md` and the paper.

## Owner decisions (the defaults stand, 2026-12-30)

1. Pairs: Opus and Sonnet (default), or add Fable 5.1 / 5.2.
2. Effort: medium for all (default), or each model's own default, which tests the product as shipped.
3. Taking 120 of the rows held-v3 would draw from: yes (default).
