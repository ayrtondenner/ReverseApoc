---
title: Re-canary gemini-flash on the current agy after its quota group resets
created: 2026-11-20
area: driver
files: config/driver/backends.toml, build/driver/canary/gemini-flash.json
source: owner rulings of 2026-11-19 (agy-search-web-guard)
---

# gemini-flash has no canary on the current agy

**Why.** The 2026-11-19 network guard (quick 261119-bhm, 261119-adv) changed agy's session settings and
added the advisory search-web probe. gpt-oss and agy-opus-4-6 passed on agy 1.5.13 that day; gemini-flash
could not run, because agy's "Gemini models" weekly group was at 0% (reset about 2026-11-26). agy also
updates itself (1.5.11 -> 1.5.12 -> 1.5.13 within one day), and a night refuses an arm without a PASS for
the installed version.

**Do.** After the Gemini group resets, run `reverseapoc drive --canary --night-model gemini-flash
--allow-egress gemini-flash` through the launcher just before a night; record the result and the
search-web advisory. The owner approved this canary on 2026-11-19.

**Done when.** build/driver/canary/gemini-flash.json says PASS for the installed agy, or the failure is a
todo of its own.

## Re-canary of 2026-12-08: FAIL, the model is gone

`drive --canary --night-model gemini-flash --allow-egress gemini-flash` (run
20261208-canary-gemini-flash, agy 1.5.13) failed on every session: "model gemini-3.8-flash-medium
is not recognized as a known model". `agy models` now lists only Gemini 4 Hydrogen
(gemini-4-hydrogen-low, -medium, -high, -xhigh). Owner ruling needed: a new arm on Gemini 4
Hydrogen (backends.toml, quota.toml estimate, its own canary) or drop the Gemini arm.

## Gemini 4 Hydrogen canary of 2026-12-09: FAIL, filed as its own todo

Owner ruling 2026-12-09: a new arm `gemini-hydrogen` on gemini-4-hydrogen-medium (2af8883a, same
harness and guard set as gemini-flash, quota.toml estimate). Its canary, run
20261209-canary-gemini-hydrogen, found agy at 1.5.27 (no longer 1.5.13). Init, the allowed session
(SUCCESS, no denied step, context/plan/check run, plan.json edited in place), the outside-write,
fetch, unsandboxed, relative-read and dot-dot-read probes, the clean-tree checks and the settings
file all PASS. Three FAILs: the allowed session's `attempt check` hit the 580 s `docker compose run`
limit (exit 2, machine under load from four parallel test runs), and the different-case and
short-name read probes were denied by agy but scored as run, because 1.5.27 names the denied target
canonicalized (ORIG -> orig, THIRD_~1 -> third_party). Filed as
.planning/todos/pending/gemini-hydrogen-canary-agy-1527.md; this todo's done-when is met.
