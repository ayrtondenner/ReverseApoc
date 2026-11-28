---
title: Transfer matches between UFO2P and TACP twins without model tokens
created: 2026-11-18
area: twins
files: tools/reverseapoc/twins.py
source: literature mining of 2026-11-18 (docs/research/notes-ideas-tooling-reproducibility.md #5; docs/research/notes-ideas-llm-decomp-research.md #5; docs/workflow.md (Select, line 44))
---

# Transfer matches between UFO2P and TACP twins without model tokens

**Why.** docs/workflow.md calls UFO2P/TACP twin functions the cheapest wins, but nothing implements twin transfer: a match in one EXE is never tried in the other. Lewis's long-tail post and coddog support clone transfer.

**Do.** First count the twins (byte-identical or relocation-identical functions across the EXEs and within each). Then a deterministic `twins` step: copy a matched source to its twin's unit, run the normal gate, and land it with no agent session.

**Done when.** The count is recorded; a test proves a twin lands through the gate; a night reports twin landings separately from agent matches.

**Effort / value.** S-M / high. Evidence and sources: docs/research/notes-ideas-tooling-reproducibility.md #5; docs/research/notes-ideas-llm-decomp-research.md #5; docs/workflow.md (Select, line 44).

## Status (2026-11-18)

Status (batch 2026-11-18, U13, merge d8a4b11d): `reverseapoc twins` is built and a test lands a twin through the gate. Dry run: 84 unmatched rows with a matched twin, 72 candidates, 67 pass on the host. Left: the owner's go to land them.

## Closed (2026-11-28)

Every "Done when" item holds:
- the count is recorded (dry run of 2026-11-18);
- a test lands a twin through the gate;
- `stats` reports tool landings, `Matched-By: reverseapoc twins`, apart from agent matches (ruling 2026-11-19).

59 twins landed on 2026-11-18 (git log, "as a twin of").

A dry run on main at 0e5b004b counts:
- 270 bodies shared across the EXEs (UFO2P 340 rows, TACP 333);
- 40 bodies shared inside UFO2P (142 rows) and 29 inside TACP (108);
- 28 unmatched rows with a matched twin: 16 candidates (new, from matches since 2026-11-18) and 12 skipped.

The 12 skips are all of one kind: a callee's twin address that the target EXE's functions.csv names no func. Landing the 16 is a run of `reverseapoc twins`, not new code.
