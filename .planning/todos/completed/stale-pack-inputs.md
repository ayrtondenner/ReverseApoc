---
title: The drive's preflight should refuse stale signature and struct tables
created: 2026-12-31
area: driver
files: tools/reverseapoc/driver.py, tools/reverseapoc/signatures.py, tools/reverseapoc/structs.py
source: held-v4 preparation (docs/learnings.md, 2026-12-30)
---

# Stale pack inputs go unnoticed

**Why.** From the 2026-11-19 splits to 2026-12-30 every pack carried a "stale" note in place of its callee
signatures, and no run noticed. `structs.json` carries no key at all, so it cannot even say it is stale.

**Do.** In preflight, compare `signatures.table_key` with each table's `key` and refuse (or rebuild, about
two minutes for both EXEs) when they differ. Give structs.json the same key.

**Done when** a drive over a changed functions.csv cannot start with stale tables, with tests.
