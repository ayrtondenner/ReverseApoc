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
