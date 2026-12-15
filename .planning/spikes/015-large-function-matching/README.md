---
spike: 015
idea: night-economics
name: large-function-matching
type: comparison
validates: "Given one frozen 20-pick sample of Tier 1 must-match rows of 256 B and up, when Codex GPT-6.1 Sol (015a), Copilot Claude Sonnet 5.5 (015b) and Codex GPT-6.1 Terra (015c, control) each run every pick once as a --hold drive, then we know which arm, if any, matches large functions at a useful rate (3 or more exact of 20) and at what plan cost"
verdict: PENDING
related: [010, 011, 012, 013]
tags: [256b, large-functions, near-miss, codex, copilot, hold, tier-1]
---

# Spike 015: large-function matching

## What This Validates

Given one frozen 20-pick sample of Tier 1 must-match rows of 256 B and up, when Codex GPT-6.1 Sol
(015a), Copilot Claude Sonnet 5.5 (015b) and Codex GPT-6.1 Terra (015c, the control) each run
every pick once as a `--hold` drive, then we know which arm, if any, matches large functions at a
useful rate, and at what plan cost.

Why it matters: on 2026-12-11 Tier 1's must-match set stood at 315 of 949 functions but only
31,186 of 504,108 bytes (6.2%). The 634 rows left average about 750 B, and the record shows
functions of 256 B and up converting at close to 0%. At the last two weeks' pace (about 7.6 KB a
week) the rest of Tier 1 takes about 62 weeks, and that assumes large rows convert at all.

Useful means 3 or more exact matches of the 16 picks that fit the pack cap (about 19%). Below that on every arm, the verdict is
INVALIDATED for "a stronger model alone", and block-wise splitting (new tooling) is the next spike.

## Prior evidence (not repeated here)

- 010: the converter plus scripted variants matched 0 of 100 rows at 256 B and up.
- 011: agents under the inferred flags matched 2 of 5 at 256-1023 B, 0 of 3 at 1 KB and up.
- docs/learnings.md 2026-11-18: Terra near-miss on 14 rows of 256-1023 B, 36 sessions, 0 exact.
- docs/learnings.md 2026-11-19: the six-shapes stop rule A/B (Terra, 20 rows), 0 exact either way,
  best percent up on 12 picks. So this spike does not re-test the stop rule.
- docs/learnings.md 2026-11-18: the Echo-style rewrite axis, null on 5 near-miss rows.

## Design

- Sample: `picks.py` (seed 15) draws from Tier 1 must-match rows (role member or hub, D-22; asm
  rows excluded, D-23) that have a partial status.csv row, so every pick has an earlier best:
  10 near-miss rows of 256-1023 B (best >= 80%), 5 rows of 256-1023 B below 80%, 5 rows of
  1024 B and up. 20 picks, 13,843 B. `picks.csv` lists them; `picks.txt` is the drive's input.
- Arms, one `--hold` drive each, `--attempts 1`, default pack (earlier best C, notes and records
  carried), default budgets (15 checks, 30 minutes, 40 turns):
  - 015a `gpt-6.1-sol` (Codex, ChatGPT Plus), 1 worker (its max_workers);
  - 015b `copilot-sonnet-5-5` (Copilot Pro), up to 4 workers;
  - 015c `gpt-6.1-terra` (Codex), the control, up to 5 workers.
- Owner rulings 2026-12-15: egress allowed for the three arms (D-11); Copilot budget accepted
  (up to about 950 of the 1,134 credits left); Codex Plus windows at 0% before the spike.
- After the three runs, `--land-held` lands each exactly-checked function once, from the
  cheapest attempt, through the usual land, lint and gate.

## How to Run

```
uv run python .planning/spikes/015-large-function-matching/picks.py
uv run reverseapoc drive --hold --picks .planning/spikes/015-large-function-matching/picks.txt \
  --night-model gpt-6.1-sol --allow-egress gpt-6.1-sol --workers 1 --attempts 1 \
  --max-sessions 16 --run 20261215-s015-sol --detach --log build/driver/20261215-s015-sol.log
```

(015b and 015c the same with their arm, workers and run id.)

## What to Expect

Per arm: exact matches of 16, matched bytes, best-percent change per pick against `picks.csv`,
checks and minutes per session, and the plan cost (Codex window and week percent, Copilot
credits from the records).

## Investigation Trail

- 2026-12-15: sample frozen (63 near-miss, 230 below-80 and 76 1 KB+ candidates).
- 2026-12-15, first dry run: 4 picks left out, their context packs over the 24,576-byte cap
  (required sections are never cut). Redrawn with a second seed (1015); the second dry run left
  4 of those 4 out again. So 7 of the 8 drawn 1 KB+ rows cannot be queued by any drive on any
  arm: the pack cap, not the model, blocks most of the 1 KB+ stratum. Ruling (orchestrator, to
  report to the owner): run the 16 picks that fit (15 of 256-1023 B, 1 of 1 KB+), record the cap
  as a result, change nothing mid-spike.

## Results

PENDING.
