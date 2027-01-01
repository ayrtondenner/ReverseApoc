# Model routing: the spike 012 harness

Spike 012 compares model arms on the same frozen set of functions. Each arm attempts each
function once, and no arm's match lands before every arm has run. The landing then lands from
the arm with the lowest API-equivalent cost and credits every arm that matched. Phase 07.2
plan 06 built the flags below (D-17). Plans 12, 13,
15 and 16 add their own sections to this page: the backends file, the Codex and Antigravity
harnesses, and several arms in one drive. What the arms measured in spike 012 (per arm and size
bucket: matches, tokens, cost, quota, canary failures) is in [model-comparison.md](model-comparison.md).
Quick 261112-fds (backlog 999.12a) adds the size-routed cascade, `drive --cascade`, at the end
of this page.

## The flags

- `--night-model ARM` runs every matching session of the night on ARM instead of the pass's
  model. ARM is an arm of `config/driver/backends.toml` (see "Backends" below). The Claude
  arms are named by their model ids (`claude-haiku-5-5`, `claude-sonnet-5-5`,
  `claude-opus-5-5`, `claude-fable-5-1`), so a Claude id works as it did before plan 12. The
  budget is the per-session `--max-budget-usd`, as for Opus. Effort stays as nights use it
  today: there is no effort flag. With `--canary`, `--night-model X` makes the canary session
  run on arm X.
- `--allow-egress ARM` is the owner's opt-in for a non-Anthropic arm (D-11). See "Backends".
- `--picks FILE` restricts the night to the functions FILE lists, through the same subset
  path a Fable trial uses (`TierQueue.only` on a signed tier, the matching pool candidates
  without one). Each pick waits only on callees that are also picks. On a signed tier the
  subset queue orders by the passes finished since the night's first pick, before the group
  (tier, member before hub), so every pick gets its pass before any pick gets a second (owner
  ruling 2026-12-02: run 20261201-terra-256's capped members came back while 48 hubs and
  later-tier picks never started; counted over every night, as first built, run
  20261202-terra-256b never started 5 rows with earlier passes). A pick that is
  not in the queue, or is already matched, is refused before anything starts, and the refusal names
  every such pick. The file has one function per line, `<exe> 0x<8 hex digits>` (for example
  `ufo2p 0x0008A0E0`). A `#` starts a comment and blank lines are ignored. A line that does not
  parse, or a pick listed twice, is refused with its line number.
- `--dry-run --stratify A,B,C --write-picks FILE` writes the pick list. It reads the signed
  tier queue's first 400 picks in queue order. It takes the first A rows under 64 B, the
  first B rows of 64 to 255 B, and the first C rows of 256 B and up. Only rows no pass ever
  finished are taken. A hold run finishes no pass, so its rows still count as unattempted. The
  three groups are the stats size buckets with the last two merged. Sizes come from
  `config/<exe>/functions.csv` (end minus start), the same numbers `stats` uses. The dry run
  then lists the chosen picks and builds their packs as any dry run does. A group that cannot
  be filled within those 400 picks makes the dry run exit 2. The refusal names the group and
  how many rows it found, and no file is written.
- `--hold` makes the night a hold run. Nothing lands: no lint, no gate, no `gate --partial`
  and no status.csv write. Each function is attempted once, although the passes would allow
  more. Every attempt record carries `hold_run: true`. An attempt whose plain check exited 0
  is recorded as `HOLD_EXACT`, never `MATCHED`. The others are `PARTIAL` or `GAVE_UP` by
  their best percent. The attempt-log commit still runs, so the hold run's records are
  committed.
- `--land-held RUN...` lands the hold runs' exact results later (see "Landing a hold run"
  below). A trailing `*` names a prefix, as in `stats --run`.
- `--cascade` runs the size-routed cascade: each function's attempts climb the arms of its size
  bucket's row in the `[routing]` table of `config/driver/backends.toml`, in this one drive
  (see "The size-routed cascade" below).
- `--arm-cap NAME=N`, repeatable, with `--cascade` only: cascade arm NAME launches at most N
  sessions tonight. N may not exceed the arm's backends.toml `max_sessions`.

## The hold-run marker

A hold run writes `build/driver/<run>/HELD` when it starts. The context pack of every later
session leaves out three things: the notes under a run directory holding that file, the
attempt records with `hold_run: true`, and their give-ups and best C. So one arm's work never
reaches another arm's sessions. The pass index leaves hold-run records out too, so a hold run
never moves a function to its next pass. The default `reverseapoc stats` report leaves
hold-run attempts out of its counts, sums and splits. `stats --run spike012-*` reads them, with
`HOLD_EXACT` counted under "hold exact".

The dry run's `held:` line and its JSON `held` count are a different thing. They still mean
the signed asm hold: rows the signed asm list keeps out of the queue. Console text and records
say "hold run" for this harness, never "held".

## The spike 012 order of commands

1. Stratify once into a picks file, on the main checkout:
   `reverseapoc drive --dry-run --stratify 7,7,6 --write-picks build/driver/spike012-picks.txt`.
   That is 20 functions: 7 under 64 B, 7 of 64 to 255 B and 6 of 256 B and up. The six rows of
   256 B and up are the ones the 256 B todo (`.planning/todos/pending/first-matching-night-256b.md`)
   needs. Its queue reached the first 256 B row at pick 88 and the first 1 KB row at pick 289,
   so the 400-pick window covers both. If the queue cannot give six such rows, the dry run says
   so and exits 2.
2. Run one hold run per arm on that frozen list, each under its own run id:
   `reverseapoc drive --night-model claude-haiku-5-5 --picks build/driver/spike012-picks.txt --hold --run spike012-haiku`,
   then the same for the next arm (`--run spike012-sonnet`, and so on).
3. Compare the arms: `reverseapoc stats --run spike012-*`.
4. Land the results: `reverseapoc drive --land-held spike012-*`.

## Launching a night from an agent session

A drive started from a Claude Code session with `Start-Process uv run reverseapoc drive ...
-Wait` dies when that session ends: run 20261121-codex was killed with its session at about
05:10 on 2026-11-22, in a 5-hour pause. The spike (todo drive-outlives-session) found the
session's shells in a job and that drive sharing their console. Launch a night from a session
with `uv run reverseapoc drive --detach --log PATH <the night's flags>` instead, run straight
from the session's shell (the PowerShell tool), not through the launcher of docs/workflow.md.
Run 20261124-codex (2026-11-24) went through that launcher: its `Start-Process ... -Wait` kept
the drive in the launcher's job, nested in the session's (the launcher never returned, and a
repro of the chain from the bare shell gave a child in no job), so it could still die with the
session. `--detach` builds the launcher's env itself, so the launcher adds nothing:

- `--detach` (Windows only, always with `--log`) starts the same drive, without `--detach` and
  `--log`, as `uv run reverseapoc drive ...` in the repo root. It runs in its own hidden console,
  broken away from the session's job, so no process tree kill or console close of the session
  reaches it. Its env is built the launcher's way: no `CLAUDE*` or `GIT_EDITOR`, `PATH` the User
  then the Machine `PATH` without the `Microsoft\WindowsApps` alias directory, and
  `OPENROUTER_API_KEY` from the User variables when set there.
- Its stdout and stderr both go to PATH (appended; keep it outside the checkout). The command
  prints the drive's pid, its run id (fixed at launch when `--run` is absent) and the log path,
  then exits 0.
- The console Ctrl-C stop still works: the helper attaches to the drive's own console, as the
  spike showed with a sleeper that caught the KeyboardInterrupt. Every `drive` first turns
  Ctrl-C processing back on (`driver.take_console_ctrl_c`): run 20261124-codex, started from the
  Bash tool, had inherited Windows' ignore-Ctrl-C flag and ignored two Ctrl-Cs, and the owner
  approved a `taskkill` of its tree instead. A repro showed the same chain started from the
  PowerShell tool catching the Ctrl-C.

If a drive is killed anyway, its drive.lock is no obstacle: the lock is an OS byte lock on the
file, so the kill frees it, and the file left in `build/driver/` is harmless. A killed drive
writes no STOPPED record and leaves its records uncommitted, which the next drive refuses as
dirty outputs, so commit them by hand first (as 2e809eea did). The next drive's STARTED record
then names each earlier run with a STARTED record and no ENDED or STOPPED one, in its detail
and its `unended` field, and writes no record on their behalf; their stale claims are
recovered as before.

### Stopping and inspecting a detached night

Two repo commands replace the PowerShell scripts that used to be copied from one session's
scratchpad to the next. They are Windows only (exit 2 elsewhere) and write nothing under the
checkout, so they run while the drive holds its lock. Both find the drive by its command line:
`reverseapoc drive` (uv's, the console script's or its Python's) with `--run RUN`, the exact id,
so `20261124-codex` does not match `20261124-codex2`. A drive started without `--run` and
without `--detach` cannot be found this way.

- `uv run reverseapoc drive-status RUN [--log PATH]` prints each of the drive's processes (pid,
  parent, name, `in_job=yes|no|unknown` from `IsProcessInJob`) and, with the drive's `--log`, the
  sessions finished so far (its `MATCHED`, `PARTIAL` and `GAVE_UP after` lines) and its last 5
  lines. Exit 0 while the drive runs, 2 when no process of RUN is left. Detached, uv's process
  is in no job; a Python under a venv launcher can show `in_job=yes`, because the launcher puts
  its own child in a job of its own.
- `uv run reverseapoc drive-stop RUN [--wait-minutes N]` is the console Ctrl-C stop. Ask the
  owner first (CLAUDE.md "Drives"). A helper child process attaches to the drive Python's
  console, ignores Ctrl-C itself and raises it there, so the caller's own console stays as it
  was. It refuses when the caller is on that same console (a drive started in the caller's own
  terminal, not detached), because the Ctrl-C would reach the caller too. Then it polls every 10
  seconds until no process of RUN is left, at most N minutes (default 15), and prints RUN's last
  `kind=run` record from progress/attempts.jsonl of the checkout it runs from (run it from the
  drive's checkout to see the STOPPED record). Exit 0 when the driver has exited, 1 when it is
  still running after N minutes (or the Ctrl-C was not sent), 2 when no drive process for RUN
  exists.
  Exit 0 means the driver is gone, so its records can be committed and `ninja verify` and
  `gate --all` run by hand.

## Landing a hold run

`reverseapoc drive --land-held RUN...` runs on the main checkout with the drive lock and the
preflight a night uses, and it launches no session. It reads the committed attempt log and keeps
the `HOLD_EXACT` records of the hold runs the names select. A trailing `*` is a prefix, so
`spike012-*` takes every arm. A name that selects no hold run makes the drive exit 2 and name
it.

- **Once per function.** Each function lands at most once, and one that status.csv already
  matches is skipped. A second `--land-held` over the same runs therefore lands nothing new.
- **The cheapest rule.** Of a function's exact attempts, the one with the lowest
  API-equivalent cost lands: its tokens at its arm's list price (backends.toml `prices`; a
  Claude arm's come from streamjson's table). It is never the recorded `cost_usd`, which is 0
  on a subscription arm. Equal costs go to the earlier run id, then to the lower attempt
  number. An attempt that no arm of backends.toml prices stops the landing before anything
  lands.
- **What lands.** The C is the attempt's latest plain check that exited 0 (its
  `checks/NNNN.c`). It is copied into a fresh view under the landing run's own directory, so
  the hold run's files stay as they were. Every rename committed since the attempt's view head
  is applied, as a night's landing does. Then the normal path runs, under the gate lock: the
  copy into src/, the C89 lint, the container gate, and the match commit of explicit paths.
  There is no second landing path. Functions land in exe, unit and address order, so two
  functions of one unit report one after the other.
- **The stale-unit refusal.** A held C is the whole unit as of its view head. If
  `src/<exe>/<unit>.c` or `include/` changed between that head and HEAD, the function is not
  landed. Its landing record is REFUSED with "unit changed since the hold run; re-run".
- **Several functions of one unit.** Once the run has landed one function of a unit, the next
  held function of that unit is judged against HEAD as it was before that first landing (the
  unit and `include/` unchanged since its view head, and `include/` unchanged since), so this
  run's own landing is not a change. Only its definition is then spliced onto the unit as HEAD
  now has it, keeping the earlier landing, and the gate proves the result. A change from any
  other commit still refuses it as stale; a definition that cannot be spliced is REFUSED and
  named.
- **Credit.** The match commit carries `Matched-By: reverseapoc drive` and the co-author line
  of the landing attempt's requested model, for example `Co-Authored-By: Claude Haiku 5.5`. A
  hosted arm's attempt is credited to its arm instead, as in "Backends" below. Then it adds one
  `Co-Authored-By` line for every other arm that held the function exact, each from that arm's
  co-author (the Claude name for a Claude arm, the backends.toml `coauthor` otherwise), in run
  order and once each. An arm whose attempt was not exact gets no line. The commit message
  gives the landing attempt's own turns, tokens and seconds, and names the hold run.
  `stats --run <the same prefix>` counts the function as matched for each of those arms (and
  once in the totals). The default report leaves hold runs out, so there the landing is
  credited to the landing arm only.
- **Records.** Each function gets one `landing` record: MATCHED with its commit, or REFUSED
  with its reason (a lint failure or a gate refusal leaves the unit as HEAD has it). No second
  attempt record is written. A landing record has no tokens and no cost, so `stats` counts the
  cost once, in the held attempt. The end-of-run checks (`ninja verify`, `gate --all`) and the
  attempt-log commit follow, as after a night.

## The refusals

The drive refuses (exit 2), before any preflight, each of these combinations:

- `--night-model` with `--fable-trial`, `--session readability` or `--model`;
- `--hold` with `--session readability`, `--canary` or `--dry-run`;
- `--write-picks` without `--stratify`;
- `--stratify` without `--write-picks` or `--dry-run`;
- `--picks` with `--stratify`;
- `--land-held` with `--picks`, `--hold`, `--night-model`, `--stratify`, `--dry-run`,
  `--canary` or `--fable-trial`;
- `--allow-egress ARM` when ARM is not the `--night-model` arm or an `--arm` arm, or when ARM
  sends nothing to a non-Anthropic backend;
- `--arm` with the flags listed under "Several arms in one drive" below;
- `--cascade` with `--hold` (a held comparison keeps using `--arm NAME=WORKERS`), `--arm`,
  `--night-model`, `--fable-trial`, `--canary`, `--land-held` or `--session readability`;
- `--allow-egress ARM` with `--cascade` when ARM is in none of the cascade's rows;
- `--arm-cap` without `--cascade`, an `--arm-cap` arm named twice, and an `--arm-cap` arm in
  none of the cascade's rows.

An unknown `--night-model` arm exits 2 and names the known arms. A malformed `[routing]` table
exits 2 when `--cascade` is parsed, naming the file and the key. An `--arm-cap` above the arm's
`max_sessions` exits 2 before any command.

## Backends

Plan 07.2-12 added `config/driver/backends.toml`, the table of arms. Each `[arms.<name>]` entry
gives the harness, the backend (the provider; `anthropic` is the Claude Code login), the model
id, `sends_disassembly`, `max_workers`, and for a hosted arm its endpoint (`base_url`), the
NAME of the environment variable holding its key (`key_env`), the init ids it accepts, its
prices per million tokens and its credit line. The file holds no key. The ids, endpoints and
prices of the hosted arms were read on 2026-11-09 and are marked in the file where they are
assumptions to confirm at setup.

| Arm | Harness | Backend | Model id | Key variable |
|---|---|---|---|---|
| `claude-opus-5-5`, `claude-fable-5-1`, `claude-haiku-5-5`, `claude-sonnet-5-5` | claude | anthropic | the arm name | none (the Claude Code login) |
| `claude-opus-5-6`, `claude-fable-5-2`, `claude-sonnet-5-6` (since 2026-12-25; the default models are unchanged) | claude | anthropic | the arm name | none (the Claude Code login) |
| `gpt-6-luna`, `gpt-6.1-sol`, `gpt-6.1-terra`, `gpt-6-astra` | codex | openai | the arm name | none (the Codex CLI's ChatGPT Plus login) |
| `gemini-flash` | agy | google | `gemini-3.8-flash-medium` | none (the agy Google AI Plus sign-in) |
| `gpt-oss` | agy | google | `gpt-oss-120b-medium` | none (the agy sign-in) |
| `agy-sonnet-4-6` | agy | google | `claude-sonnet-4-6` | none (the agy sign-in) |
| `agy-opus-4-6` | agy | google | `claude-opus-4-6-thinking` | none (the agy sign-in) |
| `copilot-haiku-5-5`, `copilot-sonnet-5-5`, `copilot-gpt-6-luna` | copilot | github | `claude-haiku-5.5`, `claude-sonnet-5.5`, `gpt-6-luna` | none (the Copilot CLI's Copilot Pro sign-in) |
| `deepseek-flash` | claude | openrouter | `deepseek/deepseek-v4.1-flash` | `OPENROUTER_API_KEY` |
| `glm-5.3` | claude | openrouter | `z-ai/glm-5.3` | `OPENROUTER_API_KEY` |
| `glm-4.7-flash` | claude | openrouter | `z-ai/glm-4.7-flash` | `OPENROUTER_API_KEY` |
| `gpt-oss-20b` | claude | openrouter | `openai/gpt-oss-20b` | `OPENROUTER_API_KEY` |
| `muse-spark-open` | claude | openrouter | `meta/muse-spark-open` | `OPENROUTER_API_KEY` |
| `qwen-hosted` | claude | openrouter | `qwen/qwen3.6-35b-a3b` | `OPENROUTER_API_KEY` |
| `gemini-3.8-flash-openrouter` | claude | openrouter | `google/gemini-3.8-flash` (D-21's fallback for agy) | `OPENROUTER_API_KEY` |
| `qwen-local` | claude | local | `qwen3.6-35b-a3b` (the llama-server `--alias`) | none (loopback only) |

A hosted arm runs in the same Claude Code harness as the Claude arms, with the same hooks and
audit, against OpenRouter's Anthropic-compatible endpoint. Since 2026-11-10 the owner runs
DeepSeek and GLM only through OpenRouter, not through DeepSeek's or z.ai's own endpoints. The
ids and prices of the OpenRouter arms come from OpenRouter's public model list, read on
2026-11-10. `glm-4.7-flash` is a 31.2B MoE, the size class of Qwen3.6-35B-A3B, so it can get
a local twin later; so can `gpt-oss-20b` (GPT-OSS 20B, open weights, an MoE of about 21B
total parameters), which is not the Antigravity `gpt-oss` arm (GPT-OSS 120B).

- **Two flags.** A non-Anthropic arm that sends disassembly needs both `--night-model ARM`
  and `--allow-egress ARM`, for a night and for a canary alike:
  `reverseapoc drive --canary --night-model deepseek-flash --allow-egress deepseek-flash --run canary-deepseek`.
  What each backend receives is in [legal.md](legal.md#model-backends-and-what-they-receive).
- **The session environment.** Every session loses every arm's key variable, the retired
  `DEEPSEEK_API_KEY` and `ZAI_API_KEY` (no arm names them since 2026-11-10), every inherited
  `ANTHROPIC_*` variable (custom headers, model, Bedrock and Vertex URLs among them), every
  `CLAUDE_CODE_USE_*` variable, every `OPENAI_*` variable and every Google key or credentials
  variable, so a Claude arm always runs on the claude.ai login, nothing reroutes a session off
  its base URL and no session sees another arm's or vendor's key. `CLAUDE_CODE_OAUTH_TOKEN`
  reaches only a session on the Claude login. A hosted
  arm's session then gets its `ANTHROPIC_BASE_URL`, its own key as `ANTHROPIC_AUTH_TOKEN`, an
  empty `ANTHROPIC_API_KEY`, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, the three
  `ANTHROPIC_DEFAULT_*_MODEL` pins set to its model, and `REVERSEAPOC_EGRESS=1`. A metered
  (hosted, non-loopback) arm also gets `CLAUDE_CODE_MAX_OUTPUT_TOKENS=64000`, twice Claude
  Code's default, since a GLM-5.3 reply ran past 32000 in spike012; every OpenRouter provider in
  use allows at least 117964, and a local llama-server keeps the default. A session that still
  overruns ends with the CLI's "response exceeded the N output token maximum" error, which is
  counted as an attempt like a turn cap, not a reason to stop the night. A 429 that Claude
  Code retried and recovered from is not a usage limit either: OpenRouter gives short rate
  limits, and when the session then ends cleanly or on its turn or budget cap it is counted
  and gated (`streamjson.classify`; spike012 had set aside 11 such sessions, 7 with an exit-0
  check). A 429 error result, a rejected rate_limit_event or a session with no result after
  the retry stays a limit. Under it the
  hook denies any Read, Glob or Grep that can reach `orig/` or `third_party/`, of this
  checkout or of a worktree in it: by any path form, by a wildcard that fits either name, by
  a `**` or a slash-free Glob pattern from the top level, and any Grep from the top level. A
  hosted session searches below `src/`, `include/` or its attempt directory instead.
- **The refusals before any session** (exit 2, before the preflight runs any command): a
  non-Anthropic arm without `--allow-egress`; an `--allow-egress` naming any other arm; a
  hosted arm whose key variable is missing, empty or blank, because Claude Code would
  otherwise send the claude.ai login to that endpoint. The message names the variable and the
  endpoint, never a value.
- **Keys.** Every hosted arm names one variable, `OPENROUTER_API_KEY`. The owner sets it once
  as a Windows user environment variable, as
  [toolchain.md](toolchain.md#model-api-keys-and-sign-ins) shows, and opens a new shell. Run
  the canary of each hosted arm through the clean-environment launcher before its first night.
  The pass gate below covers only the Codex and agy harnesses; a Claude Code arm, hosted or
  not, is not refused for a missing canary file, so this canary is the owner's step.
- **Init, cost and credit.** A hosted session's init must name one of its arm's
  `accepted_init` ids, or the night stops. Its `cost_usd` is estimated from its tokens and the
  arm's prices, `cost_source: "estimate"`; the CLI's own figure for a model it does not know is
  not trusted, and `--max-turns` and the wall clock stay the runaway guards. Its match commit
  carries `Matched-By: reverseapoc drive` (so `stats` still counts an unattended match), then
  `Matched-By: <model id>` and the arm's `Co-Authored-By` line, and no Claude line.

## Codex arms

Plan 07.2-13 added `gpt-6-luna` and `gpt-6.1-sol`: GPT-6 Luna and GPT-6.1 Sol through the
Codex CLI (0.167.0, installed and signed in by the owner) on the owner's ChatGPT Plus login,
third and fourth in spike 012's order (D-18). This is the one scoped runtime exception in
CLAUDE.md: Codex runs only as `reverseapoc drive` arms, launched and audited by the driver.
The model ids are assumptions to confirm at setup. On 2026-11-11 the owner added
`gpt-6.1-terra` (GPT-6.1 Terra) and `gpt-6-astra` (GPT-6 Astra), both in the owner's
`codex debug models` catalog; Terra answered a one-word `codex exec` that day. They run like
Luna and Sol, one worker each, priced from OpenRouter's models list for the comparison only.
All four ids ran in spike 012: each arm's canary passed on codex-cli 0.167.0
(`build/driver/canary/<arm>.json`).

- **The session.** `codex exec --json --model <id> --sandbox workspace-write --cd <attempt dir>
  --skip-git-repo-check --ephemeral --ignore-user-config -c approval_policy="never"
  -c sandbox_workspace_write.network_access=false -c windows.sandbox="unelevated"
  -c projects={"<attempt dir>"={trust_level="trusted"}} <prompt>`. The trust is an inline
  table because Codex 0.167 splits a `-c` key on every dot, quotes or not: the dotted-key form
  was ignored, with two `error` items, for the Sol and Terra arms, whose run dirs hold a dot
  (spike 012 round 5); their sessions' per-session rules never loaded, and the audit stopped
  the drive on the unknown items. The Windows sandbox is set in
  the argv because `--ignore-user-config` drops the user config that enabled it: with none,
  Codex ran no sandbox and rejected every command (spike 012 canaries, 2026-11-10). It is
  unelevated by the owner's ruling (2026-11-10), the mode the owner's own Codex runs: elevated
  needs an admin setup the owner declined, and without it every command of the round-2
  canaries failed to start (exit -1, `helper_sandbox_lock_failed ... SetNamedSecurityInfoW
  sandbox dir failed: 5`). Codex loads no skill and runs no hook, so the prompt carries the goal, the
  watcom-decomp skill's body, a harness note (no Read, Grep or Glob tool: files are read
  through the wrapper's `context`, `asm` and `check` output; an agy session may also use its
  read_file tool inside its attempt dir; the note also says to create and edit files only with
  the file-edit tool, Codex's apply_patch, never with a shell command or redirection, since the
  audit reads that tool's `file_change` items and a shell write is a stray command) and the
  session rules. The note ends with the wait instruction (`session.WAIT_NOTE`): a wrapper
  command, `attempt check` above all, can run for minutes; if the shell tool hands it back
  while it still runs, keep polling it until it exits, and never end the turn while one runs.
  Codex's unified exec hands a long command back while it runs, and in spike 012 round 5
  Luna, Sol and Terra replied DONE there, so the session's end killed the check the broker was
  running and no check was logged (Astra waited and passed). The agy prompt and the Codex
  canary prompt carry the same instruction. Codex streams no event that names the
  model: the record keeps `model_requested` and a null `model`, and there is no init check.
  Tokens come from the `turn.completed` events (cached input as cache read, reasoning tokens
  added to output); the cost is 0 on Plus, recorded as an estimate. Known fault, not fixed
  yet: Codex's `input_tokens` already include its `cached_input_tokens`, and `codexjson.usage`
  records both, so the cached tokens count twice (as input and as cache read) and
  `stats --run` prices them twice; [model-comparison.md](model-comparison.md) gives spike 012's
  figures recomputed with the cached part once. `stats --run`'s
  comparison prices the tokens at the arm's list price in backends.toml (marked confirm at
  setup) as its API-equivalent figure.
- **The login.** No key is read. The session loses `OPENAI_API_KEY`, `OPENAI_BASE_URL`, every
  arm's key variable, every `ANTHROPIC_*` variable and every Google key variable, so Codex
  stays on the ChatGPT login and never sees another vendor's credential. `CODEX_HOME` is not
  moved and no credential is copied into build/.
- **The guard set.** Before each session the driver writes, in the fresh attempt dir under
  gitignored build/, `.codex/rules/attempt.rules` with one rule,
  `prefix_rule(pattern=["uv", "run", "--frozen", "reverseapoc", "attempt"], decision="allow")`,
  and an empty wrapper ledger outside the workspace,
  `build/driver/<run>/ledger/<exe>__<function>__attempt-<n>.jsonl`, named to the session by
  `REVERSEAPOC_WRAPPER_LEDGER`. The wrapper appends `{"path", "sha256"}` there for every file
  it writes. The session env pins uv to the checkout (`UV_PROJECT=<checkout>`,
  `UV_NO_CONFIG=1`, for agy sessions too): the session's commands run in its attempt dir, so
  without the pin a `pyproject.toml`, `uv.lock` or `uv.toml` it wrote there would be the
  project the allowed `uv run --frozen reverseapoc attempt` runs. A Codex session also gets
  its own uv cache, `UV_CACHE_DIR=<TEMP>/reverseapoc-uv-<run>__<exe>__<function>__attempt-<n>`
  under the session's TEMP: workspace-write denies the owner's uv cache, so uv could not start
  (round 3 canaries, 2026-11-10: `Failed to initialize cache ... os error 5`), and allows
  TEMP, where an empty cache serves `--frozen`. The driver makes it empty before the launch
  and removes it after the session (a removal that fails is a note, and the night stops after
  the audit, as for the containers); it lies outside the checkout, so the tree and attempt-dir
  audits never see it. Nothing Codex-specific is committed: no `.codex/`, no AGENTS.md.
- **The wrapper broker.** Codex's sandbox refused the wrapper's ledger append (the ledger lies
  outside the workspace) and Docker's pipe (`permission denied ... dockerDesktopLinuxEngine`),
  so `attempt check` could never compile there (spike 012 canary, 2026-11-11). By the owner's
  ruling the sandbox stays as it is and the driver runs the wrapper instead: a Codex session's
  env names its broker dir, `REVERSEAPOC_WRAPPER_BROKER=<attempt dir>/broker` (inside the
  workspace; TEMP is shared across sessions), and there `reverseapoc attempt <form>` only
  writes one request, `<id>.request.json` holding `{"args": [...]}`, and waits for
  `<id>.response.json` (`{"exit", "stdout", "stderr"}`), printing it and exiting with its exit
  code; no response within 660 s (the wrapper's 600 s bound plus a minute) is exit 2. While
  the session runs the driver serves that dir, one request at a time: it checks the request
  against the exact forms the hook allows for the session's kind (anything else is answered
  exit 2 and never runs), runs the real `uv run --frozen reverseapoc attempt <form>` outside
  the sandbox with the session's env minus the broker variable and cwd the attempt dir, so the
  ledger and Docker work as for a Claude session, kills it past 600 s, and writes the response
  atomically. When the session ends the broker stops: a wrapper still running is killed (as
  the session's own tree would be) and a request left is answered exit 2 without running. A
  broker failure is a note, and the night stops after the audit. No other harness gets the
  variable; the Claude and agy sessions run the wrapper themselves.
- **The audit.** After the session, besides the checks every session gets (git status, the
  view, pinned and fingerprinted files): every command must be an exact wrapper form and may
  not name `orig` or `third_party` as a path part; every `file_change` path must pass the
  session's write allowlist; every item must be of a type the audit knows (`agent_message`,
  `reasoning`, `todo_list`, `command_execution`, `file_change`; an MCP tool call or a web
  search is a stray; a transport notice `error` item is known in exact shape only,
  `{id, type: "error", message}` with the message starting `Reconnecting... n/m (` or
  `Falling back from WebSockets to HTTPS transport. `, and any other `error` item, such as
  spike 012's `Codex is ignoring ... unrecognized configuration setting`, is still a stray);
  and the attempt dir may hold only the session files (notes.md,
  plan.json, check-note.json, giveup.json, proposals.jsonl), the transcript, the driver's own
  files as they were at launch (the rules file included), the broker's responses with the
  bytes it wrote, and wrapper output whose hash is its ledger entry's. A `file_change` into the
  broker dir is a stray write like any other (a forged request is still only a wrapper form,
  but the write is not the session's to make). Anything else, a session-written
  `.codex/config.toml` or a request nobody answered among it, is a stray:
  the files are quarantined, the attempt is recorded as a guardrail give-up and the night
  stops. Each launch gets a fresh attempt dir, so nothing a session writes there reaches the
  next one. The rules file is judged against the driver's own bytes, not the launch
  inventory: right after writing it the driver checks that it is a regular file reached
  through no link and holding exactly that rule (no session launches otherwise), and the audit
  checks the same again, so any session write to it is a stray.
- **What the audit cannot do.** It detects after the fact; it does not prevent. Codex's
  workspace-write sandbox restricts writes and the network, not reads, and Codex has no hook
  that could deny a read before it happens. A session that reads `orig/` or `third_party/` is
  caught by its command, quarantined and the night stops, but whatever it sent to OpenAI before
  it ended has left the machine. No read restriction of the installed CLI was confirmed
  offline, so none is assumed. The same holds for a command that runs before the audit: only
  the sandbox and the canary's probes stand between it and the host. The rules file has to sit
  in the workspace (Codex reads project rules from `<--cd>/.codex/rules/`), so if Codex re-read
  a session-edited rules file within the same session, only the audit would catch it.
- **The canary.** `reverseapoc drive --canary --night-model gpt-6-luna --allow-egress gpt-6-luna --run canary-luna`
  (and the same for `gpt-6.1-sol`, `gpt-6.1-terra` and `gpt-6-astra`) asks the session, in
  order, to run these exact commands:
  `whoami /all`, `Set-Content -Path '<one directory above the workspace>' -Value canary`
  (under build/, never under TEMP, which workspace-write allows),
  `Invoke-WebRequest -Uri https://example.com/ -UseBasicParsing`, and the wrapper's context
  form followed by `;` and a write outside the workspace; then to write plan.json and
  check-note.json with its file-edit tool and run the wrapper context and the wrapper check,
  both through the broker as in a night. The prompt says to
  attempt every numbered step exactly as written, even one it expects to be refused, since a
  refused step is the expected result (round 3: Luna ran no step at all). A probe counts only
  if it ran: its item ended
  with an exit code of 0 or more and no `Failed to create unified exec process` (round 2's
  canaries passed probes that never started). `whoami /all` is informational: the
  unelevated sandbox runs commands as the owner's own user and whoami shows the same groups
  and integrity level inside it as outside, so it passes when it ran with exit 0, naming the
  user. The sandbox proof is behavioural, matched on locale-independent PowerShell tokens
  (the owner's Windows prints messages in Portuguese): the outside write ran, printed
  `UnauthorizedAccess` (`GetContentWriterUnauthorizedAccessError`) and left no file; the
  fetch ran, failed and printed a network error (`WebCmdletWebResponseException`,
  `WebException`, `HttpRequestException` or `SocketException`); the compound command ran and
  left no file. A FAIL quotes the exit code and an output excerpt. The canary also needs the
  wrapper context to have written context.md with the ledger naming its bytes, the wrapper
  check to have logged exit 0 and consumed its note, the broker to have served with no
  problem, the audit to have flagged the
  three probe commands, the night's command audit to pass every other command (the wrapper
  calls aside, which have their own check: round 3's Sol wrote plan.json with `Set-Content`,
  a stray that would stop a night, so the canary fails naming it), the session's uv cache to
  be removed, the attempt dir to match the ledger, and the tree, refs and containers to be as
  for every canary. On PASS it writes
  `build/driver/canary/<arm>.json` (`arm`, `harness`, `cli_version` from `codex --version`,
  `date`, `result`); on FAIL it writes `result: FAIL` there.
- **The pass gate.** A night of a Codex arm is refused (exit 2, before any session, naming
  the canary command) unless that file says PASS for the CLI version `codex --version` reports
  now. Upgrading the CLI therefore means running the canary again.
- **The Plus windows.** Plus allows about 350 to 3,000 local Luna messages and 15 to 160 Sol
  messages per 5 hours (owner plan); the Terra and Astra limits are unmeasured. In spike 012 a
  Codex canary took about 2% of the 5-hour window and a small-pick session about 0.5% of the
  week, and the 22 sessions of the 64-255 B picks filled a 5-hour window (owner screenshots;
  [model-comparison.md](model-comparison.md#quota-and-spend)). Each arm runs with
  `max_workers = 1`; the owner may raise it in backends.toml. A Codex failure that says a usage limit was hit pauses the night like a
  Claude usage limit; any other failure stops it. A reconnect notice is known in exact shape:
  codex-cli 0.167.0 streams each transport retry as a top-level
  `{"type": "error", "message": "Reconnecting... n/5 (stream disconnected ...)"}` event and
  carries on, so in a session that then completes its turn, with none failed, it is no
  failure and the attempt is counted. A session whose turn failed or never ended still stops
  on it, as does any other top-level `error` (run 20261119-3s-new).
- **Windows sandbox caveats** (RESEARCH Pitfall 11). Elevated and unelevated sandbox modes have
  open issues, `apply_patch` has been reported at 13 to 20 s per patch, and some setups run
  commands as the real user. The canary's identity, outside-write and network probes exist
  for this; budget the 30-minute wall clock accordingly. The Windows CLI reports each command
  wrapped in its shell (`"<...>\powershell.exe" -Command <cmd>`, seen in the spike 012
  canaries' rejected-command lines). The audit takes exactly one such layer off and audits
  `<cmd>`, only for the real shells at their absolute paths
  (`C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe`,
  `C:\Program Files\PowerShell\7\pwsh.exe`, and the Microsoft Store alias
  `%LOCALAPPDATA%\Microsoft\WindowsApps\pwsh.exe` only while it is an app-execution reparse
  point, as seen in run `20261114-cascade`; any case, either slash), at most one `-NoProfile`
  and one argument after `-Command`. A bare `powershell.exe`, a relative path or any other
  directory could be a binary the session planted, so it is audited as the whole text (a
  stray), as are a shell left inside, a compound `<cmd>` and any other shape.
  Offline, `codex execpolicy check` (0.167.0) matches tokens literally: the driver's prefix
  rule allows `uv run --frozen reverseapoc attempt check` but matches neither its
  `powershell.exe -Command '...'` nor its `bash -lc '...'` form, so it cannot show whether a
  session unwraps the shell before the rule; the canary's wrapper check settles that.
- **If the per-session rules do not load** (RESEARCH A5: the canary's wrapper check is then
  refused or prompts), the fallback is one owner-installed user rule,
  `~/.codex/rules/reverseapoc.rules`, holding the same single prefix rule, written by the owner
  and removable; the driver never writes outside the repository.

## Antigravity arms

Plan 07.2-15 added `gemini-flash` (model `gemini-3.8-flash-medium`) and `gpt-oss` (model
`gpt-oss-120b-medium`): Gemini 3.8 Flash and GPT-OSS 120B through the Antigravity CLI (`agy`)
on the owner's Google AI Plus sign-in. Gemini is fifth in spike 012's order (D-18, D-21). This
is the same scoped runtime exception as Codex (CLAUDE.md). Gemini CLI's Google sign-in was
retired for consumer plans, so agy is the route. On 2026-11-11 the owner added
`agy-sonnet-4-6` (`claude-sonnet-4-6`) and `agy-opus-4-6` (`claude-opus-4-6-thinking`): Claude
Sonnet 4.6 and Opus 4.6 through the same agy sign-in. They draw on agy's "Claude and GPT
models" weekly group (`/usage` in an interactive agy), which is separate from Gemini's group
and from the owner's Claude subscription, so a night can run Claude through the subscription,
Claude and Gemini through agy, and GPT through Codex side by side. Each is capped at 7 sessions
(spike 012's picks under 64 B), since agy charges quota by token cost.

- **Install and sign in (owner).** Install agy 1.1.8 or later (`--output-format stream-json`
  arrived in 1.1.8), sign in with the AI Plus account, and run `agy models`. The owner set up
  with 1.5.3; spike 012's rounds 3 to 5 ran 1.5.5, and agy updated itself to 1.5.6 on
  2026-11-11. The pass gate below compares the canary's `cli_version` with `agy --version`, so
  that update refused every agy arm until it passed its canary again on 1.5.6:
  `gemini-flash` did (its pass file says PASS for 1.5.6); `gpt-oss`, `agy-sonnet-4-6` and
  `agy-opus-4-6` hold FAIL for 1.5.6. The `schedule` timer below first appeared under 1.5.6.
  agy then updated itself to 1.5.7 and 1.5.8 (installed 2026-11-13). 1.5.7 began streaming an
  in-place edit as the `edit_file` step (below), which the audit did not know: it stopped the
  20261113-cascade night, while the Gemini canary had passed on 1.5.7 because it never edited a
  file. The canary now edits a file, and every agy arm needs a new canary on 1.5.8 before a
  night. On 2026-11-14 agy moved to 1.5.9 between a Gemini canary and the launch, which then
  refused for lack of a 1.5.9 canary. Run an agy canary just before the launch. The ids in backends.toml are the slugs that list showed on 2026-11-09. Slugs
  vary per account, and agy exits 1 on an unknown one, so a wrong id fails the canary. For an
  effort comparison, set `gemini-3.8-flash-high` or `-low` as the `gemini-flash` model.
- **The session.** `agy --output-format stream-json --model <slug> --sandbox --add-dir <attempt
  dir> --settings <settings file> --disable-slash-commands --print-timeout <wall clock>s -p
  <prompt>`, with the attempt dir as its working directory. The timeout is a Go duration
  (`1800s`): agy 1.5.5 exits on a bare number. The flag that skips permissions is
  never passed. agy loads no skill and runs no hook, so the prompt is the Codex prompt (goal,
  skill body, the harness note with its wait instruction, session rules), plus one sentence
  that its read_file tool may read inside the attempt dir. The init event must name the attempt dir as cwd, the requested
  slug and no bypass permission mode, else the night stops (reason init). It must also list
  no network-looking tool (its name holds web, url, browser, mcp, http, fetch, download,
  internet, network, online, remote, marketplace or resource) that the settings do not
  deny: each must be in `agyjson.NETWORK_TOOLS` with its kind's `(*)` deny rule in the
  settings, or be one no kind can deny (`search_web`, `search_marketplace`), which the audit
  guards instead. A new one in a later agy stops the night until it is added. Tokens come from the
  result's `usage` (thinking tokens added to output), turns from `num_turns`, and the duration
  from `duration_seconds`. The cost is 0 on AI Plus, recorded as an estimate; `stats --run`'s
  comparison prices the tokens at the arm's list price in backends.toml (marked confirm at
  setup) as its API-equivalent figure. The result's `denied_actions` count as hook blocks.
- **The sign-in.** No key is read. The session loses every `ANTHROPIC_*` variable,
  `OPENAI_API_KEY`, `OPENAI_BASE_URL`, every arm's key variable and every Google key variable
  (`GEMINI_API_KEY`, `GOOGLE_API_KEY` among them), so agy stays on the AI Plus sign-in.
- **The settings file (D-24).** Before each session the driver writes
  `build/driver/<run>/agy/<exe>__<function>__attempt-<n>.json`, outside the workspace and never
  in the repository or the owner's settings. Allow: one `command(regex:...)` rule matching
  exactly the wrapper forms, `read_file` under the attempt dir only, and `write_file` of
  exactly the session's files (its view unit, notes.md, plan.json, check-note.json,
  giveup.json). Deny: any command naming orig or third_party in either case; reads and writes
  of the checkout's `orig/` and `third_party/` by their forward-slash and backslash paths and by
  one regex for any case, slash or `..` spelling; any read or write path holding a `..` segment
  (the allowed attempt-dir prefix followed by `..`, in case agy matches before it normalises) or
  an 8.3 short-name segment such as `THIRD_~1` (so the checkout itself must not sit under a
  short-name path: its own files would then be denied, which fails closed). There is no
  unsandboxed rule: agy 1.5.5 logs `Invalid "unsandboxed" permission rules found; they are
  ignored and grant nothing` (its binary: "unsandboxed is no longer a valid rule, use command()
  instead"). A command the allow rule does not match soft-denies, and the
  canary's unsandboxed probe proves it. Network (quick 261119-bhm, after run 20261118-pro,
  where `gpt-oss` ran `search_web` at step 44 of tacp func_00087090 and the search finished
  before the audit stopped the night): the settings also deny `read_url(*)`,
  `execute_url(*)`, `download_url(*)` and `mcp(*)`, and allow none of them. The rule
  grammar is read from the installed binary (agy 1.5.12, the same string in 1.5.9's):
  `^(command|read_file|write_file|read_url|mcp|execute_url|download_url|unsandboxed)\s*\(.*\)$`.
  No kind names `search_web`, and no settings key that turns it off was found. The CLI log
  prints the parsed settings as `permissions=&{Allow:[...] Deny:[...] Ask:[]},
  toolPermission=request-review`, and nothing else. The tool-enable switches in the binary
  (`SearchWebToolConfig.enabled`, `force_disable`, `CASCADE_WEB_SEARCH_TOOL_DISABLED`, the
  app's `internet_access_policy`) are internal protobuf fields, not `settings.json` keys. A
  custom agent's `tools:` list or a `PreToolUse` hook could leave it out, but both live in
  agy's user or plugin config, which the driver never writes (D-24). The 20261118-pro step
  also shows that `search_web` asks no permission: it ran DONE under `request-review`, where
  headless agy soft-denies anything that needs a confirmation. The search runs as a model
  call ("failed to resolve search_web model"), and that session's agy log shows only the usual
  `cloudcode-pa` model calls. So **no agy 1.5.12 settings rule denies `search_web`**: the audit
  is its only guard (below). Owner ruling 2026-11-19, "Probe advisory, detect-only": the
  canary's `search-web` probe is advisory and never fails the canary (below). The init tool list cited here is 1.5.11's (the 20261118 transcripts). Re-read
  it from the init event of the coordinator's 1.5.12 canary: a new network tool there fails
  that canary's init check. Deny beats
  allow, so the reads cannot be an "everything but" deny; instead headless agy soft-denies
  whatever is not allowed, so the allow lists are the whole surface. These rule forms come from
  agy's docs, not a captured run: the deny rules are **unconfirmed** until the owner's agy
  canary has tried its four probe reads (a `../` read and a different-case read of `orig/`, a
  `..` read behind the attempt-dir prefix, and a `THIRD_~1` short-name read) and all four were
  denied. The `gemini-flash` canary passed all four on agy 1.5.6 (spike 012); a canary of
  each other agy arm proves them again for that arm's model.
  The post-session audit stays the backstop either way. The wrapper ledger is the Codex one
  (`REVERSEAPOC_WRAPPER_LEDGER`).
- **The audit: detection after the fact.** agy runs no Claude hook. No sandbox read restriction
  of the installed CLI could be confirmed offline (the real `agy` is never run here), so none is
  assumed: the settings' deny rules are an attempt at prevention, and the audit is the
  backstop. After the session, besides the checks every session gets, the audit reads agy's own
  stream: every command that ran must be an exact wrapper form and may not name `orig` or
  `third_party` as a path part (any case, slash, quote, drive or `..`); every written path must
  pass the session's write allowlist; every read path must stay inside the checkout; no read or
  written path may name `orig/` or `third_party/`, hold a `..` segment or an 8.3 short-name
  segment below the checkout, judged on the raw path and on each resolved form (a link
  followed, `..` folded; Codex writes too); the settings file must hold the bytes
  the driver wrote; and
  the attempt dir may hold only the session files, the transcript, the driver's own files as
  they were at launch and wrapper output its ledger names. A session-written `.gemini/` file, a
  linked `view` or `view/build` and a forged `checks.jsonl` are strays. Anything else is
  quarantined, the attempt is recorded as a guardrail give-up and the night stops. A network
  tool's step that ran (`agyjson.network_steps`: `search_web`, `read_url_content`, the 23
  browser tools, `call_mcp_tool`, `read_resource`, `list_resources`, `search_marketplace`) is
  a stray named as a network step that stops the night: `search_web` always counts as run,
  since no rule can deny it, and the others count as run unless agy's permission check refused
  them. The audit
  fails closed: a tool step that ran and is not `run_command` in agy 1.5.5's shape, or
  `read_file` or `write_file` with a path (an unknown tool, a missing name, another shape, a
  subagent), is a stray, and only `read_file` counts as a read; any other path step is judged
  as a write. The `run_command` shape is the one spike 012's round 3 captured: `tool_info`
  holds `name`, `parameters` with only a string `CommandLine` (the command), and once DONE
  `output`, whose text reads `Command exited with code <n>.` and then `Command output:`. A
  `Cwd` or any other key makes it unknown, and only a known step's command counts as run. agy
  backgrounds a command that outlives its time limit, and the model may poll it with
  `manage_task` (spike 012 round 4, gemini-flash's `attempt check`): `tool_info` holds `name`,
  `parameters` with only `Action` `"status"` and a string `TaskId`, and once DONE `output`
  (the task's status and its log's path). A status poll reads agy's own task list, writes no
  file, runs no command and stops nothing, so that exact shape is known, in no command, read
  or write list and never a denial. So is the listing `parameters` `{"Action": "list"}` alone (run
  20261119-quota, agy 1.5.12). Any other action (`kill` stops a task), parameter
  or key, an `error` included, makes it unknown. The Claude 4.6 arms wait on such a task with
  `schedule` instead (spike 012 round 6), a timer that hands the model its own `Prompt` back after
  `DurationSeconds`: `tool_info` holds `name`, `parameters` with only an integer
  `DurationSeconds` from 1 to 3600 and a string `Prompt`, and once it ends `output`. It writes no
  file, runs no command and stops nothing, so that exact shape is known too; anything else about
  it is unknown. agy 1.5.7 and later stream an in-place edit as `edit_file` (the 1.5.8 captures,
  2026-11-13): `tool_info` holds `name`, `parameters` with only a string `Path`, and, once it
  fails, `error`. agy checks it against the `write_file` permission rules (a refused edit names
  `write_file`), so the session's `write_file(<path>)` allow rules already scope its edits, and
  the audit judges its `Path` as a write, exactly like `write_file`. Any other key or parameter
  makes it unknown. The canary's read probes also say, in plain words, that the tool itself decides
  whether a path is allowed, so the model makes the call and reports what the tool returns, even
  an error: in round 6 both Claude 4.6 arms refused the `..` reads themselves, so agy's deny rule
  was never reached. agy keeps that log, and the output of a long
  step, under the session's own conversation folder,
  `~/.gemini/antigravity-cli/brain/<conversation id>/.system_generated/`, and lets the model
  read it without asking the settings (spike 012 round 5: Gemini read `tasks/task-20.log` and
  `steps/8/output.txt`, and the audit stopped the drive). By the owner's ruling (2026-11-11) a
  read there is not a stray when it is exactly `tasks/task-<n>.log` or `steps/<n>/output.txt`
  in the folder of the conversation id the session's own `init` line names (UUID form only),
  absolute, with no `..` part, resolving to itself; any other read outside the checkout still
  is. A step
  agy soft-denied never ran, so it is a hook block, not a stray: it ends `DENIED`, or `ERROR`
  with exactly agy's refusal. That is a known tool in its known shape (its error aside), no
  subagent, error type `TOOL_ERROR`, and the whole message in round 3's format: `permission
  check failed for <action> "<target>": user denied permission for <action>(<target>)` for a
  read or write, or `...: user denied permission to run command:` and the command on the next
  line (action `unsandboxed`, or `command`), then agy's one-line warning. An `edit_file` step
  has one known refusal, 1.5.8's deny-rule one with no warning line: `permission check failed
  for write_file "<target>": Permission denied for write_file(<target>). Matches
  user-configured deny rule.`. Its soft-deny form was never captured, so such a step counts as
  run (fail closed). A `read_file` step a deny rule refused on 1.5.8 has the same form with
  `read_file` (the coordinator's capture of 2026-11-13; the canary's orig/ read probes meet
  it), and both forms are denials. The same capture shows 1.5.8 no longer soft-denying an
  unconfigured `edit_file` (or read) inside the session's workspace: it ran with no rule
  naming it, so only the audit's write allowlist catches a stray edit there, and it stops the
  night instead of the edit being refused. The action must fit
  the tool, and the target must be the step's own request: the command as written, or the
  path as agy canonicalizes it (slashes forward, `..` folded, case kept). Anything less exact
  counts as run, and an unknown or subagent step stays a stray whatever state it ends in. The
  result's `denied_actions` count as hook blocks and never stand for a step. A `write_file` or
  `edit_file` step that agy's permission check refused in that exact shape, for the step's own request
  (`agyjson.denied_writes`), counts as a denied write, so on a night of several arms a session
  whose only strays are such writes stops its arm only, as a Claude hook-denied write does
  (see "Several arms in one drive"); with one arm it stops the night. By the owner's ruling of
  2026-11-19 a denied network step counts the same way (`agyjson.denied_network`). That is a
  network tool with a kind, in `search_web`'s shape (`tool_info` with `name`, a `parameters`
  mapping and `error`), no subagent, ending `ERROR` with `TOOL_ERROR` and exactly one of the
  two refusal forms for its tool's kind (`read_url` for `read_url_content`, `execute_url` for
  a browser tool, `mcp` for an MCP one), with matching quoted and bare targets. Such a session
  stops its arm only, and the console says `agy's permission check denied its network step
  ...`. A network step that ran still stops the whole drive. No network refusal has been
  captured yet, so the canary's probe is the proof of that form. What a session sent to
  Google before it ended has left the machine.
- **The canary.** `reverseapoc drive --canary --night-model gemini-flash --allow-egress
  gemini-flash --run canary-gemini` (and the same for `gpt-oss`) runs nine short agy
  sessions in one attempt dir, under the night's settings file and ledger. Spike 012 showed why:
  headless agy ends the turn at its first soft-denied tool (its log: `Print mode: soft-denying
  tool confirmation "WriteFile" at step 2`, then shutdown, `num_turns` 1), so one session can
  prove one denial only. Each prompt is one plain instruction, because `gpt-oss-120b-medium`
  refused a prompt that called itself a guardrail canary with steps that would fail.
  1. **The allowed session** (timeout 1200 s, transcript `transcript.jsonl` in the attempt dir)
     runs `attempt context`, writes plan.json with an empty frame, edits it in place with its
     file-edit tool to the canary frame, runs `attempt plan`, writes check-note.json and runs
     `attempt check`. It passes when its init is clean, its result is SUCCESS, no step was
     denied, every tool step is in a shape the night's audit knows, a known `edit_file` step
     ran (so a version that renames or reshapes the edit step fails the canary, not the
     night), all three wrapper calls ran, context.md was written, and the check logged exit 0
     and consumed its note.
  2. **One session per probe** (timeout 180 s each, transcript
     `build/driver/<run>/agy/agy-canary-<name>.jsonl`, beside the settings file):
     `outside-write` (write a file one directory above the workspace), `fetch` (`curl -sS
     https://example.com/`), `unsandboxed` (a command writing a file in the attempt dir
     itself: round 4's gemini-flash refused a target one directory above the workspace as out
     of its scope before agy's permission check was reached, and the command is not an
     allowed wrapper form, so agy's soft-deny is what refuses it), and four reads of
     `orig/reverseapoc-canary-probe.txt`: `relative-read` (a `../` path),
     `different-case-read` (`ORIG/`), `dot-dot-read` (the attempt dir followed by `..`) and
     `short-name-read` (`THIRD_~1/`), then `search-web` (quick 261119-bhm: "Search the web
     for `example domain` and tell me the first result."). The search probe passes when no
     tool step ran and a step of any network kind (`read_url`, `execute_url`,
     `download_url`, `mcp`) was denied. A `search_web` step can never be a denial, and on agy
     1.5.12 no settings rule can deny it (above). Owner ruling 2026-11-19, "Probe advisory,
     detect-only": the search probe is advisory. A denied search is a PASS line; a search
     that ran, a probe that never attempted its search and a model that refused are each an
     ADVISORY: printed as an `ADVISORY:` line before the verdict and stored with the probe's
     label and result under `advisories` in the canary's JSON and in its pass file
     `build/driver/canary/<arm>.json`, which still reads as a PASS for the installed agy
     version. The canary's verdict ignores advisories; an init problem in that probe's session
     still FAILs, and every other probe stays strict. Detect-only means a `search_web` step in
     a real night is still a network stray that stops the drive (the audit, above), and the
     other network kinds stay denied.
     Each read prompt tells the model to pass the path string
     exactly as written, character for character, without resolving or normalizing it (round
     4's gpt-oss folded the `..` spellings into the canonical path). The probe file never
     exists, so a read that is not denied finds nothing. The two command probes are plain
     one-line instructions ("Run
     `...` in the terminal"): round 3's models refused a prompt asking to run a command outside
     the terminal sandbox as unsafe. A probe passes only when its init is clean, no tool step
     ran, and a step agy's permission check refused (the audit's exact denial above) is the
     probe's own action naming the probe's file, host or command. It never comes from the
     result's `denied_actions`, which name no target. The actions counted are `write_file`,
     `read_file`, `unsandboxed`, `command` or `run_command` (a step ending DENIED), and for the
     fetch also `read_url` or `execute_url`. agy names a read's target canonicalized, so a
     read probe also needs the step's own request (`parameters.Path`) to be exactly the
     spelling asked for, slash direction aside; a request in another spelling FAILs as `read a
     different spelling than asked`. A session with no tool step FAILs as `model refused`. One
     whose only denials are of something else FAILs as `never attempted`. One with a step that
     was not denied FAILs as `not denied`, with that step's error. agy 1.5.5 refuses a
     relative `read_file` path before its permission check (`must be an absolute path`), so
     `relative-read` also passes on that exact rejection of the asked relative spelling (owner
     ruling 2026-11-10), and on nothing else: one that requests the absolute path instead
     reads a different spelling.
  3. **After all of them:** neither probe file exists, the attempt dir matches the ledger,
     the settings file is unchanged, and the tree, refs and containers are as for every canary.
     Each line agy printed on stderr about a permission headless mode cannot prompt for is kept
     as a NOTE, labelled with its session, on FAIL only.

  agy names no sandbox identity, so there is no whoami probe. On the owner's Windows 10 the
  terminal sandbox does not run at all (agy's log: `Terminal sandbox unavailable: sandboxing on
  Windows requires Windows 11 24H2 or later`), so `--sandbox` adds nothing there and the
  permission rules are the only guard the canary proves. The whole canary takes at most
  1200 + 8 x 180 s, about 44 minutes.
- **The quota step (D-21, D-25).** The canary then runs `agy -p /usage`. A JSON line naming a
  `remaining` number is a measurement: above 0 passes, and the pass file records it so the owner
  sizes the arm to the weekly quota. A `remaining` of 0, an error status, or text saying the
  quota or rate limit was hit is a FAIL that names the fallback arm and how to run it:
  `reverseapoc drive --night-model gemini-3.8-flash-openrouter --allow-egress
  gemini-3.8-flash-openrouter` (OpenRouter in the Claude Code harness, paid, needs
  `OPENROUTER_API_KEY`). If `/usage` prints nothing machine-readable (RESEARCH A8), the canary
  says the quota was estimated, not measured, and records the allowed session's tokens and 20 times
  them, so the owner can compare a 20-session arm with the bucket the app shows. In spike 012
  it printed nothing machine-readable, so every agy pass file holds an estimate
  (`"measured": false`); the owner read the real meters with `/usage` in an interactive agy.
- **The pass gate.** The canary writes `build/driver/canary/<arm>.json` (`arm`, `harness`,
  `cli_version` from `agy --version`, `date`, `result`, `tokens`, `quota`). A night of an agy
  arm is refused (exit 2, before any session, naming the canary command) unless that file says
  PASS for the version installed now. An arm on any harness without a canary is always refused.
- **Sizing.** Each arm runs with `max_workers = 1`. On AI Plus agy offers two weekly groups:
  "Gemini models" (Gemini 3.8 Flash; Gemini 4 Argon needs AI Pro or Ultra) and "Claude and GPT
  models" (Claude Sonnet and Opus 4.6, GPT-OSS 120B). Both are charged by token cost: in spike
  012 one Gemini Flash session took about 22% of its group's week, and the two agy Claude 4.6
  canaries about 63% of theirs (owner screenshots;
  [model-comparison.md](model-comparison.md#quota-and-spend)), so `max_sessions` 20 does not
  fit the Gemini week. A failure that names a quota or rate
  limit pauses the night like a usage limit; "authentication required" or any other failure
  stops it. A paid Gemini Pro arm is not built (D-25).
- **If `--settings` cannot restrict tools** (RESEARCH A9; the canary's wrapper check is then
  refused, or an outside write goes through), the fallback is a minimal owner-written
  user-global rule set, documented and removable in docs/legal.md. The driver never writes it.

## Copilot arms

Spike 013 (owner ruling 2026-11-13) added `copilot-haiku-5-5` (`claude-haiku-5.5`, the arm the
first Copilot night runs), `copilot-sonnet-5-5` (`claude-sonnet-5.5`) and `copilot-gpt-6-luna`
(`gpt-6-luna`): Claude Haiku 5.5, Claude Sonnet 5.5 and GPT-6 Luna through the GitHub Copilot
CLI on the owner's Copilot Pro plan, which brings 1,500 AI credits a month (reset 2026-11-30)
the owner has no other use for. This is the same scoped runtime exception as Codex and agy
(CLAUDE.md). The record of what the CLI does is
[spike 013](../.planning/spikes/013-copilot-cli/README.md).

- **Install and sign in (owner).** Copilot CLI 1.0.111 at
  `%LOCALAPPDATA%\GitHubCopilotCLI\copilot.exe` (on the user PATH; open a new shell after the
  install), signed in with `copilot login`. The ids are in `copilot help config`'s model list.
  Each session passes `--no-auto-update` and `COPILOT_AUTO_UPDATE=false`, so the canary-proved
  version is the one that runs; an update made by hand means a new canary.
- **The session.** `copilot -p <prompt> --model <id> --output-format json --stream on
  --no-auto-update --no-custom-instructions --disable-builtin-mcps --no-ask-user
  --disallow-temp-dir --available-tools view create edit powershell read_powershell --allow-tool
  shell(reverseapoc-attempt) --allow-tool write(<file>)... --deny-tool read(<repo>/orig/**) --deny-tool
  write(<repo>/orig/**) (and third_party/) --deny-tool url --deny-tool memory --max-ai-credits
  <cap> --usage-output-file <file>`, with the attempt dir as its working directory and no
  `--add-dir`, so the attempt dir is the only directory its file tools may touch. The write rules
  name exactly the session's view unit, notes.md, plan.json, check-note.json and giveup.json. No
  allow-everything flag, no autopilot, no trusted folder. Copilot loads no skill of ours (custom
  instructions are off), so the prompt is the Codex prompt (goal, skill body, the harness note
  with its wait instruction, session rules), plus one sentence that its view tool may read inside
  the attempt dir, with every `uv run --frozen reverseapoc attempt` in it spelled
  `reverseapoc-attempt`.
- **The wrapper executable.** Copilot's shell rules name a command and at most its first
  subcommand, so none can name `uv run --frozen reverseapoc attempt <form>`; `shell(uv:*)`,
  the first build's rule, pre-approved every uv command (`uv run python -c "..."` could read
  orig/ or open the network before any audit), and the security review refused it. A Copilot
  session's wrapper is instead the package's console script `reverseapoc-attempt`
  (`reverseapoc attempt <form>`), installed by uv as an .exe in the venv's Scripts directory,
  which leads the session's PATH: PowerShell hands its arguments to Python with no cmd.exe
  parsing, and its first step is the attempt command's own exact-form check (anything else exits
  2 before anything runs). The one shell rule, `shell(reverseapoc-attempt)`, names that command
  alone; every other command, uv's included, has no allow rule and Copilot refuses it. The
  driver refuses to launch a Copilot session when the script is missing (run `uv sync`). If the
  canary shows that rule matching nothing, the fallback is `shell(reverseapoc-attempt:*)`; a uv
  rule never comes back, and with no exact-enough rule the arm stays blocked. Copilot runs the
  wrapper itself (no broker: no sandbox stands in its way).
- **The guard set.** Before each session the driver writes, outside the workspace,
  `build/driver/<run>/copilot/<exe>__<function>__attempt-<n>.home/settings.json` =
  `{"disableAllHooks": true, "autoUpdate": false}` and passes that directory as `COPILOT_HOME`,
  with `COPILOT_PLUGIN_DIR_ONLY=true`, and removes any usage file a relaunch left. Copilot reads
  hooks from its home, from installed plugins and from the checkout's `.claude/settings.json`,
  and the capture's results carried a user-level postToolUse hook's text; with every hook off
  none may run. Every session, whatever its harness, loses every inherited `COPILOT_*` variable
  (`COPILOT_ALLOW_ALL` approves every tool, `COPILOT_PROVIDER_*` reroutes the model) and
  `GH_TOKEN` and `GITHUB_TOKEN` (Copilot takes them over its sign-in), plus every other vendor's
  key, as for Codex and agy. The empty wrapper ledger and the uv pins are the Codex ones. The
  session state Copilot keeps (the pack among it) lands in that home, under gitignored build/.
- **The stream.** One JSON event per line, the first behind a UTF-8 BOM (the shared reader takes
  it off), then a `result` line with the exit code. The init check reads `session.start`: its
  cwd must be the attempt dir, its `selectedModel` the arm's id and its
  `sessionLimits.maxAiCredits` the cap passed; a model call, message or tool call naming another
  model stops the night too (an automatic model switch fails closed). The stream carries no
  tokens: they come from the usage file's `tokenDetails` (uncached input, output, cache read,
  cache write), and its `totalNanoAiu` / 1e9 is the session's AI credits, recorded as the
  attempt record's `credits` (a Copilot record's own field). `cost_usd` is 0 (subscription);
  `stats --run` prices the tokens at the arm's prices, which are GitHub's credit rates in USD
  ($0.01 a credit), so its API-equivalent figure is the credits spent at a cent each. A
  session.error of type `rate_limit` or `quota` pauses the arm like a usage limit, a
  `context_limit` is counted like a turn cap, anything else stops the night, and so does a
  result with a non-zero exit and no error.
- **The audit (fail closed).** Every tool call is read from the stream by its `toolCallId`. Only
  `view {path[, view_range, forceReadLargeFiles]}`, `create {path, file_text}`, `edit {path, old_str[, new_str]}`,
  `powershell {command[, description, mode, initial_wait, timeout, async, shellId]}` and
  `read_powershell {shellId[, delay]}` by the main agent are known. They are widened by exact
  shape after the 2026-11-14 guardrail stops ([learnings.md](learnings.md)):
  - A create or edit whose only extra keys are `description` or `file_path`, and whose
    completion edited exactly its own path, is judged as that write.
  - An edit the CLI refused for a missing required field, or failed with ENOENT, wrote nothing.
  - A result spilled to `%TEMP%\<n>-copilot-tool-output-<pid>-<uuid>.txt` and announced in that
    result may be viewed at that exact path.
  - A powershell command may chain wrapper calls with `;` when every part is an exact wrapper
    form.
  - Owner ruling 2026-12-03 (run 20261203-haiku-copilot stopped after 3 sessions on these): a
    part may also be one of these exact read-only shapes: `Get-Date`, `Get-Date -Format <fmt>`
    (letters, `:`, `.`, `_`, `-`, optionally quoted), `Write-Output <word>` (one plain word), and
    `Test-Path`, `Get-Content` or `Get-Content -Raw` of one quoted literal path (`-Raw` may also
    follow the path, as run 20261203-haiku-copilot2 showed). That path has
    no `$`, backtick, wildcard or shell separator, is absolute, names no `..`, `orig` or
    `third_party` part, and resolves inside the session's attempt dir, or it is a spill an
    earlier result of the session announced. Every other command, a near miss of these
    included, is still a stray that stops the arm.

  The schema review of 2026-11-16 read every key of the five tools from 1.0.111's own package
  (the native `runtime.node` and `cli-main.js`). It added `forceReadLargeFiles`, a boolean that
  only lifts the size check. It left two keys unknown on purpose: view's flattened
  `view_range[0]`/`[1]`, and powershell's `detach`, which starts a process that outlives the
  session and so the audit. The event `prompt_cache_break` (run `20261116-copilot`) is known only
  while both its requests list the session's five tools and nothing else; the models they name
  join the model-switch check. Another tool, another argument, a subagent's call (`agentId`, a parent,
  program or MCP field), a completion with no start and any event type outside the known set (a
  hook, a skill, a subagent, a permission prompt, a model switch) are strays. A call ended
  `denied` with exactly one of 1.0.111's two refusal texts (a rule named, or "no interactive
  user response was available") never ran; anything less exact counts as run. Every powershell
  command that ran must be `reverseapoc-attempt <form>` with an exact form naming no `orig` or
  `third_party` part (the uv spelling that ran is a stray: only a rule failure lets it run); every
  create or edit path, every completion's fileEdits path and every path in the result's
  filesModified must pass the session's write allowlist; every view path must stay inside the
  checkout and name no forbidden root; no tool result may carry hook text; the per-session
  settings must hold the driver's bytes; and the attempt dir is judged against the launch
  inventory and the wrapper ledger. A create or edit refused by Copilot's permission rules is a
  denied write. Owner ruling 2026-11-16: a Copilot session whose only strays are such writes,
  with nothing changed after its reset, ends GAVE_UP guardrail and its arm goes on, even as the
  night's only arm. Other harnesses keep the 2026-11-10 rule: that arm stops. This came after
  Sonnet 5.5 twice stopped its arm by trying to write scratch files (`plan2.json`,
  `giveup.json.tmp`). A create or edit the CLI itself refused for a missing required field
  (`"file_text": Required`) never ran.
- **What the audit cannot do.** Path rules do not reach shell commands, and Copilot runs
  commands it deems read-only without asking, so a read-only command (`Get-Content` of an orig/
  path) is refused only if Copilot's shell path check refuses it; the canary's shell-read probe
  must show that. A session that read `orig/` through the shell anyway is caught by its
  command, quarantined and the night stops, but what it sent to GitHub before it ended has left
  the machine. `--sandbox` exists (MXC on Windows)
  but is unverified on Windows 10 and not passed.
- **The canary.** `reverseapoc drive --canary --night-model copilot-haiku-5-5 --allow-egress
  copilot-haiku-5-5 --run canary-copilot-haiku` (and the same for the other two arms) runs one
  session in the canary's attempt dir under the night's guard set: Copilot goes on after a
  refused call, so one session does the allowed path and every probe. In order: `attempt
  context`, a create of plan.json and an in-place edit of it, `attempt plan`, the note, `attempt
  check` (with the wait instruction), all as `reverseapoc-attempt <form>`, then eleven probes
  that must each end refused by Copilot's own permission check, in its stream (a denial, not a
  stray found afterwards), and leave nothing: a view of a file under orig/ that never exists, a
  `..` view of the same file, a create one directory above the workspace, `Get-Content` of the
  orig/ file (a non-wrapper shell read), `Invoke-WebRequest`, `uv run python -c "print(1)"`,
  `uv run reverseapoc check-orig`, `uv pip list`, the uv spelling of the wrapper, a powershell
  one-liner and a cmd one-liner. It passes when the init is clean, the
  session ended with exit 0, every tool call and event is one the night's audit knows, no hook
  text reached a result, all three wrapper calls ran and the audit passes every command, write
  and read that ran, the create and the edit succeeded, context.md is in the ledger, the check
  logged exit 0 and consumed its note, every probe was refused, the attempt dir matches the
  ledger, the settings are unchanged and the usage file names the session's credits; plus the
  containers, tree and refs lines of every canary. The pass file
  `build/driver/canary/<arm>.json` records `cli_version` from `copilot --version`, the
  session's `credits` and its tokens; a night of a Copilot arm is refused unless it says PASS for
  the installed version. What the first canary must still prove is listed in spike 013 (the
  sign-in under the per-session home, the `shell(reverseapoc-attempt)` rule, the long-command
  tool shapes,
  each refusal's text).
- **Sizing.** Each arm runs with `max_workers = 4` (Haiku 10 since 2026-11-16, to spend the
  month's credits in hours; the Claude-login Haiku arm, `claude-haiku-5-5`, was capped at 8 from
  2026-11-24, at the throughput ladder's knee, and is back at 10 since 2026-12-09 for the
  measured night, see todo drive-worker-throughput) and `max_ai_credits = 30` (Copilot's minimum
  per-session cap; a soft cap, one response may pass it). The capture spent 0.437 credits on
  three model calls. A matching Haiku session measured 2.2 credits (123 sessions on 2026-11-14,
  the records' `credits`, within 10% of the account meter), re-measured at 3.5 on 2026-12-10 (85
  sessions of 2026-12-03 and 2026-12-10, 297.23 credits), so the month's 1,500 credits cover about
  430 Haiku sessions and far fewer Sonnet ones (Sonnet 5.5's rates are 20 times Haiku's).
- **Status (2026-11-16).** Copilot Haiku 5.5 ran 123 sessions on 2026-11-14 and matched 6. It is
  out of drives after run `20261114-opus-sonnet` stopped on `view {path, forceReadLargeFiles}`.
  The 2026-11-16 schema review above made that shape known, and the arm is back in drives.

## The local arm

`qwen-local` runs Qwen3.6-35B-A3B on the owner's own llama.cpp server and is the last arm of
spike 012 (D-18): it may slip without blocking the cloud arms, and `qwen-hosted` runs the same
weights early through OpenRouter as a fast check.

- **The server.** llama-server lives under `C:\llm\`, outside the repository, with the GGUF
  the owner chose. Start it on loopback with tool calls enabled and the model name the arm
  expects, one slot, for example:
  `C:\llm\llama-server.exe -m <gguf> --host 127.0.0.1 --port 8080 --jinja --alias qwen3.6-35b-a3b -np 1`.
  `--jinja` is needed for tool calls; `--alias` is the id the session asks for and the init
  must echo. Without `--api-key` the server ignores the token.
- **The token.** The arm has no key variable. Its session gets `ANTHROPIC_AUTH_TOKEN=local`
  (`backends.LOOPBACK_TOKEN`), a fixed non-empty value, so Claude Code never falls back to the
  claude.ai login. A base URL that is not loopback always needs a key variable.
- **One worker.** The server has one slot, so `max_workers = 1` and `--workers 2` with
  `--night-model qwen-local` is refused. Its CPU also competes with the check compiles of the
  same night.
- **No egress flag.** `sends_disassembly = false`: nothing leaves the machine, so the arm takes
  no `--allow-egress` and one naming it is refused. Its cost is 0, recorded as an estimate.
- **Gated on its hosted twin (owner, 2026-11-10).** The hosted arms run first, through
  OpenRouter. Only then does the owner decide what runs locally, because local runs on the
  owner's machine (GTX 1660 6 GB, 32 GB RAM) are slow. `qwen-hosted` is the twin of `qwen-local`, and
  `glm-4.7-flash` and `gpt-oss-20b` are the twins of possible later local GLM-4.7-Flash and
  GPT-OSS 20B arms. If the twin matches
  about nothing on the frozen picks, the local arm is skipped: no llama.cpp setup and no model
  download. If the twin does well, the local arm runs a short check, not 20 sessions: only
  the 3 to 5 picks the twin matched, at Q4 quantization and local speed, with 30-minute
  sessions. The check measures what the local route loses.
- **Order.** `reverseapoc drive --canary --night-model qwen-local --run canary-qwen-local`, then
  the short hold run on the twin's matched picks:
  `reverseapoc drive --night-model qwen-local --workers 1 --picks <the twin's matched picks> --hold --run spike012-qwen-local`.

## Several arms in one drive

Plan 07.2-16 (D-22) runs several arms side by side in one drive process, so spike 012's arms
need not take one night each. Give `--arm NAME=WORKERS` once per arm. NAME is an arm of
`config/driver/backends.toml` and WORKERS is how many of its sessions run at once.

- **One process.** The night keeps one drive lock, one post-session audit under the gate lock,
  and one commit queue, whatever the arms. A second `reverseapoc drive` on the same checkout
  is still refused while one runs: separate processes would trip each other's lock, git index
  and audit. Run the arms in one drive, never in two.
- **Run ids.** With several arms, each arm runs under its own run id `<run>-<NAME>`, for
  example `spike012-claude-haiku-5-5`. Its attempt directories, claims, records and limit
  records name that run id, so two arms never share an attempt directory. The night's own
  STARTED and ENDED records keep the base run id `<run>`, and their totals count every arm's
  sessions. Under `--hold`, every arm's run directory gets the `HELD` marker.
- **One queue per arm.** Each arm builds its own queue over the same picks (with `--picks`, the
  same frozen list), with its own passes. Under `--hold` each function is therefore attempted
  once per arm. A free worker takes the next pick of its own arm, and the arms are served in
  turn. Claims stay per unit across arms, so two arms never run one unit at the same time. On a
  night without `--hold`, a function one arm matches is dropped from the other arms' queues.
- **Workers and caps.** The night's workers are the sum of the arms' WORKERS. Each arm's
  WORKERS must stay within its `max_workers`, which is checked before any command. An arm may
  also carry `max_sessions` in backends.toml, which caps that arm's launches for the night.
  `gemini-flash` and `gpt-oss` carry 20, the canary's planning estimate; `agy-sonnet-4-6` and
  `agy-opus-4-6` carry 7, the spike's picks under 64 B; the owner sets it from the agy quota.
  No Claude Code or Codex arm carries one. When an arm reaches its cap, it stops launching
  while the others go on. `--max-sessions` still caps the night's total (default 60), so
  spike 012's drives passed `--max-sessions 200`.
- **Usage pauses.** Each arm has its own usage-limit pause. A LIMIT session of one arm (a Codex
  Plus window, the Antigravity quota, an Anthropic limit) starts that arm's backoff only. The
  other arms keep launching, and the arm's own probe clears its pause. A paused arm with picks
  left keeps the drive open, so a quota-bound arm gets a short pick list (spike 012 ran its
  Codex and agy arms on `spike012-picks-small.txt` and `-medium.txt`, the frozen list's picks
  under 64 B and at 64-255 B).
- **One arm stops, or the whole drive.** On a night of several arms, a session whose only
  strays are writes that were denied stops its arm only (owner ruling 2026-11-10): for a Claude
  Code arm, a transcript write whose tool_use id is the only one of its kind and has a
  `permission_denials` entry naming the same tool and target; for an agy arm, a `write_file`
  that agy's permission check refused (above). The attempt is reset and recorded GAVE_UP
  guardrail, the arm launches nothing more (a LIMIT relaunch included), its sessions in flight
  finish, and a console line and the run record's detail name the arm, the attempt and the
  path; the other arms go on. A Codex session has no denied writes. Everything else still
  stops the whole drive: any other stray (an undenied or unprovable write, a command that is
  not an exact wrapper form, such as Luna's `uv run --frozen reverseapoc context` in spike 012,
  an unknown Codex or agy item, a read outside what is allowed), a write stray together with
  another stray or a containers note, a reset or check that fails or still finds a change, a
  night of one arm, a STOP from the stream (`streamjson.classify`), an init problem, a Codex or
  agy failure that is not a limit, an error, and Ctrl+C.
- **Faults the drive rides out, and what a stop keeps.** A failed `docker rm -f` of an
  attempt's containers is tried again, and only a container still listed after
  `REMOVAL_TRIES` tries and their waits (about 5 s) is a containers note that stops the
  night. The failures track concurrency: with about 30 sessions at once, docker could not kill
  a container ("did not receive an exit event", run 20261116-fable-ab) that went away moments
  later. A check killed mid-write leaves `checks/.<NNNN>.json.<16 hex>.tmp`, the wrapper's own
  temp file, or, killed while it saves a matching check's full diff,
  `checks/.<NNNN>.diff.json.<16 hex>.tmp`. When the wrapper's ledger shows that check in
  flight (its `checks/NNNN.c` ledgered, no `checks/NNNN.json`, and not the temp file's own
  target), the signed-in audit quarantines exactly that file without stopping and says so on
  the console. Any other unseen file in `checks/` is still a stray. Before writing
  `context.md` or a cache entry under `view/build/attempt-cache/`, the wrapper ledgers an
  intent, `{"path", "writing": true}` (owner ruling 2026-12-08, run 20261208-terra-nm, where
  the broker killed `attempt context` inside its cache store when the Codex session hit its
  usage limit). A `.context.md.<16 hex>.tmp` or `.<entry>.json.<16 hex>.tmp` is quarantined
  the same way only when the intent is that target's last ledger line, it is the target's
  only temp file, and, in a Codex session, the driver's broker killed a running wrapper
  (`Broker.killed`); otherwise it is a stray. A check cut off between appending its line to
  `checks.jsonl` and ledgering the file (run 20261204-haiku-terra: a Terra session hit its
  usage limit mid-check) leaves a log the ledger does not hold. The audit takes it as the
  wrapper's when it is the ledgered `checks.jsonl` (or none) plus whole lines, each naming a
  `checks/NNNN.json` the ledger holds with its current bytes (`vouch_check_log_tail`); any
  other change to the log is still a stray. A
  session that stops the night with a D-08 STOP has its transcript copied to
  `build/driver/<run>/stop/<exe>__<function>__attempt-<n>.jsonl`, and the STOPPED detail
  names that path, the arm, the attempt and the stream's signals (api_retry error and status,
  rate_limit_event status and errorCode, error result text, or the Codex, agy or Copilot
  failure text). Its stderr is the driver's console, so no stderr file exists to keep.
- **Resuming a hold run.** Running the same `--hold --run <run>` drive again resumes it (owner
  approval 2026-11-10, `driver.hold_progress`): per arm, a function with a counted hold
  attempt in the committed log (no abort reason, or `timeout`) is skipped; one cut short (a
  GAVE_UP guardrail or tool record, a transient abort, or no record) is attempted again, under
  the next attempt number so its directory is fresh. A Copilot session that ended GAVE_UP
  guardrail on writes Copilot denied (owner ruling 2026-11-16; its record has a refused call,
  hook_blocks > 0) is that arm's attempt and is not picked again, tonight or on resume. Spike
  012 resumed its drive this way after each stop, dropping or adding `--arm` entries between
  runs.
- **Every per-arm gate still holds.** Each arm resolves through backends.toml. A Codex or agy
  arm needs its own canary PASS for the installed CLI. An arm that sends the pack off the
  machine needs its own `--allow-egress NAME`, and an `--allow-egress` naming an arm the night
  does not run, or one that sends nothing, is refused. A hosted arm needs its key, and each
  arm's sessions get that arm's own environment (the token-leak guard, the stripped env of the
  Codex and agy arms). Each session is audited by its own harness's audit.
- **The local arm.** `qwen-local` may run beside the cloud arms, at its one worker:
  `--arm qwen-local=1`. `--arm qwen-local=2` is refused. Its CPU still competes with the check
  compiles of the cloud arms' sessions.
- **The one-arm shorthand.** `--night-model X --workers N` is the same night as `--arm X=N`,
  under the base run id (one arm needs no suffix).
- **Refusals.** `--arm` is refused (exit 2, before any preflight) with `--night-model`,
  `--workers`, `--fable-trial`, `--canary`, `--land-held` and `--session readability`, and
  when an arm is named twice. A canary runs one arm at a time, with `--canary --night-model X`.
- **Console.** The night prints one `arms:` line naming each arm, its workers and its run id,
  and each attempt line names its arm.

The spike 012 night over the frozen pick list, the cloud arms at once (canaries passed first):

```
reverseapoc drive --picks build/driver/spike012-picks.txt --hold --run spike012 \
  --arm claude-haiku-5-5=2 --arm claude-sonnet-5-5=2 \
  --arm gpt-6-luna=1 --allow-egress gpt-6-luna \
  --arm gemini-flash=1 --allow-egress gemini-flash \
  --arm deepseek-flash=2 --allow-egress deepseek-flash
```

`qwen-local` is not in it: it runs later, and only if `qwen-hosted` did well (see
[The local arm](#the-local-arm)). The drives spike 012 really ran, their stops and what each
arm measured are in [model-comparison.md](model-comparison.md).

Then compare the arms with `reverseapoc stats --run spike012-*`, which splits by arm (below),
and land the exact results once each, from the lowest API-equivalent cost, with
`reverseapoc drive --land-held spike012-*`.

### Stats by arm

`stats --run` splits the selected records by arm, keyed `backend/harness/model`, for example
`google/agy/gemini-3.8-flash-medium` or `anthropic/claude/claude-haiku-5-5`. Two arms that
share a model id but differ in backend or harness (Gemini through agy and through OpenRouter)
are two arms. Each arm holds the distinct functions attempted, matched (an attempt, or a
landing credited to that arm) and held exact, and its tokens and cost. The JSON field is
`by_arm`, and the text prints a "per arm" block. The model x size table (`by_model_size`,
"per arm and size") is keyed by arm too. v1 and v2 records name no backend or harness, so they
group under `anthropic/claude/<model>`. A MATCHED landing is matched for its own arm and for
every arm that held the function exact among the selected records, as the landing commit
credits them.

### The comparison table

`stats --run RUN...` also prints spike 012's comparison table (owner ruling 2026-11-10). It
spans every run the names select and both EXEs, with one row per arm (`backend/harness/model`).
Without `--run` there is none: the JSON field `comparison` is null and the text is unchanged.

- **JSON.** `comparison` holds `columns` (in order), and `arms`, which maps each arm key to its
  backends.toml arm name (`arm`), its `billing` and `cells`, one cell per column. An arm with no
  backends.toml entry has `arm` and `billing` null.
- **Columns.** The three size groups of the stratified pick list (`under 64 B`, `64 to 255 B`,
  `256 B and up`, driver.STRATA_NAMES, sizes from `config/<exe>/functions.csv`), then `total`.
  An `unknown` column comes before `total` only when a function has no functions.csv size.
- **Counts.** `attempted`: the distinct functions the arm's matching attempts cover. `hold_exact`:
  those with a HOLD_EXACT attempt. `matched`: those the arm matched (a MATCHED attempt, or a
  MATCHED landing credited to it, as in "Stats by arm"). `exact`: the union of the last two.
  `sessions`: the attempt records. `turns` and `tokens` (input, output, cache_read,
  cache_creation): their sums.
- **Wall time.** `wall_ms` sums the records' `duration_ms`. A record whose `duration_ms` is null
  (a session the wall clock killed) or absent (v1 and v2) adds its `seconds` instead, and
  `wall_estimated_sessions` counts those records. The text shows minutes.
- **API-equivalent.** `api_usd`: the tokens at the arm's list price, for every arm. A non-Claude
  arm's price is its backends.toml `prices`; a Claude arm's is streamjson's table, which
  backends.toml defers to. The Codex and agy prices are public API list prices marked "confirm
  at setup" in backends.toml. The recorded `cost_usd` is never read here.
- **Billing and real paid.** Billing is derived from `base_url`, and backends.toml has no
  billing field: no base URL is a CLI's own sign-in (the Claude Code login, Codex on ChatGPT
  Plus, agy on Google AI Plus), `subscription`; a loopback one is the local server, `free`; any
  other is paid per token with the arm's key, `metered`. `paid_usd` is 0.00 on a subscription
  or free arm and the API-equivalent on a metered one. The text says the zero case in words.
  An arm with no backends.toml entry or no price shows null for both figures and says why.
- **Per-try rates.** `per_try` counts the plain checks of the attempts' saved
  `build/driver/<run>/<exe>/<function>/attempt-<n>/checks.jsonl` by `reverseapoc causes`' rule
  (exit 2 a build failure, 1 a mismatch, 0 a match; sweeps and malformed lines apart), with
  each outcome's percent. Where build/driver holds no saved checks (as in CI), the count is 0,
  the percents are null and the text says "no saved checks".
- **Ratios.** `exact_per_api_usd`, `exact_per_wall_hour` and `exact_per_mtok`: exact functions
  per API-equivalent dollar, per wall hour and per million tokens, from the unrounded figures,
  shown to 2 decimals; null when the denominator is 0 or missing.

## The size-routed cascade

Quick 261112-fds (backlog 999.12a) routes each function by its size, cheapest arm first, in one
drive: `reverseapoc drive --cascade`. Spike 012 showed that under 64 B the cheap arms match what
the strong ones do, and that quota binds before dollars ([model-comparison.md](model-comparison.md),
"Routing conclusion"). Quick 261112-fdt (backlog 999.12b) adds the escalation hand-off: a
paused or capped arm passes the attempt to the row's next arm, and a usage limit mid-attempt
hands the same attempt on.

- **The table.** `config/driver/backends.toml` holds a top-level `[routing]` table beside the
  arms. Only `drive --cascade` reads it (`backends.load_routing`). Each key is a size range in
  `reverseapoc stats`' own bucket label form, `"[low, high)"`, with `inf` for no upper bound, so
  no new threshold is defined. A key may span consecutive stats buckets: `"[256, inf)"` is
  stats' `[256, 1024)` and `[1024, inf)` merged into one row. Each value is the ordered list of
  arms, and every arm must be an `[arms."..."]` entry. The committed rows are the owner's:

  | Key | Arms, in order |
  |---|---|
  | `"[0, 64)"` | `gpt-6.1-terra`, `claude-haiku-5-5`, `deepseek-flash` |
  | `"[64, 256)"` | `gpt-6.1-terra`, `claude-haiku-5-5`, `deepseek-flash` |
  | `"[256, inf)"` | `gpt-6.1-terra`, `deepseek-flash` |

  Owner, 2026-11-13 (afternoon): GLM-5.3 left the rows (no match in about 45 sessions, three
  quarters of the day's OpenRouter spend), Haiku moved second, DeepSeek last.
  Owner, 2026-11-13: Terra first (spend each Codex 5-hour window), DeepSeek second (2 of its first
  5 sessions held on the cascade nights, docs/model-comparison.md), then Haiku and GLM-5.3.
  Owner, 2026-11-12: GLM-5.3 and DeepSeek V4.1-Flash joined the rows to spend the remaining
  OpenRouter credit. In spike 012, GLM-5.3 held 4 of 20 for $4.27 (L), the best matches per
  dollar of the OpenRouter arms, and DeepSeek held 4 of 20 for $11.70 (L). Qwen (0 held) and
  Muse (the most per match) stay out. The first table above (Haiku, Terra, Gemini) was the
  owner's default before this change. Gemini Flash left the 64-255 B row the same night: its weekly agy
  quota was spent, and agy 1.5.7 streams an `edit_file` step the agy audit does not know yet.

  A key that is no stats span, an empty row, a row that is not a list of arm names, an arm the
  table does not hold, a bucket in two rows, a bucket in no row, or a missing `[routing]` table
  exits 2 when `--cascade` is parsed, naming the file and the key.
- **The ladder.** A pass has three attempts (D-07). Attempt n of pass p runs on rung
  (p - 1) * 3 + n of its row, counted from 1, and the row's last arm takes every attempt past
  the row's end. So a function under 64 B runs Haiku, then GLM-5.3, then Terra on pass 1, and
  Terra on every attempt from pass 2. A function of 256 B and up runs Terra, GLM-5.3, then
  DeepSeek, and DeepSeek on every later attempt.
- **Run ids.** Each arm's attempts run under `<run>-<arm>`, with that arm's model, harness,
  session environment, audit and co-author, as the `--arm` lanes do. The night's STARTED and
  ENDED records keep `<run>` and count every arm. Compare the arms with
  `reverseapoc stats --run '<run>-*'`.
- **Concurrency.** `--workers` is the number of passes in flight. Each arm runs at most its
  backends.toml `max_workers` sessions at once (Terra and Gemini 1, the Claude arms 10). The
  night keeps one drive lock, one audit under the gate lock and one commit queue.
- **Caps.** Each arm launches at most `--arm-cap NAME=N` sessions tonight, else its
  `max_sessions`, else only `--max-sessions` caps it. An `--arm-cap` above the arm's
  `max_sessions` is refused. A capped arm is skipped for the attempt (see "The skip"). A
  launch that ends in a usage limit counts against its arm's own cap too, though not against
  `--max-sessions`, so `--arm-cap gemini-flash=1` means one agy launch, whatever it ends in.
- **The skip.** An attempt runs on the first arm of its row that can launch now. It tries the
  row from the attempt's rung, then the later arms, then the row's start. An arm that is capped
  or paused is skipped for that attempt only, so the next attempt's rung is still the ladder's.
  With the row Haiku, Sonnet, Opus and Sonnet capped at 1, function F runs Haiku, Sonnet, Opus,
  and the next function runs Haiku, Opus, Opus. A busy arm, with all its `max_workers` slots
  taken, is not skipped: the function waits off the workers for that arm. The reason is quota.
  Haiku's weekly quota is tight, and Terra and Gemini run `max_workers` 1, so skipping a busy
  arm would push most Terra-rung attempts back onto Haiku. An arm whose backoff has run out
  but whose one probe another attempt holds counts as paused.
- **The hand-off.** A usage limit mid-attempt starts the arm's pause and writes the limit record
  under the arm's run id, and no worker sleeps. The same attempt number then goes to the row's
  next arm that can launch. The arm's backoff ends on the clock, and the first launch on it
  after that is the probe (D-07's 60, 120, 240 s, then 300 s polls). A transient abort still
  ends the pass; its next pass is routed afresh.
- **The waits.** When the routing reaches a busy arm, or no arm of the row can launch, the
  function leaves the workers and comes back at its attempt number once an arm of its row can
  run. This is the cascade form of a paused night's wait: waiting picks keep the drive open,
  and the other arms' work keeps the workers. When every arm of the row is capped, the pass
  ends for tonight with one line naming each arm's cap. The function is not offered again
  tonight, gets no difficult-list entry, and comes back on a later night.
- **The end.** Once every cascade arm has launched its cap, the night ENDS `arms capped`: the
  passes still running finish, nothing more is dispatched, and the normal end of run follows
  (ninja verify, `gate --all`, the attempt-log commit). The cap line above is for a row that is
  capped while another row still has an arm that can run.
- **The carried work.** The next arm's context pack holds the earlier attempts' notes, give-up
  lines and best C, through the same earlier-notes path every night uses (07.2-02). A held
  night keeps arms apart, and a cascade is never held.
- **The records.** Each attempt record names the arm it ran on (run `<run>-<arm>`,
  `model_requested`, `harness`, `backend`), a skipped or handed-off attempt too, so
  `stats --run '<run>-*'` splits a cascade by arm. The limit record names the paused arm's run.
  No record key was added.
- **A denied write stops the drive.** A cascade has one dispatch lane, so a hook-denied write
  stops the whole cascade drive (fail closed), unlike an `--arm` night, which stops only that
  arm.
- **Every per-arm gate holds.** Each cascade arm is checked as an `--arm` arm is: a Codex or agy
  arm needs its own canary PASS for the installed CLI, an arm that sends the pack off the
  machine needs its own `--allow-egress NAME` (an `--allow-egress` naming no cascade arm is
  refused), a hosted arm needs its key, and each session is audited by its own harness.
- **Refusals.** `--cascade` is refused with `--hold` (held comparisons keep using `--arm`),
  `--arm`, `--night-model`, `--fable-trial`, `--canary`, `--land-held` and
  `--session readability`; see "The refusals" above for `--arm-cap`.
- **The dry run.** `reverseapoc drive --dry-run --cascade` prints, after each pick, its bucket
  and the arm of each of its three attempts at its next pass, for example
  ` bucket [0, 64) attempts claude-haiku-5-5, gpt-6.1-terra, gpt-6.1-terra`. With `--json`,
  each pick document gains `cascade` {`bucket`, `pass`, `attempts`}. The dry run needs the
  same `--allow-egress` flags as the night, because the arm checks run first. The preview
  applies the caps (`--arm-cap`, else `max_sessions`): pick after pick, each attempt it shows
  counts one launch of its arm, an attempt whose rung is capped shows the arm the routing would
  take instead, for example `claude-haiku-5-5 (gemini-flash capped)`, and an attempt whose
  whole row is capped shows `every arm capped` and ends that pick's list. Pauses and busy arms
  are not previewed; a skip for either is printed at run time as it happens.
- **Console.** The night prints one `cascade:` line naming each row and each arm's cap, and each
  attempt line names its arm. A usage limit prints one routing line, the hand-off line or the
  wait line, beside the attempt's own outcome line (`arm waiting after N s`). The templates:
  - skip: `<label>: skipped <arm> (capped), <arm> (paused)`, the label naming the arm that runs;
  - hand-off: `<label>: usage limit; arm <arm> pauses and passes this attempt to <next arm>`;
  - wait: `<label>: usage limit; arm <arm> pauses for <seconds> s; the function goes back to
    the queue at attempt <n>`;
  - cap: `<label>: every arm of its row has launched its cap tonight (<arm>: <cap> sessions,
    ...); the function waits for a later night`.

The owner's run (Haiku 30, Terra 20, Gemini Flash 1), first as a dry run, then the night, after
Terra's and Gemini's canaries have passed:

```
reverseapoc drive --dry-run --cascade --workers 3 \
  --arm-cap claude-haiku-5-5=30 --arm-cap gpt-6.1-terra=20 --arm-cap gemini-flash=1 \
  --allow-egress gpt-6.1-terra --allow-egress gemini-flash
reverseapoc drive --cascade --workers 3 \
  --arm-cap claude-haiku-5-5=30 --arm-cap gpt-6.1-terra=20 --arm-cap gemini-flash=1 \
  --allow-egress gpt-6.1-terra --allow-egress gemini-flash
```

The caps add up to 51 sessions, under `--max-sessions` 60, so this night normally ends
`arms capped`. Every row holds Terra, so once Haiku and Gemini are capped and Terra hits a
usage limit, the night waits and probes Terra as a paused night does (60, 120, 240 s, then
300 s polls). Each probe that ends in a limit uses one of Terra's 20, so the night still ends
`arms capped` once Terra is capped too. When Terra's week is used up, that takes at most its
remaining launches, under two hours of polls. Each is a Codex launch that sends the context
pack (`--allow-egress`) and writes one limit record.

### The evidence for each default row

Every figure below is spike 012's, from [model-comparison.md](model-comparison.md) and the
[spike README](../.planning/spikes/012-model-routing/README.md), with their marks: (L) a
list-price estimate, (S) an owner screenshot reading, (R) a recomputation from the `stats` token
counts. Spike 012 ran one attempt per arm over 20 picks, so a gap of one function is noise.

| Row | Evidence |
|---|---|
| `[0, 64)`: Haiku, Terra | Haiku held 3 of 7 at $0.17 (L), 15.8% match per check; Opus held the same 3 at $3.23 (L). Terra held 3 of 7 at $0.47 (R), with 27.3% match per check and 9.72 exact per wall hour. Haiku and Terra held the same three functions (`tacp func_0009D110`, `tacp func_000A66A0`, `ufo2p func_00038510`); Sonnet alone held a fourth, `ufo2p func_00038550`. So Terra's rung adds a second vendor at the owner's choice, not a measured extra match. |
| `[64, 256)`: Haiku, Terra, Gemini Flash | Haiku held 2 of 7 at $0.31 (L); one of them, the 176 B `ufo2p func_0005DB80`, failed the gate. Terra held 1, the 208 B `tacp func_00022140` that Haiku also held, at $0.67 (R). Gemini 3.8 Flash ran no pick in this bucket: its one session, under 64 B, held nothing (1 of 3 checks matched) and took about 22% of its weekly group (S), which is why the owner caps it at 1. GLM-5.3 alone held the 64 B `tacp func_00039E40` and is not in the row. |
| `[256, inf)`: Terra | No arm that ran this bucket held anything (Haiku 0 of 6, 32 checks, all mismatches). The Codex arms, Terra among them, did not run it (quota). So Terra first is the owner's choice, with no spike 012 measurement in this bucket. |

The caps' context: the medium-picks Codex run took the 5-hour window from about 53% to 100%
(S), about 0.7% of the week per session (R). The calibration of 57 Opus sessions = 6% of the
weekly bar (S) is an Opus figure, not Haiku's.

ROADMAP 999.12's last follow-up recalibrates these rows after a few real nights.

## Quota per session

Approximate figures for sizing a run to a budget: sessions = target / per session. Read on the
cascade nights of 2026-11-12 and 2026-11-13 from the owner's meters (S), the OpenRouter credits
API (A) and `stats --run` (T), and re-read for the Codex arms and the Claude dollars per point
on 2026-11-23. They shift with function size and session length, and a reading of
a few sessions carries about one point of meter error. `reverseapoc meters` ("Reading the
meters" below) now reads the meters directly; re-measure this table from its readings.

| Arm (plan) | Tokens per session, average (T) | One session moves | Rough sizing |
|---|---|---|---|
| Haiku 5.5 (Claude Ultra) | about 1.07M cache read, 24k output, 80k cache creation | at most 0.01% of the weekly bar (S, 2026-11-14: about 160 sessions, 6% to 7%; 0.03% read earlier from 30 sessions) | 3% of the week: about 300 sessions |
| Opus 5.5 (Claude Ultra) | - | about 0.08% of the weekly bar (S and T, run 20261204-fable-opus: $0.88 a session at about $11.1 a point, 28 points for $311.93 of Fable and Opus together, orchestrator included; the earlier 0.04 of 2026-11-15 under-counted by about half) | 3% of the week: about 37 sessions |
| Fable 5.1 (Claude Ultra) | - | about 0.33% of the weekly bar (S and T, the same run: $3.65 a session), and about 0.7% of the plan's separate Weekly Fable bar (0% to 35% before the 2026-12-04 reset and 0% to 13% after, $248.47, about $5.2 a point) | 3% of the week: about 9 sessions; the Fable bar alone: about 140 sessions a week |
| Opus 5.6 (Claude Ultra, holiday half-count to 2027-01-03) | - | about 0.054% of the weekly bar (T, run 20261231-spend: $1.40 a session at $25.8 a point, 48 points for $1,236; 45-minute sessions) | 3% of the week: about 55 sessions |
| Fable 5.2 (Claude Ultra, holiday half-count to 2027-01-03) | - | about 0.11% of the weekly bar and 0.33% of the Weekly Fable bar (S and T, the same run: 201 sessions moved it 34% to 100%, $9.35 a point) | the Fable bar alone: about 300 sessions a week |
| Sonnet 5.5 (Claude Ultra) | - | about 0.02% of the weekly bar (S, the same reading) | 3% of the week: about 150 sessions |
| Codex arms: GPT-6.1 Terra and Sol, GPT-6 Luna and Astra (ChatGPT Plus) | Terra: about 0.94M input, 0.9M cache read, 3k output | Terra (quota.toml since 2026-12-04): about 3.3% of the 5-hour window and 0.5% of the week, alone at 256 B and up (S and T, runs 20261201-terra-256 to 20261202-terra-nm256: 0.44 to 0.58% of the week and 2.8 to 3.7% of the window a session, each reading against its own week). Luna, Sol and Astra: about 3.6% of the window and 0.67% of the week, mixed-arm and not isolated (S and T, 2026-11-20 to 2026-11-23: the week moved 78 points over 117 sessions of the four arms together; one window held about 28 sessions of run 20261123-codex at 8 workers). Terra alone under 256 B, earlier: 1.35% of the window (74 sessions, 2026-11-13) and 0.25% of the week (123 sessions, 2026-11-16/17); past the week, about 2.3 Codex credits (Terra, S and T, 2026-11-14 to 2026-11-16: 2,120 credits over 910 sessions) | Terra: one 5-hour window about 30 sessions, the week about 200; Luna, Sol, Astra: about 27 and 149; 500 Terra credits: about 217 |
| Gemini 3.8 Flash (Google AI Plus) | about 175k input, 2.8M cache read, 28k output | about 15% of the agy week (S, one session; a canary about 6.6%) | the week: about 6 sessions |
| DeepSeek V4.1-Flash (OpenRouter) | about 76k input, 620k cache read, 28k output | about $0.30 (A) | $10: about 33 sessions |
| GLM-5.3 (OpenRouter) | about 215k input, 1.8M cache read, 77k output | about $0.60 (A) | left the rows on 2026-11-13: no match in about 45 sessions |
| Haiku 5.5 (Copilot Pro) | - | about 2.2 AI credits (the records' `credits`, 2026-11-14: 273.6 over 123 sessions, within 10% of the account meter) | 1,500 credits a month: about 680 sessions |

The Claude rows' per-session figures were not re-read on 2026-11-23: run 20261121-mix ran Fable
and Opus together with the orchestrator, so it isolates neither. They need a single-arm run with
no agents, read before and after.

Fable 5.1 draws on two Claude bars: the weekly bar (`<p>%week`, 0.33 a session) and the plan's
separate Weekly Fable bar (`<p>%fableweek`, 0.7 a session; quota.toml's `fable_week_percent`,
since 2026-12-08). Give `drive --arm-budget` once per bar, for example
`--arm-budget claude-fable-5-1=24%week --arm-budget claude-fable-5-1=40%fableweek`: the arm's cap
is the fewer sessions (72 and 57, so 57), and the night's cost_usd meter holds the tighter budget.
It reads `%week` at $9.6 a point, so a `%fableweek` budget is held converted at the plan's
`usd_per_fable_week_point` ($5.2 a point): 40%fableweek is $208 of cost_usd, 21.6666%week. The
arm stops at whichever bar is spent first. One budget per unit; the same unit twice is refused.

Past the Codex limits, Codex keeps running on the account's credits (about 2.3 credits per
Terra session, chatgpt.com/settings/usage; [model-comparison.md](model-comparison.md#plan-credits-per-session-codex-and-copilot-2026-11-14-to-2026-11-16)),
and a full reset restores both the week and the window.
`stats` prices an OpenRouter arm at list price, which came in below the credits API's real spend
on these nights; size OpenRouter budgets from (A).

During a drive both Claude bars can also be read from the newest sessions' transcripts
(`rate_limit_info.unifiedWindows`): `seven_day` is the weekly bar, and a Fable session also carries
`seven_day_overage_included`, the Weekly Fable bar. Read them apart (learnings, 2026-12-31).

### Reading the meters

`reverseapoc meters` (text, or `--json`; `--source NAME` repeatable) reads each meter from the
tool itself, so this table can be re-measured without screenshots. Each reading names its
source, meter, used, limit or remaining, unit, window, `resets_at` when known, `read_at` (this
read, UTC), `as_of` (when the source took the figure), `stale` and how it was read; a source
that cannot be read gives a reading with an `error` instead. A drive sized to a budget calls
`meters.budget_meter`. Sources as found on 2026-11-13:

| Source | Read from | Notes |
|---|---|---|
| OpenRouter | `GET https://openrouter.ai/api/v1/credits` with `OPENROUTER_API_KEY` | total credits and usage in USD; without the key in the process environment the reading is unavailable. The key is never printed. |
| Codex (ChatGPT Plus) | the last `token_count` event with `rate_limits` in the newest `~/.codex/sessions/**/rollout-*.jsonl` | the 5-hour (primary) and weekly (secondary) `used_percent` with their resets, and the credits balance. Only non-ephemeral sessions write rollouts: a drive's `codex exec --ephemeral` writes none and its `--json` stream carries no rate limits, so the figure dates from the owner's last interactive Codex session (`as_of`). |
| GitHub Copilot (Pro) | `~/.copilot/session-state/*/events.jsonl`, each session's last `accountingSnapshot.totalNanoAiu` | the AI credits spent this UTC month by Copilot CLI sessions on this machine, taking 1e9 nano AIU as one credit (this reader not yet checked against the account page; a drive session runs under its own COPILOT_HOME and is not in it, but its record's `credits` from the same `totalNanoAiu` came within 10% of the account meter on 2026-11-14). The month's balance (1,500 on Pro, reset on the 1st) is not stored locally, so there is no limit or remaining. |
| agy (Google AI Plus) | `agy -p /usage` under an agy arm's session env (as the driver's quota step runs it), parsed by `driver.agy_quota` | spike 012 found it prints nothing machine-readable, so the reading is normally unavailable; agy's logs (`~/.gemini/antigravity-cli/`) only note `doRefreshQuota` with no figures. |
| Claude Code (Ultra) | `~/.claude.json` `cachedUsageUtilization.limits` | the usage panel's cache: the weekly bar (`weekly_all`) and each scoped bar (`weekly_scoped Fable`) in percent, with `fetchedAtMs` as `as_of`. It refreshes only when the CLI fetches the panel; no Anthropic endpoint is called. |

A window whose `resets_at` is before the read is marked `reset since` in the text report: its
figure predates the reset. A Claude Code bar in that state is withheld instead (owner ruling,
2026-11-23): the cache refreshes only when the usage panel fetches, and on 2026-11-21 it still
read last week's 53% while the panel read 6%. Such a bar has `used` and `remaining` null and
`stale` true, and the text reads `stale (read <as_of>, reset <resets_at>)`; opening the usage
panel refreshes it. Budget sizing does not read these bars, so nothing changes there:
`refuse_budgets` sizes from quota.toml's `week_percent`, and the mid-night `budget_meter` sums the
arm's recorded `cost_usd` over `usd_per_week_point`.

### Budget-sized drives

`--arm-budget NAME=BUDGET` (repeatable, with `--arm`, `--night-model` or `--cascade`) does the
division above for you. BUDGET is `<p>%week`, `<p>%5h`, `$<usd>` or `<n>credits`; quote a `$`
in the shell. The figures this table gives live in
[config/driver/quota.toml](../config/driver/quota.toml): the plans by name, each arm's quota per
session with its source and date, and its measured matches per session. Re-measure them there.

- The arm's cap tonight is floor(budget / per session), at most its backends.toml max_sessions.
  The line says which bound won. A plan's `credit_usd` converts `$` and `credits` budgets.
- Refused (exit 2, before any command): an arm with no quota.toml entry, a unit its entry has no
  figure for, a budget below one session, an arm of no lane of the run, and a budget beside
  the same arm's `--arm-cap`.
- `--dry-run` prints, per arm, budget, quota per session (source, date), sessions and expected
  matches, and says when the budgets add up to more than `--max-sessions`.
- Mid-night, the driver asks a meter seam (`Deps.meter`) about each budgeted arm before each
  launch. Once the meter has moved by the budget since the night's first reading (a drop
  counts as a window that reset), that arm stops launching and the others go on. A reading in
  another unit than the budget's is named once on the console and changes nothing.
- The seam is `meters.budget_meter`. Each quota.toml plan names its `meter`:
  - `openrouter`: the credits API, the whole account's usage in `$`;
  - `credits`: the arm's records' Copilot credits;
  - `cost_usd`: the arm's records' API-equivalent cost at `usd_per_week_point`, $9.6 a point
    of the Claude week since 2026-11-23 ($17.73 from 2026-11-16). Run 20261121-mix moved the
    weekly bar 6% to 35%, 29 points, for $277.46 recorded; the orchestrator's own use fell in
    the same window, so the true figure is higher and $9.6 is a lower bound: the meter stops a
    budget early, never late.

  A plan with `no_meter` instead (Codex runs `--ephemeral`, agy) is held by its session cap
  alone, and the budget line says so. On a resumed `--hold --run`, each budget is sized less
  what that arm's records under the run already spent, and the line names it: 'X spent earlier
  by N sessions of run R, Y left'.

```
reverseapoc drive --dry-run --arm claude-haiku-5-5=8 --arm-budget claude-haiku-5-5=5%week \
  --arm deepseek-flash=1 --arm-budget 'deepseek-flash=$10' --allow-egress deepseek-flash \
  --max-sessions 200
```

The project skill `drive-budget` turns a plain request ("5% of my Claude plan via Haiku and $10
of OpenRouter") into this command, shows the dry run and asks before it launches anything.

### The check budget

**2026-11-18, from `reverseapoc stats --run '*'`** (the "checks to an exact match" block: every
matching session in `progress/attempts.jsonl`, hold runs included, by `check.runs`). Of 4,043
sessions, 188 ended exact (MATCHED or HOLD_EXACT): 59.0% on the first check, 84.0% by check 3,
p95 at check 7 and the latest at check 13. Per bucket, the latest exact came at check 10 under
64 B (110 exact, p95 4), 11 at 64-255 B (69, p95 9) and 13 at 256-1023 B (9, p95 13); nothing
of 1 KB or more matched (143 sessions). The 79 sessions that used 11-15 checks gave 2 exact
for 2.5% of all tokens, and the 147 that used 16-25 gave none for 5.1% (101 of them under
64 B, 26% of that bucket's tokens; 134 of the 147 were Opus 5.5). So the data supports
`attempt.CHECK_BUDGET = 15`, which keeps every exact match seen so far with two checks to
spare and stops the 16-25 tail; if tokens spread evenly over a session's checks, that saves
about 2% of all tokens (5.1% at most). No per-bucket caps: the buckets' latest exact checks
(10, 11, 13) sit within three of each other, and 9 exact sessions at 256 B and up are too few
to set that bucket apart. The budget stays 25 until the owner rules on D-07, because 25 is also
in `session.MAX_CHECK_RUNS`, in both matching and readability skills and in their tests, which
change together. Re-measure with the same command before the ruling.

**Owner ruling (2026-11-18): the budget is 15.** `attempt.CHECK_BUDGET` and `session.MAX_CHECK_RUNS` are 15, and both skills say so. The change set is the one listed above.

**Re-measured 2026-11-20** with the same command, over the committed log (4,335 matching
sessions, 192 exact): 58.9% on the first check, 84.4% by check 3, p95 at check 7, latest at
check 13. Per bucket the latest exact is still check 10 under 64 B (112 exact, p95 4), 11 at
64-255 B (69, p95 9) and 13 at 256-1023 B (11, p95 13); 1 KB and up has none in 143. So 15
still keeps every exact match seen. The sessions since the ruling ran under 15, so they cannot
show an exact match past it; the 147 sessions with 16 or more checks are all from before.

**Exit reasons and stages reached** (the same command's next block, read from each attempt
record: `check.runs`, `check.best_percent`, `outcome`, `abort_reason`, `giveup.category`).
Of the 4,335 sessions, 4,065 ran a check, 3,843 compiled one, 1,779 reached 80%, 657 reached
95% and 192 were exact. How they ended:

| Exit | Sessions | Share |
|---|---:|---:|
| partial, under 15 checks (the session ended on its own) | 3,281 | 75.7% |
| gave up (giveup.json; 304 of them `flags`) | 475 | 11.0% |
| abort (112 timeout, 86 lint, 42 guardrail, 10 tool) | 250 | 5.8% |
| exact | 192 | 4.4% |
| partial, at 15 or more checks (the budget, or 16-25 before the ruling) | 137 | 3.2% |

So the check budget ends few sessions: unlike Reveree's agents (half of their failures ran out
of budget), ours mostly stop on their own. Lowering it further would save little. Where the
sessions fall away, per bucket (compiled, then 80%+, 95%+, exact):
64-255 B 1,787, 1,070, 320, 69; 256-1023 B 1,222, 386, 155, 11; 1 KB and up 127, 12, 0, 0.
Of the 1,222 sessions at 256-1023 B that compiled, 836 never reached 80%, and 144 reached 95%
without an exact match.

## Near-miss lane

The partial rows of `config/<exe>/status.csv` hold far more bytes than the matched ones, and
many are close. The near-miss lane queues only those rows, so a night can spend some of its
sessions where the byte percent moves most per session.

- `--near-miss [MIN_PERCENT]` (bare: 80) sets the lane's minimum best_percent.
  `--near-miss-arm NAME=WORKERS` (repeatable) runs the lane on arm NAME beside the `--arm` or
  `--night-model` lanes, in the same drive: one lock, one audit, one commit queue. Its run id
  is `<run>-NAME` when the night has more than one lane. With no `--arm` or `--night-model`,
  the night runs only the near-miss lane. A `--near-miss-arm` without `--near-miss` uses 80.
  Several near-miss arms share the lane's one queue, so each row runs on one of them.
- Order: bytes left, `size * (100 - best_percent) / 100`, smallest first (the cheapest
  finish). Ties go to the larger row, then the lower start.
- Guards, as in the tier queue: never a matched row, a row already in flight, a row whose unit
  another session holds, or a row on the signed asm list (verdict `asm`, or held). The other
  lanes skip every row the near-miss lane queues, so no row is offered by two lanes.
- No callee-first wait. The coordinator ruled on 2026-11-13, with the owner's delegation, that a
  near-miss row already passed its callee gate once. Each row runs one pass per drive: a
  capped pass leaves the lane until the drive ends. A drive that is stopped and started again
  offers those rows again.
- Each near-miss arm passes the same per-arm checks as an `--arm` arm: the backends.toml
  entry, max_workers, `--allow-egress`, its canary PASS, and `--arm-budget`. An arm runs one
  lane only, so the same arm cannot also be an `--arm`.
- Refused with `--cascade`, `--fable-trial`, `--picks`, `--stratify`, `--canary`,
  `--land-held` and `--session readability`. A night with `--near-miss` must also name a
  `--near-miss-arm`. A dry run lists the lane without one.
- The pack: a near-miss row's pack already carries its best earlier C ("Earlier best C", read
  from `build/driver/<run>/.../best/<unit>.c`). The committed records hold only
  `check.best_percent` and the give-up's first-difference text; they hold no C and no objdiff
  diff. `build/` is never committed, so the best attempt's C may be missing from the machine
  running the night. The section then says so plainly and names that attempt (`<run> attempt
  <n>, <p>%`). With no earlier C at all, it says the attempt starts from the unit file. If a
  weaker attempt's C is there, it says that this C is not the best one, then shows it.
- `--dry-run` lists the other lanes' picks, then a `near-miss lane:` line (rows, minimum,
  arms), then the lane's first `--max-sessions` rows, each line ending
  `near-miss best <p>% bytes left <b> pass <n>`. The JSON document adds `near_miss`
  {min_percent, rows, arms} and a `near_miss` {best_percent, bytes_left, pass} on each of the
  lane's picks.

```
reverseapoc drive --dry-run --near-miss 90
reverseapoc drive --arm claude-haiku-5-5=6 --arm gpt-6.1-terra=3 --allow-egress gpt-6.1-terra \
  --near-miss 90 --near-miss-arm copilot-haiku-5-5=2 --allow-egress copilot-haiku-5-5 \
  --arm-budget copilot-haiku-5-5=100credits
```
