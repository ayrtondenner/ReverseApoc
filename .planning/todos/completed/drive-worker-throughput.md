---
title: How many parallel sessions this machine runs before sessions slow down
created: 2026-11-20
area: driver
files: config/driver/backends.toml, docs/model-routing.md
source: run 20261119-claude (Opus 10 + Sonnet 10 workers)
---

# Twenty sessions at once were CPU-bound

**Why.** Run 20261119-claude ran 20 Claude sessions at once; the drive log timed sessions at 1,400-3,000 s from launch to end (records: Opus median 7.6 min, Sonnet 20 min, 8 of 62 at the 30-minute limit)
against roughly 6-10 minutes on lighter nights, and only 62 sessions finished in about 2 hours. Each
attempt check compiles and diffs in Docker, so wall time per session grows with the number in flight
and sessions per hour stop rising. Quota-sized nights (spend N% of a week in H hours) need the real
ceiling.

**Do.** One measured night per setting (e.g. 6, 10, 14, 20 workers on one arm, same lane): sessions per
hour, median session wall time, CPU and Docker load. Record the knee in docs/model-routing.md and cap
max_workers to it.

**Done when.** The docs name the worker count that maximises sessions per hour on this machine.

## Data from run 20261120-quota (2026-11-20, 18 workers)

Setup: 18 workers (Fable 5.1 near-miss 10, Terra 5, Luna 1, Sol 1, Astra 1), all 18 launched at
15:23:28 after preflight; beside them about 11 Claude Code agents and a 46-minute host pytest run
in scratchpad clones, so this is a loaded reading, not a clean setting of the ladder above.

- Records' own `seconds` (T): Fable median 1,442 s (1,080-1,801, one at the 30-minute limit);
  Codex first attempts median about 715 s (683-760).
- Drive log, launch to end line (T): Codex 1,113-1,739 s, Fable 2,022-2,812 s. Every session ended
  430-1,010 s after its record's own time ran out.
- The end lines came one at a time, 70-210 s apart (15:42:01, 15:45:30, 15:47:18, 15:48:52,
  15:50:25, 15:51:50, 15:53:03, 15:54:13, then Fable 15:57:10 ... 16:10:20), although the sessions
  started together. That spacing points to a serialized step after each session (end-of-session
  audit, record or landing work under a lock) rather than to the model or CPU alone. Check this
  first: time each post-session step in the driver; if one step holds a lock for ~90-120 s at 18
  workers, sessions per hour are capped by that step, not by the worker count.
- 19 sessions finished in 47 minutes of matching (about 24 an hour).

## Built: the step timings (2026-11-24)

Every attempt record now carries `step_seconds` (optional in the v3 schema, so earlier lines stay
valid; `driver.STEPS`), the seconds of the driver's own steps around its session on Deps.clock,
to 1 decimal:

- `launch_wait`/`launch`: the gate lock at the launch's snapshot (before the session).
- `cleanup`: container removal, a Codex session's uv cache, the broker (already inside the
  record's `seconds`, as before).
- `audit_wait`/`audit`: the gate lock around the after-session snapshot and audit.
- `proposals_wait`/`proposals`: a readability session's proposals under the gate lock.
- `land_wait`/`land`: the landing section's gate lock; the hold runs up to the record's write,
  so it holds `lint`, `gate` and `partial_gate`, which are timed on their own too.
- `git_wait`/`git`: every driver git call of the launch, waiting for and holding the git lock
  (the hold overlaps the gate-lock holds).

Not in the record, because they come after its write: a match's commit and the claim's release.
A slow commit shows up as the next attempts' `land_wait`. The likely serialized step is the
whole-EXE gate, which runs inside the landing's gate-lock hold: 18 workers whose gates take
70-210 s each would give exactly the spacing of the end lines above. The first run with the
field shows whether it does.

`stats --run RUN` adds a block, "driver steps per attempt": the session's own `seconds` and each
step, median and max, over the attempts that carry the field; the total of every `_wait` step;
and the counted sessions per hour over the selected end records' wall clock. JSON: `steps`
(`attempts`, `session`, `steps`, `lock_wait`, `per_hour`); null without `--run`.

## The Haiku worker ladder (to run)

One arm, `claude-haiku-5-5`, on one lane: matching rows of 64 to 255 B from the signed tier
queue, frozen once and split round-robin, so each setting gets rows of the same spread and no
row twice. No `--hold`: the gate under the landing's lock is the step to measure. No agents
or host pytest beside the drives (the 20261120 reading above was a loaded one).

Settings asked: 4, 8, 12 and 16 workers. backends.toml gives Haiku `max_workers = 10`, and
`--arm` refuses more before any command, so capped at it the ladder is **4, 8 and 10**. 12 and
16 need the owner to raise Haiku's `max_workers` first (an owner question, not decided here):

- (a) keep the cap: three drives (4, 8, 10), about 0.75% of the week;
- (b) raise `max_workers` to 16 for the ladder: four drives (4, 8, 12, 16), about 1%;
- (c) keep the cap and add 6 as the fourth setting (4, 6, 8, 10), about 1%.

About 25 sessions per setting, one drive per setting run one after another, each with
`--arm-budget claude-haiku-5-5=0.25%week` (Haiku about 0.01% of the week a session: 25
sessions) and `--max-sessions 25`.

```
# once, on the main checkout: 100 rows of 64-255 B (with fewer in the 400-pick window the
# dry run exits 2 and writes nothing; then run --stratify 0,25,0 before each drive instead:
# the rows a drive attempted are no longer taken)
uv run reverseapoc drive --dry-run --stratify 0,100,0 --write-picks build/driver/ladder-picks.txt
# round-robin into one file per setting (PowerShell; here option (b)'s four)
$rows = @(Get-Content build/driver/ladder-picks.txt | Where-Object { $_.Trim() -and -not $_.StartsWith('#') })
$settings = 4, 8, 12, 16
for ($k = 0; $k -lt $rows.Count; $k++) { Add-Content "build/driver/ladder-picks-w$($settings[$k % 4]).txt" $rows[$k] }
# one drive per setting; start the next only after the last one's driver has exited
uv run reverseapoc drive --detach --log $env:TEMP\ladder-w4.log --run ladder-w4 --arm claude-haiku-5-5=4 --arm-budget claude-haiku-5-5=0.25%week --max-sessions 25 --picks build/driver/ladder-picks-w4.txt
uv run reverseapoc drive --detach --log $env:TEMP\ladder-w8.log --run ladder-w8 --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=0.25%week --max-sessions 25 --picks build/driver/ladder-picks-w8.txt
uv run reverseapoc drive --detach --log $env:TEMP\ladder-w12.log --run ladder-w12 --arm claude-haiku-5-5=12 --arm-budget claude-haiku-5-5=0.25%week --max-sessions 25 --picks build/driver/ladder-picks-w12.txt
uv run reverseapoc drive --detach --log $env:TEMP\ladder-w16.log --run ladder-w16 --arm claude-haiku-5-5=16 --arm-budget claude-haiku-5-5=0.25%week --max-sessions 25 --picks build/driver/ladder-picks-w16.txt
# after each drive: ninja verify and gate --all by hand (CLAUDE.md "Drives"), then
uv run reverseapoc stats --run 'ladder-w4*'
```

Under (a) or (c), `$settings` and the drives are `4, 8, 10` (three files, `$k % 3`) or
`4, 6, 8, 10`, with `=N`, `-wN` and `--run ladder-wN` to match.

Metrics per setting, all from `stats --run 'ladder-wN*'` (the `*` takes the arm's run id
`ladder-wN-claude-haiku-5-5` and the night's own ENDED record `ladder-wN`): sessions per hour
(`per_hour`), median session wall time (`session` median), and each step's median and max with
the total lock wait. The knee is the setting past which sessions per hour stop rising. If
`land_wait` grows with the workers while `gate` stays flat, the landing's gate-lock hold caps
the night, not the worker count. Record the knee in docs/model-routing.md and cap
`max_workers` to it.

## Owner ruling (2026-11-24): the ladder

Haiku's max_workers is 10 (backends.toml), so 12 and 16 would be refused. The options were:
(a) 4/8/10; (b) raise max_workers to 16 and run 4/8/12/16; (c) 4/6/8/10. Chosen: **(c) 4 / 6 /
8 / 10**, four drives of about 25 sessions each, about 1% of the Claude week, run as `ladder-w4`,
`ladder-w6`, `ladder-w8` and `ladder-w10` with the commands above and the worker count changed.

## Results (2026-11-24, claude-haiku-5-5, 64-255 B partial rows)

The first w4 and w6 runs were refused at the picks check: each picks file held a row on the
hand-off board. They were rerun as `-b` with picks outside config/handoff.csv. Figures come from
`uv run reverseapoc stats --run '<run>*'` (the step_seconds block).

| Run | Workers | Sessions | Matched | Sessions/h | Median session s | Median audit_wait | Median land_wait | Median land / gate | Lock wait total s |
|---|---|---|---|---|---|---|---|---|---|
| 20261124-ladder-w4-b | 4 | 25 | 0 | 25.9 | 387 | 0.0 | 0.0 | 67 / 61 | 529 |
| 20261124-ladder-w6-b | 6 | 24* | 0 | 21.7* | 592 | 14.6 | 7.2 | 81 / 70 | 2,273 |
| 20261124-ladder-w8 | 8 | 25 | 0 | 30.1 | 530 | 55.1 | 8.8 | 76 / 69 | 3,173 |
| 20261124-ladder-w10 | 10 | 25 | 1 | 30.4 | 537 | 98.6 | 82.1 | 86 / 75 | 6,448 |

\* w6-b stopped on the guardrail (an audit "stray path" from a session's own unit file, under
investigation), so its rate is understated.

Reading:
- The knee is at about 8 workers. Throughput stays near 30 sessions an hour, and from 8 to 10
  workers the lock wait doubles for +0.3 sessions an hour.
- The cap is the landing section's gate-lock hold: about 75-86 s per attempt, 60-75 s of it the
  gate, one attempt at a time. That puts the ceiling near 3,600 / 86, about 40 sessions an hour;
  about 30 are reached. Workers beyond 8 queue at `audit_wait` and `land_wait`.

Next (no ruling yet): cap Haiku's `max_workers` at 8 in backends.toml and docs/model-routing.md.
The real lever is the gate's time inside the lock (run the gate outside it, or gate only the
claimed unit). That needs a design and the owner's go.

## Owner ruling (2026-11-28): design only

The owner approved starting a design for moving the whole-EXE gate out of the landing's gate lock
(run the gate outside it, or gate only the claimed unit). The lock holds about 75-86 s per
attempt, which caps a night at about 40 sessions an hour. This is a design only: it comes back to
the owner before any code, because it changes the gate.

## Built (2026-11-29)

The candidate rule, the gate phase timings and the replay are built (branch
`qb-landing-candidates`; spec `docs/superpowers/specs/2026-11-29-landing-lock-candidates-design.md`).

The real-data replay (`reverseapoc candidates-replay`, rules 1-3 only, re-run under the narrowed
rule 2 of the final review):

- attempts 5146, with_checks 4853, skipped 4046 (an upper bound on the real skip rate, since
  rule 4 only adds candidates), unusable 563.
- The narrowed rule 2 costs 5 skips (4051 → 4046).
- matched_seen 155, matched_unreadable 3, matched_skipped 0. The 166 MATCHED log lines include 8
  `landing` records, which are not attempts: 155 + 3 = 158 attempt records.

Next step: the measured night (Haiku at 8 and 10 workers, about 25 sessions each, against the
2026-11-24 ladder table), on the owner's go.

## Data from run 20261204-fable-opus (2026-12-04, 20 workers, Fable 10 + Opus 10)

140 sessions in about 4.4 h of sessions (12:50 to 17:15), about 32 an hour, median session 1,570 s
(Fable) and 1,229 s (Opus). Twenty workers at those lengths would finish about 50 an hour if all
were busy, so about a third of the slots sat idle or waited (landing lock, per-unit claims,
machine load: not yet told apart; the records' audit_wait, land_wait and launch_wait can tell).
The measured Haiku night at 8 and 10 workers this todo waits on is still to run.

## Measured night (2026-12-10): Haiku at 8 and 10 workers after the landing-lock change

Two back-to-back drives on the tier queue, 0.25%week each (owner ruling: Haiku max_workers back to
10, 6e62ebe8). From the records' step_seconds (means per attempt):

| Run | Sessions | Wall (first start to last finish) | Rate | Median session | land_wait | gate (gate_land) | audit_wait | launch_wait |
|---|---|---|---|---|---|---|---|---|
| 20261210-tput-w8 (8 workers, 900f8748) | 21 | 59.7 min | 21.1/h | 1,054 s | 6.3 s | 98 s (84 s) | 23 s | 24 s |
| 20261210-tput-w10 (10 workers, e064f5a2) | 25 | 65.3 min | 23.0/h | 1,237 s | 8.8 s | 170 s (141 s) | 39 s | 19 s |

Both 0 matched; each budget stopped its arm (meter 0.259 and 0.278 %week, about 0.011 a session).
The landing lock is no longer the cap: land_wait is 6 to 9 s, against the 75 to 86 s lock hold
that capped nights at about 40 an hour. The new limit is the machine: at 10 workers the gate runs
73% longer and sessions 17% longer, for about 9% more sessions an hour. Short lanes (two or three
waves), so the rates are indicative. Suggestion to the owner: keep max_workers 10, run Haiku at 8
by default.

## Owner ruling 2026-12-11: Haiku runs at 8 by default

Keep backends.toml's max_workers at 10, run Haiku nights at `--arm claude-haiku-5-5=8` by default
(10 only when cost per hour matters less than sessions per hour). The landing lock is no longer
the cap; the machine is. Done.
