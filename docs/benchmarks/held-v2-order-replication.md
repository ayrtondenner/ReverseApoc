# Pre-registration: similarity order, read from the held-v2b base run (2026-12-09)

Owner ruling 2026-12-09: the similarity-order analysis of the held-v3 draft
([held-v3-structs-outline-order.md](held-v3-structs-outline-order.md), "Similarity order") is
applied once to run `20261127-v2-base` as a replication. It adds no session. This file is binding
from its commit. It is committed while `20261127-v2-base` is still running (launched 10:35,
2026-12-09, at 450db094) and before anyone has read that run's per-pick outcomes. Disclosure: the
orchestrating session has seen about 20 lines of the run's log, read only to check that the run
was alive (a few PARTIAL lines and one HOLD_EXACT). No outcome has been counted, listed or joined
to a pick's position. After this commit, this file is not edited. A deviation goes into the
results with its reason.

## Why this is sound

In a `--hold`, `--attempts 1` run every pick gets its session and nothing lands, so the order of
the queue changes neither a pick's pack nor its outcome (D-17). Which picks a budget-limited night
would reach first is then a question about queue positions, which two dry runs give without a
session. held-v2b's 271 picks are fresh rows under 256 B, the base run has look-alikes on, and
similarity order ranks by the best look-alike ratio, so the base run is the condition the order
would run under.

## Order captures

Both captures are taken in the main checkout after `20261127-v2-base` has ended and before
`20261127-v2-lookalike-off` is launched. That is the same commit (450db094) and the same matched
set, since a hold run lands nothing. Neither capture starts a session.

```
uv run reverseapoc drive --dry-run --json --picks config/benchmarks/held-v2b.txt --arm claude-haiku-5-5=8 --attempts 1 --max-sessions 274 --order score --run 20261127-v2-order-score
uv run reverseapoc drive --dry-run --json --picks config/benchmarks/held-v2b.txt --arm claude-haiku-5-5=8 --attempts 1 --max-sessions 274 --order similarity --run 20261127-v2-order-similarity
```

Their output is saved as `build/gate/20261127-v2/order-score.json` and `order-similarity.json`.
If either refuses (for example, `--order` refused beside `--picks`), the replication is not run,
and the reason is reported. No other ordering is substituted.

## Analysis

- **Analysed picks.** The picks of `20261127-v2-base` that finished (each got its session), that
  both captures list, and that are not over the pack cap. A pick's group is its (pass, tier) in
  the capture documents. Its position under an order is its 0-based index within its group in
  that order's list, divided by (group size - 1). A group of one gives 0.
- **Outcome.** Exact means the run's record for the pick is `HOLD_EXACT`. Every other outcome
  counts as not exact.
- **Statistic.** T = the sum, over the exact picks, of (position under score - position under
  similarity). T > 0 means similarity order puts the exact picks earlier.
- **Test.** A permutation test within groups. Under H0 the exact picks of each group are a
  uniformly random subset of that group, of the same size. The two-sided p is the share of
  100,000 permuted label sets with |T*| >= |T|, drawn with `random.Random(20261209)`. It is exact
  enumeration when the product of the groups' subset counts is 100,000 or fewer.
- **Decision (alpha 0.05, one test, no family):**
  - p < 0.05 with T > 0: reported as support for similarity order. It is not by itself a
    proposal to change the default. That waits for held-v3's own test, or goes to the owner with
    both results.
  - p < 0.05 with T < 0: recorded against similarity order.
  - Otherwise no difference is shown.
  - If held-v3 later runs, both results are reported side by side, and neither is pooled into
    the other.
- **Description only.** The exact picks in the first half of each group under each order, and a
  Mann-Whitney comparison of the best look-alike ratio between exact and non-exact picks.
- **What it cannot show.** On a real night a landed match becomes a look-alike for later rows,
  so similarity order could compound; a hold run does not measure that. Normal nights also put
  twins first, which a `--picks` run does not. The test reads queue position, not sessions saved.

## Script

The analysis script reads the two capture files and the run's records, and prints T, p and the
description. It is written and committed before it is first run on the records. Its first run
is the analysis, and it is not re-run with changed rules.

## Reporting

One paragraph and a small table in the held-v2b results section of
[model-comparison.md](../model-comparison.md), labelled as a replication on the base run, with
the two capture commands, the analysed count, T, p and the decision line above.
