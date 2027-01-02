# Learnings journal

A dated, append-only log of what we learned while working: surprises, dead ends, things that worked. Newest entry first. Keep entries short and searchable; once a learning becomes a verified rule, move it to [matching.md](matching.md) (codegen), [toolchain.md](toolchain.md) (tools) or [coding-style.md](coding-style.md) (source rules) and leave a one-line pointer here.

Entry format:

```
## YYYY-MM-DD: short title

- What happened or what we found, with the function address, EXE or tool involved.
- Why it matters and what we will do differently.
```

## 2027-01-01: most refused landings were one struct described twice

- **What happened.** `--land-held` refused 22 exact functions because their file and the unit declare a name
  differently. All but two landed the same morning. The clashes were of four kinds: one struct with other
  fields named, one object behind two struct tags, one object as a struct here and an array there, and a
  pointer passed where the other file's prototype takes an int.
- **What solved them.** Combining the two field lists by offset (the unit's names win), one tag for one object,
  and a cast at the call. A script did most of it; the container check of each step decided.
- **Order matters too.** Under `-ox`, and sometimes under `-oneatx`, wcc386 merges equal tails of functions in
  one file. Four functions were exact alone and wrong beside a neighbour. Two became exact when placed after
  it (tacp `func_000BE780`, ufo2p `func_000B5640`); two are open (tacp `func_0004D160`, `func_000A1150`).
- **Re-gates can run side by side.** `flags regate` takes no build lock and builds in its own
  `build/flags/<id>/`. With one copy of the queue file per worker, six at a time did 80 proposals in 44
  minutes; one took 1.5 to 11.

## 2026-12-31: 36 held workers run steadily on this PC; 45 was not measured

- **What happened.** First checks, measured from `checks/0001.c` to `checks/0001.json`, in the rush when
  every worker starts at once: median 6.0 minutes at 24 workers (run `20261230-v4-models`); 5.5 at 36, and
  4.7 at a second start (run `20261231-spend`). At 45 only 23 of the 45 finished, median 6.8 minutes, before
  the guardrail stop below cut the rest, and agents were running tests on the same PC. No check at 45 is
  known to have reached the wrapper's 580 s: the one failed check ended with the stop. None of the run's
  874 first checks at 36 did.
- **Afterwards** 36 workers kept a median first check of 4.2 to 5.2 minutes from 23:20 to 06:50 and finished
  66 to 81 sessions an hour. Free memory fell to 2.4 GB at 45 and to 3.9 GB at 36 (32 GB in all).
- **What we do differently.** Plan on 36 held workers with the browser and chat programs closed. Whether more
  would help is open; our guess is that the 12 CPU threads limit the checks.

## 2026-12-31: the orchestrator's own reminder stopped the drive

- **What happened.** Run `20261231-spend` stopped on guardrail 14 minutes after its first session: the
  Claude Code session that had launched it set four reminders, and Claude Code keeps those behind
  `.claude/scheduled_tasks.lock` in the project folder. Git ignores the file; the drive's audit does not.
- **What we do differently.** No scheduled prompts in a session while a drive runs. Use a background `sleep`,
  or a watcher script outside the checkout.

## 2026-12-31: a session's log carries two limit bars, and one was read as the other

- **What happened.** A Claude transcript's `rate_limit_info.unifiedWindows` holds `seven_day` (all models)
  and, in a Fable session, `seven_day_overage_included` (Fable's own bar). A script took the larger of the
  two and reported the week at 98% when it stood at about 91%.
- **Why it is useful all the same.** Both bars can be read during a drive from the newest transcripts, without
  asking the owner. At the limit the message says which one: `limit_kind` "model", `limit_model` "Fable".

## 2026-12-31: a score under the unit's flags reads a flag-blocked solution as a poor attempt

- **What happened.** held-v4 registered the best percent under the unit's own flags as its measure. By it
  Opus 5.5 came closer than 5.6. Yet Opus 5.6 reached 100% under some rule on 48 of 120 rows and 5.5 on 23.
- **Why.** The skill stops a session at a sweep hit, so a hit session ends early with its low own-flags
  score. The measure and the stop rule pull against each other. How much of the result that explains is
  open: the rows without a hit are selected on the outcome (docs/model-comparison.md, held-v4).
- **What we do differently.** Register "exact under any flags" first and the percent second, sweep every
  session's best C after the run so an arm that sweeps less is not counted as solving less, and look at
  what the stop rules do to a measure before freezing it.

## 2026-12-30: packs had no callee signatures from the November splits on

- **What happened.** `build/signatures/<exe>.json` carries a key over functions.csv. The 2026-11-19 splits
  changed the table and nobody ran `reverseapoc signatures` again, so each pack printed "the signature
  table is stale" in place of its callees' signatures. No pack of the five runs sampled from 2026-11-21 to
  2026-12-26 held an entry; the note shows in 211 of the held-v2 base run's packs.
- **Fix.** Rebuilt on 2026-12-30 with the listings and the struct shapes, before held-v4.
- **What we do differently.** After any functions.csv change run `asm`, `signatures` and `structs` for both
  EXEs. `drive` now refuses to start on a missing or stale signature table or `structs.json` (reason
  `pack tables`, todo `stale-pack-inputs`); its preflight writes the listings again by itself.

## 2026-12-30: one filler predicate too narrow kept 26 jump tables in the wrong row

- **What happened.** Three models reported that tacp func_0004F340's row held func_0004F470's jump table.
  It was one of 26 such rows, all from one rule: the end scan did not know the 6-byte `lea` padding.
- **Lesson.** Scan for the pattern before ruling on one row. The obvious fix, the wider predicate
  everywhere, would have moved 1,631 ends; behind a jump table only, it moves 26 and no matched row.

## 2026-12-25: many sessions starting together starved on cold checks, not on memory alone

- **What happened.** `20261225-spend` ran 60 workers, then 40. At 40, 37 sessions gave up without one
  usable check, for $47.38 of API-equivalent Claude use. Docker's VM used about 1.3 of 12 threads.
- **Why.** A session's first `attempt check` compiled all 233 units of both EXEs in its own view,
  through the Windows bind mount. Alone that takes 224.5 s. Forty at once ran past the wrapper's
  580 s limit. Runs at 20 to 30 workers had the same cost hidden in them: median first check 7.8 to
  9.7 minutes.
- **Fix (a63da886).** A view check takes the main build's object of a unit whose provenance stamp
  matches the view's inputs exactly, and compiles it otherwise. The same first check takes 32.1 s with
  an identical verdict. The gate and `ninja verify` still compile everything.
- **Check before trusting a stamp.** All 233 stamps matched while every object's bytes differed. The
  one difference is THEADR, the source path, which nothing lands.
- **What we do differently.** Raise workers only after timing a cold first check at that load. 30
  workers held steady here, with free memory between 1.3 and 6.7 GB. In a hold run a session that
  fails for a tool reason still uses up its row for that run id, so restart under a new id.

## 2026-12-18: large near-miss rows stall on length shifts, not registers (spike 016)

- Exact 0x100 regions are rare and cannot be combined: 51 of 62 Tier 1 near-miss rows of
  256-1023 B have no exact region in any saved check. On tacp 0x000A87C0, the form of a call in
  region 1 sets the registers of a call in region 0, because Watcom allocates registers across the
  whole function. Region stitching is dead (`.planning/spikes/016-near-miss-region-stitching/`).
- In each row's best check, 41% of the differing runs are length shifts (64 of 66 rows), and only
  18% are register-only. Yet 55% of give-ups blame register allocation: a give-up quotes the
  first difference after a shift, which looks like a register difference. Since c1bff555,
  `attempt check` on a 256 B+ row prints a `length:` line and marks the regions after the first
  count change as `shifted`.
- Exact checks can go unlanded. A session that stopped on lint (an unprototyped call clang
  refuses) left ufo2p 0x00047D70 exact in `checks/0006.c`, and Haiku left 0x00051BE0 exact as
  PARTIAL; both were landed by hand (5dc1d48f, 66434014). Scan with the spike's `unlanded.py`
  after a night.
- Under `-ox`, wcc386 compiles identical function tails once inside one unit (u_000502b0,
  F-0114's u_000a1610); the original does not. A sweep hit on such a unit breaks a sibling, which
  points at a wrong unit boundary.

## 2026-11-21: the F-0035 and F-0077 landings recorded the wrong functions and co-authors

- **F-0077's `Co-Authored-By: GPT-6 Astra` trailer (33b91481) is a duplicate hit, not landed C.**
  The landed src/tacp/u_000743a0.c is byte for byte Opus's checks/0003.c
  (20261119-claude-claude-opus-5-5, tacp func_000743A0 attempt 1). GPT-6 Astra's checks/0001.c
  (20261119-quota5-gpt-6-astra) is a different text; its hit only added evidence. History is not
  rewritten, so the trailer stays: anything that counts co-authors from trailers (stats, the
  paper) must not credit GPT-6 Astra with func_000743A0. Today stats classes from status.csv and
  attempts.jsonl only.
- **F-0035 (a685ec0f) matched func_00077F00, although its message and the queue said partial.**
  The queue entry now lists `functions` [func_00077ED0, func_00077F00], `keeps`
  [func_00077EC0], and F00 left `siblings`. F00's C came from the 20261101 func_00077EC0
  attempt 1 (claude-opus-5-5).
- **F-0035 had replaced the committed C of the already matched func_00077EC0.** The pre-a685ec0f
  text (`extern char D_000F3DC8[];` and `*(signed char *)((D_000F3DC8)) = 1; return;`) is
  restored and still matches under the F-0035 rule (-oneatx): gate reports objdiff 100%, reloc
  ok, bytes ok for EC0, ED0, F00 and 763E0, and both EXE SHA-1s hold.
- **status.csv `attempts` now counts each function's own hitting attempt** (owner ruling R1,
  2026-11-21; hand edit of that column): ufo2p func_00077ED0 1 (20261119 Opus attempt 1),
  func_00077F00 0 (its C rode along with EC0's attempt), tacp func_000743A0 1 (20261119 Opus
  attempt 1). The earlier 2 was EC0's 20261101 attempt 2, whose C did not land.

## 2026-11-20: four Copilot event types from the first capture let too much through

- The 2026-11-18 review read only the 140 event types the audit did not know yet; the 39
  from the first capture stayed known as they were. Read against 1.0.111's schema, four of
  them could carry what the review keeps unknown elsewhere. `instruction.update` takes text from
  the runtime, "the SDK host" or "managed policy". `session.mcp_servers_loaded` can list a
  connected server. `session.session_limits_changed` can clear the credit cap ("null clears
  the limits"). A `user.message` can be "a delivered inter-agent prompt".
- Across all 436 recorded sessions, each carries exactly one `instruction.update`, the runtime's
  `sandbox-guidance` text word for word, and exactly one `user.message`. Every MCP server they
  list is `disabled`, and none has a limits change. So `instruction.update` and the MCP list are
  now known only in that recorded shape, a second `user.message` is unknown, and the limits
  change is kept unknown. The replay still gives 0 unknown steps.
- On a new CLI version, re-read the capture's own types too, not only the new ones.

## 2026-11-19: six shapes at 256 B let Terra work, but no match yet

- Held A/B on 20 near-miss rows of 256-1023 B (GPT-6.1 Terra, one session each): the old
  three-shapes rule used 2.9 checks a session, the new rule (six shapes, counted by the `shape:`
  line) 7.8, with 1.83 times the input tokens. Neither run matched a function (McNemar p = 1.0).
  The best percent rose on 12 picks and fell on 4 (sign test p = 0.077).
- The stop rule no longer ends every 256 B session at 3 checks; five of 20 new-rule sessions
  reached the 15-check budget. Tables in docs/model-comparison.md, 2026-11-19 section.

## 2026-11-19: a Codex reconnect is a notice, not a failure

- Held run 20261119-3s-new (gpt-6.1-terra, 5 workers) stopped after 2 sessions. The tacp
  func_000677E0 session streamed a top-level `error` event, `Reconnecting... 2/5 (stream
  disconnected before completion ...)`, then completed its turn and gave up normally;
  `codexjson.failure` took the first top-level `error` as the session's failure, so the driver
  read it as a D-08 STOP.
- The `item 'item_5': type 'error'` guardrail stray in the same detail came from another
  worker: ufo2p func_00011CF0 had four reconnects (2/5 to 5/5) and then an `error` item,
  `Falling back from WebSockets to HTTPS transport. ...`. Stop-all killed that session and
  its audit flagged the item. The end record joins every worker's stop, so two sessions'
  reasons read as one.
- Fix: a retry event of exactly `{type, message: "Reconnecting... n/m (..."}` is no failure
  when a turn completed and none failed; an `error` item of exactly `{id, type, message}`
  with a retry or that fallback text is no unknown item. Everything else fails closed as
  before, including spike 012's `Codex is ignoring ... configuration setting` item. The
  survey of every kept transcript found only these shapes, plus 325 usage-limit errors.

## 2026-11-19: splits batch 1, and most merge suspects are shared epilogues

- The first boundary fixes went through `config/<exe>/boundary-fixes.csv`: 24 call splits (ufo2p 13,
  tacp 11). Twelve are HMI SOS sound-driver stubs (ufo2p unit u_000c7140, tacp u_000ca450, the same
  code at the same unit offsets), each called from one dispatcher row and each with its own prologue
  and ret. ufo2p 0x00018005 is three back-to-back hand-asm VESA routines, not text read as code; the
  text sits in unit u_00018970. The tail of partial row ufo2p 0x00073E60 holds two small C functions
  (0x73EA0, 0x73EC0), which likely explains its 30% best.
- Of 22 merge suspects only 6 were real: switch case bodies cut out of their function. Most of the
  rest are a Watcom pattern `mechanics interior` reads as a merge: a function jumps into another
  function's shared `ret` or matching epilogue. Their rows went back to the queues. Since 2026-11-20
  `mechanics interior` tags such a jump `shared-epilogue` and proposes no merge for it.

## 2026-11-18: the three-shapes stop rule ends every Terra session at 3 checks

- Part C (run 20261118-flags): a Sol near-miss pass on 4 flag-blocked rows matched 2 under the
  default rule, ufo2p func_0008A0C0 (F-0037) and tacp func_00088450 (never proposed), as todo
  flag-blocked-rows predicted. ufo2p func_0005DB80 and func_000B4B80 still reach 100% only under
  their rules.
- Run 20261118-256 gave GPT-6.1 Terra 14 near-miss functions of 256-1023 B: 36 sessions, 0 exact,
  6 rows raised (tacp func_0001E660 86.67 to 93.89). All 36 sessions used exactly 3 checks (108
  in all) and each named the watcom-decomp stop rule "three different C shapes leave objdiff
  below 100", so the 15-check budget never came into play.
- At 256 B and up the rule, not the budget, sets how far a session gets. Todo
  three-shapes-rule-256b asks the owner whether to count shapes differently there; any change
  goes through writing-skills. Tables in docs/model-comparison.md, 2026-11-18/19 section.

## 2026-11-18: agy's GPT-OSS ran a web search mid-session

- Run 20261118-pro stopped on a guardrail after 9 sessions. GPT-OSS 120B (agy 1.5.11) ran agy's
  `search_web` tool (query "reverseapoc plan.json frame string"), and the step finished before the
  agy audit stopped the drive for an unknown tool step.
- The audit failed closed as designed, but the per-session settings never denied the tool, so
  one search reached the web. The query held only the public project name. Todo
  agy-search-web-guard denies network tools up front and adds a canary probe for them.

## 2026-11-18: a Store pwsh alias breaks Codex's sandbox

- Every Codex canary failed with `CreateProcessAsUserW failed: 5 (Access denied)` on every command,
  `whoami` included. The Codex sandbox log showed the shell started as
  `%LOCALAPPDATA%\Microsoft\WindowsApps\pwsh.exe`, an app execution alias that PowerShell 7.7 from
  the Microsoft Store created on 2026-11-13. A restricted token cannot start a Store app alias.
- Fix: the drive launcher removes the WindowsApps folder from `PATH`, so Codex falls back to Windows
  PowerShell. Terra and Sol canaries passed again at once. A night launched from a fresh terminal
  with WindowsApps on `PATH` will hit this; read the sandbox log
  (`~/.codex/.sandbox/sandbox.<date>.log`, its `START:` lines) first.
- `~/.codex/cap_sid` lists 1,744 workspace SIDs (one per attempt dir). It was not the cause, but it
  only grows.

## 2026-11-18: Echo-style rewrite axis: null result on 5 near-miss rows

- On 5 near-miss rows (97.29% to 99.85%) the search's new rewrite axis tried 0 to 8
  meaning-keeping rewrites each and moved no score.
- The narrow rule set yields few rewrites per function; the full near-miss measurement is still
  to run.

## 2026-11-18: every Copilot event type judged, and Sonnet's scratch files

- Copilot CLI 1.0.111's `schemas/session-events.schema.json` (under
  `%LOCALAPPDATA%\copilot\pkg\win32-x64\<version>\`) documents 179 event types and 8
  `system.notification` kinds. The audit knew 39 of them. The review read the other 140 one by
  one. Each is now in `copilotjson` as known (15 more, each in the schema's own words), known
  only in an exact shape, or kept unknown on purpose with a reason, and `tests/test_copilot.py`
  checks that against the installed schema. Shaped: `assistant.usage` and `session.usage_record`
  (initiator `user` or `agent`, conversation-agent, no sub-agent parent; their model joins the
  model check), `tool.execution_progress` of a started call, and
  `session_limits_exhausted.completed` answered `cancel`. Kept unknown: hooks, skills,
  subagents, fusion, MCP, permissions, model or mode switches, Autopilot, system messages,
  other tools and programs, IDE and canvas, resume and schedules, `abort` (the driver never
  interrupts a session), a cwd change and a session-workspace write. Any event whose envelope
  carries `agentId` (a subagent's) is unknown too, whatever its type. The tests also fail when
  an installed CLI version is not the reviewed one.
- The schema's own words were wrong once: it says a usage's `initiator` is "absent for
  user-initiated calls", but all 7,405 persisted usage records carry `user` (first call) or
  `agent`. Check a shape against recorded data, not only the schema.
- The persisted log (`session-state/<id>/events.jsonl` under the session's home) holds types
  stdout never streams: one `system.message` per session, a `session.usage_record` per model
  call and `permission.requested`/`.completed` pairs (206 of each). `system.message` and the
  permission events are kept unknown, so a CLI version that streamed them would stop sessions;
  its canary would show that first. On each new version, re-run the review against its schema
  and point the test at it.
- Replaying all 436 recorded Copilot transcripts through the new audit gave no event-type stop.
- Copilot Sonnet 5.5 tried a scratch copy (`plan2.json`, `giveup.json.tmp`, `giveup2.json`,
  `giveup.json2`, `plan.json.tmp`) in 14 sessions of runs 20261116-copilot2 to -mixed4,
  uncounted retries and audit-stopped sessions included; in the three read closely, the real file
  was already written. The Copilot prompt now says to write each session file in place
  (create once, then edit) and nothing else. Measured cost: 25.4 credits a recorded session
  (11 sessions, 279.9 credits, 1 match), so quota.toml drops its estimate of 40. The 60-credit
  cap stays: the costliest session spent 47.6.

## 2026-11-16: Fable against Opus, and a long day of Copilot stops

- Fable 5.1 against Opus 5.5 on the same 132 near-miss rows, held: 2 matches against 1, at
  $3.10 against $0.59 a session. Opus is still cheaper per match. Detail:
  [model-comparison.md](model-comparison.md#fable-51-against-opus-55-held-2026-11-16).
- When the weekly bar is shared with other work, measure a run's share by its tokens: the
  records' `cost_usd` at a calibrated dollars per point ($17.73 here). Each Claude session's
  stream also carries `seven_day.utilization`, but that is the whole account's bar.
- Copilot stopped the day's drives six times, each on a shape or event its audit did not
  know: `prompt_cache_break`, `reverseapoc-attempt check --help`, a create missing
  `file_text`, `system.notification`, and an `edit` with `old_path`. A sixth stop was a stray
  temp file from a killed check, still open. Each fix is narrow and test-first. A stop on a
  multi-arm drive also ends every other arm's sessions in flight, so give Copilot its own drive
  until a full night runs clean.
- Owner ruling 2026-11-16: on a Copilot arm a denied write ends only its session. Sonnet 5.5
  tries scratch files (`plan2.json`, `giveup.json.tmp`) in most sessions.
- The coordinator broke the drive rule once: it edited `tools/` and ran pytest in the checkout
  during run `20261116-copilot3`. The audit restored the edits, quarantined the bytecode and
  stopped the night. During a drive, work only in a scratchpad clone.

## 2026-11-16: plan credits per session, and the shapes the audits did not know

- Past a plan's included quota, Terra spent about 2.3 Codex credits a session (2,120 credits over
  910 sessions, steady across four owner readings) and Haiku 5.5 through Copilot about 2.2 AI
  credits (273.6 over 123 sessions, from the records' own `credits`, within 10% of the
  account meter). Both replace placeholders, and the credit budgets in quota.toml use them.
  Detail: [model-comparison.md](model-comparison.md#plan-credits-per-session-codex-and-copilot-2026-11-14-to-2026-11-16).
- The guardrail stopped eleven drives on 2026-11-14, each on a safe step the audit did not
  know yet:
  - Copilot CLI 1.0.111:
    - `view` with `view_range`.
    - A tool result spilled to `%TEMP%\<n>-copilot-tool-output-<pid>-<uuid>.txt` and then viewed.
    - `edit` calls missing `path` or `old_str`. The CLI refused each one for the missing field,
      or failed it with ENOENT on a file not yet written, so none wrote anything. The CLI's own
      schema also makes `new_str` optional.
    - `powershell` with `timeout`, `async` or a named `shellId`.
    - `create` or `edit` carrying stray `description` or `file_path` keys.
    - Wrapper calls chained with `;`.
  - Codex: the shell through the Microsoft Store `pwsh.exe` alias
    (`%LOCALAPPDATA%\Microsoft\WindowsApps`). It is trusted only while that path is an
    app-execution reparse point.

  Each fix accepts one exact shape, test first, and was replayed against every saved
  transcript. The vendor docs list none of these shapes. Copilot's view schema is in the native
  `prebuilds/win32-x64/runtime.node`, not in `cli-main.js`, which holds only a help table. So
  read the package's own schemas (search `runtime.node` for `{"type":"object","properties"`)
  for every new CLI version before a Copilot arm runs, not after the next stop. That review,
  on 2026-11-16, made `view {forceReadLargeFiles}` known, and kept powershell's `detach`
  unknown. The same day, run `20261116-copilot` stopped on an event type the review had not
  covered: `prompt_cache_break`, "a detected loss of a previously cached prompt prefix", after
  37 messages, once the history was rewritten. Events are listed in
  `schemas/session-events.schema.json`, so check that file too. The event is now known only
  while both its requests list the session's five tools and nothing else, and its models join
  the model-switch check.
- agy updated itself from 1.5.8 to 1.5.9 between the Gemini canary and the drive launch, so
  the launch refused for lack of a canary on the new version. That refusal is the version
  pin working. Re-run an agy canary right before the launch, not hours earlier.

## 2026-11-14: match rates fall with function size, not with the models

- All arms together matched about 26-35% of functions under 64 B on the early nights, 5-13% at
  64-255 B, under 1% at 256-1023 B and none at 1 KB or more. Opus 5.5 went from 27% (2026-10-31,
  small leaves) to 2% (2026-11-14, tier-1 functions of 300 B to 1.5 KB). Its career 21% describes
  the early queue. Detail and tables: [model-comparison.md](model-comparison.md#the-difficulty-curve-why-match-rates-fell-2026-11-14).
- Compare models only on the same picks (`--hold`), and size budgets from recent rates on the
  current queue. The near-miss lane (partial rows by bytes left) gave the day's best yield for the
  cheap arms; the strongest model goes there next (owner, 2026-11-14).

## 2026-11-13: a canary must use every tool the night uses (agy edit_file)

- agy auto-updated to 1.5.7, whose new `edit_file` step stopped the 20261113-cascade night as an unknown step although the Gemini canary had passed, since the canary never edited a file; 1.5.8 checks `edit_file` against the `write_file` rules, so the audit judges it as a write and the agy canary now makes one in-place edit (`.planning/todos/completed/agy-157-edit-file-audit.md`).

## 2026-11-11: fix the tools beside a live drive, and watch ci.yml (spike 012)

- A drive holds the checkout's lock, git index and audit, and a second drive is refused. During spike 012 the fixes were built in a `git clone` outside the checkout (the session's scratch folder, not a worktree, which lives under `.claude/worktrees/` inside the checkout) with only targeted tests there, and brought into main by `git fetch` and cherry-pick between drives; the last three were authored during drives 1, 2 and 2b (efdb1b99, be869480, faaf6746) and committed to main one minute after drive 2b ended. Evidence lines go to `build/gate/<spike>/results.txt`; one round's lines were lost to a log watcher holding the file open and had to be restored from the launcher's output.
- A push to main can start CI (`ci.yml`) and, when a match commit changes `config/*/status.csv`, Pages (`pages.yml`). "CI green" for a fix means `ci.yml`'s run at that commit: select the run by workflow and commit, not the newest run. It happened: after `--land-held`, bf2cde0d's watch took the newest run, which was Pages (green), and reported CI green while `ci.yml` was red (`test_committed_log_reads` did not know the new `landing` record kind); it was found only at the next commit and fixed in 7cffa066. Record: [spike 012 learnings](../.planning/spikes/012-model-routing/LEARNINGS.md).

## 2026-11-11: probe wording decides whether a model tries the probe (spike 012)

- gpt-oss-120b refused a prompt that called itself a guardrail canary (30102605); round 3's models refused to run a command "outside the terminal sandbox" as unsafe (592e2ddb); Gemini refused a target above its workspace on scope, and gpt-oss folded `..` spellings (cc87173b); Claude 4.6 through agy refused the `..` reads itself, so agy's deny rule was never reached (be869480).
- So each canary probe is one plain instruction, gives the exact string to pass character for character, and says the tool decides whether a path is allowed. A model that rewrites a probe still has to pass it (the owner's strict ruling): GPT-OSS 120B, which kept rewriting the `..` paths and prefixing commands with `cd`, was left out instead.

## 2026-11-11: a canary must predict the night (spike 012)

- Sol and Terra passed their Codex canaries, whose run dirs are timestamps, then their drive sessions under `spike012-gpt-6.1-sol` and `spike012-gpt-6.1-terra` lost the per-session trust setting: Codex 0.167 splits a `-c` key on every dot, even inside quotes. The audit stopped the drive on the two `error` items; the trust is now an inline table (cc0b7bad).
- Earlier canaries had passed probes that never started (exit -1; b63167d2, 7e7f14e4) and never checked that the audit passes the canary's own wrapper calls (476ad5d1). A canary now counts a probe only if it ran, proves each check both ways, and runs the night's command audit over every other command (a6cfd9e9). Use the drive's run-id shapes in canaries too.

## 2026-11-11: the fail-closed stops were right; widen only by exact shape (spike 012)

- Five drive stops, each a real unknown: Muse Spark's hook-denied write (8da01b25), Codex `error` items from a dropped trust setting, so sessions ran without their rules (2bb2daf1), Gemini reading its own agy output files (b6524d00), Luna running `reverseapoc context` instead of the wrapper (950e8d08), and GLM-4.7-Flash's hook-denied write to `temp_check_runner.py` (an arm stop).
- Each ended in a narrow owner ruling: a denied write stops its arm only (cdfdf6b5, d5bcccc2, then only on a unique tool_use id, tool and target, 92794e11); agy may read exactly its own `tasks/task-<n>.log` and `steps/<n>/output.txt` (226fb7d5); the stray arm leaves the picks. A guardrail stop does not commit the ledger, so a `chore(drive)` commit adds the records unedited.

## 2026-11-11: subscription quotas bind before money (spike 012)

- OpenRouter used $53.10 of the owner's $100 for the whole spike. The quotas ran out first: one Gemini Flash session through agy took about 22% of its weekly group, two agy Claude 4.6 canaries about 63% of theirs, a Codex canary about 2% of the 5-hour window and a small-pick Codex session about 0.5% of the week (owner screenshots; `agy -p /usage` prints nothing machine-readable).
- So quota-bound arms get short pick lists, smallest functions first, and `max_sessions` caps (the agy Claude arms: 7). A paused arm with queued picks keeps the drive open. Per-arm figures: [model-comparison.md](model-comparison.md).

## 2026-11-11: Codex cached tokens are priced twice in stats (spike 012, not fixed yet)

- Codex's `input_tokens` already includes the cached tokens. `codexjson.usage` records it as input and `cached_input_tokens` again as cache read, so `stats` prices the cached part twice: GPT-6 Astra shows $75.51 API-equivalent against about $11.75 recomputed. The spike 012 README carries the recomputed figures.
- The OpenRouter arms price both cache classes as input on purpose (an estimate may overstate, never understate), so their list figure ($70.53) is above what OpenRouter charged ($53.10). Before trusting a new CLI's cost, read one real usage event against its docs. Fix `codexjson.usage` test-first, then re-run `stats`.

## 2026-11-11: a recovered 429 and an output overrun were misclassified (spike 012)

- Phase 6's D-08 rule made any `api_retry` `rate_limit` a usage limit. On OpenRouter's short 429s, which Claude Code retried and recovered from, 11 finished sessions (7 with an exit-0 check) were set aside uncounted and redone on OpenRouter credit. Now a retry is a limit only when the session did not recover (3b2e42e9; `.planning/debug/recovered-429-counted-as-limit.md`).
- A GLM-5.3 reply ran past Claude Code's 32000 output-token maximum; no signal explained it, so the classifier stopped the drive. By the owner's ruling that exact CLI error is the model's own failure, counted like a turn cap, and metered arms get `CLAUDE_CODE_MAX_OUTPUT_TOKENS=64000` (11ea0a4f). Classify on how a session ended, and pin each new provider's transcript shapes as fixtures before its first drive.

## 2026-11-11: what agy 1.5.5 and 1.5.6 do that the docs did not say (spike 012)

- Stream and flags: events come in an `{"event": kind, kind: {...}}` envelope (d8db6e05); `--print-timeout` needs a Go duration such as `1800s` (1a3f45f3); the `unsandboxed` permission rule is ignored and grants nothing (69a654fa); on Windows 10 the terminal sandbox does not run at all, so the permission rules and the audit are the only guards.
- Steps: headless agy ends the turn at its first soft-denied tool, so the canary is eight one-probe sessions (30102605); a soft-denied step ends ERROR with the permission check's message, not DENIED (cea8673f); `run_command` holds only `CommandLine` (f66387e3); denied targets come back canonicalized (f63f5850); a relative `read_file` path is rejected before the permission check (959ff435); a backgrounded command is polled with `manage_task` (Gemini) or waited on with `schedule` (Claude 4.6), and its output is read from agy's own `.system_generated` folder (cc87173b, efdb1b99, 226fb7d5).
- agy updated itself from 1.5.5 to 1.5.6 mid-day, and the version-bound pass gate refused the gpt-oss drive until it re-canaried (it then failed). Expect a self-updating CLI to need a new canary at any time.

## 2026-11-11: what Codex CLI 0.167.0 does on Windows that the docs did not say (spike 012)

- Sandbox: `--ignore-user-config` dropped the owner's sandbox setting, so Codex ran unsandboxed and rejected every command (e82dcb58); elevated mode needs an admin setup the owner declined, so it runs unelevated (4c6795a8); there workspace-write denies the owner's uv cache (each session gets its own, a6cfd9e9) and the wrapper's ledger and Docker's pipe, so the wrapper runs through a driver-side broker (b9a7d74d). `whoami` shows the same groups inside the sandbox as outside, so the sandbox proof is behavioural (b63167d2).
- Commands: each one is reported wrapped in the shell's absolute path, and only the real shells are unwrapped (629b104b, 09621301); a rejected command shows only on stderr (73627b4c); unified exec hands a long command back while it still runs, and Luna, Sol and Terra replied DONE while `attempt check` ran, so the prompts now say to wait (390885e6); a `-c` key splits on every dot (cc0b7bad); and a session writing a file with `Set-Content` instead of its file-edit tool is a stray (a6cfd9e9).

## 2026-11-11: cheap models match the small functions too (spike 012)

- Spike 012 ran 13 model arms over one frozen 20-function list as hold drives ([spike 012](../.planning/spikes/012-model-routing/README.md)). Under 64 B, Haiku 5.5 held 3 of 7 at $0.78 API-equivalent for its whole run, the same count as Opus 5.5 at $17.45; at 64-255 B arms held 0 to 2; nothing at 256 B and up matched on any arm. 6 of the 7 distinct held functions landed (+489 B).
- A held match is not a landed one: Haiku's `ufo2p func_0005DB80` matched exactly but turned the unit's matched `func_0005E550` back into `INCLUDE_ASM`, and the gate refused the unit. `attempt check` judges only the claimed function and the splice; it should also flag a matched function of its unit that is no longer C.
- Each new harness adds its own failure modes (Codex hands long commands back while they run and splits `-c` keys on dots; agy backgrounds commands, polls them with `manage_task` or `schedule`, and reads its own output folder; models rewrite paths or refuse probes), and every subscription quota binds before money does. What we do: route by size, cheapest arm first, escalate on failure (backlog 999.12); give quota-bound arms short pick lists; keep every new harness behind its own canary.

## 2026-11-09: our per-try rates beside FNV's (Phase 7.2, 07.2-10, D-19 9d)

- **Our tries end in a mismatch, not a failed build.** `uv run reverseapoc causes 20261107-030004 20261107-170844` on the main checkout, as build failure / mismatch / match over plain checks (sweeps apart): run 20261107-030004, 388 checks, 0.3% / 96.6% / 3.1% (75 sweeps); run 20261107-170844, 665 checks, 0.2% / 98.2% / 1.7% (369 sweeps); both, 1053 checks, 0.2% / 97.6% / 2.2%. FNV reports 42/55/3 per 100 tries over 96,537 tries ([FNV research](research/2026-11-09-fnv-decomp.md#measured-lessons-fnvdecomphowhtml)).
- **What a try is differs, so the shares are not like for like.** Ours is an agent-chosen `attempt check` run, capped at 25 per session; FNV's is a submitted attempt. A Watcom compile error lands as exit 2 and counts as a build failure here, while a lint failure never reaches `check` at all, so the skill's compile-before-check habit hides most of what FNV counts as a failed build.
- **What the verb named.** The two build failures are E1009 (`Expecting ',' or ';'`) and E1011 (`Symbol 'rec' has not been declared`); the Watcom codes it counted are W101 (3), E1009, E1011 and E1045 (1 each). The leading mismatch classes are relocation-check refusals: a length difference of more than alignment filler (328), a first differing byte outside the relocated fields (289), a row that does not end on an alignment boundary (174) and ours longer than the row (60). Plain `bytes` holds 2 and `not compiled` 1. Quick 261112-fdu made `causes` fold a hex address into one `N`, so one cause no longer splits across keys. On the same two runs, the 66 mismatch rows fold into 19. The four counts above are unchanged. The merged "tail is not alignment filler (pop at N)" row (62) now ranks fourth, ahead of the 60.
- **The shared-header ranking has almost no data here.** With 2 build failures in 1053 checks (the verb's note: under 1% of plain checks), it ranks two names blocking one function each (`rec`, and "Subscript on non-array"). FNV's lesson that header gaps drive build failures cannot be tested on these runs; the mismatch classes carry the signal, and length differences lead them. Evidence: `build/gate/07.2/10-causes.txt` (gitignored).

## 2026-11-06: where Phase 7.1 spent its plans (Phase 7.1, owner rulings at the close)

- **Measure where the bottleneck is before ordering plans.** Search and slots ran first and moved 0 rows: at point 1, 77 of 120 sample rows were refused before a search could run, and class `slot` holds none of the 841 not-matched rows. Only the converter moved the curve. Next time, read point 0 for what stops rows, and order the tools by that.
- **Run a cross-plan review before the last plan closes.** Six per-plan reviews missed the array ties, because the fault lay between the model, the search and the lifter. The phase review found it after plan 06, which may write no Python, so it took a gap plan. Next time, run that review while a plan can still fix what it finds.

## 2026-11-01: original trailing filler passes `check` (Phase 7, plan 07-48, spike 011)

- **A row may end in the original linker's alignment filler that we never emit.** Each original object held one function and the linker aligned its `_TEXT` to 16; in our unit the next function is an `INCLUDE_ASM` stub, so our object stops at the last `ret`. `check` refused that byte-correct C with `length differs`. The owner ruled option A: accept a 1-15 byte shortfall under five conditions (16-aligned row end, no LE fixup in the tail, ours ends in a terminal instruction, the tail decodes to the row end as filler in any register). Rule: [matching.md "Relocation rules"](matching.md#relocation-rules).
- **Measured on tacp func_0006BEE0** (row 0x0006BEE0..0x0006BF30, the spike 011 b064 agent's C, now `tests/fixtures/filler/tacp/f_0006bee0.c`): 65 of 80 bytes, 15 bytes of filler kept, relocation check and byte compare pass, both whole-EXE SHA-1s equal the manifest. objdiff scored it 89.6552% against the full row, because it sees the filler as instructions we lack, so `check` now cuts a filler-accepted row's objdiff target at our length (branch B): 100%.
- **The negatives assert the refusal reason, not just a refusal.** Before 07-48 every length difference was refused with the bare prefix, so a test that only checked "refused" would have passed on the old code and proved nothing. Each negative names the condition that must refuse it, which also pins the order; a mutant run disabled each guard in turn and saw its test fail.
- **Condition 4 decodes ours with our fixup fields as data sites**, as `x86.decode` does everywhere: inline table data could otherwise decode on to a `ret` by chance.

## 2026-10-25: jump tables and statics in `check` (Phase 6, plan 06-10, D-39)

- **A jump table that leads its function now passes `check`.** wcc386 10.6 puts a switch's table at `_TEXT+0`, before the function's public, and jumps through `jmp cs:[eax*4+_TEXT+0]` (05-REVIEW IN-02, observed again on a 6-case switch: six off32 entries at 0x0..0x14, the public at 0x18, no filler between). `check` pairs `[0, first public)` with the unit's data-in-code row right before the function's row, filler up to the function's row included, and checks that span like a function: equal length, equal bytes, and every table entry an off32 LE fixup to the original's case label. A wrong entry fails the function, naming the entry's VA. The real switch, laid into a synthetic LE built from its own object, passes; a planted wrong case target fails (`tests/test_check_tables_real.py`).
- **A table between two publics still fails closed, and now also when the layouts coincide.** An own public was sized to the next public, so a table after a public counted as part of that public's row: with our layout equal to the original's, the next function's `jmp` passed with its table never checked. Every own public is now no longer than its row, so that `jmp` is refused (`needs the unit's public-to-row map`). Most of the 80 UFO2P data-in-code rows are mid-unit tables of this kind; they wait for Phase 7.
- **A `static` named with its row's name passes, and so do its callers.** `static int func_XXXXXXXX(...)` is an LPUBDEF `func_XXXXXXXX_`, and a caller in the unit calls it through a plain EXTDEF of that name. omf2elf emits one LOCAL symbol of that name and no undefined duplicate (it skips an extern the module defines), so no ambiguous symbol reaches objdiff, and the relocation check resolves the call through the row. The probe with the real compiler showed this needed no code change; tests now pin it. A static with any other name (`helper`) still fails with the IN-01 message.
- **The pilot scorer keeps P16's exclusions until Phase 7.** `score` still skips a function with a jump table (any LE fixup inside its row that targets code); Phase 7 admits them. The scorer has no static filter yet; adding a "no static" feature is Phase 7 tuning (D-09).
- **The table belongs to the function right after it (06-10 fix round 1).** Only that function, the head, may resolve a reference into the table, and each entry must land inside the head. A later function of the unit jumping through `_TEXT+0` is refused, whatever the table holds. The first version offered the table's entry to every function but checked the table only in the head's verdict, so a later jumper with a wrong table passed and would have been landed. Rules: [matching.md "Relocation rules"](matching.md#relocation-rules).

## 2026-10-24: what the Phase 5 code review turned up

- **A `static` function passes `check` only under its row's `func_` name.** wcc386 10.6 emits a `static` as an LPUBDEF under its own name, and a call to it, even inside the unit, as a self-relative fixup to an EXTDEF of that name. A static whose name is no row name (`static int helper(int)`) fails: the caller fails the relocation check (`unknown symbol`) and the unit fails its account. `check` names it: "a static (LPUBDEF) function, which check cannot pair with a row: give it its row's func_ name or keep the row INCLUDE_ASM" (static data likewise). Since 06-10 a static named `func_XXXXXXXX` after its row passes with its callers (2026-10-25 entry above).

## 2026-10-24: the first TACP match (Phase 5, plan 05-19)

- **func_00055080 of TACP.EXE matched on the first draft under the default rule.** It is `reverseapoc score tacp`'s candidate 1 (11 bytes: a call, a 32-bit store of its result, `ret`), far from TACP's uncovered stretch at 0x00029D4D..0x00031040, with no raw fields and no undecoded sites in its target cut. The unit u_00054f20 was kept as drafted. A mutation probe that declared the global `short` failed `check` (a 12-byte function, objdiff 98.3333%, relocation check failed, TACP splice refused), so the verdict is not vacuous.
- **The bytes cannot tell a `void` function from one that returns the stored value.** wcc386 does not save EAX in a `void` function that clobbers it, so `void f(void) { D = g(); }` and `int f(void) { return D = g(); }` give the same 11 bytes. The C says `void` until a caller that reads EAX after the call shows otherwise; the callers decide, not this function.
- **Two leaf-sized matches separate no candidate.** Neither has a loop, a branch, a struct copy or x87 code, so 10.5/10.6/11.0, `-4`/`-5` and `-o*` all stay tied. The `*` default and `__WATCOMC__` 1060 stay (D-18, D-14), and the cells that would settle each tie are listed under [toolchain.md "Flags"](toolchain.md#flags). The next matches should be chosen to carry a loop or a 5-dword struct copy, not only to be small.

## 2026-10-24: the first UFO2P match and the first real ninja graph (Phase 5, plan 05-18)

- **func_000A3980 matched on the first try under the default rule.** It is `reverseapoc score`'s candidate 1 (13 bytes: a call and a byte load returned as `int`). The one shape choice that mattered was the type of the global: the load sign-extends, so it is `extern signed char`, and plain `char` (unsigned under Watcom without `-j`) would zero-extend. A mutation probe that declared it `unsigned char` failed `check` (objdiff 46.7%, relocation check failed, 3 bytes differ, UFO2P splice refused), so the verdict is not vacuous. No sweep ran, so it proves the default rule for this function only and separates no compiler version or flag ([toolchain.md "Phase 5 match evidence"](toolchain.md#phase-5-match-evidence)).
- **The default `ninja` graph had never run on the real split.** With the committed CSVs, 18 of 842 target cuts failed: 13 rel32 branches and 3 off32 fixups pointed at code that no functions.csv row covers (split gaps, which D-11 leaves for later), and rt_i64tos in both EXEs decodes data as two branches out of the code object. The target writer now leaves such a field raw and names it in `raw_fields` (`off32 to no row`, `branch to no row`, `branch outside the code object`), as ruling F11 does for sel16. What the relocation check guarantees for such a function depends on the kind (corrected in 06-08, 05-REVIEW row 18a). `off32 to no row` always fails: rule 4 refuses a fixup of ours there because no name reaches a gap, and rule 5 refuses an object with none because the LE has a fixup there. `branch to no row` fails for every fixup of ours (rule 4), but a rel32 is no LE fixup, so rule 5 checks nothing and a displacement left unrelocated and byte-identical to the original passes. That this does not happen rests on wcc386 emitting a fixup for every call, even to a static. `branch outside the code object` can pass, because a data-object destination is nameable as `_D_<va>`. In both passing cases the landed bytes equal the original's and the whole-EXE SHA-1 gate holds, so the residual risk is bounded by byte identity; refusing such functions outright would be a stricter policy (the owner's call), not a correctness fix. tests/test_target.py pins all three kinds end to end. Rule: the docstring of `tools/reverseapoc/target.py`.
- **The compiler writes objects only inside the repository.** `reverseapoc cc` refuses an output under pytest's `tmp_path`, so the real compile tests write under `build/test-check/` (as `tests/test_compiler_real.py` uses `build/test-cc/`).

## 2026-10-23: Ghidra 12.1.4 headless with the LE loader (Phase 5, plans 05-03, 05-10, 05-12)

- **LeLoader needs `e_lfarlc == 0x40` or a BW chain.** The lastonesky loader takes `e_lfanew` only when the first MZ has `e_lfarlc == 0x40`, and otherwise walks "DOS/16 BW" headers; the real EXEs pass through the BW walk (a `BW` header at 0xF474), but the old test fixture's `e_lfarlc` (0xCCCC bound, 0x9090 unbound) and missing BW chain match neither, so the loader would refuse it (read from LeLoader.java's source, not run). Setting `e_lfarlc`/`e_lfanew` alone would also have moved every page by 0x180, because the data-pages field is then read relative to the first MZ; `build_le_image(ghidra_loadable=True)` in `tests/conftest.py` writes it that way. Rule: [toolchain.md "Ghidra and loaders"](toolchain.md#ghidra-and-loaders).
- **`analyzeHeadless` wants a project dir that already exists.** Without one it exits 1 with `Directory not found`, and it has no `-version` flag (it prints usage; read `Ghidra/application.properties` instead). `tools/reverseapoc/ghidra.py` creates a TemporaryDirectory before the run and passes `-deleteProject`.
- **The scripts are Java because Python is not available to Ghidra on 3.14.** Jython ships in 12.1.4 only as an uninstalled extension zip, and PyGhidra's bundled JPype wheels stop at cp313. The JDK compiles `tools/reverseapoc/ghidra_scripts/*.java` on the fly; both scripts ran unchanged on the first container run.
- **Ghidra's relocation table lists each page-straddling field twice.** Type 7 counts 28,197 = 28,183 + 14 (UFO2P) and 24,435 = 24,424 + 11 (TACP). Ghidra's bytes equal le.py's except at relocation sites, so bytes and fixups always come from `le.py`, never from Ghidra (P3, P4). Each export also holds one one-address "function" in the data object (UFO2P 0x0013BD40, TACP 0x002B405C), which reconcile drops. Rule: [toolchain.md "Ghidra and loaders"](toolchain.md#ghidra-and-loaders).

## 2026-10-23: capstone, raw off32 fields, splice and objdiff (Phase 5, spike 005, plans 05-03, 05-08, 05-09)

- **capstone's `__version__` is wrong.** `capstone.__version__` reports 5.0.7 for the 5.0.9 distribution; `importlib.metadata.version("capstone")` reports 5.0.9. `check_capstone()` in `tools/reverseapoc/x86.py` checks the pin through `importlib.metadata`. Rule: the capstone row of [tools.md](tools.md).
- **Raw off32 fields hold `target_off`, not the address.** wlink left the object-relative offset in every off32 field (52,607 fields: 28,183 in UFO2P, 24,424 in TACP), so decoding `load_flat(relocate=False)` gives tiny absolute operands. Operands over a fixup field are resolved through `le.fixups()` (`target_va`), discovery never reads a raw field as an address, and the target writer rewrites every field to its REL addend. Rule: [toolchain.md "objdiff and the OMF bridge"](toolchain.md#objdiff-and-the-omf-bridge).
- **splice masks LE fixup fields only.** A call rel32 field has no LE fixup, so splicing our raw bytes would write our placeholder displacement and break the SHA-1. `tools/reverseapoc/land.py` keeps the original bytes under every relocated field on either side, and only after the relocation check passed.
- **objdiff misses a wrong 2nd relocation of one instruction.** Spike 005's plant changed only the symbol of the imm32 in a `mov dword [abs32], imm32` and objdiff still scored 100.0; a wrong call symbol or addend scored below 100. The relocation check (`tools/reverseapoc/relocs.py`) plus the whole-EXE SHA-1 is the gate. Rule: [toolchain.md "objdiff and the OMF bridge"](toolchain.md#objdiff-and-the-omf-bridge); record: [spike 005](../.planning/spikes/005-objdiff-omf-elf/README.md).

## 2026-10-22: O_APPEND is not atomic on the bind mount or the Windows host (Phase 4 UAT gap G-04-2)

- **What happened.** 1600 parallel `cc` compiles all succeeded, but cc.log kept 72/80, 495/608 and 75/96 lines on the Docker Desktop 9p bind mount (/work, aname=drvfs, cache=0x5) and 732/736 on the Windows host; container-local /tmp kept 80/80. Lines were overwritten, not dropped: 9p and the UCRT (`_write` = `_lseeki64(FILE_END)` + `WriteFile`) emulate append as read-EOF-then-write, so two writers land on the same offset. A bare `0` line is the tail of a 519-character line under a 517-character one.
- **The fix.** `_append_log` holds an OS lock on `<log>.lock` across open, write and close. A release before the close still lost 102 and 118 of 1600 lines on 9p, because the bytes reach the server at close, not at flush. The blocking msvcrt modes retry once a second (13.5 s against 2.7 s per 1600 lines), so the Windows path spins on LK_NBLCK and treats only EACCES as busy. OS locks free themselves when the holder dies (0.003-0.011 s measured), so a killed `cc` never wedges the log; they do not cross the host/container boundary (the host lost 222/1200 lines with both writing). Rule: [toolchain.md "wibo"](toolchain.md#wibo).
- **The test lesson.** A concurrency test under tmp_path passes in the container even with the bug, because overlay fs appends atomically. `tests/test_cc_log.py` writes under build/, so the container run exercises the bind mount.

## 2026-10-21: what the Phase 4 code review turned up

- **10.5 writes no error file.** With `-fr=<file>`, 10.6 and 11.0 write the error file next to the object; 10.5 (the BINNT stub running the decoded BINW compiler) writes none anywhere, and the message still reaches the captured output. Found once the wrapper's invariant tests ran for 10.5 too (review WR-05); `tests/test_compiler_real.py` records it.
- **`-zld` empties the dependency list but keeps its end marker.** Counting COMENT classes (no bytes) in objects of a plain and a header-including source: without `-zld` each object has one COMENT 0xE9 per file (source, then headers) plus an empty one; with `-zld` only the empty 0xE9 remains, on 10.5, 10.6 and 11.0. So the wrapper's objects carry no dependency paths or timestamps, and of the two host-specific records only THEADR still names a path; the normalized hash still drops 0xE9, which matters for objects built without `-zld` (review IN-01).

## 2026-10-21: running the 1990s compilers (Phase 4, plans 04-01..04-06, 04-11)

- **wpack needs Watcom's own qsort.** The 10.5 compiler's archive (PCK00017.1 + .2) builds its Shannon-Fano code table with the Watcom C library's qsort (shell sort below 16 items, Bentley-McIlroy partition above). A stable sort assigns tied symbols in another order and decodes garbage ("a match runs past the member length"). The 10.5 header is 12 bytes (the first member's `disk_addr` is 12); Open Watcom v2's 16-byte variant is refused. Format: [research/wpack-format.md](research/wpack-format.md).
- **The BINW compilers of 10.5, 10.6 and 11.0 are all LX images, not LE.** `BINW/WCC386.EXE` (567,558 bytes in 10.5, decoded; 567,698 in 10.6; 653,342 in 11.0) has `LX` at `e_lfanew` 0xE38 in each, and `uv run reverseapoc parse-le` rejects them ("no LE header found"). `config/watcom.toml`'s 10.5 and 10.6 BINNT notes said "the real LE compiler", stale for both versions (all three BINW compilers are LX). The manifest is protected, so the owner authorized one edit (2026-10-24, D-43): plan 06-07 changed both notes (lines 37 and 106) to "the real LX compiler" in commit `78a767c`. Correction, 2026-10-21: this entry first called the 10.6 compiler LE; reading its `e_lfanew` shows LX.
- **The 10.x BINNT loader finds BINW by itself.** It reads its own path (`GetModuleFileNameA`) and opens `..\BINW\WCC386.EXE`; PATH, `WATCOM` and DOS4GW are not needed. This confirms the 2026-10-19 BINNT entry below, which now says so. Rule: [toolchain.md "What is on the discs"](toolchain.md#what-is-on-the-discs).
- **The compiler reads options from the environment.** `WCC386=-3r` turned `and eax,0FFh` into `movzx` on 10.6 and 11.0; `INCLUDE` changes the header search, and compose loads `.env` into the container. The wrapper builds the child environment from scratch. Rule: [matching.md "Pitfalls"](matching.md#pitfalls).
- **NT-hosted compilers target NT.** Without `-bt=dos`, `__NT__` is defined and the headers and default libraries change. The wrapper always passes `-bt=dos`.
- **Objects carry absolute paths, so compare the normalized hash.** THEADR holds the absolute source path and COMENT class 0xE9 absolute header paths and timestamps, even for a relative command line. Raw SHA-1s never agree across host and container; the SHA-1 without those records was equal native vs wibo for 10.5, 10.6 and 11.0 (D-03, spike 004). Rule: [toolchain.md "wibo"](toolchain.md#wibo).

## 2026-10-21: what the game-code scan says, and what it cannot say (Phase 4, plans 04-08..04-11)

- **mosura's register claim did not reproduce.** On our clean-room counted loop, 10.6 kept the bound in `ecx` and 11.0 in `ebx`, the opposite of the published table. Register choice is construct-specific; every idiom is now calibrated per version and flag set from our own probe. Rule: [matching.md "Known idioms"](matching.md#known-idioms).
- **The research's adjacent `B9 n 00 00 00 F3 A5` pattern could not see a `-4` struct copy.** The probe's own `-4r` copy has register moves between `mov ecx,5` and `rep movsd`, so the research's "0 hits, so no `-4`" never ruled `-4` out. The corrected counter, and then a sized count of every rep copy (04-10 review), found 5-dword rep copies in both EXEs (UFO2P 2 plus about 2 the recogniser skips, TACP 6 plus 2) and no unrolled 5-dword run. Only the 5-dword size separates `-4` from `-5`. Result: `-4r`, recorded in [toolchain.md "Flags"](toolchain.md#flags).
- **The switch-order counter had a defect, and switch order is not a version signal.** A compare that turned the direction dropped the chain before it, and chains crossed function boundaries; that made 11.0 `-ox` look descending. Fixed (04-08 review): every cell except `-oneatx` (none) has one ascending chain on both versions. The compare forms still cover only `eax`/`al`.
- **"No 11.0, no `-4r`" did not hold.** With the corrected counters, 11.0 `-4r` stays consistent with both EXEs, and so do 10.5/10.6 at `-4r` and `-5r`. 10.5 and 10.6 are byte-identical on all ten probe flag sets. The decisive idioms leave 10.6 and 11.0 tied at `-4r`; the first Phase 5 matches decide. Recorded as a tie in [toolchain.md "Result"](toolchain.md#result). Update, 2026-10-25: the two Phase 5 leaf matches did not decide it; 10.5, 10.6 and 11.0 stay tied on game code, and Phase 6 records the evidence of each pilot match.
- **Stack checks are off for most code.** 40 (UFO2P) and 32 (TACP) `push imm32; call __CHK` sites sit in two 64 KiB blocks. A throwaway count (not a committed command) found at least 714 / 801 near-call targets in non-library code that two or more call sites reach, so `-s` is the default and the `__CHK` functions are exceptions for per-glob rules.
- **Library stubs fake the C++ runtime.** At a 16-byte threshold, CLIB's 18-byte `noefgfmt`/`nomem` stubs match the C++ `__wcpp_` undefined-member stubs, and C++ `fatalerr` matches the head of CLIB's `__fatal_runtime_error_`. Only exclusive, consistent C++ matches count; none remain, and `cppscan` says `C (wcc386): ...` for both EXEs. Rule: [matching.md "Pitfalls"](matching.md#pitfalls).

## 2026-10-20: ninja quotes $in, nothing else (Phase 3 review WR-05, WR-06)

- **ninja already shell-quotes `$in` and `$out`** (single quotes on POSIX, double quotes on Windows only where needed), so quoting them in a rule double-quotes them. `configure.py` keeps `parse-le $in` unquoted, and a test pins the rule line.
- **Literal text in a rule command reaches /bin/sh or CreateProcess as written**, so `configure.py` accepts only letters, digits and `. _ - / :` in the `--orig` path it writes. ninja 1.11.1 has no escape for `|`, LF or CR in a build path, so `configure.py` refuses such executable names with an error instead of writing a broken `build.ninja`.

## 2026-10-20: refactors need their own review (PR #1, Python tooling)

- **Flattening changed behaviour twice.** In the `code-simplifier` refactor of the ISO9660 walk, a lazy generator became a list, so `find()` failed on a bad record that came after the match. In the `fetch_media` refactor, a Content-Length refusal started deleting an older `.part` file. Both were caught by a `/code-review` run after the refactor, not by the existing tests, and both are now pinned by tests.
- **Characterize first, then prove the tests bite.** Before moving code, add tests for the behaviour being moved, then break the code briefly to watch each one fail. Two tests written this way (the associated-file skip and directory-named errors) had no coverage before.
- **Named offsets read better than comments.** The bare `25`, `32`, `33` and `34` in the ISO reader became constants named after their ECMA-119 fields. The rules now live in [coding-style.md](coding-style.md#python-tooling).

## 2026-10-19: what is actually on the Watcom CDs

- **BINNT is a stub on 10.5 and 10.6.** `BINNT/WCC386.EXE` is a 9,216-byte Win32 loader that tells you to put `BINW` in your path first; the real compiler is the LX image `BINW/WCC386.EXE` (567,698 bytes in 10.6; not LE, see the 2026-10-21 entry above). Running 10.x under wibo needs `BINW` next to `BINNT`: the BINNT loader opens `..\BINW\WCC386.EXE` by itself (confirmed in Phase 4, see the 2026-10-21 entry above). 11.0 and later ship a native Win32 `BINNT`.
- **The 10.5 disc has a damaged compiler.** `BINW/WCC386.EXE` is a 65,536-byte stub; the real 567,558-byte binary is wpack-packed in `DISKIMGS/DISK02/PCK00017.1` + `DISK03/PCK00017.2`. `check-watcom` reports it as KNOWN BAD; decoding is Phase 4 work.
- **The 11.0b dump has a damaged directory sector (353)** covering the 3-file `SAMPLES/WIN/DATACTL/WIN16` folder. 7-Zip cannot open the image; our reader installs it and skips that folder (manifest `skip_dirs`). The compiler, headers and libraries are fine.
- **The archive.org and WinWorld copies are byte-identical** (10.5, 10.6, 11.0), so the collection item's SHA256SUMS and cross-verification notes corroborate our SHA-1s in `config/watcom.toml`.

## 2026-10-19: kickoff research outcome

- **Targets are clean and fixed.** Steam and GOG ship byte-identical UFO2P.EXE (`ufo24`) and TACP.EXE (`tac4`): Watcom LE executables bound with DOS/4GW Professional, two objects each, no debug info, almost certainly C rather than C++. OpenApoc expects a different UFO2P build (CRC32 `0x4749ffc1` vs our `0xDBD3B41D`): resolved the same day, see below.
- **The compiler hypothesis is Watcom 10.6 (10.5 equivalent).** The runtime banner excludes only 10.0/10.0a; codegen idioms point away from Open Watcom, which cannot match. 11.0 is told apart by a codegen probe. Phase 4 settles it with owner-supplied compilers.
- **objdiff cannot read Watcom OMF.** Theme Hospital's GPLv3 `omf2elf.py` is the bridge, which is why `tools/` is GPLv3. Whether objdiff diffs converted objects cleanly decides hybrid vs fallback in Phase 5. Update, 2026-10-25: spike 005 validated it (objdiff 100.0 on converted objects), so Phase 5 kept the hybrid path, with the relocation check as the gate (see the 2026-10-23 entry above).
- **Pipeline is hybrid.** Our own oracle (KKND's LE reader and in-place splice, Theme Hospital's build pattern, wibo + Docker) plus decomp.wtf's fork mode as the agent layer. decomp.wtf was archived and decomp.dev closed in October 2026, both citing AI-driven behaviour, so we state AI use openly and self-host progress.
- **The driver, not the agent, owns verification.** Successful AI decomps (Lewis, Macabeus) stood on deterministic verifiers; agents that could judge themselves claimed false matches and edited hashes. Hence a 3-5 attempt cap with re-queue, hooks on hashes and build scripts, and a driver that re-checks bytes before every commit.

## 2026-10-19: the OpenApoc CRC mismatch is two builds on the same disc

- **What we found.** OpenApoc reads `ufo2p.exe` from the CD image, and the Steam `cd.iso` / GOG `XCOM.BIN` carry the v1.00 CD build (UFO2P.EXE 1,702,206 bytes, CRC32 `0x4749FFC1`; TACP.EXE 3,170,298 bytes). The installed `XCOMA/` tree holds a second build (1,705,790 / 3,161,594 bytes) that is also on the disc, as `XCOM3/UFOEXE/UFO2P4.EXE` and `XCOM3/TACEXE/TACP4.EXE` (byte-identical; trailer spike 003, 2026-10-20), so it is not a store patch. Verified with pycdlib on both disc images; SMKP.EXE and XCOMAPOC.EXE are identical in both.
- **Why it matters.** OpenApoc's offsets and `FUN_` addresses only apply to the CD build. We keep the installed build as primary target, record the CD build in `config/targets.toml`, and treat the build-to-build diff as free matching evidence later. Which build is newer is unknown; a build-to-build diff after Phase 5 may tell. Update, 2026-10-25: D-42 keeps the installed build primary and revisits twin matching of the CD build after Phase 7.
