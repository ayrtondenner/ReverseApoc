---
title: Twins and flags landings can match a reserved row
created: 2026-12-08
area: flags
files: tools/reverseapoc/flags.py, tools/reverseapoc/twins.py, tools/reverseapoc/driver.py (reserved_keys)
source: held-v2 dry run of 2026-12-08 (docs/benchmarks/held-v2-lookalikes.md, amendment of 2026-12-08)
---

# Twins and flags landings can match a reserved row

**Why.** config/benchmarks/reserved.txt keeps a held set's rows out of the night queues only.
On 2026-11-28 three held-v2 picks were matched outside them: tacp 0x0003A760 by the `flags
approve` landing of F-0093 (14bb47f8), and ufo2p 0x000B76D0 and 0x000B76F0 by `reverseapoc
twins` landings (04eb1cd5, c042cdee). The held pair had to move to held-v2b (271 picks). A flag
landing re-gates the whole unit, so it can also match a reserved row as a unit sibling.

**Do.** Test first. Proposal: `flags approve` refuses (or at least warns about, naming the set) a
landing whose re-gate matches a reserved row, the target or a sibling; `twins` skips a reserved
row with a reason, as it does other skips. Ask the owner refuse vs warn before building.

**Done when.** Both paths are tested against a reserved row, or the todo is closed with the
owner's reason.

## 2026-12-09 status

Owner ruling 2026-12-09: refuse, not warn; releasing a set stays a commit to
config/benchmarks/reserved.txt (no override flag). Built test first:

- `driver.reserved_reasons(config_root)`: each reserved row with the refusal text naming the
  set file(s) that hold it.
- `flags approve` (`_approvable` -> `_refuse_reserved`) refuses, before any write, a landing
  whose gate could match a reserved row: a function the proposal names or one the landed C
  defines that status.csv has not matched (a sibling left as INCLUDE_ASM cannot match and does
  not refuse). Tests: `test_approve_refusals[reserved target]`,
  `test_approve_refusals[reserved sibling]`,
  `test_approve_lands_beside_a_reserved_sibling_it_cannot_match`.
- `twins` skips a reserved target at plan time (`_transfer`), the reason naming the set, so
  `twins --dry-run` shows it and neither the land nor the propose branch touches it. Tests:
  `test_a_reserved_target_is_skipped_naming_its_set[land|propose]`,
  `test_the_dry_run_shows_the_path_of_each_twin[reserved-...]`.

Done when is met: both paths are tested against a reserved row.
