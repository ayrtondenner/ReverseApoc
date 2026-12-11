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

## Status (2026-12-11)

Built, not run (owner ruling 2026-12-11: the probe may use up to 15% of the Claude weekly bar). Positive controls picked: `leakage.POSITIVES` = Q_rsqrt (id-Software/Quake-III-Arena code/game/q_math.c), R_PointToAngle and P_Random (id-Software/DOOM linuxdoom-1.10/r_main.c, m_random.c); `leakage sample` uses them by default, and sample.csv gains unit and name. Runner: `reverseapoc leakage run --dir DIR --arm NAME... --max-usd USD` (tools/reverseapoc/leakage_run.py, tests/test_leakage_run.py), Claude-login arms only, one tool-less `claude -p --safe-mode` turn per prompt from an empty cwd outside the checkout, fail closed on init, limit, stop and budget. Scorer: `leakage objdiff` (container) and `leakage score` (tools/reverseapoc/leakage_score.py, tests/test_leakage_score.py). Pre-registration, a draft pending the owner's go: docs/benchmarks/leakage-probe.md (arms Haiku, Sonnet, Opus, Fable; ceiling $41.46 = 4.32%week and 4.95%fableweek, expected 1.34%week; hard stop --max-usd 144 = 15%week). Left: the owner's go (and rulings on Sonnet and on the Fable bar's share), the run, the Results section and the paper's threats paragraph; the non-Claude arms still need a drive session kind (2.7).

## Done (2026-12-11): the probe ran, every Claude arm clean

Owner ruling 2026-12-11 (up to 15% of the week). Haiku ran first as the canary, then Sonnet,
Opus and Fable: 412 answers, $4.51, all four arms clean with H4 holding (2 to 3 of 3 positive
controls recalled; 0 of 30 matched functions reproduced at W>=90 against 0 of 30 controls).
Results, reference hashes and deviations: docs/research/leakage-controls.md "Results
(2026-12-11)"; the paper paragraph's [result] is filled in. Non-Claude arms remain out of scope
(they need the drive session kind of 2.7).
