---
title: Other wrapper temp files left by a killed check still stop a night
created: 2026-11-18
area: driver
source: batch 2026-11-18 worker reports
---

# Other wrapper temp files left by a killed check still stop a night

U1 (batch 2026-11-18) excused only `checks/.NNNN.json.<hex>.tmp`. Other files written by fileio.write_atomic, such as `.context.md.<hex>.tmp` and temp files under `view/build/attempt-cache/`, can be left by a killed check and still stop the night. Decide which are safe to quarantine, with the same ledger check.

## Partial resolution (2026-11-20)

The wrapper (`attempt.py`) calls `fileio.write_atomic` (temp name `.<name>.<16 hex>.tmp`,
fileio.py:40) in the attempt dir at four places:

| Target | Call site | Ledger entry before the write? |
|---|---|---|
| `checks/NNNN.json` | `_record`, attempt.py:1236 | yes: `checks/NNNN.c` (attempt.py:1188) |
| `checks/NNNN.diff.json` | `_save_diff`, attempt.py:1321, run at :1198 for a plain matching check only | yes: `checks/NNNN.c` |
| `context.md` | `cmd_context`, attempt.py:2263; `contextpack.write_pack`, contextpack.py:974 | no |
| `view/build/attempt-cache/<form>[.<NAME>].json` | `_cache_store`, attempt.py:2203 (asm and context) | no |

(`checks/NNNN.c` and `checks/NNNN.note.json` are O_EXCL creates and `checks.jsonl` an append:
no temp file.)

What the runs show (searched every `build/driver/` tree of the checkout on 2026-11-20, read
only): the only wrapper temp files ever left in an attempt dir are `checks/.NNNN.json.<hex>.tmp`
(20261116-fable-ab and 20261116-mixed4, both quarantined; 20261113-cascade2-claude-haiku and
spike012-claude-sonnet, Claude sessions, still in place). No `.context.md.*.tmp`, no
attempt-cache temp file and no diff temp file has been seen. The `view/build/check-custom/.../
*.prov.json.<hex>.tmp` files two fable-ab attempts hold are the container's, under view/build/,
which the audit does not inventory.

Done: `checks/.<NNNN>.diff.json.<16 hex>.tmp` joins the U1 rule. It is written in the same
in-flight window as the observed shape, so the same ledger check proves it the wrapper's:
`checks/NNNN.c` ledgered, no `checks/NNNN.json`, and (new, for both shapes) no ledger entry for
the temp file's own target. A diff leftover is excused only in a matching session
(`check_leftovers(..., diffs=claim.session != READABILITY)`): a readability or sweep check
saves no diff. Tests: `tests/test_codex.py::test_a_check_killed_saving_its_diff_leaves_a_leftover_and_nothing_else`,
`tests/test_copilot.py::test_a_check_killed_saving_its_diff_does_not_stop_the_night`.
docs/model-routing.md "Faults the drive rides out" says so.

## Open question for the owner: `.context.md.<hex>.tmp` and attempt-cache temp files

Neither write has a ledger entry before it, so the ledger cannot show it in flight, and a
session could plant a file of either shape. The attempt-cache name also carries the session's
own `attempt asm NAME` argument. Both still stop the night. Options:

1. **Keep them strays (current behaviour, fail closed).** Cost: a session killed inside
   `attempt context` or an `attempt asm`/`context` cache store stops the night. Never seen in
   any run so far. Recommended until one is seen.
2. **Ledger an intent before each such write.** The wrapper appends a line such as
   `{"path": "context.md", "writing": true}` before write_atomic (read_wrapper_ledger already
   ignores lines without a sha256, so older audits are unaffected), and the audit quarantines
   `.context.md.<16 hex>.tmp` or `view/build/attempt-cache/.<entry>.json.<16 hex>.tmp` only when
   the ledger's last line for that target is the intent. Same proof as U1; needs an attempt.py
   change and a ledger-format note in docs.
3. **Quarantine by shape alone.** Not recommended: it excuses a file any session can make
   without a stop.
4. **The wrapper removes its own stale temp files at the start of each context/asm run.** Does
   not cover the usual case (a session killed at its timeout mid-command), so not enough alone.

## Owner ruling (2026-11-24)

Chosen: option 1, keep them strays. A session killed inside `attempt context` or an
`attempt asm`/`context` cache store stops the night, as now. None has been seen in a run; revisit
only when one is. Options were: 1 keep strays (chosen), 2 ledger an intent before each write,
3 quarantine by shape alone, 4 the wrapper removes its own stale temp files at start.

## Re-check against the code (2026-12-08): neither is safe to quarantine

Read again at d45a03d5. The writes now ledger their targets after the fact (`_ledgered` after
`context.md`, `_ledger_cache` after a store), but still no line before any of them:

- `.context.md.<16 hex>.tmp`: `cmd_context` (attempt.py:2382, cache hit) and
  `contextpack.write_pack` (contextpack.py:1269, via `_rebuild_pack`) write before anything
  is ledgered in that run. `context.md` is rewritten on every run and its ledger line is
  whatever the last run left, so it says nothing about a write in flight. The driver's own
  `write_pack` (driver.py:11551) runs before launch, and a fault there stops the night anyway.
- `view/build/attempt-cache/.asm[.<NAME>].json.<16 hex>.tmp`: `cmd_asm` stores the entry
  (attempt.py:2322) with no ledger line earlier in the run, and NAME is the session's own
  argument.
- `view/build/attempt-cache/.context.json.<16 hex>.tmp`: the store follows `context.md`'s ledger
  line, the only case with a ledger line before the write. But `read_wrapper_ledger` keeps no
  order (proving "last line is context.md" needs a new reader), and `context.md` is ledgered
  by every run, hit or miss, so "context.md ledgered, no cache entry ledgered" also holds
  after a run that stored nothing: a run outside a view (no cache key), or a store that
  `_cache_store` failed and swallowed. A file planted after such a run would be excused. Not
  the U1 standard, where `checks/NNNN.c` without `checks/NNNN.json` names one check that
  never finished.

Only option 2 (an intent line before each write) would meet the standard; the owner's ruling of
2026-11-24 stands, so nothing is excused. Pinned:
`tests/test_codex.py::test_a_context_or_cache_temp_file_stays_a_stray` (both shapes are never
`check_leftovers` and stay inventory strays, even with `context.md` ledgered and no cache entry;
it fails when the inventory excuses `*.tmp`). Left pending: revisit when a run leaves one.

## Incident 2026-12-08: run 20261208-terra-nm stopped on an attempt-cache temp file

The case the 2026-11-24 ruling waited for. Run 20261208-terra-nm (Codex Terra arm, 5 workers)
stopped at 18:43:02: `STOPPED guardrail ... stray paths: build/driver/20261208-terra-nm/tacp/
func_0004B770/attempt-1/view/build/attempt-cache/.context.json.d765b357f47c5159.tmp: a
wrapper-owned file the wrapper's ledger never saw (codex audit)`.

Hypothesis tested and refuted: "the audit of another session that ended (func_0007A0A0, 18:42:40)
scanned func_0004B770's live attempt dir and caught its wrapper mid write_atomic". The audit
never looks outside the ending session's own dir: `_audit` -> `_audited` ->
`_signed_in_strays(session)` runs `check_leftovers`, `attempt_inventory` and
`codex_inventory_strays` on `session.claim.attempt_dir` only (driver.py, `_signed_in_strays`),
and the git-status part (`_unexplained`) never names an ignored build/ path. So the stray was
found by func_0004B770's own audit, and its session had ended, 3 minutes earlier.

What happened (files read on disk, nothing written):

- `transcript.jsonl` (mtime 18:39:42.28): Codex ran `uv run --frozen reverseapoc attempt context`
  (item_1, in_progress), then `error`/`turn.failed`: the ChatGPT usage limit. The session ended.
- Ledger `build/driver/20261208-terra-nm/ledger/tacp__func_0004B770__attempt-1.jsonl` (mtime
  18:39:47.142971100) holds one line, `context.md`: the brokered wrapper (cmd_context, cache
  miss) rebuilt the pack, wrote `context.md` (18:39:47.113) and ledgered it.
- `view/build/` mtime 18:39:47.142971100, the same tick as the ledger append: `_cache_store`'s
  `mkdir` of `attempt-cache/`, then `write_atomic` opened `.context.json.<hex>.tmp` (`open("xb")`).
- `broker/3915f2d354acf21e.response.json` (18:39:47.204, 60 ms later): exit 2, stderr
  `wrote .../context.md; notes: ...` (printed just before `_cache_store`) then `the session ended
  before the broker could answer`. `Broker.stop` saw the session end and `kill_tree`d the
  running wrapper between the temp file's open and its write.
- The quarantined copy is 0 bytes (`_quarantine` copies, so its mtime 18:42:43.835 is the audit's
  time, not the file's): an `open("xb")` with nothing written, as the kill window says.
- The audit ran at 18:42:43, 3 s after func_0007A0A0's record (18:42:40): it waited on the gate
  lock under which audits run (inferred from the order; not traced further). The delay plays
  no part: the file had sat there since 18:39:47.

Root cause: not a race between sessions. The driver's own broker killed its own wrapper
mid-`_cache_store` when the Codex session died on its usage limit, and the audit, as the
2026-11-24 ruling fixed, takes the half-written cache temp file for a stray. Second instance of
the U1 shape (a killed wrapper's write_atomic), on a target the ledger cannot vouch for.

Proposed fix (needs the owner: it reverses the 2026-11-24 ruling for this shape), option 2 of
above, made exact by a fact only the driver holds:

1. The wrapper ledgers an intent before each unvouched write: `{"path": <target>, "writing":
   true}` before `write_pack`/`write_atomic` of `context.md` and before `_cache_store`'s write
   (read_wrapper_ledger ignores lines without a sha256, so older readers are unaffected).
2. A new ordered reader of the ledger: a target is in flight when its last line is the intent.
3. `Broker` records that it killed a running wrapper (`stop()` with `_proc` alive), which no
   session can forge.
4. `check_leftovers` (or a sibling) quarantines `.context.md.<16 hex>.tmp` and
   `view/build/attempt-cache/.<entry>.json.<16 hex>.tmp` only when (2) and (3) both hold, the file
   is regular, and nothing else in the ledger follows the intent; a Claude or Copilot session
   (no broker) gets (2) alone, as U1 has. Everything else stays a stray.
5. Tests first: the 20261208-terra-nm shape (ledger `context.md` + intent, empty
   `.context.json.<hex>.tmp`, broker killed a wrapper) quarantines without a stop; the same
   file with no intent, with the intent followed by the entry's own line, or with no broker kill,
   stays a stray (`test_a_context_or_cache_temp_file_stays_a_stray` keeps the no-intent case).

A cheaper alternative, also the owner's call: `Broker.stop` lets a running wrapper finish (bounded
by RUN_TIMEOUT_S) before answering `_ENDED`, so a session cut off by a limit never leaves a
half-written file; costs up to a check's length per dying session, and a wrapper killed by its
own timeout still leaves the shape.

## Owner ruling (2026-12-08) and Done

Chosen: the proposal above, reversing the 2026-11-24 ruling for these two targets only
(`context.md` and the attempt-cache entries); everything else stays a stray.

- `attempt._intend` appends `{"path", "writing": true}` to the wrapper ledger before each
  `context.md` write (`cmd_context` on a hit, `_rebuild_pack` before `write_pack` on a miss)
  and each cache store (`_cache_store`, asm and context); a failed store ends it with
  `{"path", "writing": false}`. `read_wrapper_ledger` ignores both (no sha256).
- `driver.wrapper_in_flight` reads the ledger in order: a target is in flight when its last
  line is the intent. `driver.write_leftovers` names, per target in flight, the one
  `.<name>.<16 hex>.tmp` beside it (a regular file, the target's only temp, in the attempt dir
  or the real cache dir, never through a link).
- `broker.Broker.killed` records that the broker killed a running wrapper (at its stop or past
  its bound); `_Session.broker_killed` carries it to the audit. A Codex session's write
  leftovers are quarantined only with it; Copilot and agy sessions (no broker) rely on the
  intent alone. The console says "a killed wrapper's temp file quarantined".
- docs/model-routing.md "Faults the drive rides out" says so.

Tests: `tests/test_codex.py::test_wrapper_in_flight_reads_the_ledger_in_order`,
`::test_a_killed_context_or_cache_write_is_a_leftover_only_in_flight` (run 20261208-terra-nm's
shape, other targets, a planted second temp), `::test_a_linked_cache_dir_is_never_walked_for_a_write_leftover`,
`::test_a_context_or_cache_temp_file_not_in_flight_stays_a_stray` (the bcb705cd pin, renamed:
no intent, still strays), `::test_run_20261208_terra_nm_does_not_stop_the_night`,
`::test_the_terra_shape_without_its_proof_still_stops[no intent|no broker kill]`;
`tests/test_copilot.py::test_a_killed_cache_store_needs_only_its_intent_without_a_broker[intent|no intent]`;
`tests/test_broker.py::test_the_broker_records_each_wrapper_it_killed`;
`tests/test_attempt_wrapper.py::test_view_context_and_asm_ledger_an_intent_before_each_write`.
Nothing is left: moved to completed/.
