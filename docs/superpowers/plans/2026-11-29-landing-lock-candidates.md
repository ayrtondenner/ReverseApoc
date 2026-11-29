# Gate only candidate matches under the landing lock: implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** an attempt that its own `attempt check` proved non-exact, at unchanged inputs, skips the lint and the full gate under the landing lock. Every other attempt lands exactly as today. The gate's phases are timed so that a faster gate (approach C) can be judged on data later.

**Architecture:**
- A pure decision, `candidates.py`, reads the attempt's `checks.jsonl` and compares the C each check recorded with the bytes that would land (rules 1-3).
- The driver adds the input-staleness test (rule 4) and a HEAD-moved re-check under the lock. It then takes one of two paths: today's full landing, or a short path that records the partial score.
- `check` and `gate` report phase timings in their JSON. The driver copies them into the record's `step_seconds`.

**Tech Stack:** Python 3.14, uv, pytest, ruff. The gate runs in the container (`docker compose run --rm -T build ...`).

**Spec:** `docs/superpowers/specs/2026-11-29-landing-lock-candidates-design.md` (approved 2026-11-29). Executors read it first.

## Global Constraints

- A match is decided only by today's full gate under `gate_lock`. No attempt is recorded MATCHED or lands without it.
- An attempt skips the full gate only when all four rules hold:
  1. the landing bytes equal the C of a plain check (`sweep` false);
  2. that check's `exit == 1`;
  3. no plain check of those same bytes has `exit == 0`;
  4. none of `<unit>`, `include` and `config/cflags.txt` changed between the view head and HEAD.

  Anything uncertain makes the attempt a candidate: no check log, an unreadable line, `exit == 2`, a missing view head, any read or git error.
- Under the lock, if HEAD differs from the HEAD recorded at decision time, the attempt is a candidate.
- Records stay schema 3. The new `step_seconds` keys and the new top-level `gated` field are optional, and the strict validator accepts them (`STEPS`, `_STEP_SECONDS_FIELD`, driver.py ~1051-1054, ~1139).
- `gated` is written only on `_counted` matching records, never on hold or readability records. `_salvage` (the LIMIT path) stays unchanged.
- A non-candidate's `status.csv` and feed come out byte-for-byte as today's partial path writes them: `_reset`, then `gate --partial` on the best C, then the record.
- `.claude/rules/tools.md`: test first, YAGNI, shallow nesting, no bare `python` (use `uv run pytest` and `uv run ruff check .`). The whole suite and ruff must be green in the container too.
- No drive may be running while this is built or merged (CLAUDE.md, "Drives").

## Review Focus

1. **The view unit was edited after its last check.** The landing bytes match no check, so the attempt is a candidate. Pinned in Task 1 (`test_unchecked_edit_is_a_candidate`).
2. **A rename landed between the decision and the lock.** HEAD moved, so the attempt is a candidate even though the unit and `include/` are unchanged. Pinned in Task 2 (`test_head_moved_under_the_lock_is_a_candidate`).
3. **The last check exited 2 (a tool error) after an earlier exit-1 check of the same bytes.** The exit-1 line still proves non-exact, and the exit-2 line is ignored. An exit-2 line alone proves nothing. Pinned in Task 1 (`test_tool_error_is_no_evidence`).
4. **`flags approve` committed a new rule for the unit since the view head.** Rule 4 fails, so the attempt is a candidate. Pinned in Task 2 (`test_cflags_change_since_view_head_is_a_candidate`).
5. **A non-candidate's partial score.** `gate --partial` still runs, on the same best C, and `status.csv` gets the same row as today. Pinned in Task 2 (`test_non_candidate_writes_the_same_partial_as_today`).

---

### Task 1: The decision from the check log (rules 1-3)

**Files:**
- Create: `tools/reverseapoc/candidates.py`
- Test: `tests/test_candidates.py`

**Interfaces:**
- Consumes: `driver._check_line(raw: str) -> dict | None` (driver.py ~2231) and `attempt.CHECK_LOG`. Import them lazily inside the function if driver imports this module, so the import does not loop.
- Produces: `proven_non_exact(attempt_dir: Path, landing: bytes) -> bool`. It returns True only when some plain line with `exit == 1` has a `source` file whose bytes equal `landing`, and no plain line with `exit == 0` has a source with those bytes. Any read error, link or missing file counts as no evidence, so it returns False.

- [ ] **Step 1: Write the failing tests** in `tests/test_candidates.py`. Each builds an attempt dir with `checks/NNNN.c` files and a `checks.jsonl` of lines `{"exit": E, "sweep": S, "best_percent": P, "source": "checks/NNNN.c", "sweep_hit": null}`:
  - `test_exit_one_of_the_landing_bytes_is_proof`: one plain exit-1 line whose source equals the landing bytes → True.
  - `test_unchecked_edit_is_a_candidate`: plain exit-1 lines exist, but none has the landing bytes → False.
  - `test_an_exact_check_of_the_same_bytes_wins`: two plain lines with the same bytes, one exit 1 and one exit 0 → False.
  - `test_tool_error_is_no_evidence`: an exit-2 line alone → False. An exit-1 line plus a later exit-2 line, both with the landing bytes → True.
  - `test_a_sweep_line_never_counts`: a sweep line with `exit == 1` and the landing bytes → False.
  - `test_missing_or_broken_log_is_a_candidate`: no `checks.jsonl`, a malformed line only, a source that is a link, or a missing source → False.
- [ ] **Step 2: Run** `uv run pytest tests/test_candidates.py -q`. Expected: FAIL, because the module does not exist yet.
- [ ] **Step 3: Implement `proven_non_exact`** in `tools/reverseapoc/candidates.py`, with the module docstring naming the spec. Read the log line by line with `_check_line`, and compare bytes, not text.
- [ ] **Step 4: Run** `uv run pytest tests/test_candidates.py -q` and `uv run ruff check .`. Expected: all pass.
- [ ] **Step 5: Commit**: `feat(driver): decide from an attempt's own checks whether it can match`.

### Task 2: The driver's two paths (rule 4, the HEAD re-check, the record)

**Files:**
- Modify: `tools/reverseapoc/driver.py`:
  - `_counted` (~6143-6167);
  - a new `_Night` method beside `_stale_reason` (~6599);
  - `STEPS` (~1051);
  - the record's optional fields (~1139);
  - `_record_attempt` (~7284-7345).
- Test: `tests/test_driver_candidates.py`, built with the fake `Deps` and night fixtures that the landing tests in `tests/test_driver.py` use. Read them first and reuse their helpers.

**Interfaces:**
- Consumes: `candidates.proven_non_exact` (Task 1); `_view_bytes(session) -> bytes` (~5033); `_view_head(attempt_dir) -> str | None` (~2299); `self._git(...)`.
- Produces:
  - `_Night._inputs_unchanged(head: str, claim: _Claim) -> bool`: True when `git diff --quiet head HEAD -- <unit_rel> include config/cflags.txt` exits 0, and False on exit 1 or any other result.
  - `_Night._non_candidate(session) -> str | None`: the HEAD id when the attempt may skip the gate, else None. It runs before `gate_lock` and is timed as step `decide`.
  - Record field `gated: bool`.
  - `STEPS` gains `"decide"`.

- [ ] **Step 1: Write the failing tests** in `tests/test_driver_candidates.py`:
  - `test_proven_non_match_skips_lint_and_gate`: the fake deps record calls. A non-candidate PARTIAL makes no `deps.lint` and no `deps.gate` call, makes one `deps.partial_gate` call on the best C, and writes a record with outcome PARTIAL, `gated` False and a `step_seconds.decide` key.
  - `test_non_candidate_writes_the_same_partial_as_today`: the same session with the rule forced off (gated True) and on (gated False) gives identical `status.csv` and feed bytes, and identical records apart from `gated`, `gate` and `step_seconds`.
  - `test_candidate_lands_as_today`: an exact check of the landing bytes leads to lint, then gate, then a MATCHED commit. The record has `gated` True.
  - `test_head_moved_under_the_lock_is_a_candidate`: the fake `rev-parse HEAD` returns a new id between the decision and the lock, so the gate runs.
  - `test_cflags_change_since_view_head_is_a_candidate`: `git diff` over the three paths exits 1, so the gate runs.
  - `test_missing_view_head_is_a_candidate`: there is no `view-head.txt`, so the gate runs.
  - `test_hold_and_readability_records_carry_no_gated`: neither path writes the field.
  - `test_records_with_gated_and_decide_validate`: the record validator accepts both new fields, and still rejects an unknown `step_seconds` key.
- [ ] **Step 2: Run** `uv run pytest tests/test_driver_candidates.py -q`. Expected: FAIL.
- [ ] **Step 3: Implement.**
  - In `_counted`, after the `self.config.hold` branch and before `with self._landing(session)`, call `self._non_candidate(session)` to get the decision HEAD.
  - Inside the landing, take the short path when the decision is non-None and HEAD is unchanged. The short path is `_reset` + `_partial_gate` (when PARTIAL and a best source exists) + `_record_attempt(..., gate=None)`, and the outcome comes from best percent as today.
  - Pass `gated` through `_record_attempt` as a keyword argument that defaults to None. Write it only when it is not None.
  - Add `"decide"` to `STEPS` and `gated` to the optional fields.
  - Time the decision with the existing `_step` helper, not under a lock.
- [ ] **Step 4: Run** `uv run pytest tests/test_driver_candidates.py tests/test_driver.py tests/test_driver_records.py -q` and `uv run ruff check .`. Expected: all pass.
- [ ] **Step 5: Commit**: `feat(driver): land only candidate matches through the full gate under the lock`.

### Task 3: Gate phase timings into the record

**Files:**
- Modify: `tools/reverseapoc/check.py` (`check_unit`'s result and its `to_json`), `tools/reverseapoc/gate.py` (`gate_units` ~639-700, `GateResult.to_json` ~217), `tools/reverseapoc/driver.py` (`STEPS`; where `_judge` reads `GateRun.doc`, ~6049-6078).
- Test: `tests/test_gate.py` (or the file holding `gate_units` tests), `tests/test_check.py`, `tests/test_driver_candidates.py`.

**Interfaces:**
- Produces:
  - `check_unit`'s JSON gains `"timings": {"compile": s, "land": s, "diff": s}`: seconds as floats, from `time.perf_counter()` around the unit compile, the `land_all` of both EXEs, and the objdiff with the SHA-1 compare.
  - `GateResult.to_json()` gains `"timings": {"check": s, "cross": s, "write": s, "total": s}`, plus the first check's compile/land/diff copied up as `compile`, `land`, `diff`.
  - `STEPS` gains `"gate_compile", "gate_land", "gate_diff", "gate_cross", "gate_write", "gate_startup"`. `gate_startup` is the driver's `gate` step minus the JSON's `total`, floored at 0.
- [ ] **Step 1: Write the failing tests.**
  - `test_gate_json_reports_its_phases`: with a fake `check_fn` returning fixed timings, the gate's JSON carries `timings` with all keys numeric, and `total` ≥ the sum of check, cross and write.
  - `test_check_json_reports_compile_land_diff` (the check tests' fixtures).
  - `test_record_carries_gate_phases`: a fake gate doc with timings gives a record whose `step_seconds` holds the six `gate_*` keys, and `gate_startup == round(max(0, gate - total), 1)`.
  - `test_gate_without_timings_still_records`: an old-shaped doc gives no `gate_*` keys and no error.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Time the phases with `perf_counter()` and put them only in the JSON; the text report is unchanged. The driver reads `doc.get("timings")` defensively.
- [ ] **Step 4: Run** `uv run pytest tests/test_gate.py tests/test_check.py tests/test_driver_candidates.py tests/test_stats.py -q` and `uv run ruff check .`. Expected: pass. `stats --run` shows the new steps through `STEPS` with no stats change. If it does not, add them in `stats._steps` and pin that with a test.
- [ ] **Step 5: Commit**: `feat(gate): time the gate's phases and record them per attempt`.

### Task 4: The match commit's seconds on the console

**Files:**
- Modify: `tools/reverseapoc/driver.py` (`_commit_match` ~6357-6407, and the console line printed for a match).
- Test: `tests/test_driver_candidates.py`.

**Interfaces:**
- Produces: the existing MATCHED console line gains ` (commit N.N s)`. The record is unchanged.
- [ ] **Step 1: Write** `test_match_line_shows_commit_seconds`: with a fake clock advancing 2.5 s across the commit, the console line contains `commit 2.5 s`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.** Measure with `self.deps.clock()` around the commit, and append the seconds to the line already printed for the match.
- [ ] **Step 4: Run** `uv run pytest tests/test_driver_candidates.py tests/test_driver.py -q` and `uv run ruff check .`. Expected: pass.
- [ ] **Step 5: Commit**: `feat(driver): print a match commit's seconds`.

### Task 5: The replay over recorded attempts, and the docs

**Files:**
- Create: the function `replay(build_driver: Path, log: Path) -> ReplayReport` in `tools/reverseapoc/candidates.py`. `log` is `progress/attempts.jsonl`, and the CLI passes the checkout's two paths.
- Modify: `tools/reverseapoc/cli.py` (a subcommand `candidates-replay`); `docs/workflow.md` (the driver section, one paragraph); `.planning/todos/pending/drive-worker-throughput.md` (a "Built" section).
- Test: `tests/test_candidates.py`.

**Interfaces:**
- Produces:
  - `ReplayReport`, a frozen dataclass: `attempts: int`, `with_checks: int`, `skipped: int`, `matched_skipped: tuple[str, ...]` (attempt dirs of MATCHED records the rule would skip), `per_run: dict[str, tuple[int, int]]` (run → (attempts, skipped)).
  - `replay` walks `<build_driver>/<run>/<exe>/<func>/attempt-N/`. For each attempt it reads the view unit (`view/src/<exe>/<unit>.c`) as the landing bytes and applies rules 1-3 only, through `proven_non_exact`. It joins the MATCHED outcome from `progress/attempts.jsonl` (run, exe, function, attempt number).
  - The CLI prints the counts, and exits 1 when `matched_skipped` is non-empty.
- [ ] **Step 1: Write the failing tests.**
  - `test_replay_counts_skips_and_matched_skips`, on a synthetic build/driver with three attempts: one proven non-exact, one unchecked edit, and one MATCHED whose landing bytes an exit-1 check holds (a constructed violation). It expects `attempts == 3`, `skipped == 2` (the proven non-exact and the constructed violation), and `matched_skipped` holding exactly the MATCHED one's attempt dir.
  - `test_replay_cli_exits_one_on_a_matched_skip`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement `replay` and the subcommand.** Read-only: open files and write nothing.
- [ ] **Step 4: Run** `uv run pytest tests/test_candidates.py -q` and `uv run ruff check .`. Then run the replay on the real records: `uv run reverseapoc candidates-replay`. Expected: `matched_skipped` empty, and exit 0. Paste its counts into the todo's "Built" section. If it lists any MATCHED attempt, stop: the rule is wrong, so report it and do not merge.
- [ ] **Step 5: Docs.** In `docs/workflow.md` (the landing paragraph), say that a session its own checks proved non-exact records its partial score without the full gate, give the four rules in one sentence, and say that the gate's phases are recorded. In the todo, add the replay's counts and the next step: the measured night (Haiku at 8 and 10 workers, about 25 sessions each), on the owner's go.
- [ ] **Step 6: Final check.** Run `uv run pytest -q` (the whole suite) and `uv run ruff check .`, then the container: `docker compose run --rm test` and `docker compose run --rm -T test bash -lc "uv sync --locked -q && uv run ruff check ."`.
- [ ] **Step 7: Commit**: `feat(driver): replay the candidate rule over recorded attempts; document it`.
