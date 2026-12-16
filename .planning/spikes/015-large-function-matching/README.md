---
spike: 015
idea: night-economics
name: large-function-matching
type: comparison
validates: "Given one frozen 20-pick sample of Tier 1 must-match rows of 256 B and up, when Codex GPT-6.1 Sol (015a), Copilot Claude Sonnet 5.5 (015b) and Codex GPT-6.1 Terra (015c, control) each run every pick once as a --hold drive, then we know which arm, if any, matches large functions at a useful rate (3 or more exact of 20) and at what plan cost"
verdict: INVALIDATED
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
  4 of those 4 out again. So 8 of the 9 drawn 1 KB+ rows cannot be queued by any drive on any
  arm: the pack cap, not the model, blocks most of the 1 KB+ stratum. Ruling (orchestrator, to
  report to the owner): run the 16 picks that fit (15 of 256-1023 B, 1 of 1 KB+), record the cap
  as a result, change nothing mid-spike.
- 015a, run 20261215-s015-sol (Codex GPT-6.1 Sol, 1 worker): ENDED, queue exhausted, 15
  sessions. The last 1 KB+ pick, ufo2p 0x0005AE20, was left out at run time: its pack came to
  24,993 B against 24,443 B in the dry run (the records it carries grew), so 9 of 9 drawn 1 KB+
  rows were blocked. Every record lists `earlier best C` among its `truncated` sections, with
  the draft, the control-flow outline and every earlier attempt record, give-up and note.
- 015b, run 20261215-s015-sonnet (Copilot Claude Sonnet 5.5, 4 workers): STOPPED guardrail after
  1 recorded session. The Copilot audit refused `reverseapoc-attempt diff | head -60` as not an
  exact attempt wrapper form; stop-all killed the 3 other workers (their credits are spent and
  unrecorded). Widening the audit is an owner ruling (asked 2026-12-15); 015b is open until then.
- 015c, run 20261215-s015-terra (Codex GPT-6.1 Terra, 5 workers): ENDED, queue exhausted, 15
  sessions.
- Landing: `drive --land-held "20261215-s015-*"` landed tacp func_0005CA80 from the Sol attempt
  (e5e77bfc); the run's own `ninja verify` and `gate --all` passed (checks_failed empty).

## Results

Verdict so far: **PARTIAL**. 015a 1 of 15 exact (below the bar of 3), 015c 0 of 15, 015b open.

From `results.py` (records in progress/attempts.jsonl; percents are objdiff best per session):

| Pick | Stratum | Size | Earlier best | Sol | Terra |
|---|---|---|---|---|---|
| ufo2p 0x000AB090 | near-miss | 387 | 99.96 | 91.09 | 94.89 |
| tacp 0x0005CA80 | near-miss | 640 | 83.97 | **EXACT** (4 checks) | 91.18 |
| tacp 0x00013690 | near-miss | 558 | 92.33 | 91.46 | 91.46 |
| tacp 0x000ABAD0 | near-miss | 512 | 83.08 | 82.85 | 81.81 |
| ufo2p 0x00049A80 | near-miss | 576 | 86.63 | 89.17 | 69.10 |
| tacp 0x00024280 | near-miss | 267 | 90.10 | 88.78 | 83.97 |
| tacp 0x0004D870 | near-miss | 560 | 82.17 | 84.63 | 78.36 |
| tacp 0x00063C90 | near-miss | 800 | 83.23 | 88.49 | 86.48 |
| tacp 0x0001E900 | near-miss | 559 | 94.92 | 90.55 | 86.10 |
| tacp 0x0003D160 | near-miss | 379 | 94.86 | 93.43 | 92.43 |
| ufo2p 0x000AA140 | below 80 | 352 | 61.11 | 58.80 | 61.29 |
| ufo2p 0x00099DB0 | below 80 | 752 | 78.17 | 79.06 | 76.37 |
| ufo2p 0x00050D70 | below 80 | 304 | 67.13 | 64.76 | 66.77 |
| tacp 0x00049EC0 | below 80 | 576 | 47.82 | 49.77 | 46.88 |
| ufo2p 0x000A8970 | below 80 | 448 | 72.65 | 69.91 | 67.84 |
| ufo2p 0x0005AE20 | 1 KB+ | 1184 | 59.28 | over cap | over cap |

| Arm | Sessions | Exact | Best up / down | Checks | Session minutes | Input / output tokens |
|---|---|---|---|---|---|---|
| Sol | 15 | 1 (640 B) | 5 / 9 | 69 | 117 | 19.1M / 99k |
| Terra | 15 | 0 | 3 / 12 | 76 | 117 | 27.1M / 79k |

What the spike found:

1. **The context-pack cap, not the model, is the first wall at 256 B and up.** 9 of 9 drawn 1 KB+
   rows cannot be queued at all (packs of 24,870 to 28,415 B against the 24,576-byte cap), and on
   every one of the 30 sessions at 256-1023 B the cap cut the earlier best C, the Ghidra draft,
   the control-flow outline and every earlier attempt record. Near-miss work on large rows starts
   from scratch: on 21 of 29 non-exact sessions the arm ended below the row's earlier best, the
   clearest being ufo2p 0x000AB090 (earlier 99.96%, Sol 91.09%, Terra 94.89%).
2. **Sol beats Terra on the same picks**, though neither reaches the bar: 1 exact against 0, best
   up on 5 picks against 3, and fewer checks for it (69 against 76). The one exact match (640 B,
   earlier best 83.97%, 4 checks) shows a 256 B+ function can match from scratch.
3. **Copilot cannot run unattended at this size yet**: Sonnet pipes the wrapper through `head`,
   which the fail-closed audit refuses.

Signal for the build: before testing stronger models further, keep the near-miss material in the
pack for large rows (a larger cap for 256 B+ rows, or carrying the earlier best C ahead of the
optional sections). That is a tooling change and an owner ruling; the natural next spike re-runs
these same picks with the best C kept, on Sol and Terra, to measure the cap's effect alone.

Plan cost (owner readings, S, 2026-12-15): Codex Plus went from 0% to 90% of the 5-hour window
and 0% to 14% of the week over the two Codex runs (30 sessions: about 3% of the window and 0.47%
of the week a session, Sol and Terra together). Copilot Pro went from 365.9 to 481.8 of 1,500
credits over 015b: about 116 credits for 1 recorded session and the 3 that stop-all killed. The
records carry tokens only (`cost_source: estimate`, `cost_usd` 0 on the plan).

Owner rulings after these results (2026-12-15): keep the earlier best C in the pack for rows of
256 B and up (with a 32,768-byte cap for them, best C cut last), widen the Copilot audit to an
attempt-wrapper command piped to `head -N` only, and re-run the spike on the same picks.
Landed as 2d4802ca (pack) and 1234cad6 (audit); 5a3f5806 fixed the MCP pin test a39c83af broke.

## Re-run (round 2, the pack change alone)

Same 16 picks, same arms and settings, new run ids: 015d Sol (20261215-s015r-sol), 015e Terra
(20261215-s015r-terra), 015f Copilot Sonnet (20261215-s015r-sonnet). The only change against
round 1 is the pack: a 32,768-byte cap and the earlier best C cut last for rows of 256 B and up.
Note: every round-1 attempt is now in the picks' records too, so round 2 also carries one more
attempt record and give-up per pick than round 1 did.
Round 2 runs `picks-r2.txt`: the 15 picks left after round 1 landed tacp 0x0005CA80.

### Round 2 results

- 015f, run 20261215-s015r-sonnet (Copilot Sonnet 5.5): STOPPED guardrail after 1 recorded
  session. Sonnet trimmed the wrapper's output the PowerShell way,
  `reverseapoc-attempt asm | Select-Object -First 3` (and `-First 1` in a second session), which
  the `head -N` ruling does not cover. Copilot's shell is PowerShell, so `head` would fail there
  anyway. Open: whether to accept `| Select-Object -First N` by the same exact-shape rule.
- 015d, run 20261215-s015r-sol (Codex Sol): ENDED, max sessions, 15 sessions.
- 015e, run 20261215-s015r-terra (Codex Terra): 12 sessions, then the Codex 5-hour window ran
  out (20 limit waits, 5,520 s); stopped by `drive-stop` under the owner's grant (2026-12-16).
  Not run: tacp 0x0004D870, ufo2p 0x00050D70, ufo2p 0x0005AE20.

From `results.py` (both rounds; r2 keeps the earlier best C in every pack, 0 of 27 cut):

| Pick | Size | Earlier best | Sol r1 | Sol r2 | Terra r1 | Terra r2 |
|---|---|---|---|---|---|---|
| ufo2p 0x000AB090 | 387 | 99.96 | 91.09 | 97.81 | 94.89 | 97.81 |
| tacp 0x0005CA80 | 640 | 83.97 | **EXACT** | landed | 91.18 | landed |
| tacp 0x00013690 | 558 | 92.33 | 91.46 | 91.46 | 91.46 | 91.46 |
| tacp 0x000ABAD0 | 512 | 83.08 | 82.85 | 82.75 | 81.81 | 83.15 |
| ufo2p 0x00049A80 | 576 | 86.63 | 89.17 | 92.58 | 69.10 | 89.17 |
| tacp 0x00024280 | 267 | 90.10 | 88.78 | 88.93 | 83.97 | 90.10 |
| tacp 0x0004D870 | 560 | 82.17 | 84.63 | 82.17 | 78.36 | not run |
| tacp 0x00063C90 | 800 | 83.23 | 88.49 | 88.32 | 86.48 | 86.86 |
| tacp 0x0001E900 | 559 | 94.92 | 90.55 | 97.32 | 86.10 | 94.92 |
| tacp 0x0003D160 | 379 | 94.86 | 93.43 | 94.86 | 92.43 | 94.86 |
| ufo2p 0x000AA140 | 352 | 61.11 | 58.80 | 58.80 | 61.29 | 61.11 |
| ufo2p 0x00099DB0 | 752 | 78.17 | 79.06 | 83.73 | 76.37 | 78.17 |
| ufo2p 0x00050D70 | 304 | 67.13 | 64.76 | 67.13 | 66.77 | not run |
| tacp 0x00049EC0 | 576 | 47.82 | 49.77 | 51.46 | 46.88 | 46.88 |
| ufo2p 0x000A8970 | 448 | 72.65 | 69.91 | 72.65 | 67.84 | 72.65 |
| ufo2p 0x0005AE20 | 1184 | 59.28 | over cap | 63.32 | over cap | not run |

| Arm | Sessions | Exact | Best up / equal / down (2 decimals) | Checks | Session minutes |
|---|---|---|---|---|---|
| Sol r1 | 15 | 1 | 5 / 0 / 9 | 69 | 117 |
| Sol r2 | 15 | 0 | 6 / 4 / 5 | 67 | 131 |
| Terra r1 | 15 | 0 | 3 / 0 / 12 | 76 | 117 |
| Terra r2 | 12 | 0 | 3 / 6 / 3 | 93 | 148 |

### Verdict

**INVALIDATED** for "a stronger model, or keeping the near-miss material, is enough": over both
rounds the Codex arms matched 1 of 57 sessions at 256 B and up, below the bar of 3 per arm, and
round 2 matched none of 27. Copilot could not run unattended (2 guardrail stops).

What the pack change did do: with the earlier best C kept, sessions stopped losing ground (rows
that fell below the earlier best went from 9 to 5 on Sol and 12 to 3 on Terra; 10 of 27 round-2
sessions ended exactly on the earlier best), and the 1 KB+ row could run at all (63.32%, a new
best). So the cap was hiding the near-miss material, and it was worth fixing (2d4802ca stays). It
does not convert near-misses into matches: sessions now restart from the best C and stall at it.

Signal for the build: at 256 B and up the limit is no longer context but the per-session search.
The next spike is the one this spike named as the fallback: block-wise matching (match a large
function a basic block or region at a time against objdiff's per-instruction diff), which needs
new tooling. Sol remains the better Codex arm at this size.

Plan cost, round 2 (records; the owner's meters not yet read): Sol 15 sessions, Terra 12 plus 20
usage-limit waits. Copilot's second stop spent credits on 1 recorded and 3 killed sessions.

### Copilot re-run (2026-12-16, after the Select-Object -First N ruling, 205b2acd)

Run 20261216-s015r2-sonnet: STOPPED guardrail after 2 recorded sessions (tacp 0x00024280 PARTIAL
88.62%, tacp 0x00049EC0 GAVE_UP 43.79%, best C kept in both). Sonnet paged the wrapper's output,
`reverseapoc-attempt check | Select-Object -Skip 40 -First 30`, beyond the ruled shape, and the
transcript audit also flagged attempt-1/plan2.json. Three runs, three new shell spellings: each
exact-shape widening is followed by another idiom, and each stop kills the other workers' sessions.
Copilot stays unproven at this size (0 exact in 4 recorded sessions).

Why Copilot pipes the wrapper (transcript of 20261216-s015r2-sonnet tacp 0x00049EC0, read
2026-12-16): no output was truncated (`check` 5.8K characters, `diff` 15.7K, both returned whole).
Sonnet wanted a slice of a long output: `diff | Select-Object -First 70`, and
`check | Select-Object -Skip 40 -First 30`, which re-runs a whole check (and spends one of the 15)
to read 30 lines. The `plan2.json` stray was a create call for a numbered copy the Copilot
instructions name as forbidden: a separate behaviour no paging fixes. Owner ruling 2026-12-16:
add a read-only `--lines A-B` option to the wrapper's printing verbs and tell Copilot to use it,
instead of widening the audit per shell spelling.

Copilot cost of the two re-runs (owner reading, S): 481.8 to 727.4 of 1,500 credits, about 246
credits for 3 recorded sessions (2 runs) and the sessions stop-all killed.

### Copilot with the page option (2026-12-16, 63588b2c)

Run 20261216-s015r3-sonnet: 6 sessions, then STOPPED guardrail on `reverseapoc-attempt check
--lines 1-1` (--lines on check, which takes none). Results: tacp 0x00024280 GAVE_UP 88.78%,
ufo2p 0x000AA140 48.67%, ufo2p 0x000AB090 GAVE_UP with 0 checks, tacp 0x00013690 88.94%,
tacp 0x0003D160 95.33% (a new best; both Codex arms stopped at 94.86%), tacp 0x00049EC0 GAVE_UP
46.98%. Over four Copilot runs: 10 recorded sessions, 0 exact. Owner reading during the run:
959.1 of 1,500 credits (at least 593 since 365.9 before 015b).

The writing-skills pass that followed (cf8be7ab) taught the skill the page and that check takes
none (its detail is in `attempt diff`): baseline 0 of 5 sliced an output, final text 3 of 3 on
all three test questions. The paper carries both (facts-1216c, 06-agents-and-drive and
08-results).
