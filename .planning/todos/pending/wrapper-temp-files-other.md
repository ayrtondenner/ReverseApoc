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
