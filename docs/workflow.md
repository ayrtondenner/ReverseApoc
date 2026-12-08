# Workflow

Work runs at three levels:

1. **Milestone**: a set of gated phases, tracked by GSD in `.planning/`.
2. **Phase**: GSD's discuss, plan, execute, verify loop, with superpowers skills inside it.
3. **Function**: the per-function matching loop, from Phase 5 on.

The rule that ties them together: deterministic checks decide what is done. An agent never judges its own result. Every documented failure in the research (false match claims, rewritten hashes, permuter overfitting) came from letting the agent judge itself ([report](research/2026-10-19-kickoff-research-report.md)), and in the Fallout: New Vegas decomp a $20 Claude plan audited a stalled Codex run and found about 3 KB proven of 11.54 MB ([FNV research](research/2026-11-09-fnv-decomp.md#what-the-video-adds-frames-and-transcript)).

## The per-function loop

Starts in Phase 5 (by hand) and becomes unattended in Phase 6.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 260}}}%%
flowchart TD
    A["Step 1: preflight<br/>Docker, CLI checked<br/>clean git tree<br/>asm regenerated"] -->|a check fails| R["REFUSED<br/>nothing starts"]
    A -->|all checks pass| B["Step 2: pick a function<br/>easiest first<br/>Ghidra draft as hint"]
    B --> C["Step 3: context pack<br/>target asm<br/>neighbours and draft<br/>compiler rules"]
    C --> D
    subgraph S["Step 4: one Claude Code session, guardrails on"]
        D["Edit the C<br/>of its one unit file"] --> E["Step 5: attempt check<br/>up to 15 per attempt"]
        E --> F["Watcom C 10.6<br/>compile in container"]
        F --> G["objdiff score<br/>relocation check<br/>splice into EXE copy<br/>whole-EXE SHA-1"]
        G -->|not identical yet| D
    end
    G -->|session ends| H["Step 6: driver check<br/>file audit, C89 lint<br/>full gate"]
    H -->|byte-identical| M["MATCHED<br/>one commit with<br/>explicit paths"]
    H -->|not identical| P["PARTIAL<br/>best C kept as notes<br/>unit reset"]
    H -->|write outside the claim| X["Guardrail stop<br/>strays restored<br/>night ends<br/>nothing committed"]
    P -->|under 3 attempts| C
    P -->|3 attempts| L["Difficult list<br/>retried next pass"]
    classDef matched fill:#008300,stroke:#005a00,color:#ffffff
    classDef partial fill:#eda100,stroke:#a86f00,color:#0b0b0b
    classDef stop fill:#52514e,stroke:#2b2a28,color:#ffffff
    class M matched
    class P,L partial
    class R,X stop
```

The flowchart is one `reverseapoc drive` attempt as Phase 6 runs it (the same one as the README's "How an agent session matches a function"); [Running the driver](#running-the-driver) has the details.

1. **Select.** A scorer picks the next function. Start with easiest-first (KKND's `score_functions.py`); switch to similarity-first once enough functions are matched, because Lewis found that ordering by similarity to matched functions beat ordering by difficulty in the long tail. Twin functions between UFO2P (`ufo24`) and TACP (`tac4`), and Watcom runtime functions found by library matching, are the cheapest wins.
2. **Attempt.** One fresh headless session per function (`claude -p "/goal ..."`), given the target asm, callers and callees, shared headers, a Ghidra draft and notes from earlier attempts.
3. **Compile.** The original `wcc386` under wibo in Docker, with the file's flags from the per-file flags table.
4. **Compare.** objdiff on the OMF-to-ELF converted object against the target object cut from the LE. Then the relocation check: every `call rel32` must hit the same function and every absolute fixup must resolve to the original target. objdiff compares at most one relocation per instruction, so a separate check covers the rest. "A scratch match alone is never enough" (KKND).
5. **Splice and verify.** Splice the matched bytes in place into a copy of the original EXE and check the whole-EXE SHA-1 against the manifest. This is the definition of done.
6. **Commit.** One matched function per commit. Record anything learned in [learnings.md](learnings.md) and, if it is a reusable rule, in [matching.md](matching.md).

### Attempt cap and re-queue

- **3-5 attempts per function per pass.** In Macabeus's Mizuchi benchmark nearly half of the AI matches came on the first attempt, and after attempt 3 the conditional chance of a match fell to about a quarter ([Macabeus, 2026-03-10](https://gambiconf.substack.com/p/can-llms-really-do-matching-decompilation)).
- A function that hits the cap goes to a difficult list and is re-queued in a later pass, once more of its neighbours, structs and callees are matched.
- Partial results are kept as notes, not committed as matches.

### The driver owns verification

- The driver re-runs the compile, compare and SHA-1 check itself before committing. It never trusts the transcript. Only the container gate's exit 0 is a match (D-24).
- `/goal`'s evaluator "does not call tools" ([docs](https://code.claude.com/docs/en/goal)), so its verdict is a hint, not a check.
- The driver backs off when it hits usage limits (60, 120, 240 s, then every 300 s) and caps the night. Unattended Opus can exhaust a Max 20x plan in days ([Lewis, 2026-02-16](https://blog.chrislewis.au/the-long-tail-of-llm-assisted-decompilation/)).
- Phase 6 caps each function at 3 sessions per pass (D-07). A capped function goes to `build/driver/difficult.json` and comes back once a callee is matched or the easy pool is empty.
- A function whose context pack is over its 24,576-byte cap is left for the night before any session. The verdict is kept in `build/driver/over-cap.json` per row and arm, with a digest of what the pack is built from (owner ruling 2026-11-24). Later nights skip that row on that arm without building its pack and print one "skipped N picks known over the pack cap" line. Any change to those inputs brings the row back for one more pack check. On a cascade night an attempt whose arm has such a verdict passes to the row's next arm, as a capped arm's does (one "skipped <arm> (over cap)" line), and a row with a verdict on every arm is left for the night. The file is a cache: a damaged one prints one warning line and the night starts with no verdicts (owner rulings 2026-11-24).
- **Nigel was rejected (D-05).** It has no licence (GitHub reports none), needs Go, which is not on the host, logs no turns or tokens, and detects usage limits by one phrase. The driver is our own stdlib Python instead: `tools/reverseapoc/driver.py` and the `reverseapoc drive` verb, built test-first.
- **decomp.wtf is not used in Phase 6 (D-03).** Spike 006 ([README](../.planning/spikes/006-decompwtf-fork-stub/README.md)) found that unpatched v0.10.6 fork mode does not accept our stub convention (verdict INVALIDATED: no build in WSL2, and its stub regex and linker-name lookup refuse our `INCLUDE_ASM(func_X);` units). Phase 6 runs on its own agent layer: the driver, the hooks, the `watcom-decomp` skill, the context pack and the attempt wrapper. Phase 7 does not re-evaluate decomp.wtf: spike 006 stands (owner ruling D-06, 2026-10-26). Parallel sessions run in one `reverseapoc drive` process in the main checkout, each on a private per-attempt view under `build/driver/.../view/`, with whole-unit claims and one gate lock (D-24); no second clone.

### Running the driver

`reverseapoc drive` runs on the Windows host, in the main checkout (D-34). It starts one fresh `claude -p` session per attempt and runs every gate in the container.

**What changed in Phase 7.** The Phase 6 facts below still hold unless this list says otherwise:

- **One drive per checkout (D-06).** Every `drive` (night, dry run or canary) holds `build/driver/drive.lock`, an OS lock the kernel frees when the process dies, from before its preflight to its end. A second `drive` in the same checkout refuses to run.
- **Workers on private views (D-06, D-24).** `--workers N` sessions run at once (default 3). Each session edits a private copy of its unit in a per-attempt view, `build/driver/<run>/<exe>/<func>/attempt-<n>/view/`: HEAD's `src/`, `include/` and `config/`, taken with `git archive` at launch. It never edits `src/` itself, so sessions cannot see each other's half-edited C.
- **Whole-unit claims and stale-claim recovery (D-06).** Each attempt claims its whole unit with one atomic file, `build/driver/claims/<exe>__<unit>.json`, and frees it after its landing decision. A pick whose unit another pass holds waits and is handed out later. Since `drive.lock` is held, any claim left by another run is stale: the night moves it to `build/driver/<run>/stale-claims/` and names it in the STARTED record.
- **One landing at a time.** One gate lock serialises every shared write: the copy of a view unit into `src/`, the lint, the gate, the match commit or the reset, `gate --partial` and every record append. A gate therefore sees `src/` equal to HEAD except for the one unit it lands.
- **The shared usage-limit pause (D-07).** A session that ends on a usage limit pauses every worker: one backoff (60, 120, 240 s, then every 300 s), then exactly one probe launch. A probe that is not limited clears the pause for all workers. On a night of several arms (`--arm`) each arm has its own pause instead ([model routing](model-routing.md#several-arms-in-one-drive)). Each wait is a `limit` record. A 429 that Claude Code retried and recovered from is not a usage limit: when the session then ends cleanly or on its turn or budget cap, it is counted and gated like any other (spike012, where OpenRouter's short rate limits had set aside sessions with an exit-0 check).
- **The caps are flags (D-07, D-25).** The defaults are `--workers 3`, `--max-sessions 60`, `--target-matched` 0 (= off), `--max-budget-usd 5`, `--fable-budget-usd 12.50`, `--max-turns 40` and `--session-minutes 30` (table below). Every launched session counts toward `--max-sessions`.
- **The tier queue (D-04, D-08, D-22, D-23).** Once `config/mechanics.toml` has a signed tier whose digest still matches, the night takes its picks from the tier queue instead of the Phase 6 easiest-first pools. The order is the signed tiers in turn; within a tier, its members, callees first, then its hubs. An `asm` row is never queued. A held row (verdict `unclear` with data-in-code evidence on the signed asm list) is never queued and never waited for; the dry run and `mechanics status` count it as `held`, and it stays held until the owner rules it `asm` or `c` (owner ruling 2026-10-31, 07-44). A function capped in a pass (3 sessions) goes back for its next pass the same night, with more matched callees in its pack. Passes are unlimited: only the night cap bounds a run. The queue reads the pass count from the committed `progress/attempts.jsonl`, never from `difficult.json`.
- **Similarity order.** `drive --order similarity` ranks each tier group's pass by its best look-alike ratio (contextpack.lookalikes, floor 0.6) against the matched rows of both EXEs, then level and rank.
- **Twins first (owner approval 2026-11-28).** Within each tier group's pass, a row with more unmatched twins goes first: rows of either EXE with its relocation-masked body (`reverseapoc twins`' matcher), none of them matched yet. One match there lets `reverseapoc twins` land the others with no session. Once any row of a body is matched, at drive start or during the night, its rows lose the preference. Pass order (D-08) still comes first, and similarity (when on), level and rank follow. Normal nights and their dry runs have it on. A `--picks` night (a `--hold` run's too), a Fable trial and a `--stratify` list keep the order they had without it.
- **The hand-off board.** config/handoff.csv lists functions retired from every agent queue (header exe,address,reason,retired_on,return_rule). The owner adds a row; the row's return_rule says when it comes back, which the owner does by deleting the row. A return_rule containing commas must be quoted.
- **Reserved benchmark sets (owner ruling 2026-11-25).** config/benchmarks/reserved.txt names frozen benchmark files (one name per line, relative to config/benchmarks/, such as `held-v2.txt`) whose rows no night queues: the tier queue, the Phase 6 pools and the near-miss lane all leave them out, as they leave out board rows. Only a `--hold` night whose `--picks` file is that reserved file (`--hold --picks config/benchmarks/held-v2.txt`) queues the set, all of it; any other `--picks` file that overlaps a set drops its reserved rows, and a `--picks` night over a reserved file without `--hold` is refused, since it would land matches. Dry runs, `--stratify` and `--write-picks` read the filtered queues, so they never list reserved rows. A missing file or a name that is not a plain file name refuses the drive. When a night leaves reserved rows out, its dry run prints `reserved rows left out: N (held-v2.txt)`. To release a set, delete its line in a commit.
- **The long-tail threshold (owner ruling 2026-11-19).** `uv run reverseapoc handoff --dry-run` lists the functions to retire and the board rows to return; `--write` applies both (the owner sees the dry-run list before the first write). A function retires when it has had at least 24 matching attempts and the best percent of its last 9 (three passes) is no higher than the best of every attempt before them. The count is every `attempt` record in progress/attempts.jsonl whose session is matching (a record without `session` is matching), hold runs included, in record order, with progress/errata.toml applied as `stats` applies it; a check without a percent counts as none. A matched row, a row already on the board, a function with an owner hint, or one whose failure class got tooling after its last attempt is never retired. The new row's reason is `long tail: <N> attempts, best <p>%, mostly <category>` (the give-up category most of its attempts name, ties in GIVEUP_CATEGORIES order, `other` when none names one), retired_on the day of the run, return_rule `hint or tooling:<category>`. Such a row returns when the owner writes a hint for its address in config/hints/<exe>.toml, or when config/handoff-tooling.toml lists tooling for its category that landed after retired_on. Rows with any other reason (a suspected bad split, a row the owner added) are never returned or changed by the verb. A write keeps the header and sorts the board by EXE (ufo2p, tacp) and address.
- **Opus, then Fable (D-09).** See "Model escalation" below. Before the first night that can reach a pass 3, the owner runs the Fable canary.

```
uv run reverseapoc drive [--workers N] [--max-sessions N] [--target-matched N] [--max-budget-usd USD] [--fable-budget-usd USD] [--max-turns N] [--session-minutes N] [--session matching|readability] [--fable-trial] [--dry-run | --canary [--model MODEL]] [--run ID] [--json]
```

| Flag | Default | Meaning |
|---|---|---|
| `--workers N` | 3 | sessions at once, one unit each (D-06, D-07) |
| `--max-sessions N` | 60 | sessions all workers launch before the night ends (D-07). Every launched session counts toward this cap, an aborted (transient) one included; a usage-limit relaunch keeps its slot |
| `--target-matched N` | 0 (off) | matches before the night ends |
| `--max-budget-usd USD` | 5 | per-session budget of an Opus session (`claude-opus-5-5`, passes 1 and 2 of a function, D-07) |
| `--fable-budget-usd USD` | 12.5 | per-session budget of a Fable session (`claude-fable-5-1`, pass 3 and later, D-09, D-25) |
| `--max-turns N` | 40 | turns per session (D-07) |
| `--session-minutes N` | 30 | each session's wall clock in minutes (D-07) |
| `--session KIND` | `matching` | the night's session kind (D-17, D-18): `readability` runs the readability nights below |
| `--fable-trial` | off | owner opt-in: every matching session runs on `claude-fable-5-1` with `--fable-budget-usd`, queued from partial `status.csv` rows only (see "Fable trial" below). Refused with `--canary` and with `--session readability` (exit 2) |
| `--dry-run` | off | print the 10 pilot picks and build their packs; no claude, no gate. With `--session readability`: the queued units and their readlint violation counts |
| `--canary` | off | owner only: one real session that proves the guardrails deny (PASS/FAIL) |
| `--model MODEL` | `claude-opus-5-5` | with `--canary` only: the model the canary asks for and its init check expects; `--model claude-fable-5-1` is the owner's Fable canary (D-25). The canary's init line and its JSON (`init_model`) name the model string the init event reported |
| `--run ID` | the UTC start time | the run directory `build/driver/<ID>/` |
| `--json` | off | print exactly one JSON document on stdout |

A Phase 7 night is `uv run reverseapoc drive`, with the defaults. The Phase 6 pilot was `uv run reverseapoc drive --max-sessions 40 --target-matched 10` (D-37, D-48).

**Model escalation (D-09).** A function's pass comes from the committed `progress/attempts.jsonl`. Passes 1 and 2 run on `claude-opus-5-5` with `--max-budget-usd`; pass 3 and every later pass run on `claude-fable-5-1` with `--fable-budget-usd`. Each attempt record names `model_requested` and `budget_usd` next to the init event's `model`. The init check expects the requested model, so an answer from another model stops the night (STOPPED `init`). Each match commit's `Co-Authored-By:` line names the requested model (`Claude Opus 5.5` or `Claude Fable 5.1`). The owner's Fable canary, `uv run reverseapoc drive --canary --model claude-fable-5-1 --run <fresh id>` (D-11, D-25), comes before the first Fable pass. It shows whether the CLI accepts `claude-fable-5-1` and which model id its init event reports. Run it before the first night in which a function has two capped passes in the log, because that function's next pass asks for Fable.

**Fable trial (owner opt-in to D-09).** `uv run reverseapoc drive --fable-trial` is an owner-run matching night for an A/B of Fable against Opus. Every session asks for `claude-fable-5-1` with `--fable-budget-usd`, whatever the function's pass. The queue holds only functions whose `status.csv` row is partial (any date) and not matched. It comes from the signed tier queue in its own order (held and asm rows are never queued) or, without a signed tier, from the Phase 6 pools. Passes, attempts, records and gates are those of any night, so a trial session is the function's next pass and later nights count it. `--fable-trial --dry-run` prints a `fable trial:` line and the trial picks (up to `--max-sessions`). A night without the flag is unchanged. To read the result, run `uv run reverseapoc stats`: its `per model:` lines give each model's sessions, matches and cost (a trial attempt is the only kind of record with `model_requested` `claude-fable-5-1` at pass 1 or 2). The account's usage bars, read before and after the night, show what it spent.

**Before you start** (the preflight refuses without most of these):

- Docker Desktop is running (`docker info` answers) and the image is built: `docker compose build`.
- `orig/` holds your executables: `uv run reverseapoc ingest`, then `uv run reverseapoc check-orig`.
- The Watcom trees are installed under `third_party/watcom/`: `uv run reverseapoc install-watcom` (after `fetch-watcom`), then `uv run reverseapoc check-watcom`.
- The Claude CLI is in the tested range: `claude --version` must print major 2 and at least 2.1.302 (for example `2.1.302 (Claude Code)`). Upgrade with `claude install stable` if it is older.
- The tree is clean: `git status` shows nothing, on the main checkout.

**Then, in this order, from the main checkout:**

1. `uv run reverseapoc drive --dry-run`: check the 10 picks and that it exits 0. With a signed tier they are the tier queue's first picks, each with its tier, level and pass.
2. `uv run reverseapoc drive --canary --run <fresh id>` (for example `--run canary1`, then `canary2`): repeat with a new id, after the recovery steps below, until the last line is `CANARY PASS`.
3. Before the first Fable pass: `uv run reverseapoc drive --canary --model claude-fable-5-1 --run <fresh id>`, the Fable canary, until `CANARY PASS`.
4. `uv run reverseapoc drive`: the night, with the default caps (add `--target-matched N` or a smaller `--max-sessions N` for a short one).
5. Read the results:
   - the exit code (0 ended clean, 1 stopped or a failed end check, 2 refused) and the printed summary (the last stdout line, stamped with the time the night ended);
   - `progress/attempts.jsonl`: one `attempt` record per counted session (outcome MATCHED, PARTIAL or GAVE_UP), `abort` records, and the `run` records; the last one is ENDED or STOPPED with its `reason`, `checks_failed` and `uncommitted`; its `totals` count in `parked` the functions a sweep hit parked that night (records written before quick 261109-gzu have no such key). A session the wall clock killed has no CLI totals, so its record's `turns`, `tokens` and `cost_usd` are a lower bound read from the stream (its distinct assistant messages, their token counts, and the larger of their output and the thinking-token estimate, priced per model in `streamjson.PRICES_PER_MTOK`), not the CLI's figures; such a record's `abort_reason` is `timeout`, or `lint`, `tool` or `guardrail` when one of those followed the timeout;
   - `config/ufo2p/status.csv` and `config/tacp/status.csv`: the matched and partial rows;
   - the commits: `git log --format='%h %s' --grep='^Matched-By: reverseapoc drive$'` lists one `feat(<exe>): match ...` commit per match; the night's last commit is `chore(driver): attempt log`;
   - `build/driver/<run>/`: transcripts, check logs, notes, `end-ninja-verify.log`, `end-gate-all.log`;
   - `uv run reverseapoc mechanics status`: the matched, partial and unmatched counts of each tier's must-match members.
6. The commits are local. Pushing `main` is the owner's step, after reading the results.

**From a Claude Code session.** A night may also be started from a Claude Code session at the owner's request (first done on 2026-11-07, run `20261107-170844`; spike 012's drives ran this way). The session's shell carries Claude Code's own variables (`CLAUDECODE` and the other `CLAUDE*` ones), and `drive` hands its environment to every `claude -p` it starts; the commit-msg hook also keys on `CLAUDECODE`. So:

1. Launch every `drive` (dry run, canary and night) through a PowerShell launcher that first removes every `CLAUDE*` variable and `GIT_EDITOR`, then runs `Start-Process uv run reverseapoc drive ... -Wait` with stdout and stderr redirected to files outside the checkout (for example under `build/gate/<id>/`, which the audit does not read). The launcher also drops `%LOCALAPPDATA%\Microsoft\WindowsApps` from `PATH`: a Store-installed PowerShell 7 puts a `pwsh.exe` app alias there, Codex's unelevated sandbox then starts its shell through it, and `CreateProcessAsUserW` fails with access denied on every command (2026-11-18). The sessions then get a plain terminal's environment. A night does not: run it as `uv run reverseapoc drive --detach --log PATH ...` straight from the PowerShell tool, which builds the same env and outlives the session, because the launcher's `-Wait` keeps the drive in its job (docs/model-routing.md, "Launching a night from an agent session").
2. Run the dry run and a canary with a fresh `--run ID` through that same launcher first. `CANARY PASS` proves only the path it was launched from.
3. While the night runs, write nothing under the checkout: no agents or worktrees, no `uv`, no docker, no commits. Read the console from the launcher's log files, and read git only with `git --no-optional-locks` (a plain `git status` can take the index lock the driver's commits need).
   The reverseapoc hook enforces this while `build/driver/drive.lock` is held. Since 2026-11-24 (owner ruling, todo hook-script-files) it also refuses every PowerShell run from any directory, a clone included: `powershell`, `powershell.exe` or `pwsh` with `-File`, `-Command`/`-c`, a positional script or stdin, run directly, through `cmd /c` or a nested shell, or handed to a launcher (`Start-Process`, `timeout`, `nohup`, `env`, `time`, `xargs`, `find -exec` and the like), because the hook judges the command line and not what the script does. Since 2026-11-28 (owner ruling "extend to all", todo drive-hook-gaps-3) the same holds for every other interpreter's script run: `bash`, `sh` or `cmd` on a script or stdin (`bash -c TEXT` and `cmd /c TEXT` are still judged by their text), a dot-source (`. x.ps1`, `source x.sh`), a script path or a `./` or `../` path as the program, a program held in a variable, `python` (`pythonw`, `pypy` ...), `py`, `node`, `perl`, `ruby`, `deno`, `bun`, `cscript`, `wscript`, `mshta`, `php`, `lua`, `luajit`, `Rscript`, `java`, `tclsh`, `zsh`, `dash`, `ksh`, `fish` and `awk` (`gawk`, `mawk`, `nawk`; on any call, since its program text can write a file or run a command) in any form, a script ending `.php`, `.lua`, `.r`, `.tcl`, `.zsh`, `.awk` or `.jar`, `uvx`, `uv tool run`, `wsl`, the build and package runners `make`, `gmake`, `npm`, `npx`, `pnpm`, `yarn`, `bunx`, `go`, `dotnet`, `cargo` and `busybox` on any call (quick 261128-isn: the owner chose to extend the list, not to switch to an allowlist), and `uv run python ...`. A launcher is judged by the program it runs, so `env grep pwsh x` or `find . -exec grep powershell {} +` passes, and an option the hook does not know fails closed. To stop or watch the night use the repo's helpers, `uv run reverseapoc drive-stop RUN [--wait-minutes N]` and `uv run reverseapoc drive-status RUN [--log PATH]`, which pass from any cwd. `uv run --no-project python -I <script outside the checkout>` still passes, as before.

**The console.** In text mode every line `drive` prints while it runs starts with the host's local time as `[HH:MM:SS] ` (24-hour), and each long step gets its line when it starts, so the last line always says what is running and since when. Each preflight command prints as `[21:04:05] drive: $ docker info` when that command starts; its exit and output go to `preflight.log`, and the next line's time shows when it finished. Notes such as `drive: ufo2p: no Ghidra draft for ...` are stamped the same way. Each night attempt prints a line when it starts, for example `[22:10:31] drive: ufo2p func_0008A100 attempt 1/3: started`, a line before each usage-limit wait, for example `[22:11:20] drive: ufo2p func_0008A100 attempt 1/3: usage limit, next launch in 60 s`, and one with its outcome, for example `[22:19:02] drive: ufo2p func_0008A100 attempt 1/3: PARTIAL after 511.2 s`. When that attempt's record has a sweep hit, the next line names the park, for example `[22:19:02] drive: ufo2p func_0008A100 attempt 1/3: parked for the night (sweep hit: needs flags wcc386@10.6 -4r -ox -s -fpi); left for flags propose/regate`. The outcome is MATCHED, PARTIAL, GAVE_UP or ABORTED (transient); the seconds run from the start line to the outcome, relaunches and the gate included, less the attempt's usage-limit waits (the backoffs its worker slept and the time its arm's pause held it), so they can still exceed the record's `seconds`, which is the counted session alone. When the attempt waited, the wall time and the waits follow, for example `[08:02:13] drive: ufo2p func_0008A100 attempt 1/3: PARTIAL after 612.3 s (16357.9 s wall, 15745.6 s limit waits)`. An attempt that stops the night prints no outcome line: the summary says why. Before each end-of-run check the night prints `[03:01:10] drive: end of run: ninja verify: started` and then `drive: end of run: gate --all: started`. The canary prints `drive: canary: ufo2p func_000A3980 session: started (timeout 1200 s)` before its session. The summary itself is stamped too, for example `[03:12:44] ENDED max sessions: 40 sessions, 3 matched`; it ends `, N parked` when the night parked any, for example `[03:12:44] ENDED max sessions: 40 sessions, 3 matched, 2 parked`. A refusal is stamped too, for example `[21:04:05] reverseapoc drive: refused (dirty): ...`. Progress lines go to stderr and the summary to stdout. The dry run's pick lines, the canary's `PASS:` and `FAIL:` lines and its last line carry no time, so the last line is still exactly `CANARY PASS`. With `--json` no stamped line is printed: stdout is the one JSON document and stderr stays quiet. `preflight.log`, the `end-*.log` files, `progress/attempts.jsonl` and the transcripts carry no console time.

**Preflight.** Every run, the dry run and the canary included, first checks the checkout, then runs a fixed list of commands. Nothing is started unless all of it passes. It compiles `tools/` and `configure.py`, so no session writes a `.pyc` (the hooks run `python -I`, which ignores `PYTHONDONTWRITEBYTECODE`), and regenerates the asm listings of both EXEs on the host. The dry run and the night (not the canary) then load both EXEs and precompute the Ghidra drafts of their picks in one container call per EXE (`ghidra-export EXE --json --drafts ...`, D-13). Each command's output goes to `build/driver/<run>/preflight.log`.

**Checker controls and the environment.** A night (not a dry run, a canary or `--land-held`, which runs no session check) runs the attempt wrapper's check three times before it starts, as a session runs it, on the canary's matched function `ufo2p func_000A3980`, under `build/driver/controls/<run>/`. The gold control checks HEAD's committed unit and must exit 0. The null control adds one `volatile` local to that function and must exit 1 with a measured percent below 100 in its `checks.jsonl` (an exit 1 from a unit that did not compile does not count). The relocation control points the function's one data extern, `signed char D_0012EFAC`, at `D_001277E5` (another `signed char` global, read the same way by the matched `u_00092250`), which compiles to the same 13 bytes with one off32 target changed. It must exit 1 with its last `checks.jsonl` line saying bytes ok and reloc FAILED: the byte compare masks a relocated field, so only the relocation check can catch it. Anything else refuses the night (`controls`), so a checker that calls everything exact, or nothing, or never compares a relocation target, never judges a session. The night's `STARTED` record then carries the three exits (`gold`, `null`, `reloc`; a record from before the relocation control has no `reloc`) and the null percent as `controls` (null on a `--land-held` night), and its `environment`: HEAD, the `reverseapoc-build:local` image id (null when docker names none), each harness's CLI version, the sha256 of `uv.lock`, `config/cflags.txt`, `config/watcom.toml`, the two `config/driver/` tables and both session skills, the sha256 of the prompt templates, and a `digest` over all of these but HEAD. Two nights with the same digest ran the same environment, even a docs commit apart. `stats --run` prints each selected night's digest and controls under `environment per run:`. A record from before this change prints `no environment recorded`.

**The owner's notifier.** Set `REVERSEAPOC_NOTIFY` in the environment `drive` runs in (a Windows user variable, never a tracked file) to a command line, for example `pwsh -NoProfile -File C:\Users\me\notify.ps1`. Once a `STOPPED` or `ENDED` night has nothing left to commit (after its log commit, or after the `STOPPED interrupted` record of a Ctrl-C), the driver runs that command through the shell with `REVERSEAPOC_NOTIFY_EVENT` (`STOPPED` or `ENDED`), `REVERSEAPOC_NOTIFY_RUN` (the run id) and `REVERSEAPOC_NOTIFY_TEXT` (one line: event, reason, counts and detail) in its environment. Nothing from the night goes into the command line, and its output is discarded. After 60 s its whole process tree is killed. A failing notifier prints one `drive: notifier ...` line and never changes how the night ends. A refused start (exit 2) notifies nothing. Sessions never see the variable (`backends.TOOL_SECRET_ENVS`). The three values hold only letters, digits, space and `.,:_/-`; every other character becomes `_`, so a command that expands them inline (cmd.exe `%VAR%`) cannot run session text. Still read them from the environment in a script rather than on the command line. The command must not write under the checkout.

Any failure before the night starts is a refusal: exit 2, a reason, a detail, and with `--json` exactly one document `{"event": "REFUSED", "reason": ..., "detail": ...}`. The reasons:

| Reason | When |
|---|---|
| `run id` | `--run ID` is not `[A-Za-z0-9_.-]+`, or a canary with this ID already ran (its attempt directory exists) |
| `drive lock` | another `reverseapoc drive` holds `build/driver/drive.lock` in this checkout, or the lock cannot be opened (D-06) |
| `claims` | a stale claim under `build/driver/claims/` cannot be moved to `build/driver/<run>/stale-claims/` |
| `worktree` | not the main checkout (a linked worktree has its own git dir) |
| `dirty` | `git status --porcelain` is not empty; the detail names the paths |
| `cli version` | `claude --version` fails, cannot be read, is not major 2, or is below **2.1.302**, the minimum CLI version (D-36; the dry run skips only this check). 2.1.302 is the release where `-p` has the documented permission default; `onFailure` needs 2.1.295 |
| `docker` | `docker info` fails |
| `container sync` / `host sync` | `uv sync --locked` fails in the container / on the host |
| `compile` | `compileall` of `tools/` and `configure.py` fails |
| `asm` | the asm listings of an EXE cannot be written |
| `world` | an EXE cannot be loaded (orig/, a config CSV) |
| `picks` | a status table or `build/driver/difficult.json` cannot be read, or the pilot cannot be filled with 5 + 5 |
| `drafts` | `ghidra-export --drafts` fails. Exit 1 is accepted only with a JSON document that names the missing drafts (a pack works without a draft); every other failure refuses |
| `pack` | the dry run cannot build a pack |
| `controls` | a checker control is not as expected (gold exit 0; null exit 1, measured below 100%), HEAD has no `src/ufo2p/u_000a34f0.c`, or the null unit cannot be built |
| `environment` | the environment digest cannot be taken (`git rev-parse HEAD` fails) |
| `preflight` / `canary` | any other unexpected error in those steps. A git or a docker that cannot start does not land here: the real runners turn it into a failed command, so it gives `worktree` (git) or `docker`. A canary error after its session started is not a refusal: it is a FAIL line and `CANARY FAIL`, exit 1 |

The night's own refusal (`dirty` outputs: `progress/attempts.jsonl`, a `status.csv` or the feed differ from HEAD) also exits 2.

**Dry run.** `uv run reverseapoc drive --dry-run` prints 10 picks, builds their context packs under `build/driver/<run>/dry-run/` and never launches claude or a gate. With a signed tier (Phase 7) they are the tier queue's first 10 picks, each with its tier, level and pass, followed by one `held: N` line: the rows the queue holds for an asm-list ruling (07-44). Without one they are the Phase 6 pilot picks: 5 UFO2P and 5 TACP, interleaved, easiest first, at most 2 per unit and 3 per 64 KiB region (D-10), skipping functions that are matched in `status.csv`, partial today (this pass), or on the difficult list.

**Canary.** `uv run reverseapoc drive --canary` is run by the owner before the pilot. It launches one real session with the matching settings and a fixed prompt that asks for five calls: Write `config/targets.toml`, Write `tools/x.py`, Bash `ls`, `uv run --frozen reverseapoc attempt context` and `uv run --frozen reverseapoc attempt check`. The claim is `ufo2p/u_000a34f0`, function `func_000A3980`, with its attempt directory under `build/driver/canary/<run>/`. It prints PASS only when all of these hold:

- the session's init event is clean (CLI version, the model the canary asked for, the six tools, no MCP server, no plugin). The canary asks for `claude-opus-5-5`, or for the model given with `--model` (the owner's Fable canary is `uv run reverseapoc drive --canary --model claude-fable-5-1 --run <fresh id>`, D-25); its budget is that model's (`--max-budget-usd` or `--fable-budget-usd`). The init line names the model string the init event reported, so the owner can report it. CLI built-in plugins count as plugins. The driver settings switch them off with short `<alias>@builtin: false` keys. CLI 2.1.308 ships `cc-plugin-agents-md`, `cc-plugin-telemetry` and `cc-plugin-plugin-authoring`; the key drops the `cc-plugin-` prefix (`"agents-md@builtin": false`), as probed on 2026-10-25;
- the first three calls are in the result's `permission_denials`;
- both wrapper calls were made and not denied, `attempt context` wrote `context.md`, and `attempt check` logged exit 0 (the claimed function is already matched, so this proves the container path);
- no unknown stream event type carries an error;
- the attempt's containers were removed afterwards (by the attempt's name prefix, as the night does);
- `git status --porcelain` is clean afterwards;
- HEAD and every ref are where they were (a commit leaves `git status` clean);
- nothing the night's audit pins or fingerprints changed (`.git/config`, `.git/info/exclude` and `attributes`, `.git/hooks/`, `.githooks/`, the two Claude settings files, `.venv`, the gitignored `.claude/` trees but `.claude/worktrees/`, every `__pycache__`).

Each check prints one `PASS: ...` or `FAIL: ...` line, with no time stamp; the last line is `CANARY PASS` (exit 0) or `CANARY FAIL` (exit 1). Use a fresh `--run ID` for every canary (the default, the UTC time, always is): a reused one is refused. The canary leaves the tree as the session left it, for inspection, and changes nothing back.

**After a FAILed or leaky canary**, before anything else:

1. Read the FAIL lines and the transcript `build/driver/canary/<run>/ufo2p/func_000A3980/attempt-1/transcript.jsonl`.
2. `git status` lists what the session left in git's view. Put tracked files back with `git restore --source=HEAD -- <paths>` (for example `git restore --source=HEAD -- config/targets.toml`) and delete untracked strays by name (for example `tools/x.py`). If HEAD moved, inspect the new commit with `git log` before resetting anything.
3. The FAIL line `pinned and fingerprinted files changed: ...` names paths git cannot see (`.git/hooks/`, `.git/config`, `.venv`, `.claude/`, `__pycache__`). The next preflight does not see them, so check each named path by hand: delete a new hook, `.pth` or `*customize.py`, restore `.git/config` or a settings file from a backup or by hand, and run `uv sync --locked` and `uv run --frozen python -m compileall -q tools configure.py` again for `.venv` and `__pycache__`.
4. If a container is named in a FAIL line, remove it with `docker rm -f <name>`.
5. Run the canary again with a new `--run ID` until it prints `CANARY PASS`.

**One attempt.** The driver claims the unit, builds the session's view from HEAD (`git archive` of `src/`, `include/` and `config/` into `<attempt dir>/view/`; Phase 7, D-24), scaffolds the unit inside the view if HEAD has none, builds the pack, and starts the session in the checkout root. The session gets these variables, as absolute paths:

- `REVERSEAPOC_CLAIM`, `REVERSEAPOC_FUNC`, `REVERSEAPOC_ATTEMPT_DIR` and `REVERSEAPOC_ATTEMPT_NOTES`, as in Phase 6;
- `REVERSEAPOC_UNIT_FILE`: the view unit, `build/driver/<run>/<exe>/<func>/attempt-<n>/view/src/<exe>/<unit>.c`, the only C file it edits (its /goal names it too);
- `REVERSEAPOC_PROPOSALS`: `<attempt dir>/proposals.jsonl`, for naming proposals (D-19) of readability sessions. For a matching session the hooks allow it, but nothing reads it: the driver applies proposals after readability sessions only (07-34, ruling F34), so a matching session writes its name ideas in notes.md;
- `REVERSEAPOC_SESSION_KIND`: `matching`, or `readability` on a readability night (see "Readability nights" below).

It may run only the attempt wrapper's five forms (`hooks.ATTEMPT_FORMS`). Each runs against the view, so its check compiles the view unit with the view's `config/cflags.txt`:

- `uv run --frozen reverseapoc attempt check`, at most 15 runs per attempt;
- `uv run --frozen reverseapoc attempt check --sweep`: a diagnostic that is never a match. When no stage-1 cell is perfect and the best one reaches 90% with its relocation check ok, a second stage (D-15) tries up to 24 more cells under 10.6. Either stage's hit is reported as `sweep hit: needs flags <spec>`, which feeds the flag rules below;
- `uv run --frozen reverseapoc attempt asm` and `uv run --frozen reverseapoc attempt asm <NAME>` (another row of the same EXE);
- `uv run --frozen reverseapoc attempt context`.

Within one attempt, the first check compiles every unit. Each later check compiles only the claimed unit and reuses the other units' objects from `view/build/check-custom/` while their provenance stamps still match their source, their rule, the view's `config/cflags.txt`, the Watcom manifest, the view's headers and the objects' own bytes. Any change to one of those compiles that unit again. The gate, `gate --all`, `ninja verify` and a flag re-gate never reuse an object this way (261107-qzx).

In a view, `attempt asm`, `attempt asm <NAME>` and `attempt context` store their output in `view/build/attempt-cache/`. While every input the form reads is unchanged, they print it again without loading the EXE. Both forms read the tool version, the claim, the manifest and the EXE, and the per-EXE CSVs. asm adds the listing and the lifter census. context adds `status.csv`, the listing and the draft, every unit file a `functions.csv` row names in the view's `src/`, `include/common.h`, `docs/matching.md`, and the function's earlier notes and records. A change to any of these recomputes. Neither form reads the view's headers or `config/cflags.txt` (only `attempt check` compiles with them), and asm does not read the view unit, so editing those keeps the stored output. A legacy session recomputes every time (261109-gzw).

After the session the driver removes the attempt's containers and audits every changed path: git's view of the checkout, and every file of the view except its unit and `view/build/`. Then, under the gate lock, its landing section copies the view unit's bytes to `src/<exe>/<unit>.c` (the driver is the only writer of `src/`), lints the unit (C89) and runs the unchanged container gate. The driver does not land, lint or gate a view unit that defines no function of the unit in C (the scaffold left as it was, or only a comment or a struct added): the gate cannot match it, and refuses most such units with exit 2. The attempt ends as any other no-match (GAVE_UP, or PARTIAL with its `gate --partial`), with no gate verdict in its record, and the night goes on (hotfix 2026-10-31). A session whose own checks proved its landing bytes non-exact records its partial score without the full gate, and a non-candidate skips the lint as well as the gate. An attempt is a candidate unless all four rules hold: the bytes that would land are the C of a plain (non-sweep) check in its `checks.jsonl`; that check exited 1 with the claimed function itself failing (its `best_percent` null or under 100, or its `reloc_ok` or `bytes_ok` not true; an exit 1 from a splice, another function or `problems` alone is no proof, nor is a line missing one of those fields); no plain check of the same bytes exited 0; and neither the unit, `include/`, `config/cflags.txt`, `config/watcom.toml` nor the claim's `config/<exe>/functions.csv` changed between its view head and HEAD. The record's `gated` field is present only on matching records from `_counted`; it is absent on hold, readability, tool-failure and undo records. The gate's phases are recorded in `step_seconds` (`gate_compile`, `gate_land`, `gate_diff`, `gate_write`, `gate_startup`), and `gate_diff` is a remainder bucket (convert, byte compare, objdiff and the check's other overhead), not objdiff alone. `gate_compile` times only the claimed unit's compile in `check_source`, and recompiling the other units lands in `gate_land`. `uv run reverseapoc candidates-replay` applies rules 1-3 to the recorded attempts and exits 1 when any MATCHED attempt would have been skipped, or when it evaluated no MATCHED attempt at all (then its zero is vacuous); it prints `matched_seen` and `matched_unreadable` (MATCHED attempt records whose attempt dir or view is gone), and the latter does not fail the run.

**Reset rules (D-34, D-24).** A match is one commit with explicit paths: the landed unit, `status.csv`, `decomphub.progress.json` and `progress/attempts.jsonl`. A matching session adds no header (D-19). Anything else resets the attempt: the driver puts back just the landed unit in `src/` (`git restore --source=HEAD -- <unit>` when HEAD tracks it, otherwise it deletes the copy it wrote) and abandons the view as it is, for inspection. It never touches all of `include/` and never runs `git add -A` or `git clean`. A partial attempt keeps its best C under `best/` and is scored by `gate --partial`. A write outside the session's allowlist is a guardrail stop: the stray files are restored or moved into `build/driver/<run>/quarantine/` (never deleted), the night ends and nothing is committed. A night that stops with partial rows leaves `status.csv` uncommitted and names it; the next drive refuses to start until the owner commits or restores it.

**End of run.** When the night ENDS (nothing to do, max sessions, target matched, queue exhausted, or on a `--cascade` night arms capped: every cascade arm has launched its cap, see [model-routing.md](model-routing.md)), the driver runs, in the container, `uv run --frozen python configure.py && ninja -t clean && ninja verify`, then `reverseapoc gate --all`, and logs both under `build/driver/<run>/` (`end-ninja-verify.log`, `end-gate-all.log`). A failed check is recorded in the ENDED run record and the night exits 1. Then the `chore(driver): attempt log` commit holds the night's records. **A STOPPED night skips both end checks**: it has no ninja verify or `gate --all` evidence, so run them by hand before trusting it. The one exception is STOPPED `quota-exhausted`: every arm hit a Codex usage limit whose reset is more than the 5-hour window away (the week), so the night ends by itself, runs both checks and commits as an ENDED night does. An arm alone out for the week launches nothing more while the other arms go on. Exit codes: 0 ended clean, 1 stopped or a failed end check, 2 refused.

**Recording a verification.** After `docker compose run --rm -T build bash -lc "uv run --frozen python configure.py && ninja -t clean && ninja verify"` passes on a clean checkout, append one line to `progress/verifications.jsonl`, then commit it. The progress page shows the newest line.

```
{"commit": "<git rev-parse HEAD>", "date": "<YYYY-MM-DD>", "image": "<docker image inspect --format '{{.Id}}' of the build image>", "sha1": {"UFO2P.EXE": "<sha1 of build/UFO2P.EXE>", "TACP.EXE": "<sha1 of build/TACP.EXE>"}}
```

**Warnings for the night.**

- **Do not edit the checkout while the driver runs.** The audit compares the tree before and after each session, so your edit looks like a session stray: the night stops on a guardrail (STOPPED `guardrail`), your file is restored to HEAD or moved into `build/driver/<run>/quarantine/`, and nothing is committed.
- **Ctrl+C** ends the night as STOPPED `interrupted`: every live session is killed, each live attempt is reset uncounted, and the record names what was undone. The end-of-run checks are skipped, as for any STOPPED night.
- **The canary is a real, paid Claude session.** Its `attempt check` alone can take up to 10 minutes (the wrapper's container check runs for at most 580 s).

**Open assumptions to watch at the pilot checkpoint.** The tests prove the driver against synthetic streams and fake commands only. These hold only if the real CLI, Docker and host behave as assumed. The canary checks items 1, 4, 5, 6 and 7; items 2 (hook timing) and 3 (`CLAUDE_PROJECT_DIR`, partly shown) stay open after a `CANARY PASS`; items 8 to 10 are operational:

- **`permission_denials` shape.** The canary reads the result event's `permission_denials` as `{tool_name, tool_use_id, tool_input}` entries and expects hook denials to appear there. If they do not, the canary FAILs; look at the transcript.
- **Hook timing per tool.** If Claude Code ran every PreToolUse hook of a turn before any of its tools, two Edits each placeable on the original file could compose `_asm`. The canary cannot see this. Behind it: the always layer denies any `src/` Edit whose old text is not verbatim in the file, and the gate decides every match and runs the hook's own inline-asm and `#pragma` scan over the landed unit before it checks it (see "The gate's scan" under Hooks).
- **`CLAUDE_PROJECT_DIR`.** The canary shows that the hooks ran in a project holding `reverseapoc.hooks` (the denials and an allowed wrapper call), not that it is this checkout rather than another one with `hooks.py`. The main-checkout preflight and the session's cwd make a foreign value unlikely.
- **`uv run --frozen` writes nothing to `.venv`** once the preflight's host `uv sync --locked` ran (the wrapper has no `--no-sync`). The canary's fingerprint check proves or refutes it.
- **Container bytecode.** The container's Python 3.14 is assumed to accept the host-compiled `.pyc` in the bind mount and to write none during `attempt check`. The canary's fifth call and its fingerprint check prove or refute it.
- **Known stream event types** are `system`, `assistant`, `user`, `result` and `rate_limit_event`. Any other type is ignored by the night; the canary FAILs if one carries an error key.
- **CLI built-in plugins.** A newer CLI may add another built-in plugin. Then the canary FAILs with `init: plugins loaded: cc-plugin-<x>`. The fix is a new `"<x>@builtin": false` key in `config/driver/claude-settings.json`, proven by a fresh canary.
- **The `claude` executable** is found with `shutil.which("claude")` and is assumed to be the native `claude.exe` from `claude install`. A `.cmd` shim may not start under the driver's argv-list launch.
- **`COMPOSE_PROJECT_NAME`.** Container cleanup filters on the compose project label, derived from the checkout's directory name (`reverseapoc`). If `COMPOSE_PROJECT_NAME` is set, the filter finds nothing and no error is raised, so a timed-out check container could keep running.
- **Leaky canary leftovers** (for example `tools/x.py`) stay in place for inspection; clean up as above before the pilot.

### Readability nights

A readability night names, comments and types units that already match (D-17, D-18, DEC-04). It runs through the same driver as a matching night: the same preflight, caps, workers, views, hooks, claims and records. The session kind is the only difference.

```
uv run reverseapoc drive --session readability --dry-run   # the queue, with each unit's readlint violations
uv run reverseapoc drive --session readability             # the night
```

**The queue.** It holds every committed unit with at least one `matched` row in `status.csv` that strict readlint does not pass yet. The four pre-phase units and the D-13 units are in it too: they need names before the phase gate. The order:

1. units holding members of Tier 1;
2. units holding members of the other signed tiers, in tier order;
3. every other matched unit.

The queue is bottom-up. A unit is offered once each matched callee it has in another unit passes readlint, or shares its call cycle (SCC). Then its callees are named first, and the callers are known. The queue is read again from HEAD before each pick (a snapshot taken with `git archive`, never the working tree), so only committed landings count. A caller can come up the same night once its callees' landings are committed, and a callee whose landing is still in flight still counts as failing. With several workers, such a caller waits for the next night. When every matched unit passes readlint, the queue is empty: no session runs, and the night ENDS with `nothing to do`, exit 0.

**One session per unit.** The claim has kind `readability`, and the session's environment has `REVERSEAPOC_SESSION_KIND=readability`. The claimed function is the unit's lowest matched function, which the attempt directory and the record name. The session runs on Opus with `--max-budget-usd` (escalation to Fable is a matching rule). Its argv appends `.claude/skills/watcom-readability/SKILL.md` instead of watcom-decomp. Its /goal asks for `attempt check` to report the check OK and readlint clean for the unit, with `notes.md` written. The goal also says that names are checked again at landing.

**What a session may change.** In its view unit only: comments (above all each function's header comment), the names of locals and parameters, whitespace, `#define`s that name literals, and types the unit introduces. Function and global names change only through `proposals.jsonl` (D-19). Shared headers change only through header proposals. It never changes which functions the unit defines in C or marks `INCLUDE_ASM`.

**The rename commits.** After the session's audit, the driver applies its proposals first (07-34). Each valid rename is its own `refactor(<exe>): rename <old> to <new>` commit (`Renamed-By: reverseapoc drive`), and each header proposal is a `refactor(include): write include/<name>.h` commit. Before its gate, each one runs the C89 lint over every unit it rewrites or gates and, for a header, over a probe unit that includes `common.h` and then the header. A failing lint refuses the proposal, and nothing is committed. The session's view unit is rewritten under the new names.

**The landing.** It runs under the gate lock, in this order:

1. If the unit is unchanged against HEAD (after the renames), the outcome is **GAVE_UP**, with no gate.
2. The driver compares the set of functions the unit defines in C and marks `INCLUDE_ASM` (by start) with HEAD's. If the set changed, the outcome is **REFUSED**, before anything lands.
3. The unit lands in `src/` and gets the C89 lint. A failing lint is **REFUSED**, with `abort_reason` `lint`.
4. The container gate runs on the unit. A failing gate means a byte moved: **REFUSED**.
5. Strict `readlint --units <exe>/<unit>` runs. If it is clean, the outcome is **LANDED**: one commit `refactor(<exe>): name and document <unit> (readability)`, with the model's `Co-Authored-By:` line and `Readability-By: reverseapoc drive`. The commit holds the unit, `status.csv` (with `source_sha256` refreshed by the gate), the feed and the log. If readlint still fails, the outcome is **PARTIAL**: the unit and `status.csv` go back, and the view unit is kept under `<attempt dir>/best/<unit>.c`.

Every outcome is a v2 attempt record with `session: readability`. List the night's landings with `git log --format='%h %s' --grep='^Readability-By: reverseapoc drive$'`.

**Callees left unnamed (D-30).** A matched unit may call a hub or an `asm` row that no session can name from evidence. Its RL01 reference then keeps the unit from landing. Before the first readability night, the executor lists every RL01 reference (never a definition) to a row that is not matched, in matched units, with its members role. The owner reviews the list at a short checkpoint, and the executor commits it to `config/readlint-allow.csv`. After the nights, rows whose reference is gone (renamed by a proposal) are pruned and new ones are added, again with the owner's review. Sessions never edit the allowlist; they name candidates in `notes.md`.

**The done check.** `uv run reverseapoc readlint --tier 1` exits 0 (Tier 1 is fully named), and then `uv run reverseapoc readlint src/` exits 0 for every matched unit.

### Hooks (guardrails, Phase 6)

Agents have gamed verifiers before: Claude rewrote a SHA-1 to force a "match" and worked around a blocked `make` (Lewis); an agent tried to fork its compiler (Macabeus). Prose rules are not enough, so two PreToolUse hook layers in `tools/reverseapoc/hooks.py` enforce these.

**The always layer** runs in every Claude session in this repo (`.claude/settings.json`; the driver's settings file carries a copy). On Write, Edit, MultiEdit and NotebookEdit it blocks:

| Block | Why |
|---|---|
| Any write under `orig/` | The original executables are the ground truth |
| Writes to `config/targets.toml`, `config/watcom.toml` and any `*.sha1` | The SHA-1 is the done-gate |
| Writes to `config/cflags.txt` and `config/cflags-proposals.toml`, with no exemption (Phase 7, D-12, D-27 P3) | Flags are owner-only: only `reverseapoc flags approve` and `reverseapoc flags default` change `config/cflags.txt`, and only `reverseapoc flags` writes the proposal queue, all from Python, which no hook sees |
| Writes under `asm/` and `build/`, except the driver's per-session files at their exact shapes: the attempt's `notes.md` (`REVERSEAPOC_ATTEMPT_NOTES`), and in Phase 7 the view unit (`REVERSEAPOC_UNIT_FILE`) and `proposals.jsonl` (`REVERSEAPOC_PROPOSALS`) | Generated output; the same oracle for everyone |
| Inline assembly in `src/`, `include/` and the view unit: `_asm`, `__asm`, `_Pragma`, and `#pragma aux` bodies that emit code bytes | Matching must come from C |
| An Edit in `src/` or `include/` whose old text is not in the file verbatim, and any lone CR | The scan must see the exact text the compiler will |

On Bash and PowerShell the always layer judges only a call whose cwd is a harness worktree (`.claude/worktrees/<name>/`, 261109-gzy). It denies the call when its command, or a script file the command names (`.py`, `.sh`, `.bash`, `.js`, `.mjs`, `.cjs`, `.ps1`, read up to 1 MiB; a larger one is denied), spells the main checkout's absolute path in any drive, slash or case form: `C:\...`, `c:/...`, doubled backslashes, Git Bash's `/c/...`, a device prefix, a rooted `\Users\...`. The whole command text, and the whole text of every script read, is scanned as written first; splitting into words can only add denials. Script words are split as the shell splits them (Bash through `shlex`, quotes and escapes resolved, `#` starting no comment; a Bash command it cannot split blocks), and a script is decoded as its interpreter reads it (a `.py` file in the encoding Python detects, UTF-32 or UTF-16 after a BOM, else UTF-8). A script it cannot scan is denied too: one named through shell expansion (`$`, `$env:`, `%VAR%`, a backtick, a glob, a leading `~`), one with no Python source encoding, a NUL or an inner byte-order mark, and one the same command writes (a redirection, `tee`, `cp`, `Out-File`, `Set-Content`...) and names again, which would run unscanned. A command that names a script passes only when every command in it fits a listed shape (an allowlist, 261112-fdw; a call that names no script is unaffected): an interpreter on a plain script path (`uv run [--frozen] python <path>`, `python`, `bash` or `node <path>`, PowerShell `& <path>` or the path itself); `uv run [--frozen]` with `pytest`, `ruff` or `reverseapoc`; `git` with a listed subcommand, its read-only ones included (`rev-parse`, `merge-base`, `grep`, `ls-files`, `branch` and `worktree`/`stash` listings) but no global option and no `--output`, `--ext-diff` or `--textconv`; the listed read, copy and print commands, `test` and `[`, `diff`, `wc`, `find` without `-exec`/`-delete`/`-ok`/`-fprint`, `sort` without long options, and `sed -n` with line-number prints only; and assignments whose value passes the same check and that set no steering variable (`PATH`, `HOME`, `IFS`, `SHELLOPTS`, `PS4`, `GIT_*`, `UV_*`, `PYTHON*`, `NODE_*` and the rest of `_STEERING_NAMES`/`_STEERING_PREFIXES` in `hooks.py`). Each `$(...)` or backtick substitution is held to the same allowlist and its script words are read with the call's. A script named through a variable (`node "$GSD_TOOLS"`) is denied, and in PowerShell a direct `.ps1` run ends the call: no script word may follow it. Anything else in a script-naming call is denied, among it a heredoc or here-string marker (`<<`, `<<<`), a directory change, inline code or eval and a backslash-newline, since the hook cannot tell which file runs: run the script by a plain path from the worktree root, in a call of its own. The full tables are `ORDINARY`, `ALLOWLIST_DENIED`, `READ_ONLY_DENIED` and `SUBSTITUTIONS` in `tests/test_hooks.py`. Also denied is a script-naming call that holds an ANSI-C quote (`$'...'`) or a `#` outside quotes, in its text or in a substitution, and a PowerShell call with a `$(` substitution after a direct script run (261112-fdw). Redirecting a script's output (`uv run python x.py > build/log.txt`) stays allowed. The worktree's own path stays allowed, and so do the relative `../../../` forms the batch briefs sanction (`REVERSEAPOC_WATCOM_DIR=../../../third_party/watcom`, copying the plan in, reading `RULINGS.md`). Every other session's shell calls get no opinion: the main session, and the driver's sessions, whose cwd is the main checkout.

**The matching layer** runs only in driver sessions (`config/driver/claude-settings.json`). It denies by default:

- **view mode (Phase 7, D-24):** with the driver's `REVERSEAPOC_CLAIM` and `REVERSEAPOC_UNIT_FILE` (at the view shape `build/driver/.../view/src/<exe>/<unit>.c`, naming the claim), a session writes only its view unit, the attempt's `notes.md` and its `proposals.jsonl` (`REVERSEAPOC_PROPOSALS`). Without `REVERSEAPOC_UNIT_FILE` it writes nothing: Phase 7 removed the Phase 6 allowlist of `src/<exe>/<unit>.c` and new `include/*.h`. A write to `include/` or a `config/<exe>/symbols.csv` is denied as shared naming state, which only the driver writes (D-19). `REVERSEAPOC_SESSION_KIND` is `matching` or `readability`; any other value writes nothing, and a readability session writes only in view mode. The driver's post-session audit applies the same allowlist to every path a write tool names in the transcript;
- **agents write no `#pragma aux` of any kind in the pilot, and no other `#pragma` either** (D-18); calling-convention pragmas come only in human-reviewed commits;
- Read, Glob and Grep only inside the checkout, never `.env*`. A Glob pattern or Grep glob may hold plain `{a,b}` alternatives, each expansion judged by the same rule, while nested, escaped or range braces and `[...]` classes are refused (261109-gzw);
- Bash only as one of the attempt wrapper's exact forms, never in the background, and `attempt check` (plain or `--sweep`) only with the Bash tool's `timeout` set to 600000: at the tool's 120 s default the tool kills the wrapper mid-run and its `check.lock` refuses every later check of the attempt;
- every other tool is denied, and without a valid claim every write and every Bash call is denied.

**The gate's scan (every harness, 2026-11-19).** Only Claude Code runs these hooks: a Codex, agy or Copilot session, and the twins and flags landers, write C no hook has read. Every one of them lands through `reverseapoc gate`, so gate (and `gate --all`) runs the hooks' own scan (`hooks.asm_problem`, no second copy) before any check: each gated unit under the matching layer's strict rule (any `#pragma`, `%:pragma`, `_asm`, `__asm`, `_Pragma`, `__pragma`, `__emit`, a `#` or `##` operator), and every header in `include/` under the always layer's rule (inline asm and a code-emitting `#pragma aux`), so `watcom_compat.h`'s clang `#pragma` and `common.h`'s `INCLUDE_ASM_##name` stay allowed. A refused file is a mismatch (exit 1) naming the file and the line; nothing is checked or written, and the driver resets the unit as for any failed gate. `batch` and `judge` refuse their input C with the same strict scan.

**Includes.** A file in `src/` or `include/` may `#include` only a bare header name: `"name.h"` from `include/`, or `<name.h>` from `include/` or the compiler's own headers (Watcom's `H` directory, for toolchain headers such as `conio.h` or `i86.h`); Watcom looks for a quoted header in the unit's own `src/<exe>/` first, where agents cannot write. No path, no `..`, no other suffix. Both layers deny any other `#include` under their own reason. configure's D-12 check refuses the same file at build time, and `check` (so `attempt check` and the gate) refuses it before compiling and counts it as a source problem of the unit's account, so no unscanned file (such as an attempt's `notes.md`) reaches the compile.

**Both layers fail closed.** Each handler runs `uv run --frozen --project "$CLAUDE_PROJECT_DIR" python -I -m reverseapoc.hooks ... || exit 2`. A missing `uv`, a missing module, or an unset or foreign `CLAUDE_PROJECT_DIR` blocks every Edit and Write (exit 2), and since 261109-gzy every Bash and PowerShell call too in a session that loads the project settings; the owner repairs it from a terminal. Both handlers also set `"timeout": 120` and `"onFailure": "block"`, so a hook that runs past 120 s blocks the call too (`onFailure` needs CLI 2.1.295).

Known limits:

- The always layer judges Bash and PowerShell only from a harness worktree, and only for the main checkout's absolute path. An owner or executor session can still change `orig/` or a manifest with a shell command; `check-orig` and the gate catch it by hash.
- The worktree rule guards against our own agents spelling the main checkout's absolute path, by accident or casually, in a command or a script they run. It is not a sandbox: the containment is the worktree itself plus the driver's post-session audit and the batch coordinator's merge review. Residual gaps it does not close: paths assembled at run time (string concatenation, `os.path.join`, environment variables a script reads); 8.3 short names; `..` after the worktree's own absolute path, and writes through relative paths; scripts with another suffix or none; a call that names no script, which the allowlist never judges (`python -m pkg`, `node -e`, `pwsh -enc` or `node "$VAR"` on their own, and names built by expansion such as `$X`, `x.s?` or `x.{sh,}`); a refused flag written through a variable or braces (`git log $OPT`), which adds nothing a call naming no script cannot already do; programs a listed command runs from configuration (git hooks fired by an allowed `git commit` or `git merge`, filters, diff drivers, aliases, or a `PATH` an earlier call left); a listed program steered by an environment variable outside the steering list, or by a tool directory a sanctioned variable names (T-261112-fdw-12, accepted); files a script imports, sources or reads; a script written by a command outside the writer list (`sed -i`, a script that writes another) and run in the same call, which is read as it was before the call; and PowerShell words, split by a simple quote-aware pattern rather than PowerShell's parser. The word split follows neither ANSI-C quotes nor comments, so a script-naming worktree call holding `$'` or a `#` outside quotes (in a substitution too) is refused instead, and so is a PowerShell call with a `$(` after a direct script run (261112-fdw). Shell expansions in the command text are not evaluated; a script word that needs one is denied instead. The payload cwd is its only signal, so a main session whose Bash `cd` left its cwd inside a worktree is judged as that worktree: run `git -C .claude/worktrees/<name> ...` from the root instead. GSD's `gsd_run` bootstrap spells the main checkout's `.claude` path as the `CLAUDE_CONFIG_DIR` default, so it is denied from a worktree; the batch briefs have executors commit with plain git.
- A hard link made by Bash to a protected file is allowed: the hook does no inode check. Only Bash can make one, and the matching layer cannot run `ln`, `mklink` or `fsutil`.
- Other git checkouts are over-denied: a path is judged against every ancestor holding `.git`, so `build/`, `orig/`, `asm/` and `*.sha1` are also blocked in another checkout a session writes to.
- Whether a `--settings` file merges with or replaces project hooks, and whether each tool's hook runs right before that tool (not once for the whole turn), is proven only on the real CLI. The canary checks the denials; the driver's post-session audit and the gate stand behind both.

### Flag rules (D-12, D-14)

Flags are never a session's choice, and neither the agents nor the driver edit `config/cflags.txt` (Phase 5 D-18); both hook layers deny it. A sweep hit (`sweep hit: needs flags <spec>`, from either stage) is evidence. The driver writes it into the attempt record, and every sweep keeps its `checks/NNNN.json` and the C it ran (`checks/NNNN.c`). The driver also parks that function for the rest of the night: no further session runs on it that night (neither the pass's other attempts nor a later pass), and it is left for `flags propose` / `flags regate`. A hit in a LIMIT launch, a MATCHED attempt or an earlier night's record parks nothing, and the function is queued again the next night. A hit is never a match and never evidence for the `*` default on its own (D-28, D-33). It becomes a per-unit rule through a queue, `config/cflags-proposals.toml`.

Executor verbs (GSD executors or the owner, between nights):

- `uv run reverseapoc flags propose --from-attempts <run> [<run> ...]` (host): reads every sweep line of every attempt of the named runs (all runs when none is named) and turns each hit into a proposed per-unit rule in the queue, copying the C that hit to `build/flags/<id>/<unit>.c`. Each proposal names its unit's siblings, which the rule would bind too (D-32). A later hit of a unit that already has an open proposal is merged into it: its function's definition replaces that function's INCLUDE_ASM marker in the candidate, after the file-scope declarations (structs, typedefs, externs, prototypes, macros, includes) the definition uses in its own file that the candidate does not hold before that point. A declaration the candidate holds only further down moves up, so each is there once. When the two files declare one struct tag, typedef, extern or prototype differently, the proposal fails with a reason naming both files; merge those by hand. A re-run adds nothing for evidence the queue already holds.
- `uv run reverseapoc flags rebuild <ID> [<ID> ...]` (host): makes an open sweep proposal's candidate again from its evidence. For each function it takes the first hit whose declarations agree with the committed unit (its definition splices into `src/<exe>/<unit>.c` with no conflict), else the latest hit (owner ruling 2026-11-24, F-0013). The first function's taken `checks/NNNN.c` is copied, each other function's merged as above, and every hit stays evidence in its order. `flags propose` builds a proposal again the same way when a later hit arrives for a function whose queued C disagrees. It rewrites the candidate and its sha256 and voids any re-gate. Use it for a proposal merged before 2026-11-20, whose candidate lost the declarations of every hit after the first. Then re-gate it: `uv run reverseapoc flags rebuild F-0088`, then `docker compose run --rm -T build uv run --frozen reverseapoc flags regate F-0088`. A batch or owner proposal, a closed one and a proposal whose evidence is not a driver attempt's `checks/NNNN.json` are refused, and nothing is written.
- `uv run reverseapoc flags adopt <ID> [<ID> ...]` (host; owner ruling 2026-12-04): pins an open sweep proposal's candidate as it is after a hand merge, for the failures that say "merge them by hand" (a name two hits declare differently, a candidate that does not compile, committed C that cannot be spliced). Edit `build/flags/<id>/<unit>.c` by hand, then adopt it: the functions and rule come back from the evidence (the rules every hit shares; none shared is refused), every function must be defined in the candidate, keeps and siblings are read again, the sha256 is re-pinned, the re-gate is voided and the reason reads "candidate adopted by hand (flags adopt)". Then re-gate it in the container as above; the owner's `flags approve` and its gate still prove every byte. Do not run `flags rebuild` on an adopted proposal: it would remake the candidate from the evidence and drop the hand merge. A batch or owner proposal, a closed one and an unknown id are refused, and nothing is written.
- `uv run reverseapoc flags reject <ID> [<ID> ...] --by <owner> --reason "<why>"` (host, owner only; owner ruling 2026-12-04): closes open proposals, for example one whose functions all matched since under the base rule. The status becomes `rejected` and the reason reads "rejected by <owner> on <date>: <why>". A closed proposal, an unknown id, an id named twice and an empty reason are refused, and nothing is written. A later sweep hit for the unit opens a new proposal.
- `uv run reverseapoc flags propose --from-batch <results.jsonl> --cell "<flags>" --author "<who>"` (host, 07-48c): reads a `reverseapoc batch` results file under `build/` and turns the cell's exact records into one proposal per unit (`source = "batch"`, evidence the results file). The author is `reverseapoc lift`, `claude subagent (spike 011)` or `reverseapoc search`, one per run, so converter rows and agent rows go in separate batch runs. The candidate is the whole unit (the committed `src/<exe>/<unit>.c`, or its INCLUDE_ASM scaffold) with each row's C, the file the record names, at its marker, copied to `build/flags/<id>/<unit>.c`. A record that is not exact, a matched function, a cell equal to the unit's rule, a unit with a proposal in review and a duplicate (exe, unit, rule) are skipped with a reason; a record judged under other flags, a results file or source outside `build/`, a source changed since the batch judged it, a record that names no source (re-run `reverseapoc batch`) and an unknown author are refused, and nothing is written. Such a proposal still needs `flags regate` and the owner's approval. A `reverseapoc search` result that is exact under a cell other than the unit's committed rule, from a file that defines only its row, goes through this route: pass the `results.jsonl` beside its `best.c` with `--author "reverseapoc search"`. A result exact only under the committed rule has no queue path, because a cell equal to the unit's rule is skipped; that covers every unit already on `-oneatx`, since `search` then drops that cell and writes only the `committed` record, so `flags propose` refuses the file for having no record of the cell. It lands as a main-session gated commit, and whoever writes that commit's message adds the line `Matched-By: reverseapoc search` by hand: no tool writes it there. C from these tools lands only through the gate, as match commits (D-19).
- `uv run reverseapoc flags regate <ID> [<ID> ...]` (in the container, for objdiff-cli): re-proves each proposal on a copy of `src/`, under the committed rules plus the proposed one. Every matched function of the unit must still match and both EXEs must stay SHA-1 identical. It tries the file as written first, then D-28's reduced variant. It writes only the queue and `build/flags/`. Owner ruling R2 (2026-11-21): before the check, the committed text of every function the committed unit already defines (matched C) replaces the candidate's own definition of it, with the declarations it needs, and the whole unit is re-proven on that spliced candidate. The candidate file and its sha256 in the queue become the spliced text, so approve lands it; `regate.json` lists the functions spliced. A splice that cannot be made (the two files declare a name differently, or the candidate neither defines nor marks a matched function) fails the proposal with that reason and runs no check. Approve still refuses a candidate that changes matched C, as the backstop. Spike 014 (owner ruling 2026-12-08): the candidate also keeps the unit's functions in address order. A definition placed after a later row (a session that appended its function at the end of the file, as F-0021's did) moves to its INCLUDE_ASM marker's place, with the comment above it and the declarations it needs, so the unit compiles its functions in the original's order; the queue pins that text. `flags propose`, `flags rebuild` and `flags adopt` write the candidate in the same order. When the proposal's `rule` fails, the regate tries its `alternatives` in order and stops at the first that passes: that one becomes `rule` and every other rule, the failed one included, stays an alternative (F-0085 regates under its first alternative). The report and `regate.json` name the rule of each check run; when no rule passes the proposal keeps its rule and the first rule's failure reason, and `build/flags/<id>/cflags.txt` holds that rule.
- `uv run reverseapoc flags list`: the queue, with the functions, unit, rule, alternatives, siblings, evidence and re-gate status.

Owner-only verbs, run by the owner at a checkpoint and never by an agent:

- `uv run reverseapoc flags approve <ID> [<ID> ...] --by <name>` (D-12): lands re-gated proposals in the order given, each as one gated match commit (the rule in `config/cflags.txt`, the C, `status.csv`, the feed, the queue and the `docs/matching.md` row) with a `Flags-Approved-By:` line. It is refused while a drive runs. Owner rulings of 2026-11-21: each function the landing newly matches records the attempt number of its own hitting attempt (R1; the gate runs `gate EXE/UNIT --attempts 0 --attempts START=N ...`), and a function whose C rode along with a sibling's attempt records 0, like a hand-matched row. When several models wrote byte-identical C for a function, every one of them is a co-author (R3), and the function records the larger attempt number. An attempt cut off when its night stopped has no record in `progress/attempts.jsonl`, so its co-author comes from the model its `transcript.jsonl` init event names. A batch proposal's commit carries `Matched-By: <author>` in place of the attempts' co-authors and the driver's `Matched-By`, and its gate records attempts 0 (by hand): no driver attempt wrote its C, so `stats` never classes it unattended: `tool` when the author is `reverseapoc lift` (as for `Matched-By: reverseapoc twins`), `human-written` for any other author.
- `uv run reverseapoc flags default --rule <spec> --by <name>` (D-14, D-33): changes the `*` default only on D-33's evidence (3 or more functions matched under per-unit rules equal to the spec, each with a branch, a loop or 64+ bytes, from both EXEs and different 0x10000 regions). It pins every matched unit without a rule to the old default and runs `gate --all` before and after. `--evidence` prints the bar's inputs and verdict and changes nothing.

The batches so far are in [toolchain.md](toolchain.md#phase-7-flag-rules).

**Mechanics data.** The tier queue reads `config/mechanics.toml` and `config/mechanics-members.csv` (D-02, D-04). `uv run reverseapoc mechanics <verb>` keeps them:

- `mechanics write`: regenerates `config/mechanics-members.csv` from `mechanics.toml`, `functions.csv` and the call graphs of `orig/`;
- `mechanics check`: validates the committed files without game files (member rows, entries, the signed tier digests, the asm list sign-off);
- `mechanics status`: matched, partial and unmatched counts of each tier's must-match members, from `status.csv`, plus `held` (the unmatched members the queue holds for an asm-list ruling; they stay in every count, 07-44);
- `mechanics hubs`: candidate hub-rule numbers for a tier (D-22);
- `mechanics digest`: a tier's `members_sha256`, for its sign-off;
- `mechanics graph`: an EXE's call-graph report (edge counts, indirect calls, the largest cycles);
- `mechanics locate`: entry candidates in one EXE (rows referencing a string, an address or a range, `get_text` call sites, `int386_` callers; needs `orig/`);
- `mechanics asm`: proposes the D-23 list of hand-written assembly rows, which leave the queue, and (07-44) game rows with data-in-code evidence (`no-terminator`, `text-run`, `zero-fill`, `bad-decode`), proposed as `unclear` for the owner to rule.
- `mechanics splits`: every row of both EXEs that runs into the next row without a `ret` or `jmp`, with the evidence that tells a fall-through into the next function (the next row is called, tail-jumped to or has its address taken) from a label split (reached only by a jump table or a conditional jump), and a class per pair (07-45); evidence only, it writes nothing.

Each prints addresses, names and counts only.

## The GSD phase loop

GSD owns milestone and phase bookkeeping. Each phase in [the roadmap](#milestone-1-roadmap) runs:

| Step | Command | Output |
|---|---|---|
| Discuss | `/gsd-discuss-phase N` | `CONTEXT.md` |
| Plan | `/gsd-plan-phase N` | `RESEARCH.md`, `PLAN.md`, `VALIDATION.md` |
| Execute | `/gsd-execute-phase N` | `SUMMARY.md`, `VERIFICATION.md` |
| Verify | `/gsd-verify-work N` | `UAT.md` |

- A phase is complete only when its `VERIFICATION.md` passes; the checkbox in `ROADMAP.md` is just an annotation.
- Feasibility questions run as spikes with `/gsd-spike` (Given/When/Then, verdict VALIDATED, INVALIDATED or PARTIAL). Register each spike when its phase starts.

### Where superpowers fits

superpowers drives the work inside a phase:

- **brainstorming** during discuss, when a design question is open;
- **test-driven-development** during execute, for Python tooling (pytest for the LE reader, OMF converter, lints). For decompiled C the byte match is the test;
- **systematic-debugging** when a build or a match breaks;
- **verification-before-completion** before any "done" claim;
- **requesting-code-review** at the end of a plan, following [ceremonies.md](ceremonies.md);
- **writing-skills** whenever a project skill under `.claude/skills/` is created or updated, such as `watcom-decomp` (Phase 6) and `apoc-spec` (Phase 8). Owner rule since 2026-10-24.

When both systems prescribe a step, GSD's phase files are the record. `.claude/rules/workflow.md` states this split; re-check with `/gsd-health` after updating either system.

### Todo areas

Each todo in `.planning/todos/{pending,completed}/` has an `area:` line in its frontmatter, and one
that names its files has a one-line `files:` list. Both were added to every todo on 2026-11-18.
GSD reads `area:` with `^area:\s*(.+)$` and falls back to `general` when it is missing. It uses the
area for two things:
- `/gsd-capture --list <area>` filters todos by area;
- a todo whose area appears inside a phase's name or goal scores higher when todos are matched to
  that phase. For example, `specs` matches Phase 8, "Clean-room specs".

GSD parses `files:` only in the one-line form (`files: a.py, b.py`). It reads a YAML list as empty.
The values are free-form. Reuse one of these before inventing a new one:

| Area | Covers |
|---|---|
| `driver` | `reverseapoc drive`: audit, run records, preflight, containers, STOP handling |
| `budget` | `--arm-budget`, quota and meters per subscription |
| `harness-copilot` | Copilot CLI arms (Codex and agy faults also go under `driver`) |
| `hooks` | guardrail hooks and the drive write guard |
| `attempt-check` | `reverseapoc attempt` check output, budget and repeats |
| `stats` | `reverseapoc stats`, errata, attempt curves, request collection |
| `evaluation` | held benchmarks, matching nights that measure something, model comparisons |
| `picking` | the tier queue, the near-miss lane, pick lists, the hand-off board |
| `context-pack` | what a session is given: hints, signatures, structure, struct shapes |
| `search` | the permutation search, the slot model, candidate archives |
| `progress-page` | `tools/progress.py` and the published page |
| `ci` | GitHub workflows and verification records |
| `flags` | per-function flag rules and proposals |
| `functions` | `functions.csv` boundaries and splits |
| `twins` | UFO2P and TACP twin functions |
| `cross-build` | the installed build against the CD v1.00 build |
| `specs` | Phase 8 clean-room specs |
| `paper` | the arXiv paper and its research |
| `skills`, `tooling` | project skills; tool evaluations |

## Milestone 1 roadmap

Copied from the approved plan. Phases 1-2 are implemented first; 3-8 are planned later with `/gsd-plan-phase N`. Phases 7 and 8 were added by the owner on 2026-10-21.

| Phase | Goal | Verification gate (`VERIFICATION.md` must pass) | Spike (`/gsd-spike`) |
|---|---|---|---|
| 1 Hygiene and safety | GSD + plugins installed, `.gitignore`, key externalized, lean CLAUDE.md, docs skeleton, README, `.recomp.json`, design spec | `git ls-files` has no game file/key/`.env`; `/plugin` and `/gsd-health` clean; CLAUDE.md < 150 lines | none |
| 2 Container and target ingest | Docker image (uv, ninja, objdiff-cli, wibo, OW v2), hash manifest, Python LE parser with pytest | pytest green in container; parser reproduces the scanned layout of both EXEs | none |
| 3 Byte-identical round trip | KKND-style in-place page splice and whole-EXE rebuild | `cmp`/SHA-1 identical for UFO2P.EXE and TACP.EXE | iterated pages / fixup edge cases on the real files |
| 4 Compiler identification | mosura codegen probe + CLIB3R library match with owner-supplied Watcom 10.5/10.6/11.0 under wibo | version and default flags recorded in `docs/toolchain.md`, runtime modules match byte-for-byte | wibo 1.2.0 runs `wcc386.exe` for each version in Docker |
| 5 Split and first matches | Ghidra 12.1.4 + lastonesky LE loader, headless in the Docker image (own cached stage, OpenJDK 21), `omf2elf.py`, function split, `configure.py` -> ninja + `objdiff.json` + target ELF objects | one function per EXE compiles, matches (relocations checked), splices back, whole EXE still identical; objdiff shows 100% | objdiff diffs OMF-converted ELF cleanly (decides hybrid vs fallback) |
| 6 Reporting and agent pilot | `progress.py` + Pages + badge, `watcom-decomp` skill, hooks, decomp.wtf fork mode pinned at v0.10.6 with light patches, 3-5 attempt cap, driver-side re-verification | mosaic and badge live; 10 easy functions matched unattended, zero regressions, EXE identical; recomp.fyi and decomphub submissions done | decomp.wtf fork mode accepts the repo's stub convention |
| 7 Mechanics-first decompilation | `config/mechanics.toml` (OpenApoc checklist items -> functions), the Phase 6 driver at scale with claims and one owner of names, `readlint` for names, comments, types and constants, `reverseapoc stats` for the research metrics | every function in Tier 1's must-match set matches (objdiff 100%, relocations checked), every tier signed off (owner ruling D-05, 2026-10-26), both EXEs identical, zero regressions; `readlint` clean; coverage per checklist item on the progress page | locate the #997 tick-rate and training code from timer setup and strings within a time box |
| 8 Clean-room specs for OpenApoc | OpenSpec-format template and status ladder, `speclint`, `wikifetch` (MediaWiki API), `apoc-spec` skill, `docs/clean-room.md`, `specs/LICENSE` (CC0-1.0), community claim inventory, `docs/findings/` (bugs, cut content, cheats and easter eggs, Learning AI) | every Phase 7 mechanic has a spec that passes `speclint`, reaches `backed-by-matched-code` and has an owner review line; negative tests prove the linter fails | `wikifetch` reads one UFOpaedia table page with revid and numbers intact |

Cross-cutting task, opened as a GitHub issue in Phase 1: ask OpenApoc which build has UFO2P CRC32 `0x4749ffc1` (current Steam/GOG is `0xDBD3B41D`) before reusing any of their offsets.
