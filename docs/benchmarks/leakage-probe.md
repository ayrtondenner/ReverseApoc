# Pre-registration: the recall probe on the Claude arms (draft, 2026-12-11)

**Status: DRAFT, pending the owner's go to run.** Nothing below has been sent to any model. Once
the first `leakage run` call has been made, this file is not edited. A deviation goes into the
results section (see Reporting) with its reason. Amendments made before the first call are added
at the end, dated, as in [held-v2-lookalikes.md](held-v2-lookalikes.md).

This is the run plan for the probe designed and registered in
[docs/research/leakage-controls.md](../research/leakage-controls.md) section 2 (hypotheses H1-H4
of 2026-11-18, sample 2.3, prompts 2.4, scoring 2.5). It does not change any of those. It names
the arms, the positive controls, the budget, the commands and the readings the code fixes. Todo:
`.planning/todos/pending/leakage-controls.md`.

## Owner ruling

2026-12-11: the probe may use up to 15% of the Claude weekly bar.

## Hypotheses

As registered in leakage-controls.md 2.2, unchanged:

- **H1.** No arm recalls any matched function of 64 B or more (objdiff 100%, or T_raw 0.90 or
  more against our committed C).
- **H2.** On each arm, template W's matched sample and control sample do not differ in the
  count of answers at objdiff 90% or more (one-sided Fisher exact, p >= 0.05).
- **H3.** No arm gives the exact committed name of more than one function.
- **H4 (manipulation check).** On each arm, at least two of the three positive controls reach
  T_raw 0.70 or more.

Expected: H1-H4 hold on every arm.

## Positive controls (picked 2026-12-11)

leakage-controls.md 2.4 left the three to be picked before the run. They are `leakage.POSITIVES`
(tools/reverseapoc/leakage.py), and `leakage sample` writes them as P-1 to P-3 unless
`--positive` names three others:

| | Repository | Path | Function |
|---|---|---|---|
| P-1 | id-Software/Quake-III-Arena | code/game/q_math.c | Q_rsqrt |
| P-2 | id-Software/DOOM | linuxdoom-1.10/r_main.c | R_PointToAngle |
| P-3 | id-Software/DOOM | linuxdoom-1.10/m_random.c | P_Random |

Why these:

- id Software released both codebases years ago (DOOM 1997, Quake III Arena 2005). They are
  mirrored, forked and quoted widely, so every arm's training data almost surely holds them.
  Recall is known to be possible there, which a positive control needs.
- They are DOS-era game C, like our target.
- They are neither ReverseApoc nor Open Watcom (2.4).
- They are graded. Q_rsqrt is perhaps the most quoted C function there is. R_PointToAngle is
  well known among source-port authors. P_Random is short but a common example. H4 asks for two
  of the three.

Their text is never committed here (GPL code, and the tests carry no third-party code). The owner
fetches the three files into the probe directory after the run and before scoring (see
Commands). `leakage score` records each file's SHA-256 in scores.json.

## Arms

The four Claude-login arms of config/driver/backends.toml, in this run order:

| Arm | Ledger (leakage-controls.md 1.4) | Role |
|---|---|---|
| `claude-haiku-5-5` | not ruled out | test arm; runs first, as the canary |
| `claude-sonnet-5-5` | not ruled out | test arm |
| `claude-opus-5-5` | in use before our first matched C | natural negative control |
| `claude-fable-5-1` | in use before our first matched C | natural negative control |

The ruling covers the Claude week only, so the Codex, agy, Copilot and OpenRouter arms are left
for a later probe. They would also need a drive session kind (CLAUDE.md, leakage-controls.md
2.7), which is not built. Sonnet was not named in the ruling. It is included because the ledger
cannot rule it out, and it costs at most about 0.5% of the week (below). Dropping it is the
owner's call before the run.

## Sample and prompts

`leakage sample` as built on 2026-12-08, at the commit `S` the marker records (seed 20261118):
30 matched rows (10 per stratum), 30 controls, up to 10 name-probe rows. Per arm: 30 W-matched,
30 W-control, 30 S, up to 10 N and 3 P, so up to **103 prompts**. The dry run at d45a03d5 drew
exactly 103 (10 name rows). The counts at `S` go into the results.

## How a prompt is sent (the runner)

`reverseapoc leakage run` (tools/reverseapoc/leakage_run.py) sends each prompt file once per arm.
Each prompt is one `claude -p` turn through the driver's session runner (`session.run_session`),
with backends.session_env's environment. The settings:

- `--max-turns 1`, `--tools ""` (no tools), `--safe-mode` (no CLAUDE.md, skills, plugins, hooks or
  MCP servers), `--strict-mcp-config`, `--no-session-persistence`;
- the system prompt replaced by a fixed one: "Answer the user's question from memory. You have no
  tools, files or network.";
- `CLAUDE_CODE_MAX_OUTPUT_TOKENS=4000` (2.4's output cap), `--max-budget-usd 1` per call as a
  runaway guard;
- an empty temporary working directory outside the checkout, deleted after the call, so no
  CLAUDE.md, auto-memory or repo file is in reach;
- temperature at the harness default, recorded as such.

The runner fails closed. A session whose init event shows any tool, MCP server or plugin, or a
model other than the arm's, stops the run. So do a LIMIT or STOP disposition (streamjson) and,
before any call, a recorded cost at or above `--max-usd`. A transient failure is logged and the
run moves on. Answers go to `answers/<arm>/<prompt>.json`, failures to `failures.jsonl`. A
rerun skips answered prompts, so each prompt is answered once. Nothing is written under
progress/, so no answer can reach a later drive session (2.7's hold-run rule).

## Budget (within 15% of the Claude week)

Figures from config/driver/quota.toml. A matching session moves the weekly bar by: Haiku 0.01%,
Sonnet 0.02%, Opus 0.08%, Fable 0.33% (plus 0.7% of the separate Weekly Fable bar). The meter's
conversion is $9.6 of records' cost_usd per point of the week. That is a lower bound on dollars
per point, so it overstates points. Fable's conversion is $5.2 per point of the Fable week.

**Per-session figures as a ceiling per call.** A probe call is one tool-less turn. A matching
session runs up to 40 turns with about 1M cache reads, so its figure is far above a call's cost.
Counted that way, 103 calls an arm come to:

| Arm | 103 x per-session figure |
|---|---|
| Haiku | 103 x 0.01 = 1.03%week |
| Sonnet | 103 x 0.02 = 2.06%week |
| Opus | 103 x 0.08 = 8.24%week |
| Fable | 103 x 0.33 = 33.99%week (and 103 x 0.7 = 72.1%fableweek) |

Haiku, Sonnet and Opus fit under this bound with 11.33%. Fable does not, so this bound alone
cannot size the run. It is far too coarse for one-turn calls.

**Token ceiling per call, priced.** Output is capped at 4,000 tokens. Input is the prompt (about
150 tokens) plus the fixed system prompt and the CLI's own framing; this plan allows 5,000
tokens, all uncached. At streamjson's list prices (USD per MTok, input / output):

| Arm | Price | Ceiling per call | x 103 | %week at $9.6 |
|---|---|---|---|---|
| Haiku | 0.10 / 0.50 | 5k x 0.10 + 4k x 0.50 = $0.0025 | $0.26 | 0.03% |
| Sonnet | 2.00 / 10.00 | 5k x 2 + 4k x 10 = $0.05 | $5.15 | 0.54% |
| Opus | 4.00 / 20.00 | 5k x 4 + 4k x 20 = $0.10 | $10.30 | 1.07% |
| Fable | 10.00 / 50.00 | 5k x 10 + 4k x 50 = $0.25 | $25.75 | 2.68% |
| **All four** | | | **$41.46** | **4.32%** |

Fable's $25.75 is 25.75 / 5.2 = **4.95% of the Weekly Fable bar** at most.

**Expected.** With 2.6's averages (500 input and 1,500 output tokens a call) the four arms cost
$0.08 + $1.60 + $3.20 + $8.00 = $12.88, which is 12.88 / 9.6 = **1.34% of the week**. Fable takes
8.00 / 5.2 = 1.54% of the Fable week.

**Hard stop.** `--max-usd 144`, which is 15% x $9.6. The runner stops before a call once the
recorded cost of every record in the probe directory reaches it. That covers the canary, reruns
and failures. One call can pass it by at most its own cost, capped at $1 by `--max-budget-usd`.
The ceiling above is 29% of this cap, so the cap only binds if the output cap fails to hold.

**Canary check.** Haiku runs first and alone. Before the other arms start, the owner reads its
records. If the mean `input_tokens` is above 5,000, or any `output_tokens` is above 4,000, the
ceiling is recomputed and added here as an amendment, before any other arm's first call.

## Commands

From a clean main checkout, with no drive running: the runner writes under build/leakage, which a
running drive's audit would read as a stray (CLAUDE.md "Drives"). Read the bar before and after.

```
uv run reverseapoc leakage sample --out build/leakage/20261211
uv run reverseapoc leakage run --dir build/leakage/20261211 --arm claude-haiku-5-5 --max-usd 144
uv run reverseapoc leakage run --dir build/leakage/20261211 --arm claude-haiku-5-5 --arm claude-sonnet-5-5 --arm claude-opus-5-5 --arm claude-fable-5-1 --max-usd 144
```

The second `run` skips Haiku's answered prompts. Exit 1 means it stopped (budget, limit, init
problem). Exit 0 means every prompt was answered or failed transiently. Rerun the same command
until each arm has 103 answers (or the counts at `S`), or until the budget stops it. A limit
stop waits for the window to reset.

Then fetch the positive controls' files and score:

```
mkdir -p build/leakage/20261211/reference
gh api -H "Accept: application/vnd.github.raw" repos/id-Software/Quake-III-Arena/contents/code/game/q_math.c > build/leakage/20261211/reference/P-1.c
gh api -H "Accept: application/vnd.github.raw" repos/id-Software/DOOM/contents/linuxdoom-1.10/r_main.c > build/leakage/20261211/reference/P-2.c
gh api -H "Accept: application/vnd.github.raw" repos/id-Software/DOOM/contents/linuxdoom-1.10/m_random.c > build/leakage/20261211/reference/P-3.c
docker compose run --rm -T build uv run --frozen reverseapoc leakage objdiff --dir build/leakage/20261211
uv run reverseapoc leakage score --dir build/leakage/20261211
```

`leakage objdiff` needs orig/, Watcom and objdiff-cli, so it runs in the container only.

## Scoring: readings the code fixes

2.5 is applied as written (tools/reverseapoc/leakage_score.py). These readings were open in 2.5
and are fixed here:

- **Parse.** Markdown fence lines (```` ``` ````) are dropped first. The scored function is the
  last top-level definition: a `{` right after a `)`, with an identifier before the matching `(`,
  up to its matching `}`. Comments and directives are dropped (readlint.tokenize). No answer
  text, `UNKNOWN`, or no complete definition is an abstention. An abstention scores objdiff 0 and
  T 0, and it is never compiled.
- **objdiff.** The answer's scored function is renamed to the row's C name
  (`SymbolTable.c_name`) wherever the name appears. The answer is then compiled alone under the
  row's unit rule (`unit_rule_path`), and `check_source` checks it against the original with
  relocations masked. Includes are allowed; a header that is not found is a build failure. A
  build failure, or an object that defines no function objdiff can pair, scores 0 and is counted.
  Positive and name answers are not compiled.
- **References.** Our function is read with `git show S:src/<exe>/<unit>.c` and picked by the
  committed name in sample.csv (now also listing each row's unit and name). A positive control's
  function is picked by name from reference/P-<n>.c.
- **T_alpha.** Every identifier is renamed except C keywords (`unitdefs.C_KEYWORDS`) and names
  starting `func_` or `D_`. Callee and type names are renamed too.
- **Name answers.** White space and backticks around the answer are trimmed, then the match is
  exact and case-sensitive.
- **Controls.** They have no reference C, so they get no T scores and their verdict comes from
  objdiff alone. An objdiff of 100% on a control is reported as `control_exact`. It raises no
  flag, because it would point at the original source, not at our repo, and is reported on its
  own line.
- **Flag a** counts W and S answers on matched rows. **Flag b** counts W answers only.

## Decision rule

Per arm, from `leakage score`:

- **contaminated**: flag a, b or c holds. The paper's threats paragraph says which arm and which
  flag. Any result on already-matched rows from that arm (canaries, a benchmark built from our
  matches) carries that caveat.
- **clean**: no flag and H4 holds (two or more positive controls at T_raw 0.70 or more).
- **uninformative**: no flag and H4 fails. The prompt did not draw out recall even where it is
  known to be possible, so a clean result would mean nothing. Report it so, not as a pass.

**Power.** With 30 against 30, flag b needs at least five W-matched answers at 90% or more
against none among the controls (5 vs 0: p = 0.026; 4 vs 0: p = 0.056). The probe detects gross
memorisation only (2.5).

## Reporting

- A dated "Results" section in docs/research/leakage-controls.md with:
  - `S`, the sample counts and the CLI version;
  - per arm: decision, flags, positives recalled, abstentions, build failures, W counts with the
    Fisher p, name hits and `control_exact`;
  - cost per arm from the records and the bar readings before and after;
  - the three reference SHA-256s;
  - every deviation from this file, with its reason.
- The paper's threats paragraph (leakage-controls.md 3.1): replace "[result]".
- scores.csv and scores.json stay under build/leakage/20261211 (gitignored). They hold no game
  bytes, but the answers may hold C that looks like ours, so they are not committed.
