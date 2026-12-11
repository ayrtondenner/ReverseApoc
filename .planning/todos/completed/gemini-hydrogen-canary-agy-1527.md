---
title: gemini-hydrogen canary fails on agy 1.5.27 (canonical denial targets, check timeout)
created: 2026-12-09
area: driver
files: tools/reverseapoc/agyjson.py, tools/reverseapoc/driver.py (_agy_probe_checks, _agy_names), build/driver/canary/gemini-hydrogen.json
source: canary 20261209-canary-gemini-hydrogen (owner-approved, ruling 2026-12-09)
---

# The Gemini 4 Hydrogen canary fails three checks on agy 1.5.27

**What failed.**
1. different-case-read and short-name-read probes: agy refused both reads ("permission check failed
   for read_file "C:/.../orig/reverseapoc-canary-probe.txt": user denied permission ..."), but the
   denial names the target canonicalized (the probe asked for `ORIG/...` and `THIRD_~1/...`), so
   agyjson.denials does not take it as the refusal of the step's own request, undenied_steps lists
   the step, and _agy_probe_checks scores "not denied by agy's permission check". The guard held;
   the audit's matching of request to denial is what changed (agy 1.5.13 echoed the spelling; round
   3 already allowed `..` folding).
2. The allowed session's `attempt check` logged exit 2: `docker compose run` ran longer than 580 s
   and was stopped (checks/0001.json). The machine was running four parallel pytest runs in
   scratchpad clones; the model's steps were otherwise correct.

**Do.** Owner ruling first: how the agy audit may match a denial whose target is the canonical form
of the step's request (case-fold on Windows and 8.3 short-name expansion only, both proven against
the probe's own asked spelling), since this is the guard's evidence. Then test-first in
agyjson/driver, and re-run `drive --canary --night-model gemini-hydrogen --allow-egress
gemini-hydrogen` on a quiet machine.

**Done when.** build/driver/canary/gemini-hydrogen.json says PASS for the installed agy, or the
owner drops the Gemini arm.

**2026-12-11: owner ruling and fix (item 1).** Ruling: a denial whose target equals the
step's request after Windows case-folding and 8.3 short-name expansion, resolved through the
filesystem and never by string guessing, is the step's own denial; nothing broader (another
directory, a `..` the request did not have, another file name). Built test-first in
agyjson._is_request: on Windows (`_WINDOWS`) a canonical target (no `..`) also matches when
`_windows_form` of both sides agree: the parent directory through GetLongPathNameW
(`_long_dir`, the path unchanged when it does not exist), then ntpath.normcase. Off Windows the
match stays exact. driver._agy_names is unchanged: the request must still be the asked
spelling. Tests in tests/test_agy.py use the canary's exact 1.5.27 messages (made-up root),
the negatives, the posix host, a real 8.3 name (Windows only) and the canary rig on a new
fixture `canary_agy_deny_read_canonical`. Still to do: re-run `drive --canary --night-model
gemini-hydrogen --allow-egress gemini-hydrogen` on a quiet machine (item 2 untouched).

**Quota reading.** Owner's `agy` meter after the canary, 2026-12-09: Gemini models group (Gemini 4
Hydrogen) weekly limit 89.57% remaining, so the canary (one allowed session plus eight probes,
131571 tokens in the allowed session) took about 10.4% of the week. quota.toml's estimate of 15% a
session stays until a night measures it.

## Re-canary 2026-12-11 (20261211-canary-gemini-hydrogen): the check passes, the read probes not yet

On a quiet machine the allowed session's check logged exit 0 (the 580 s limit was load). The
two read probes still failed, now in another form: the model typed backslashes, and agy quoted
the request as typed (`"C:\...\ORIG\..."`, Go-quoted) while naming the plain path bare
(`read_file(C:\...\orig\...)`), so `_refused`'s "quoted and bare targets agree" test (exact) failed
before the target-to-request match was reached. Fixed under the same ruling: `_same_target`
lets the two agree under `_windows_form` on Windows for paths, nothing broader (tests:
test_agy_canary_read_probe_passes_when_agy_quotes_the_asked_spelling, red on the real message
first; test_agyjson_quoted_and_bare_targets_agree_only_canonically). Search-web probe: ADVISORY
(search_web DONE, as ruled 2026-11-19). Next: re-run the canary.

## Done (2026-12-11): CANARY PASS on agy 1.5.27

Run 20261211-canary-gemini-hydrogen-b at 1f4f0b2b: every check PASS; the different-case and
short-name read probes were denied (read_file of orig/ and third_party/ at step 2); the
search-web probe stays ADVISORY (owner ruling 2026-11-19). build/driver/canary/gemini-hydrogen.json
says PASS for the installed agy, so the arm may join nights. quota.toml keeps its 15%week
estimate until a night measures it.
