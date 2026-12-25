# Pre-registration draft: Opus and Sonnet 5.5 against 5.6 on fresh rows (held-v4)

Drafted 2026-12-25. This is a draft: it becomes binding when committed together with the frozen pick
list, before the first session. After that it is not edited; a
deviation goes into the results with its reason.

## Question

On the same rows, packs, tools and limits, does the 5.6 model get closer to a match than the 5.5
model? Two pairs: Opus 5.5 / 5.6 and Sonnet 5.5 / 5.6. Fable 5.1 / 5.2 is left out: by rough estimate
it would cost more than both pairs together, and most of a Weekly Fable bar.

## Picks

- **Population:** tier-queue rows (`member` or `hub`) of 256 to 1023 B with no attempt record and no
  status row. 275 rows on 2026-12-25 (read-only count; signed asm and hand-off rows still to be
  removed at the freeze).
- **Why this size:** only 1 never-attempted row of 64 to 255 B is left and none under 64 B. Rows of
  1 KB and up have never matched (143 sessions to 2026-11-18, 53 on 2026-12-18).
- **Draw:** 120 rows at random, seed 20261226, frozen in `config/benchmarks/held-v4.txt` and named in
  `reserved.txt` in the same commit. A row whose pack is over the cap is replaced by the next in the
  shuffled order, before the freeze only.
- **Side effect:** held-v3's draft draws its larger rows from the same population. This leaves about 155.

## Conditions

One drive, four arms side by side, 6 workers each (24; today's run is steady at 30):

    uv run reverseapoc drive --hold --detach --log <log> --run <date>-v4-models \
      --picks config/benchmarks/held-v4.txt --attempts 1 --session-minutes 45 \
      --pack-variant effort-medium --max-sessions 480 \
      --arm claude-opus-5-5=6 --arm claude-opus-5-6=6 \
      --arm claude-sonnet-5-5=6 --arm claude-sonnet-5-6=6

- **Effort is pinned to medium.** The API defaults differ: Sonnet 5.5 defaults to high, the other three
  to medium. What Claude Code sends when no effort is given is not verified, so the run sets it.
- Same commit, image, skill and matched set for every arm. A hold run lands nothing, and no arm sees
  another arm's work.
- Claude arms only: an effort variant refuses other harnesses, and nothing goes to OpenAI or GitHub.

## Analysis (fixed before the run)

- **Unit:** a row both models of a pair finished. A session that ended on a tool fault or a timed-out
  check with no score is listed and its row is left out of that pair.
- **Primary, per pair:** best objdiff percent, 5.6 minus 5.5, Wilcoxon signed-rank, two-sided. An exact
  match counts as 100. A row where only one model has a score is counted and reported, not imputed.
- **Two tests, Holm-adjusted, alpha 0.05.**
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

1. After 20261225-spend2 ends: land its exact matches, finish the flag proposals, commit.
2. Test first: extend `tests/test_stats.py` to reproduce the held-v4 draw, as for held-v2.
3. Freeze the list, reserve it, commit this file, dry-run, show the owner the dry run.
4. Launch only on the owner's yes to that exact command.
5. Commit the analysis script before it first reads the records. Then `stats --compare`, land the exact
   matches, release held-v4 from `reserved.txt`, write up in `docs/model-comparison.md` and the paper.

## Owner decisions (defaults in place)

1. Pairs: Opus and Sonnet (default), or add Fable 5.1 / 5.2.
2. Effort: medium for all (default), or each model's own default, which tests the product as shipped.
3. Taking 120 of the rows held-v3 would draw from: yes (default).
