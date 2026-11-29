# Gate only candidate matches under the landing lock

Status: design for the owner's review (todo drive-worker-throughput; owner ruling 2026-11-28:
"design only, comes back before any code"; owner's choice 2026-11-29: approach A plus the
measurements toward C).

## Intent

A drive's sessions per hour are capped by one lock, not by the number of workers.

After each session, the driver takes `Night.gate_lock` (driver.py ~3788) and does the following
in turn:

1. copies the view unit into the shared `src/`;
2. lints it in the container;
3. runs the authoritative gate, `gate <exe>/<unit> --attempts N --json`, which recompiles every
   unit of both EXEs and checks both SHA-1s;
4. then commits a match, or restores and records a partial score with `gate --partial`.

The Haiku worker ladder of 2026-11-24 measured the hold at 75-86 s per attempt, 60-75 s of it the
gate. That caps a night near 3,600 / 86, about 40 sessions an hour. About 30 an hour were
reached, and from 8 workers on, the extra workers only queue at `land_wait` and `audit_wait`.

Most of that hold is spent on attempts that cannot match. About 96% of attempts end PARTIAL or
GAVE_UP. Each session has already checked its own C in its private view (`attempt check`, which
splices both EXEs and checks the SHA-1). The driver already reads that log for hold runs
(`exact_source`, driver.py ~2283).

The goal is to keep the full gate for every attempt that could match, and let every attempt the
session itself proved non-exact skip it. That attempt only records its partial score.

## Goals

- Cut the landing-lock hold of a proven non-match from about 80 s to about 10 s, the record
  write plus `gate --partial`'s 3-5 s.
- Leave the oracle unchanged for anything that lands. A match is still decided only by today's
  full gate under the lock, and every landed commit still keeps both EXEs SHA-1 identical.
- Measure where the gate's own 60-75 s goes, so a later change that makes the gate faster
  (approach C) can be judged on data.

## Non-goals

- Running the authoritative gate outside the lock, or in a private tree with a re-check
  (approach B, rejected below).
- Changing `gate`, `check`, the lint, the commit or the records' meaning.
- Making the gate faster now (approach C). This design only measures it.
- Changing hold runs, `--land-held`, readability sessions or the near-miss lane's own logic,
  except where noted.

## Anti-goals: this would be a failure even if it ran

- Any attempt landing, or being recorded MATCHED, without today's full gate.
- A match lost through a skip the session's own evidence did not justify. A skip is allowed only
  when that evidence proves the exact bytes that would land are not exact.
- `status.csv`'s partial scores or the feed drifting from what `gate --partial` writes today.

## Constraints

- A matching landing touches only its unit (D-19). The gate's verdict also depends on HEAD's
  other units, `include/`, both EXEs' status.csv and symbols.csv.
- A view check runs against the view's HEAD, which can be older than landings made since, and
  `_renames_since` rewrites the view unit with renames committed since then.
- Records are schema 3. New `step_seconds` keys are optional fields, as the 2026-11-24 batch
  added them.
- Tests come first (`.claude/rules/tools.md`). The whole suite and ruff must be green in the
  container too.

## Approaches considered

- **A. Gate only candidates under the lock (chosen).** Decide before the lock, from the
  session's own check log, whether the attempt is a candidate. Non-candidates skip the lint and
  the full gate. The oracle is untouched, the change is small and it reuses existing readers.
  The only risk is a missed match, and the candidate rule below makes that impossible for the
  bytes that would land.
- **B. Full gate in a private tree outside the lock, accepted only if HEAD has not moved.**
  Rejected. On a busy night HEAD moves often, so it re-gates often. It is the most complex
  option and the easiest to get wrong in a way that lands a wrong result.
- **C. A faster gate: recompile only the changed unit and keep a warm container.** Deferred. It
  would speed up every landing, but the split of the gate's time is not measured (container
  start-up, compile, splice, objdiff, SHA-1). This design adds that measurement.

The owner chose A plus the measurements toward C (2026-11-29).

## The design

### The candidate rule

An attempt that defines C (`_defines_c`) is a **candidate** unless all four of these hold:

1. The bytes that would land (`_view_bytes`, with renames since the view head applied) are byte
   for byte the C of a plain check in the attempt's `checks.jsonl`. "Plain" means not a sweep
   line, as `exact_source` uses it.
2. That check exited 1 and the claimed function itself failed: its line's `best_percent` is
   under 100 or null, or its `reloc_ok` or `bytes_ok` is not true. A line missing any of those
   fields is no evidence. `attempt check` exits 0 for an exact function, 1 for a mismatch and 2
   for a tool error or an exit that disagrees with its JSON (attempt.py ~543-556); check's `ok`
   needs every function ok and every splice ok (check.py ~1074-1077). So exit 1 also covers an
   exact claimed function whose splice, another function or unit-wide `problems` failed, which
   says nothing about the claimed function; the real data has 48 such plain exit-1 lines. Only
   exit 1 with the claimed function failing counts as evidence; an exit of 2 is no evidence.
3. No plain check of those same bytes exited 0.
4. The check's inputs are still current: neither the unit, `include/`, `config/cflags.txt`,
   `config/watcom.toml` nor the claim's `config/<exe>/functions.csv` changed between the
   attempt's view head (`view-head.txt`) and HEAD. That is `_stale_reason`'s `git diff --quiet`
   test, reused with those config paths added. A view check reads the view's copy of the flags,
   taken from HEAD at the view head. Drive commits never touch `config/cflags.txt`, but the
   owner's `flags approve` does, so adding it costs nothing and fails safe. (My call.) The
   compiler pins and the function table are inputs of the check as well.

Amended 2026-11-29 after the final review: rule 2 now also needs the claimed function itself to
have failed, and rule 4 now also diffs `config/watcom.toml` and `config/<exe>/functions.csv`.
The approved text said "exited 1" and listed `config/cflags.txt` only.

Every other attempt is a candidate and lands exactly as today. That covers:
- no check log;
- a final file never checked (edits after the last check);
- an exact check;
- a stale view;
- a missing view head;
- any read error. The rule fails toward today's path.

Why it cannot drop a match of the bytes that would land: the function's own bytes depend only on
its unit, `include/` and the flags. A check of those exact bytes at an unchanged unit and
`include/` reproduces the gate's verdict for that function. Other units change only the
whole-EXE splice, which a non-exact function never reaches. Renames applied at landing change
the bytes, so rule 1 fails and the attempt becomes a candidate.

Builder: confirm that `attempt check`'s exit status means "the claimed function is exact"
(attempt.py ~449-458, check.py), and that the flags it uses are the unit's committed flags. If a
check can exit non-zero for another reason (a tool error, the lint), count only the exit code
that means "not exact" toward rule 2, and treat any other as no evidence.

### The non-candidate path

Under `gate_lock`, as today, with no copy into `src/`, no lint and no full gate:
- `_reset` (a no-op when nothing was copied; keep it for symmetry);
- `gate --partial` on the best C exactly as today, when the outcome is PARTIAL and a best source
  exists;
- the attempt record, with outcome PARTIAL or GAVE_UP by best percent, as today, and no gate
  verdict (as a lint failure has none today).

Record the decision so it can be audited: a new optional attempt-record field, `gated`
(boolean), and `step_seconds.decide`, the time the candidate rule took. `gated: false` means the
full gate was skipped by the rule.

### The candidate path

Unchanged: copy, lint, full gate, match commit or reset plus `gate --partial`.

### Where the decision runs

Before taking `gate_lock`, so its git calls (`_stale_reason` uses `git diff`, under `git_lock`)
do not lengthen the hold. `_counted` is called without the lock held and takes it only in
`_landing` (driver.py ~4877, ~6121). Record HEAD when the decision is made.

Under the lock, if HEAD has moved at all since then, the attempt is a candidate. Re-checking
only rule 4 would not be enough: a rename commit landing in between changes only `symbols.csv`,
so rule 4 still passes, but `_renames_since` then changes the bytes that would land, so rule 1
no longer holds. Comparing two commit ids costs nothing. (My call, after the builder check.)

### The measurements toward C

- **Inside `gate`:** add optional phase timings to `gate --json`'s output: the container
  start-up, which the driver measures as the run's wall time minus the gate's own; the unit
  compile; the land or splice of both EXEs; the objdiff and cross-check; the status and feed
  write.
- The driver copies them into the record as optional `step_seconds` keys, for example
  `gate_compile`, `gate_land`, `gate_diff`, `gate_write`, and the remainder as `gate_startup`.
- The match commit stays out of the record. `_commit_match` writes the MATCHED record first and
  then commits it (driver.py ~6369-6379), so a record cannot hold its own commit's time, and
  changing that order would touch the undo and truncation path (`_undo_match`, F19). Instead,
  the driver prints the commit's seconds on the console line it already prints for the match.
  Measurements toward C need only the gate's phases. (My call.)
- `stats --run` shows the new steps in its "driver steps per attempt" block, the way it shows the
  current ones.
- Every new key (`decide`, the `gate_*` phases) and the `gated` field are added to the strict
  record validator (`STEPS` and `_STEP_SECONDS_FIELD`, driver.py ~1051-1054) as optional fields.

### Proving it

- Unit tests (synthetic attempt dirs and a fake `Deps`) for each candidate case above: a skip only
  when all four rules hold, and each failure mode falls back to the full gate.
- A test that a non-candidate never calls `deps.gate` or `deps.lint`, still calls `partial_gate`,
  and writes the same record fields as today apart from `gated` and `decide`.
- A replay over the existing `build/driver` attempt dirs, read-only. There are about 8,400 of
  them, about 5,200 with a `checks.jsonl`, and the view unit on disk already holds the bytes as
  landed. It applies rules 1-3 only. Records do not store HEAD at landing time, so rule 4 cannot
  be replayed faithfully, and rule 4 can only turn a skip into a candidate. Two consequences:
  - if no MATCHED record satisfies rules 1-3, none satisfies 1-4, which is the stronger guard
    against the main anti-goal;
  - the skip count under rules 1-3 is an upper bound on the real skip rate.

  Report both figures, overall and per run. The measured night is proposed only if no MATCHED
  record would have been skipped. Its value is judged from the skip rate, which is presented to
  the owner with the proposal. (My call, after the builder check.)
- One measured night on the ladder's settings (Haiku, 8 and 10 workers, about 25 sessions each,
  about 0.5% of the Claude week, sized from quota.toml). Compare `per_hour`, `land_wait` and
  `audit_wait` with the 2026-11-24 table. This run needs the owner's go, like any paid run.

## Scope calls (mine)

- `_salvage`, the LIMIT path that also runs the full gate under the lock (driver.py ~6095-6113),
  stays unchanged: it is rare.
- `gated` is written only on the matching sessions' records from `_counted`, never on hold or
  readability records.

## Left to the builder

- Where in `_counted` the decision sits, and the helper's name.
- How to read `checks.jsonl` and match bytes. Reuse `_check_line` and `exact_source`'s reading.
- The exact gate phase boundaries, as long as they add up to the gate's wall time.
- Whether `decide` sits in `step_seconds` or alongside it.

## Open for the owner after the replay

Whether `audit_wait` (the after-session audit under the same lock) also needs to shrink. The
ladder shows it growing with workers too. The replay and the measured night will show whether it
becomes the next cap once landings shorten.
