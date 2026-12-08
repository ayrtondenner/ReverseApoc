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
