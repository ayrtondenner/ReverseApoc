---
title: Order picks by similarity to matched functions, cross-EXE included
created: 2026-11-18
area: picking
files: tools/reverseapoc/picker.py, tools/reverseapoc/contextpack.py
source: literature mining of 2026-11-18 (docs/research/notes-ideas-tooling-reproducibility.md #4; docs/research/notes-ideas-agentic-projects.md #2; docs/workflow.md (Select))
---

# Order picks by similarity to matched functions, cross-EXE included

**Why.** workflow.md says to switch to similarity-first picking once enough functions are matched (Lewis found it beat difficulty-first in the long tail), but `picker.py` orders by score only, and the pack's look-alikes come from the same EXE only.

**Do.** Add a similarity score (from the existing retrieval/BSim notes) to the tier queue as an ordering option, and draw pack look-alikes from both EXEs.

**Done when.** `drive --dry-run` shows the similarity order; a held comparison against score order is recorded in docs/model-comparison.md.

**Effort / value.** M / high. Evidence and sources: docs/research/notes-ideas-tooling-reproducibility.md #4; docs/research/notes-ideas-agentic-projects.md #2; docs/workflow.md (Select).

## Status (2026-11-18)

Status (batch 2026-11-18, U4): `drive --order similarity` is built (cross-EXE ratios; pass order D-08 still dominates). Left: the held comparison run, and cross-EXE look-alikes inside the pack (todo cross-exe-lookalikes-in-pack). Owner question: apply similarity across passes (D-08)?

Status (2026-11-24): cross-EXE look-alikes inside the pack are built (todo cross-exe-lookalikes-in-pack, completed). Left: the held comparison run and the owner question above.

## Owner ruling (2026-11-28): within each pass

Pass order (D-08) stays first; the similarity order applies within each pass. This changes one
thing at a time, so the held comparison against score order isolates the ordering.
