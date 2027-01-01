# Pre-registration: struct shapes and similarity order on held-v3 (draft of 2026-12-09, amended 2026-12-11)

Drafted on 2026-12-09, before any run of held-v3 and before held-v3 exists, and amended in place
on 2026-12-11 with the owner's rulings (listed at the end). It is the pre-registration of the
held A/B named in two todos, `struct-shapes-across-functions` and `similarity-first-picking`.
The third factor of the 2026-12-09 draft, the control-flow outline (todo
`structure-first-large-functions`), is deferred (see "Deferred: the control-flow outline"). The
file name keeps the draft's for the links to it.

It becomes binding when the owner commits it with the items of "Open before running" settled.
Once the first run below has started, this file is not edited. A deviation goes into the
results section of [model-comparison.md](../model-comparison.md) with its reason, and this file
stays as it was. Amendments made before the first run are added at the end, dated, as in
[held-v1b-ablations.md](held-v1b-ablations.md) and [held-v2-lookalikes.md](held-v2-lookalikes.md).

Placeholders, filled in by the amendment that freezes held-v3: `2026MMDD` (the run-id label),
`<C>` (the run commit), `<F>` (the freeze commit), `|S|` and `n_L` (pick counts), `<N>` (= |S| +
n_L, the `--max-sessions`) and `<B>` (the budget per run).

## Why one document for two features

The two features are measured by one design: one held set, one base run and one single-factor
variant run, with the ordering question answered from the base run alone.

- **Similarity order needs no run of its own.** In a hold run with `--attempts 1` and
  `--max-sessions` at the pick count, every pick gets one session whatever the order, and its
  pack does not depend on the order: nothing lands during the run and a hold run's work never
  reaches a pack (D-17). So a second run under `--order similarity` would repeat the base run's
  conditions pick for pick, and a paired test of it would compare two runs of one condition.
  What the order changes is which picks a budget-limited night reaches first. That is read from
  one run that gives every pick its session (score order, the default), with the queue position
  of each pick under both orders taken from dry runs at the run commit. Any full-coverage base
  run serves; this one is the base run below.
- **Struct shapes need the base and one variant run.** The section is switched off against the
  same full pack. Struct shapes apply to every size, so the variant runs over the whole set.
- **What sharing costs.** The two tests share a base run, so a fault or drift in that run
  touches both. They are one family: the decisions use Holm-adjusted p over the two tests (owner
  ruling 2026-12-11; held-v1b decided each factor alone and reported Holm as description).

## What is measured

Two single factors. Everything else (arm, skill text, prompts, cflags, image, matched set,
look-alikes, the control-flow outline, the check's `shape:` line) is the same in every run.

| Factor | On (base) | Off | Switch |
|---|---|---|---|
| Struct shapes (todo struct-shapes-across-functions) | the pack's Struct shapes section, from build/structs/<exe>/structs.json | the pack has no Struct shapes section, heading and all; structs.json is not read | `drive --pack-variant no-struct-shapes` (`attempt.NO_STRUCT_SHAPES`, built 2026-12-11 at fd156543). It reaches the session's `REVERSEAPOC_PACK_VARIANTS`, the pack cache key and the STARTED record's environment and digest as `no-lookalikes` does |
| Similarity order (todo similarity-first-picking) | n/a: measured from the base run | | **exists:** `drive --order score|similarity` (tools/reverseapoc/cli.py, `picker.ORDERS`; refused only with `--session readability` and `--land-held`). Used here only in dry runs |

- **The struct-shapes factor is the pack section only.** The skill text (watcom-decomp SKILL.md,
  the **Struct shapes** bullet) names the section in both conditions, as it names the look-alikes
  section under `no-lookalikes`. The headers `reverseapoc structs` writes are not touched.
- **The order factor, as the owner ruled it (2026-11-28).** Pass order (D-08) stays first; the
  similarity order applies within each pass. The comparison is score order against similarity
  order within each group of the tier queue, by the dry runs' tier and pass.

## Picks

One frozen file, config/benchmarks/held-v3.txt, reserved in config/benchmarks/reserved.txt in
the commit that adds it: the S rows below, sorted, then the drawn L rows, sorted (by exe, then
start, as held-v2's).

### Population

Every row of config/mechanics-members.csv that the tier queue serves (role member with a member
item, or role hub: `picker._group_rows`, the held-v2 census rule), that is not a held row of the
signed asm list (`mechanics.signed_held`) and not on config/handoff.csv at the freeze commit, in
one of two strata by functions.csv size:

- **S, under 256 B: the held-v2b picks that neither held-v2 run matched.** The held-v2 census
  took every never-attempted queue row under 256 B, so no fresh row under 256 B is left outside
  held-v2b. After the held-v2 pair and its `--land-held` (2026-12-10), the held-v2b rows that
  neither run checked exactly have had two hold sessions and no other. Their packs are fresh
  packs: hold records stay out of later packs (D-17), so a pack carries no earlier notes,
  give-ups or best C for them. Left out: a row matched in status.csv, a row with an exact record
  (MATCHED or HOLD_EXACT) in either held-v2 run (`20261127-v2-base`,
  `20261127-v2-lookalike-off`; this covers the 13 the landing refused), and a row with any
  attempt record of another run by the freeze. Rows that failed two sessions are expected to
  match less often than held-v2's fresh rows (see "Power"). Every S row is taken.
- **L, 256 to 1023 B: never attempted.** No config/<exe>/status.csv row and no attempt record in
  progress/attempts.jsonl at the freeze commit. Rows of 1 KB and up are left out: nothing at
  1 KB or more has ever matched (model-comparison.md, "The difficulty curve"). L is sampled
  (owner ruling 2026-12-11).

The rows of 256 B and up that are partial in status.csv are left out. Their packs carry earlier
work (carry), and held-v1c's partial rows gave 0 exact picks in every condition.

**Counts at 665cc7e1 (the draw helper below, read-only, 2026-12-11).** |S| = 211 (held-v2b's 271
less the 60 exact in either held-v2 run; no S row had another run's record yet). |L| = 275.
held-v2.txt and held-v2b.txt left reserved.txt on 2026-12-10 (3137e886), so normal nights can
now try S and L rows until the freeze: the counts can only fall.

### Draw

S is taken whole. L is sampled: one Python `random.Random(20261209)` draws
`sample(sorted(L), n_L)`, with

  n_L = min(|L|, (500 - |S|) // 2)

the most L sessions a run's 5.0%week leaves after S's sessions, at the per-session figures of
"Budget" (1 and 2 hundredths of a %week). At 665cc7e1: n_L = (500 - 211) // 2 = 144, so 355
picks.

No `reverseapoc` command writes a held set: held-v1 and held-v2 were written by a one-off
script and pinned by tests in tests/test_stats.py. held-v3 follows that with helpers beside
`_held_v2_census`, written and tested on 2026-12-11:

- `_held_v3_strata(queued, sizes, status, records, v2b)`: S and L by the population rules;
- `_held_v3_sample(small, large)`: S, then the seeded L sample, each sorted;
- `_held_v3_budget(|S|, n_L)`: a run's budget, rounded up to the next 0.1;
- `_held_v3_at(root, commit)`: all three from `commit`'s config (the held-v2 census files),
  progress/attempts.jsonl and config/benchmarks/held-v2b.txt;
- `test_held_v3_draw`: the draw at `_HELD_V3_BASE` (now `HEAD`), printed as the file's rows with
  the counts and the budget.

**The draw, one command, in the main checkout at the freeze commit `<F>`** (no drive running):

```
uv run --frozen pytest -q -s tests/test_stats.py -k held_v3_draw
```

Its rows go into held-v3.txt under a header that states the population, `<F>`, the seed, |S|,
|L|, n_L and its use (this document), as held-v2.txt's does. The same commit adds held-v3.txt to
reserved.txt, sets `_HELD_V3_BASE` to `<F>`, and adds tests that

- reproduce the file from `<F>` with `_held_v3_at` (skipped in a shallow clone);
- check that no pick is on the hand-off board and that the file is in reserved.txt.

### Eligibility and ineligible picks

- **At the freeze:** the population rules above.
- **Over the pack cap.** A pick whose pack is over `contextpack.PACK_CAP` (24,576 bytes) gets no
  session (`pack over cap`, or skipped as known over the cap). It stays in the file and is left
  out of every pair. The base dry run lists these picks before any session; they are named in
  the results. At 256 B and up this may be most of the L sample: on 2026-11-18, 38 of the first
  40 unattempted rows at 256 B and up were over the cap (model-comparison.md, "The 256 B
  night"). Over-cap picks spend nothing, so the runs may spend well under `<B>`.
- **Matched or on the board before or between runs** (hand work; twins and flags landings refuse
  a reserved row since todo `reserved-rows-in-landings`, so this rule is a fallback). The drive
  then refuses the file. Every run uses a copy without those picks, named held-v3b.txt, frozen
  with the same tests and reserved. The dropped picks are named, and the sample is never
  redrawn. A copy made after a run has started applies to the run not yet started. The finished
  run's records of the dropped picks are left out of every pair.

## Arm, repeats, budget

- **Arm.** `claude-haiku-5-5` (Claude Code login), 8 workers (its `max_workers`), `--hold`, the
  CLI's default effort, after the Haiku canary passes on the installed CLI.
- **Repeats.** k = 1: one session per pick and run (`--attempts 1`, `--max-sessions <N>`).
- **Budget per session.** 0.01%week under 256 B (quota.toml `week_percent`, as held-v2), and
  0.02%week at 256-1023 B: the 256 B night priced a Haiku session at about 0.018%week (1.508% for
  84 sessions, held-v1b-ablations.md amendment of 2026-11-25), rounded up.
- **Budget per run.** `<B>` = 0.01 x |S| + 0.02 x n_L %week, rounded up to the next 0.1
  (`_held_v3_budget`); by the n_L rule it is at most 5.0. At 665cc7e1: 2.11 + 2.88 = 4.99, so
  `<B>` = 5.0, and the two runs spend at most 10.0% of the Claude week (owner ruling 2026-12-11:
  about 10% in total). Haiku's session cap from the budget is floor(`<B>` / 0.01%week), above
  the pick count, so `--max-sessions` binds, as in held-v2. The meter at $9.6 a point predicts
  less than the cap.
- **When.** On the owner's go, with a Claude bar reading before and after each run. If a run
  would cross the weekly reset, the owner rules whether to start it or wait (Open item 10).

## Run matrix and order

| Run id | Picks | Variants | Struct shapes |
|---|---|---|---|
| `2026MMDD-v3-base` | held-v3.txt | none | on |
| `2026MMDD-v3-structs-off` | held-v3.txt | `no-struct-shapes` | off |

The ids carry 2026MMDD as a label and keep it if the runs start on another day.

**Order.** Base, then structs-off, back to back from a clean main checkout at one commit `<C>`.
In between there is:

- no other drive;
- no `--land-held`;
- no commit to src/, config/*/status.csv, config/benchmarks/ or the pack code;
- no `reverseapoc structs` run and no other write under build/structs/.

The matched set feeds the look-alikes and the struct section's matched marks, and structs.json is
the struct section itself.

**Before the base run, at `<C>`, written under build/gate/2026MMDD-v3/:**

1. `uv run reverseapoc structs UFO2P` and `uv run reverseapoc structs TACP`, then the sha256 of
   both build/structs/<exe>/structs.json files into `structs-sha256.txt`. They are not in the
   environment digest (`driver.ENVIRONMENT_FILES`), so this file is the record that the base run
   read the shapes it names (Open item 5).
2. Each drive command below once with `--dry-run` in place of `--hold`, with `--json`, saved as
   `dry-base.json` and `dry-structs-off.json`. A dry run builds every listed pick's pack under
   build/driver/<run>/dry-run/ and lists over-cap picks. Each dry run must accept every pick of
   the file.
3. The two order dry runs:

   ```
   uv run reverseapoc drive --dry-run --json --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --attempts 1 --max-sessions <N> --order score --run 2026MMDD-v3-order-score
   uv run reverseapoc drive --dry-run --json --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --attempts 1 --max-sessions <N> --order similarity --run 2026MMDD-v3-order-similarity
   ```

   saved as `order-score.json` and `order-similarity.json`. Each pick's document has its tier,
   level and pass, and under similarity its best look-alike ratio.
4. The analysed list, written by a script from the dry-run documents and packs alone (pack
   content, never an outcome), with its count: `with-struct-shapes.txt`, the held-v3 picks not
   over the cap whose base dry-run pack has a Struct shapes section other than `none`, and whose
   base and structs-off dry-run packs cut the same optional sections. The equal-cuts rule matters
   because the structs-off pack is smaller and can keep sections the full pack cut (look-alikes,
   best C, callers, draft, callee signatures, outline: contextpack.py `_Optional.cut`). Without
   the rule a pair could differ in more than one section.

### The commands

```
uv run reverseapoc drive --hold --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=<B>%week --attempts 1 --max-sessions <N> --run 2026MMDD-v3-base
uv run reverseapoc drive --hold --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=<B>%week --attempts 1 --max-sessions <N> --pack-variant no-struct-shapes --run 2026MMDD-v3-structs-off
```

At 665cc7e1 these would read `<N>` = 355 and `<B>` = 5.0. The cli refuses `--hold` with
`--dry-run`, and a dry run starts no session. A night is run with `drive --detach --log` from
the main session, as every night (docs/model-routing.md).

### Incomplete runs

- A run that stops before every pick has had its session is resumed once with the same `--run`
  (todo resumed-held-run-budgets: the budget is sized less what the run already spent). This
  covers a budget meter stop, a harness STOP, or a Ctrl-C on limit exhaustion.
- A run that stops at its first launch with 0 sessions, on a tooling fault, is re-run unchanged
  under a new suffix (`-b`, `-c`), as held-v1c's were. The stopped run is named in the results.
- Picks a run still did not finish are left out of every pair that run is in
  (`stats --compare`'s finished-picks rule) and named.
- If the base run is not complete after its one resume, the ordering analysis uses its finished
  picks and names the rest. A pick the base did not finish has no outcome, so it is left out of
  both orders' positions.

## Analysis and decision rules

**Outcome.** Per pick and run: exact (MATCHED or HOLD_EXACT, `stats --compare`'s rule) or not. A
pick counts in a pair only if both runs finished it (model-comparison.md "Adding the next
comparison").

### Struct shapes

- **Analysed picks.** `with-struct-shapes.txt`, further restricted to the picks whose two run
  records have the same `truncated` list (a check against the dry runs). All held-v3 picks are
  reported as description, split by stratum.
- **Test.** Exact two-sided McNemar on the discordant analysed picks, from
  `uv run reverseapoc stats --compare 2026MMDD-v3-base 2026MMDD-v3-structs-off --json`, restricted
  to the analysed list.
- **Decision (on the Holm p, see Family):**
  - p < 0.05 with base ahead: the section stays, now measured.
  - p < 0.05 with structs-off ahead: the result goes to the owner as a proposal to drop the
    section.
  - Otherwise no difference is shown. The section stays, recorded as "not shown to help at this
    power".

### Similarity order

- **Analysed picks.** The base run's finished picks that both order dry runs list, not over the
  cap. A pick's group is its (pass, tier) in the dry-run documents. Its position under an order is
  its 0-based index within its group in that order's dry-run list, divided by (group size - 1).
  A group of one gives 0.
- **Statistic.** T = the sum, over the exact picks, of (position under score - position under
  similarity). T > 0 means the similarity order puts the matched picks earlier.
- **Test.** A permutation test within groups. Under H0 the exact picks of each group are a
  uniformly random subset of that group, of the same size. The two-sided p is the share of
  100,000 permuted label sets with |T*| >= |T|, drawn with `random.Random(20261209)`. It is exact
  enumeration when a group's subsets number 100,000 or fewer in all. The tool is
  `reverseapoc.orderperm` (built for the held-v2 replication):
  `uv run --frozen python -m reverseapoc.orderperm --score build/gate/2026MMDD-v3/order-score.json --similarity build/gate/2026MMDD-v3/order-similarity.json --run 2026MMDD-v3-base`.
- **Decision (on the Holm p):**
  - p < 0.05 with T > 0: the result goes to the owner as a proposal to make `--order similarity`
    the default of normal nights (within each pass, the 2026-11-28 ruling).
  - p < 0.05 with T < 0: score stays the default, and the result is recorded.
  - Otherwise no difference is shown, and score stays the default.
- **What it cannot show.**
  - On a real night a landed match becomes a look-alike for the rows after it, so a similarity
    order could compound. Nothing lands in a hold run, so this design does not measure that.
  - Normal nights also put twins first (workflow.md, "Twins first"); a `--picks` night does not.
  - The test reads queue position, not sessions saved.
- **Description.** Matches in the first half of each group under each order, and a
  Mann-Whitney comparison of the best look-alike ratio between exact and non-exact picks.

### Family

The two tests share the base run and the set, so they are one family (owner ruling 2026-12-11).
Each decision uses the Holm-adjusted p over the two raw p-values, at alpha = 0.05. The raw
p-values are reported as well. `stats --compare` prints a Holm p only over the runs it is given,
so the family adjustment is computed by hand and shown. The held-v2 order replication (p =
0.0384, [held-v2-order-replication.md](held-v2-order-replication.md)) is a separate result and
is not in this family.

### Description only

These decide nothing:

- exact counts with Wilson 95% intervals per run and stratum;
- best percent per pick, with an exact sign test on the paired best percents of the struct
  shapes' analysed picks;
- tokens and cost per session (`stats --run`), pack bytes per condition;
- the over-cap and cut-section counts, and the meter readings.

## Power, stated in advance

Model as in held-v2: pick difficulty from a Beta with mean m and concentration 1, the variant's
odds the base's times OR, exact McNemar at alpha 0.05 (before Holm), k = 1, 800 trials
(simulation of 2026-12-09, seed 20261209). With n discordant picks all one way, p = 2 x 0.5^n,
so at least 6 are needed.

| Analysed picks | m | Power at OR 3 | Power at OR 2 | Size at OR 1 |
|---|---|---|---|---|
| 100 | 1% | 0.00 | 0.00 | 0.00 |
| 250 | 1% | 0.02 | 0.00 | 0.00 |
| 150 | 2% | 0.03 | 0.01 | 0.00 |
| 250 | 2% | 0.11 | 0.05 | 0.01 |
| 250 | 3% | 0.22 | 0.09 | 0.02 |
| 150 | 5% | 0.20 | 0.07 | 0.01 |
| 250 | 5% | 0.42 | 0.16 | 0.02 |
| 400 | 5% | 0.63 | 0.28 | 0.02 |

Expected rates:

- **S (held-v2b rows that failed two sessions).** Under the Beta model with concentration 1, two
  failures leave a mean of about m/3. held-v2's base run read 52 of 271 (19.2%), so about 6.4%.
- **L (fresh rows, 256-1023 B).** The match rate at 256-1023 B, all arms together, was 0.4 to 1%
  on the nights of 2026-11-13 and -14 (difficulty curve). Fresh rows may do somewhat better, so
  m is about 1 to 2%. Many L picks are likely over the cap and give no pair.

What follows:

- **Struct shapes.** The analysed share is not known before the dry run. With about half of the
  211 S picks and few L picks touching a shape, near 120 to 150 analysed picks at about 5%,
  power at OR 3 is about 0.2.
- **Order.** Power depends on how strongly the look-alike ratio tracks a match. The held-v2
  replication found T = +3.50, p = 0.0384 on 52 exact picks; here about 14 exact picks are
  expected (211 x 6.4% plus a few L), so only a shift at least as strong would show.

These are weak tests, like held-v2's, and "no difference shown" is the likely result for both.
The decision rules cover it. Raising the power needs a stronger arm or more picks, not a
different test.

## Reporting

One dated section in [model-comparison.md](../model-comparison.md) above "Adding the next
comparison", in the form of "Held context ablations on held-v1c". It gives:

- the struct shapes' paired table and decision; the ordering statistic, its p and the decision;
- the raw and Holm p-values;
- each run's id, head, environment digest, controls, sessions, exact, parked and over-cap picks,
  and wall time;
- `structs-sha256.txt`, the analysed count, the dropped and unfinished picks;
- every run that doesn't count, and the meter readings.

The stats, dry-run documents and analysed list go under `build/gate/2026MMDD-v3/`. The
struct-shapes and similarity-first todos each get a status line pointing to the section; the
structure-first todo gets one pointing to "Deferred" here. The paper facts pack follows (memory:
paper tracks tooling).

## After the runs

`drive --land-held '2026MMDD-v3-*'` lands the exact picks, once each, from the cheapest attempt.
Then one commit removes held-v3.txt (and any held-v3b copy) from config/benchmarks/reserved.txt.

## Deferred: the control-flow outline

The 2026-12-09 draft also tested the pack's Control-flow outline section (rows of 256 B and up,
`structure.MIN_SIZE`) with a `no-outline` variant over a large-only file, held-v3-large.txt, in a
third run, `2026MMDD-v3-outline-off`. The owner dropped that arm on 2026-12-11, to revisit later
on a stronger model. The reason: with Haiku at 1 to 2% on 256-1023 B rows, and most of those
packs over the cap, its power at OR 3 was about 0.1 or less, for up to 5.5%week. So:

- no `no-outline` variant is built;
- there is no held-v3-large.txt, no outline-off run, no `with-outline.txt`, no outline launch
  rule and no outline test in the family;
- L stays in held-v3.txt, sampled, for the struct-shapes factor and the ordering analysis; the
  outline section stays on in both runs.

A later pre-registration on a stronger arm (the draft's option: Sonnet 5.5 at about 0.02%week a
session on small rows, likely more at 256 B) takes the outline up, with its own population.

## Open before running

Each item needs an owner ruling or tooling before the freeze amendment, unless it says
otherwise. Status as of 2026-12-11.

1. **Switch for struct shapes.** Settled: `no-struct-shapes` built (fd156543), test first: the
   pack omits the section, heading and all, and nothing else changes; a drive with no variant
   keeps its pack and digest. The draft's "the section body says it is off" was replaced by
   leaving the section out (owner ruling 2026-12-11).
2. **Switch for the outline.** Deferred with the outline arm; not built.
3. **The variant names.** Settled: `no-struct-shapes`.
4. **Analysed-list and permutation scripts.** The permutation tool exists
   (`reverseapoc.orderperm`, used once for the held-v2 replication). **Open:** the script that
   writes `with-struct-shapes.txt` from the dry-run packs is to be written and reviewed before
   the base run, as held-v2's with-lookalike list was.
5. **structs.json in the environment.** **Open.** The struct shapes are a pack input outside the
   environment digest (`driver.ENVIRONMENT_FILES`). Either add their hashes to the STARTED
   record, or accept the hand-made `structs-sha256.txt` (item 1 of "Before the base run"); the
   design above uses the latter unless the owner rules otherwise.
6. **`--order` is not recorded in a run's STARTED record.** Not blocking: only dry runs use
   `--order similarity` here. It does block any later real-night comparison of orders.
7. **Power and arm.** Settled: the outline arm is dropped (owner ruling 2026-12-11).
8. **Best percent as an endpoint.** Settled with item 7: it was asked for the outline factor.
   Best percent stays description, as in every held A/B so far.
9. **Census or sample, and the budget envelope.** Settled: S whole, L sampled with seed
   20261209, sized so the two runs spend about 10% of the Claude week (owner ruling 2026-12-11;
   "Draw", "Budget").
10. **Runs across a weekly reset.** **Open.** Is a gap between the two runs acceptable, with
    nothing run or committed in between, if a run would cross the reset? Each run is at most
    5.0%week, so both fit in one week if started early enough.
11. **Holm as the decision family.** Settled: one Holm family over struct shapes and similarity
    order (owner ruling 2026-12-11).
12. **Reserving L before held-v2 ends.** Moot: held-v2 and held-v2b were released on 2026-12-10
    (3137e886). Until the freeze, normal nights can try S and L rows; the population rules drop
    them, so the counts only fall. The sooner the freeze, the larger the set.
13. **Landings on reserved rows.** Settled: todo `reserved-rows-in-landings` is completed and on
    main (`driver.reserved_reasons`; `flags approve` and `twins` refuse a reserved row).
14. **Alternatives.** Moot: (a) a no-struct-shapes arm on held-v2b needed to run before held-v2's
    `--land-held`, which happened on 2026-12-10; (b) the ordering replication on
    `20261127-v2-base` was registered and run ([held-v2-order-replication.md](held-v2-order-replication.md)).

## Owner rulings 2026-12-11

On the open items of the 2026-12-09 draft:

1. **Struct shapes switch (items 1, 3).** Build the `no-struct-shapes` pack variant. Built test
   first on 2026-12-11 (fd156543); with it the pack leaves the Struct shapes section out
   entirely.
2. **Outline arm (items 2, 7, 8).** Dropped for now, to revisit later on a stronger model: no
   `no-outline` variant, no held-v3-large.txt, no outline-off run (see "Deferred").
3. **Census or sample (item 9).** Sample instead of census, sized to about 10% of the Claude week
   in total for the two remaining runs (base and structs-off), at this document's per-session
   figures (0.01%week under 256 B, 0.02%week at 256-1023 B). Applied as S whole and L sampled
   with `random.Random(20261209)`, n_L = min(|L|, (500 - |S|) // 2), so each run's budget is at
   most 5.0%week: at 665cc7e1, 211 S + 144 L = 355 picks, 5.0%week a run, 10.0% in all.
4. **Family (item 11).** One Holm family over the factors that remain: struct shapes and
   similarity order.

For the other items this amendment follows the draft where it states a recommendation (item 1's
switch over moving structs.json; item 6 not blocking). Items 4 (analysed-list script), 5
(structs.json hashes) and 10 (weekly reset) remain open.

## Note 2027-01-01: the larger rows are used up

held-v3 was never frozen. On 2026-12-31 the owner ruled that the 153 never-attempted tier-queue rows of 256 to
1023 B could be spent on run 20261231-spend, at the expense of this set's L rows. All but tacp 0x00022670
(over the pack cap) got an Opus 5.6 session there, and the 50 smallest never-attempted rows of 1 KB and up
went to run 20270101-spend2 (25 got a session, 25 were over the pack cap). So no row of 256 to 1023 B is left for L. A freeze would have only the S
rows, or needs another population for L, such as rows of 1 KB and up or rows with one earlier attempt.
