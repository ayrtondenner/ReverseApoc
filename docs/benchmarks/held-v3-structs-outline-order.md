# Pre-registration: struct shapes, the control-flow outline and similarity order on held-v3 (draft of 2026-12-09)

Drafted on 2026-12-09, before any run of held-v3 and before held-v3 exists. It is the
pre-registration of the held A/B named in three todos:
`struct-shapes-across-functions`, `structure-first-large-functions` and
`similarity-first-picking`. It becomes binding when the owner commits it with the rulings of
"Open before running" settled. Once the first run below has started, this file is not edited. A
deviation goes into the results section of [model-comparison.md](../model-comparison.md) with its
reason, and this file stays as it was. Amendments made before the first run are added at the
end, dated, as in [held-v1b-ablations.md](held-v1b-ablations.md) and
[held-v2-lookalikes.md](held-v2-lookalikes.md).

Placeholders, filled in by the amendment that freezes held-v3: `2026MMDD` (the run-id label),
`<C>` (the run commit), `|S|`, `|L|` and `|A|` (pick counts), `<B_all>` and `<B_L>` (budgets).

## Why one document for three features

The three features are measured by one design: one held set, one base run and two single-factor
variant runs, with the ordering question answered from the base run alone.

- **Similarity order needs no run of its own.** In a hold run with `--attempts 1` and
  `--max-sessions` at the pick count, every pick gets one session whatever the order, and its
  pack does not depend on the order: nothing lands during the run and a hold run's work never
  reaches a pack (D-17). So a second run under `--order similarity` would repeat the base run's
  conditions pick for pick, and a paired test of it would compare two runs of one condition.
  What the order changes is which picks a budget-limited night reaches first. That is read from
  one run that gives every pick its session (score order, the default), with the queue position
  of each pick under both orders taken from dry runs at the run commit. Any full-coverage base
  run serves; this one is the base run below.
- **Struct shapes and the outline can share the base.** Both are pack sections, switched off one
  at a time against the same full pack. The outline exists only for rows of 256 B and up
  (`structure.MIN_SIZE`, tools/reverseapoc/structure.py:29), so its variant runs over the large
  stratum only; struct shapes apply to every size, so their variant runs over the whole set. The
  large stratum's base run then serves both factors. Separate pre-registrations would need two
  base runs over the large stratum, about 5% of the Claude week more (see "Budget"), and would
  give the ordering analysis no cheaper data.
- **What sharing costs.** The three tests share a base run, so a fault or drift in that run
  touches all three. They are treated as one family: the decisions use Holm-adjusted p over the
  three tests (an owner ruling below; held-v1b decided each factor alone and reported Holm as
  description).

## What is measured

Three single factors. Everything else (arm, skill text, prompts, cflags, image, matched set,
look-alikes, the check's `shape:` line) is the same in every run.

| Factor | On (base) | Off | Switch at 450db094 |
|---|---|---|---|
| Struct shapes (todo struct-shapes-across-functions) | the pack's Struct shapes section, from build/structs/<exe>/structs.json | the section says none | **none.** `attempt.PACK_VARIANTS` (tools/reverseapoc/attempt.py:149-153) holds only `no-lookalikes`, `no-carry` and `effort-<level>`; the section is always built (contextpack.py:1301, `structs.section`, structs.py:641). Proposed variant: `no-struct-shapes` (Open item 1) |
| Control-flow outline (todo structure-first-large-functions) | the pack's Control-flow outline section, for rows of 256 B and up | the section says none | **none.** `_outline` (contextpack.py:1216, called at :1311) has no variant. Proposed variant: `no-outline` (Open item 2) |
| Similarity order (todo similarity-first-picking) | n/a: measured from the base run | | **exists:** `drive --order score|similarity` (tools/reverseapoc/cli.py:2326, `picker.ORDERS` at picker.py:338-340; refused only with `--session readability` and `--land-held`, cli.py:2219). Used here only in dry runs |

- **The outline factor is the pack section only.** The check's `shape:` line (attempt.py:828)
  and the skill's six-shapes rule at 256 B and up that reads it (measured by the three-shapes A/B,
  model-comparison.md 2026-11-19) stay in both conditions. Removing the line would change the
  session's stop rule as well, so the A/B would no longer test one thing. The skill text
  (SKILL.md line 139) names the outline section in both conditions, as it names the look-alikes
  section under `no-lookalikes`.
- **The order factor, as the owner ruled it (2026-11-28).** Pass order (D-08) stays first; the
  similarity order applies within each pass. The comparison is score order against similarity
  order within each group of the tier queue, by the dry runs' tier and pass.

## Picks

Two frozen files, both under config/benchmarks/ and both reserved:

- **held-v3.txt**: strata S and L below, listed sorted within each stratum, S first.
- **held-v3-large.txt**: the L rows of held-v3.txt only, in the same order. The outline-off run
  reads it, so that run spends no session on rows whose pack has no outline.

### Population

Every row of config/mechanics-members.csv that the tier queue serves (role member with a member
item, or role hub: `picker._group_rows`, the held-v2 census rule), that is not a held row of the
signed asm list (`mechanics.signed_held`), not on config/handoff.csv and not matched in
config/<exe>/status.csv at the freeze commit, and that falls in one of two strata by
functions.csv size:

- **S, under 256 B: the held-v2b picks that neither held-v2 run matched.** The held-v2 census
  took every never-attempted queue row under 256 B, so no fresh row under 256 B is left outside
  held-v2b (count below). After the held-v2 pair and its `--land-held`, the held-v2b rows that
  are still not matched have had two hold sessions and no other. Their packs are fresh packs:
  hold records stay out of later packs (D-17), so a pack carries no earlier notes, give-ups or
  best C for them. A held-v2b row with any non-hold attempt record by the freeze is left out.
  Rows that failed two sessions are expected to match less often than held-v2's fresh rows (see
  "Power").
- **L, 256 to 1023 B: never attempted.** No config/<exe>/status.csv row and no attempt record in
  progress/attempts.jsonl at the freeze commit. Rows of 1 KB and up are left out: nothing at
  1 KB or more has ever matched (model-comparison.md, "The difficulty curve"), and the todo names
  256-1023 B.

The rows of 256 B and up that are partial in status.csv (293 at 256-1023 B) are left out. Their
packs carry earlier work (carry), and held-v1c's partial rows gave 0 exact picks in every
condition.

**Counts at 450db094 (read-only count of the committed config and attempt log, 2026-12-09; the
held asm rows not yet subtracted).** Under 256 B: 0 never-attempted queue rows outside held-v2b
(4 rows at 64-127 B were tried and have no status.csv row; they are not never-attempted and not
held-v2b, so they are out). held-v2b: 271. At 256-1023 B: 275 never attempted, 11 tried with no
status.csv row, 293 partial, 24 matched, 1 on the board. At 1 KB and up: 158 never attempted.
Nights between now and the freeze can only lower L.

### Draw

A census of both strata at the freeze commit, no sampling, as held-v2. No seed is needed. If the
owner rules a sample instead (Open item 9), the draw is held-v1's: one Python
`random.Random(20261209)` draws `sample(sorted(stratum), n)` from S, then from L, listed in that
order.

No `reverseapoc` command writes a held set: held-v1 and held-v2 were written by a one-off script
and pinned by tests in tests/test_stats.py (`_held_v1_sample`, `_held_v2_census`). held-v3 follows
that: a census helper `_held_v3_census(root, tried, v2b, v2_runs)` beside `_held_v2_census`,
the files written from it at the freeze commit, and tests that

- reproduce both files from the freeze commit's config, attempt log and held-v2b.txt;
- check that held-v3-large.txt is exactly the L rows of held-v3.txt, in its order;
- check that no pick is on the hand-off board, and that both files are in reserved.txt.

Each file's header states the population, the freeze commit, the per-stratum counts and its use
(this document), as held-v2.txt's does.

**Freeze timing.** The freeze commit is the same commit that releases held-v2.txt and
held-v2b.txt from reserved.txt after their `--land-held`, so no normal night can queue an S row
between the release and the reservation (Open item 12 covers reserving L earlier).

### Eligibility and ineligible picks

- **At the freeze:** the population rules above.
- **Over the pack cap.** A pick whose pack is over `contextpack.PACK_CAP` (24,576 bytes) gets no
  session (`pack over cap`, or skipped as known over the cap). It stays in the files and is left
  out of every pair. The base dry run lists these picks before any session; they are named in the
  results. At 256 B and up this may be most of L: on 2026-11-18, 38 of the first 40 unattempted
  rows at 256 B and up were over the cap (model-comparison.md, "The 256 B night"). See the
  outline launch rule below.
- **Matched or on the board before or between runs** (hand work; twins and flags landings refuse
  a reserved row since the change of todo `reserved-rows-in-landings`, built 2026-12-09 and
  merged after the held-v2b pair, so this rule is a fallback). The drive then refuses the
  file. Every run uses copies without those picks, named held-v3b.txt and held-v3b-large.txt,
  frozen with the same tests and reserved. The dropped picks are named, and the sample is never
  redrawn. A copy made after a run has started applies to the runs not yet started. The finished
  runs' records of the dropped picks are left out of every pair.

## Arm, repeats, budget

- **Arm.** `claude-haiku-5-5` (Claude Code login), 8 workers (its `max_workers`), `--hold`, the
  CLI's default effort, after the Haiku canary passes on the installed CLI.
- **Repeats.** k = 1: one session per pick and run (`--attempts 1`, `--max-sessions` = the file's
  pick count).
- **Budget per session.** 0.01%week under 256 B (quota.toml `week_percent`, as held-v2), and
  0.02%week at 256-1023 B: the 256 B night priced a Haiku session at about 0.018%week (1.508% for
  84 sessions, held-v1b-ablations.md amendment of 2026-11-25), rounded up.
- **Budget per run.** 0.01 x |S| + 0.02 x |L| %week, rounded up to the next 0.1:
  - base and structs-off: `<B_all>`;
  - outline-off: `<B_L>` = 0.02 x |L|, rounded up.

  At the 450db094 upper bounds (|S| at most 271, |L| at most 275), `<B_all>` is at most 8.3 and
  `<B_L>` at most 5.5, so the matrix spends at most 22.1% of the Claude week. With about 230 S
  rows and 250 L rows it is about 7.3 + 7.3 + 5.0 = 19.6%. Over-cap picks spend nothing.
  Haiku's session cap from the budget is floor(budget / 0.01%week). That is above the pick count,
  so `--max-sessions` binds, as in held-v2. The meter at $9.6 a point predicts less than the cap.
- **When.** On the owner's go, with a Claude bar reading before and after each run. If a run
  would cross the weekly reset, the owner rules whether to start it or wait (Open item 10).

## Run matrix and order

| Run id | Picks | Variants | Struct shapes | Outline (L rows) |
|---|---|---|---|---|
| `2026MMDD-v3-base` | held-v3.txt | none | on | on |
| `2026MMDD-v3-structs-off` | held-v3.txt | `no-struct-shapes` | off | on |
| `2026MMDD-v3-outline-off` | held-v3-large.txt | `no-outline` | on | off |

The ids carry 2026MMDD as a label and keep it if the runs start on another day.

**Order.** Base, then structs-off, then outline-off, back to back from a clean main checkout at
one commit `<C>`. In between there is:

- no other drive;
- no `--land-held`;
- no commit to src/, config/*/status.csv, config/benchmarks/ or the pack code;
- no `reverseapoc structs` run and no other write under build/structs/.

The matched set feeds the look-alikes and the struct section's matched marks, and structs.json is
the struct section itself.

**Before the base run, at `<C>`, written under build/gate/2026MMDD-v3/:**

1. `uv run reverseapoc structs UFO2P` and `uv run reverseapoc structs TACP`, then the sha256 of
   both build/structs/<exe>/structs.json files into `structs-sha256.txt`. They are not in the
   environment digest (`ENVIRONMENT_FILES`, driver.py:9624), so this file is the record that the
   three runs read the same shapes.
2. Each drive command below once with `--dry-run` in place of `--hold`, with `--json`, saved as
   `dry-base.json`, `dry-structs-off.json` and `dry-outline-off.json`. A dry run builds every
   listed pick's pack under build/driver/<run>/dry-run/ and lists over-cap picks. Each dry run
   must accept every pick of its file.
3. The two order dry runs:

   ```
   uv run reverseapoc drive --dry-run --json --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --attempts 1 --max-sessions <|S|+|L|> --order score --run 2026MMDD-v3-order-score
   uv run reverseapoc drive --dry-run --json --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --attempts 1 --max-sessions <|S|+|L|> --order similarity --run 2026MMDD-v3-order-similarity
   ```

   saved as `order-score.json` and `order-similarity.json`. Each pick's document has its tier,
   level and pass, and under similarity its best look-alike ratio.
4. The analysed lists, written by a script from the dry-run documents and packs alone (pack
   content, never an outcome), with their counts:
   - `with-struct-shapes.txt`: the held-v3 picks not over the cap whose base dry-run pack has a
     Struct shapes section other than `none`, and whose base and structs-off dry-run packs cut
     the same optional sections;
   - `with-outline.txt`: the held-v3-large picks not over the cap whose base dry-run pack kept
     the Control-flow outline, and whose base and outline-off dry-run packs cut the same other
     optional sections.

   The equal-cuts rule matters because a smaller pack can keep sections that the full pack cut:
   look-alikes, best C, callers, draft and callee signatures are cut before the outline
   (contextpack.py:354-358). Without the rule a pair could differ in more than one section.

### The commands

```
uv run reverseapoc drive --hold --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=<B_all>%week --attempts 1 --max-sessions <|S|+|L|> --run 2026MMDD-v3-base
uv run reverseapoc drive --hold --picks config/benchmarks/held-v3.txt --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=<B_all>%week --attempts 1 --max-sessions <|S|+|L|> --pack-variant no-struct-shapes --run 2026MMDD-v3-structs-off
uv run reverseapoc drive --hold --picks config/benchmarks/held-v3-large.txt --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=<B_L>%week --attempts 1 --max-sessions <|L|> --pack-variant no-outline --run 2026MMDD-v3-outline-off
```

`no-struct-shapes` and `no-outline` do not exist yet (Open items 1 and 2). The cli refuses
`--hold` with `--dry-run`, and a dry run starts no session.

**Outline launch rule (pack-only, fixed in advance).** The outline-off run is launched only if
`with-outline.txt` holds at least 60 picks. Below that, the outline factor is reported as "not
testable on this population" and no outline-off session runs. The count depends only on pack
sizes, never on an outcome. At 60 picks and the expected rate, no OR in the power table below
reaches 0.05 power.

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

### Control-flow outline

- **Analysed picks.** `with-outline.txt`, restricted to picks whose two run records have the same
  `truncated` list once the outline's own entry is set aside. All L picks are description.
- **Test.** Exact two-sided McNemar, from
  `uv run reverseapoc stats --compare 2026MMDD-v3-base 2026MMDD-v3-outline-off --json`,
  restricted to the analysed list (the base run's S picks fall out, as outline-off has no record
  of them).
- **Decision.** The same three outcomes, for the outline section. A drop proposal would leave the
  `shape:` line and the six-shapes rule as they are.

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
  enumeration when a group's subsets number 100,000 or fewer in all.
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

The three tests share the base run and the set, so they are one family. Each decision uses the
Holm-adjusted p over the three raw p-values, at alpha = 0.05. If the outline factor is not
testable (launch rule), the family has two tests. The raw p-values are reported as well.
`stats --compare` prints a Holm p only over the runs it is given, so the family adjustment is
computed by hand and shown.

### Description only

These decide nothing:

- exact counts with Wilson 95% intervals per run and stratum;
- best percent per pick, with an exact sign test on the paired best percents of each factor's
  analysed picks;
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

- **L (fresh rows, 256-1023 B).** The match rate at 256-1023 B, all arms together, was 0.4 to 1%
  on the nights of 2026-11-13 and -14 (difficulty curve). Fresh rows may do somewhat better, so
  m is about 1 to 2%.
- **S (held-v2b rows that failed two sessions).** Under the Beta model with concentration 1, two
  failures leave a mean of about m/3. With held-v2's expected 12%, that is about 4%. held-v2's
  actual rate, once read, updates this before the runs. It changes the stated power only, never a
  test or a rule.

What follows:

- **Outline.** At most 275 L picks, fewer after the cap, at 1 to 2%: power at OR 3 is at most
  about 0.1. A null is the expected outcome unless the effect is very large.
- **Struct shapes.** The analysed share is not known before the dry run. With about half of the
  roughly 480 picks touching a shape, at a mixed rate near 3%, power at OR 3 is about 0.2.
- **Order.** Power depends on how strongly the look-alike ratio tracks a match, which no record
  measures yet. With an expected 10 to 15 exact picks in the base run, only a strong shift would
  show.

These are weak tests, like held-v2's, and "no difference shown" is the likely result for all
three. The decision rules cover it. Raising the power needs a stronger arm or more picks, not a
different test (Open items 7 and 8).

## Reporting

One dated section in [model-comparison.md](../model-comparison.md) above "Adding the next
comparison", in the form of "Held context ablations on held-v1c". It gives:

- per factor, the paired table and the decision; the ordering statistic, its p and the decision;
- the raw and Holm p-values;
- each run's id, head, environment digest, controls, sessions, exact, parked and over-cap picks,
  and wall time;
- `structs-sha256.txt`, the analysed counts, the dropped and unfinished picks;
- every run that doesn't count, and the meter readings.

The stats, dry-run documents and analysed lists go under `build/gate/2026MMDD-v3/`. The
struct-shapes, structure-first and similarity-first todos each get a status line pointing to the
section. The paper facts pack follows (memory: paper tracks tooling).

## After the runs

`drive --land-held '2026MMDD-v3-*'` lands the exact picks, once each, from the cheapest attempt.
Then one commit removes held-v3.txt and held-v3-large.txt (and any held-v3b copies) from
config/benchmarks/reserved.txt. If the outline-off run was not launched, the release follows the
two runs that were.

## Open before running

Each item needs an owner ruling or tooling before the freeze amendment, unless it says
otherwise.

1. **Switch for struct shapes: missing.** Build a `no-struct-shapes` pack variant:
   - add it to `attempt.PACK_VARIANTS` (attempt.py:149-153);
   - honour it in `contextpack.gather` (contextpack.py:1301), so the section body says it is
     off, as `no-lookalikes` does;
   - test that a drive with no variant keeps its pack and digest, as held-context-ablations did.

   The only switch today is deleting or moving build/structs/<exe>/structs.json (the section then
   says no file was built, structs.py:649). That state is not in the STARTED record or the
   environment digest. Not recommended; it needs an owner ruling if used.
2. **Switch for the outline: missing.** Build a `no-outline` pack variant on `_outline`
   (contextpack.py:1216, :1311), leaving the check's `shape:` line and the skill as they are.
   Same tests.
3. **The variant names.** `no-struct-shapes` and `no-outline` are proposals; the commands above
   change if the built names differ.
4. **Analysed-list and permutation scripts.** Both are to be written and reviewed before the
   base run, as held-v2's with-lookalike list was. Their inputs are the dry-run documents and
   packs.
5. **structs.json in the environment.** The struct shapes are a pack input outside the
   environment digest (driver.py:9624, :9673). Either add their hashes to the STARTED record, or
   accept the hand-made `structs-sha256.txt` (item 1 of "Before the base run").
6. **`--order` is not recorded in a run's STARTED record** (driver.py:9673). This does not block
   this design, since only dry runs use `--order similarity`. It does block any later real-night
   comparison of orders.
7. **Power and arm.** The outline arm has power of about 0.1 at OR 3 with Haiku. The choices:
   - run it as a cheap, likely-null test;
   - drop it (saves `<B_L>`, up to 5.5%week);
   - move the L stratum to a stronger arm, as its own pre-registration. Sonnet 5.5 is about
     0.02%week a session on smaller rows, likely more at 256 B. Opus 5.5 is about 0.08%week a
     session, about 44%week for two L runs, which is out of reach.
8. **Best percent as an endpoint.** Should the paired sign test on best percent decide anything
   for the outline factor? It is description here, as in every held A/B so far. Promoting it
   must be ruled before the base run.
9. **Census or sample, and the budget envelope.** The census matrix costs up to 22.1%week (about
   19.6 expected), against the 10% Haiku envelope the owner set for held-v1b's week. Options:
   - structs-off over S only (saves about 5%week, loses the L struct picks);
   - a sampled L (seed 20261209);
   - splitting the runs across a weekly reset (item 10).
10. **Runs across a weekly reset.** Is a gap between runs acceptable, with nothing run or
    committed in between, if a run would cross the reset?
11. **Holm as the decision family.** This differs from held-v1b, where each factor decided alone
    and Holm was description.
12. **Reserving L before held-v2 ends.** Normal nights at 256 B and up (such as the Terra 256 B
    runs) use up L rows until it is frozen. A reserved.txt commit between the two held-v2 runs
    falls outside held-v2's rule, which names only src/ and status.csv. Is it allowed there?
    Otherwise the freeze waits for held-v2's release.
13. **Landings on reserved rows.** Settled by tooling: `flags approve` and `twins` refuse a
    landing that would match a reserved row, naming the set (todo `reserved-rows-in-landings`,
    built 2026-12-09 on a branch that merges after the held-v2b pair). Confirm it is on main
    before held-v3 is frozen.
14. **Alternatives the owner may prefer, each with a cost.**
    - (a) A no-struct-shapes run as a third arm on held-v2b, before held-v2's `--land-held`. It
      pairs with `20261127-v2-base` on fresh rows at about 12%, roughly 0.5 power, for about
      2.8%week. Against it:
      - it would be registered after that base run started;
      - the base run's struct section state is unknown (was structs.json built on the machine?
        Its packs show it);
      - it pairs runs from different days and heads;
      - it delays held-v2's landing, a deviation from held-v2-lookalikes.md.
    - (b) The ordering analysis above, applied as a replication to `20261127-v2-base` (271 fresh
      picks, no extra session). This is sound only if it is committed before anyone reads that
      run's per-pick outcomes.
