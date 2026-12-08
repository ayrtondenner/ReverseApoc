---
title: Leakage controls: a contamination ledger and a recall probe
created: 2026-11-18
area: paper
files: docs/research/leakage-controls.md
source: literature mining of 2026-11-18 (docs/research/notes-ideas-llm-decomp-research.md #10)
---

# Leakage controls: a contamination ledger and a recall probe

**Why.** The paper claims the source was never published; the memorization-floor and Reveree work ask for evidence, not assertion.

**Do.** A ledger of any public partial sources found; a recall probe (ask models for known function bodies without context); a naming-floor ablation; hypotheses written before the run.

**Done when.** A dated report in docs/research and a paragraph in the paper's threats section.

**Effort / value.** S / medium (high for the paper). Evidence and sources: docs/research/notes-ideas-llm-decomp-research.md #10.

## Status (2026-11-18)

Status (batch 2026-11-18, U14): docs/research/leakage-controls.md (contamination ledger, pre-registered recall probe, draft threats paragraph). Left: the probe run, and the paper's threats paragraph.

## Status (2026-12-08)

Sampler and prompt writer built (owner ruling: build it now, run it later): `reverseapoc leakage sample --out build/leakage`, tools/reverseapoc/leakage.py, tests/test_leakage.py. Dry run at d45a03d5: 30 matched and 30 controls (10 per stratum each), 10 name-probe rows, 100 prompt files; nothing sent to any model. The readings it fixes and the counts are in docs/research/leakage-controls.md §2.3. Left: pick the three positive controls; build the runner (a no-tool drive session kind per harness, §2.7) and the §2.5 scorer; run in a hold run; the paper's threats paragraph.
