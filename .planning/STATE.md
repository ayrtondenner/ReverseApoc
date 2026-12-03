---
gsd_state_version: "1.0"
milestone: v1.0
milestone_name: Milestone 1
current_phase: "07.2"
current_phase_name: FNV-inspired matching pipeline
status: executing
stopped_at: Phase 07.2 context gathered
last_updated: "2026-12-03T14:56:30.171Z"
last_activity: 2026-11-28
last_activity_desc: Phase 07.2 execution started
state_head: 561f4b5c0432e33f37a06c769f415a6a839014cf
progress:
  total_phases: 10
  completed_phases: 7
  total_plans: 145
  completed_plans: 126
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-10-26)

**Core value:** Every match is proven by a deterministic oracle (rebuilt EXE SHA-1 identical to the original, objdiff 100% for the function), never by an agent's own judgement.
**Current focus:** Phase 07.2 — FNV-inspired matching pipeline

## Current Position

Phase: 07.2 (FNV-inspired matching pipeline) — EXECUTING
Plan: 1 of 16
Status: Executing Phase 07.2
Last activity: 2026-12-03 - Completed quick task 261203-gks: docs/toolchain.md per-unit -o rules analysis and KKND/Theme Hospital -o research

Progress: [████████░░] 78%

Next steps:
1. Phase 07.2: all 16 plans complete, VERIFICATION 19/19 `human_needed`; owner UAT 6 tests pending (`/gsd-verify-work 07.2`).
2. Held runs the 2026-11-18 tooling waits on (full-diff A/B at 64-255 B, structure-first and structs at 256 B+, similarity order, held-v2 look-alikes, the leakage recall probe) and the owner rulings on twins and splits (todos under .planning/todos/pending/).
3. Then Phase 8 (clean-room specs).

## Performance Metrics

**Velocity:**
- Total plans completed: 81
- Average duration: -
- Total execution time: 0.0 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 1 | 2 | - | - |
| 2 | 2 | - | - |
| 3 | 10 | - | - |
| 04 | 13 | - | - |
| 05 | 20 | - | - |
| 06 | 27 | - | - |
| 07.1 | 7 | - | - |

**Recent Trend:**
- Last 5 plans: -
- Trend: -

*Updated after each plan completion*
**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 04 P11 | 24min | 3 tasks | 8 files |
| Phase 04 P12 | 9min | 2 tasks | 2 files |
| Phase 04 P13 | 18min | 3 tasks | 5 files |
| Phase 05 P01 | 10min | 2 tasks | 4 files |
| Phase 05 P12 | 42min | 3 tasks | 7 files |
| Phase 05 P18 | 32min | 3 tasks | 7 files |
| Phase 05 P19 | 17min | 3 tasks | 4 files |
| Phase 05 P20 | 25min | 3 tasks | 2 files |
| Phase 07 P48 | 54 min | 4 tasks | 16 files |
| Phase 07 P48b | 48 min | 3 tasks | 8 files |
| Phase 07 P48c | 53 min | 3 tasks | 8 files |

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- [Roadmap]: Phase structure fixed by the owner in `docs/workflow.md`; Milestone 1 phases are numbered 1-8 (Phases 7 and 8 added by the owner on 2026-10-21)
- [Roadmap]: A phase is complete only when its `VERIFICATION.md` passes; ROADMAP checkboxes are annotations
- [Phase 3]: In-place page splice for the MVP; full LE rewrite deferred (reopen trigger: a matched function changes size). Proven: three EXEs rebuild SHA-1 identical (Phase 3 gate)
- [Phase 04]: Game code: Watcom C 10.6 (10.5 byte-identical on the probe, 11.0 tied at -4r, candidate pending Phase 5 matches); linked runtime 10.6, no mix
- [Phase 04]: config/cflags.txt default is * wcc386@10.6 -4r -s -fpi (the flags the scans support); -s kept because only 40/32 functions call __CHK, which get per-glob rules in Phase 5
- [Phase 04]: Phase 4 gate green on host (974 passed, 6 platform-only skips) and container (980 passed, 0 skipped), ruff clean; rebuild SHA-1 identical; check-watcom OK; compiler/probe real tests pass under wibo
- [Phase 04]: cc.log appends are serialised by a stdlib OS lock on the sidecar <log>.lock (fcntl.flock / non-blocking msvcrt.locking retrying only on EACCES), released after the log closes; host and container on one log at once is unsupported (G-04-2)
- [Phase 04]: UAT 2026-10-23: owner re-tested G-04-2 (320 parallel compiles per environment, no lost line) and accepted the shipped `--log` behaviour; a docs note on a nameless or folder `--log` is backlog 999.1; review IN-08..IN-13 (info) left open in 04-REVIEW-DISPOSITION.md
- [Phase 05]: Spike 005 VALIDATED (D-02, D-19): objdiff-cli 3.8.2 scores the converted cmain386 OMF object at 100.0 for __CMain in both EXEs with only an address-to-name map; hybrid pipeline stays
- [Phase 05]: objdiff misses a wrong 2nd relocation of one instruction (100.0, spike 005 P3): the SPL-09 relocation check is the match gate; code sections are named _TEXT on both sides (a .text target is unpaired)
- [Phase 05]: 05-12: Ghidra 12.1.4 + LxLoader v12.1.4-1 (SHA-256 pinned), OpenJDK 21 and clang 18 are in the image; D-20 strip of docs/ and top-level Extensions/ kept (image 898,389,257 bytes)
- [Phase 05]: 05-12: Ghidra makes one one-address function in each EXE's data object (UFO2P 0x0013BD40, TACP 0x002B405C); reconcile (05-16) drops entries outside the code object
- [Phase 05]: 05-18: first UFO2P match func_000A3980 (u_000a34f0) under the default wcc386@10.6 -4r -s -fpi rule; no sweep, no cflags rule, * default unchanged (D-18)
- [Phase 05]: 05-18: target.py leaves references into no functions.csv row and branches out of the code object raw (named in raw_fields, F11 principle) so every real unit cuts and the default ninja graph builds
- [Phase 05]: 05-19: first TACP match func_00055080 (u_00054f20) under the default wcc386@10.6 -4r -s -fpi rule; no sweep, no cflags rule
- [Phase 05]: 05-19: two leaf-sized matches separate no Phase 4 candidate (10.5/10.6/11.0, -4/-5, -o* tied); * default and __WATCOMC__ 1060 stay (D-18, D-14)
- [Phase 05]: 05-20: Phase 5 gate green on main from a clean ninja graph (both units compiled by wcc386@10.6 under wibo, linted, landed SHA-1 identical); both first-match checks exit 0; host 1540p/25 platform skips, container 1563p/2 Windows-only skips, ruff clean; 05-VALIDATION.md signed off 13/13 with build/gate/05-evidence/ logs
- [Phase 05]: UAT 2026-10-24 (5/5 passed): the owner accepted the 05-18 raw-fields deviation from 05-08 (override in 05-VERIFICATION.md), the 898 MB image and capstone 5.0.9 (in the uv venv volume, not the image), and the 7 hand boundary verdicts. Follow-ups: backlog 999.3 (`asm` `_Alphabet` collision, Phase 6) and 999.2 (readlint must reject `func_`/`D_` placeholders, Phase 7)
- [Phase 06]: 06-27 pilot result (D-37): owner run 20261026-005209 reached 3 MATCHED in 40 sessions: ufo2p func_0008A0E0 (07e3ecc), tacp func_0006EE30 (3d005bb) and ufo2p func_0008A100 (558f35a), so 2 UFO2P + 1 TACP, about USD 14 per match. The gate re-checked it independently: each match commit was re-gated in the container (gate --all exit 0, both SHA-1s identical), the final tree passed from clean (ninja verify and gate --all exit 0), the drift and schema tests passed, and no guardrail record was found. All three matches hold under the `*` default; the sweeps leave 10.5/10.6/11.0 and -4r/-5r tied (docs/toolchain.md Phase 6 match evidence)
- [Phase 06]: Owner ruling 2026-10-26: the PARTIAL pilot is accepted. AGT-11 = partial, owner-accepted 2026-10-26 (3/10), and the 10-match target carries to Phase 7. AGT-11 is not marked complete in REQUIREMENTS.md
- [Phase 06]: UAT 2026-10-26 (3/3 passed): fresh owner canary3 = CANARY PASS under the post-review guardrails (CR-01, CR-02, WR-02, WR-04); the owner confirmed the 39 judgment-tier prohibitions incl. row 5 (6180802 timing); progress page passed (Playwright also checked desktop/phone, light/dark). Phone mosaic legibility deferred to backlog 999.4; 06-UI-REVIEW.md scored 17/24 (advisory)
- [Phase 07]: 07-48 trailing filler (owner option A): a 1-15 byte shortfall passes check only when the row end is 16-aligned, no LE fixup lies in the tail, ours ends in a terminal instruction (our fixup fields are data sites) and the original's tail decodes to the row end as any-register alignment filler; land keeps the tail original
- [Phase 07]: 07-48 objdiff branch B: tacp func_0006BEE0 scored 89.6552% against the full row, so check_source cuts a filler-accepted row's objdiff target at start + reloc.length (100% after)
- [Phase 07]: 07-48b: the leading table's span accepts ours short of the original only by alignment filler before a 16-aligned head (07-48 conditions 1, 2, 3, 5; not 4), through check_function(table=True), passed only by check._head_reloc
- [Phase 07]: 07-48b: tacp func_0001E860 (f_0001e860.c) is exact only under -4r -oneatx -s -fpi; it joins Task 2b's D-12 proposal list via 07-48c, not Task 2a; the orchestrator lands it
- [Phase 07]: 07-48c: flags propose --from-batch turns a reverseapoc batch cell's exact records into one D-12 proposal per unit (source batch, author one of AUTHORS, evidence the results JSONL, candidate the whole unit with each row's C at its marker); batch records carry source and source_sha256
- [Phase 07]: 07-48c: the queue's author key is optional and written only when set, so the 44 committed entries round-trip byte for byte; a batch landing carries only Matched-By: <author> with gate attempts 0, so stats classes it human-written

### Pending Todos

None yet.

### Blockers/Concerns

- [Phase 4]: RESOLVED 2026-10-19: Watcom 10.5, 10.6 and 11.0 media are supplied in gitignored `third_party/watcom-media/` (archive.org items Watcom_C_10.5/10.6/11.0; ISO SHA-1s 0722e749…, 211f4e7a…, 1708a29f…, re-checked in this session). Extracted trees go to `third_party/watcom/<ver>/`. RESOLVED 2026-10-21 (04-03/04-06/04-11): install-watcom 10.5 decodes the real BINW/WCC386.EXE from DISKIMGS PCK00017.1/.2 and config/watcom.toml pins it; the main checkout was migrated with --force
- [Phase 4]: For 10.5/10.6, `BINNT\WCC386.EXE` is a 9,216-byte Win32 loader for the LX compiler `BINW\WCC386.EXE`, so the layout needs `binw/` as well as `binnt/`; 11.0's BINNT is native (WCC386.EXE + WCCD386.DLL) (reported by session reverseapoc-f2 on 2026-10-19; CONFIRMED 2026-10-21 by spike 004: the loader opens ..\BINW\WCC386.EXE itself)
- [Phase 5]: RESOLVED 2026-10-24: clang 18 (`clang-18=1:18.1.3-1ubuntu1`, `clang=1:18.0-59~exp2`) is in the Docker image and runs the `reverseapoc lint` gate (05-12); capstone 5.0.9 py3-none wheels work on Python 3.14 (05-03); both re-proven by gate plan 05-20 (container lint and test_lint.py unskipped)
- RESOLVED 2026-10-26: [Phase 6]: Repo visibility must be settled before Pages and listings (Pages on a private repo needs a paid plan). 33-live.log: Pages live, root 200
- [Cross-cutting]: OpenApoc offsets describe the CD v1.00 build (UFO2P CRC32 `0x4749ffc1`); re-locate before reuse
- [Cross-cutting]: RESOLVED 2026-10-21: docs/toolchain.md and docs/learnings.md now say the installed UFO2P.EXE/TACP.EXE are the disc's `UFO2P4.EXE`/`TACP4.EXE` build (spike 003), not a store patch

### Quick Tasks Completed

| # | Description | Date | Commit | Status | Directory |
|---|-------------|------|--------|--------|-----------|
| 261026-9uc | Progress badges and mosaic labels: README Progress section shows two per-EXE shields (UFO2P.EXE, TACP.EXE; tools/progress.py writes one shields.io endpoint JSON per EXE, combined progress-shield.json stays published) and progress.svg draws a label on each large unit (game unit = unit name, library unit = its largest runtime function name; no label on small squares; deterministic bytes; tooltips kept). Brief: .superpowers/sdd/let-s-work-on-phase-effervescent-nebula/progress-visuals-brief.md. TDD. | 2026-10-26 | e5b9d80 | — | .planning/quick/261026-9uc-progress-badges-and-mosaic-labels-readme-progress-section-sh |
| 261026-9ue | Drive timestamps: prefix every `drive:` console line and each attempt's start and finish line printed by `reverseapoc drive` with local time [HH:MM:SS] through an injectable clock seam; exit codes and --json (exactly one document) unchanged. TDD. | 2026-10-26 | 35b8e68 | — | .planning/quick/261026-9ue-drive-timestamps-prefix-every-drive-console-line-and-each-at |
| 261026-9ud | Progress page: new progress.html written by tools/progress.py and published by .github/workflows/pages.yml, linked from the README; per-EXE percent bar plus a one-tick-per-function strip and the labelled mosaic inline, design plan in the brief (system font, existing palette, dark scheme, no JavaScript, deterministic). Depends on the badges-and-labels task (same file tools/progress.py). TDD. | 2026-10-26 | 6bea752 | — | .planning/quick/261026-9ud-progress-page-new-progress-html-written-by-tools-progress-py |
| 261101-b5f | drive --fable-trial: opt-in Fable night on Opus-PARTIAL functions (D-09 owner opt-in, A/B) | 2026-11-01 | df0519d | A/B ran 2026-11-16 as held run 20261116-fable-ab (docs/model-comparison.md) | [261101-b5f-opt-in-drive-flag-for-a-fable-trial-nigh](./quick/261101-b5f-opt-in-drive-flag-for-a-fable-trial-nigh/) |
| 261101-js8 | Timed-out drive sessions record a stream cost lower bound instead of zeros | 2026-11-01 | 6fde4ef | — | [261101-js8-record-a-lower-bound-cost-for-timed-out-](./quick/261101-js8-record-a-lower-bound-cost-for-timed-out-/) |
| 261101-qvp | Batch harness in tools/reverseapoc/batch.py with reverseapoc judge and batch verbs (spike 010/011 port, TDD) | 2026-11-01 | d9d370f | complete | [261101-qvp-move-the-spike-010-011-batch-harness-int](./quick/261101-qvp-move-the-spike-010-011-batch-harness-int/) |
| 261107-qka | Converter curve harness in .planning/converter-curve (point 8 baseline reproduces Point 7 by the matched-row control) | 2026-11-08 | 6924bd53 | — | .planning/quick/261107-qka-measurement-harness-for-the-converter-follow-ups-copy-planni |
| 261107-qkb | Lift signed divide by a power of two (point 9: op cdq 125 to 31, exact 18 near 12 unchanged) | 2026-11-08 | 67c25cf1 | — | .planning/quick/261107-qkb-lift-signed-divide-by-a-power-of-two-in-tools-reverseapoc-li |
| 261107-qkc | One argument count per callee, no E1151 (point 10: compile-failed 27 to 0, exact 18 near 12 unchanged) | 2026-11-08 | 19b2245f | — | .planning/quick/261107-qkc-fix-e1151-in-the-lifter-externs-setdefault-keeps-the-first-c |
| 261107-qkd | Lift struct copies, inline strlen and memcpy, x87 forms; header prototype fix 47b09fa0 (point 11 and 13) | 2026-11-08 | 370a652d | — | .planning/quick/261107-qkd-lift-string-ops-movsd-repne-scasb-rep-movsd-movsw-45-first-r |
| 261107-qke | Close the Phase 7.1 review leftovers WR-02, IN-01, IN-02, IN-03 (point 12) | 2026-11-08 | d865e156 | — | .planning/quick/261107-qke-close-the-phase-7-1-review-leftovers-in-planning-todos-pendi |
| 261107-qzx | Cache unchanged sibling unit objects in attempt check (second check 86 s to 19 s, cc.log +1) | 2026-11-08 | d7bfbee7 | complete | [261107-qzx-cache-unchanged-sibling-unit-objects-in-](./quick/261107-qzx-cache-unchanged-sibling-unit-objects-in-/) |
| 261109-gzt | Lifter takes header prototype counts and types (curve point 15: three outside-Tier-1 compile failures fixed, Tier 1 18/12 unchanged; post-merge fix 9749898d) | 2026-11-09 | febd017e | — | .planning/quick/261109-gzt-lifter-header-prototype-argument-counts-agreed-counts-in-too |
| 261109-gzu | Driver parks a function for the night after a sweep hit (totals.parked) | 2026-11-09 | 03123eb8 | — | .planning/quick/261109-gzu-driver-parks-a-function-for-the-rest-of-the-night-once-a-swe |
| 261109-gzv | attempt check shows our disassembly beside the original at the first difference; sweep cells show first_va and size | 2026-11-09 | 77a2b668 | — | .planning/quick/261109-gzv-attempt-check-output-shows-the-session-s-own-compiled-object |
| 261109-gzw | Brace globs in Glob/Grep; attempt asm/context cache per view (asm 1.03 to 0.70 s, context 8.24 to 0.75 s) | 2026-11-09 | 9c8a875f | — | .planning/quick/261109-gzw-hooks-accept-brace-globs-e-g-a-b-in-the-attempt-command-form |
| 261109-gzy | Worktree shell commands that spell the main checkout are denied, fail closed (two security rounds; residual risk todo) | 2026-11-09 | bf8a7f56 | — | .planning/quick/261109-gzy-project-pretooluse-hook-tools-reverseapoc-hooks-py-via-claud |
| 261109-gzz | probe/README.md figures re-read or marked as preview | 2026-11-09 | 03c1d99b | — | .planning/quick/261109-gzz-probe-readme-md-identify-the-lines-taken-from-07-1-research |
| 261110-f30 | Spike 012 per-arm comparison table (stats --run), list prices for Codex/agy arms, land-held credits every arm that matched | 2026-11-10 | 725fce51 | — | [261110-f30-spike-012-comparison-table-and-multi-arm](./quick/261110-f30-spike-012-comparison-table-and-multi-arm/) |
| 261112-fds | 999.12a size-routed cascade core (drive --cascade, [routing], --arm-cap) | 2026-11-12 | 2ccc2111 | — | .planning/quick/261112-fds-backlog-999-12a-size-routed-cascade-core-roadmap-md-phase-99 |
| 261112-fdt | 999.12b cascade escalation and pause hand-off | 2026-11-12 | 6d96fdbd | — | .planning/quick/261112-fdt-backlog-999-12b-cascade-escalation-and-pause-handoff-depends |
| 261112-fdu | causes folds hex addresses into one key | 2026-11-12 | 94a4c824 | — | .planning/quick/261112-fdu-todo-planning-todos-pending-causes-hex-address-keys-md-in-to |
| 261112-fdv | watcom-decomp skill names actions, not Claude Code tools | 2026-11-12 | f0b64cf4 | — | .planning/quick/261112-fdv-todo-planning-todos-pending-skill-harness-neutral-wording-md |
| 261112-fdw | worktree hook allowlist closes the residual bypasses | 2026-11-12 | 2c7db2fa | — | .planning/quick/261112-fdw-todo-planning-todos-pending-worktree-hook-residual-bypasses |
| 261112-fdx | slot model lines A-C drawn past the 07.1 sweep (D broke) | 2026-11-12 | cf4cc3c0 | — | .planning/quick/261112-fdx-todo-planning-todos-pending-slot-model-array-ties-md-what-is |
| 261119-bhq | boundary-fixes.csv input and suspects on the board | 2026-11-19 | 199378c3 | — | — |
| 261119-bhm | agy network tools denied, search-web probe | 2026-11-19 | f55c25e8 | — | — |
| 261119-bhl | gate refuses pragma and inline asm on every harness | 2026-11-19 | afff156d | — | — |
| 261119-bho | stats --compare finished picks and Holm | 2026-11-19 | 2305abaa | — | — |
| 261119-bhn | reverseapoc handoff threshold and return rules | 2026-11-19 | 3800328e | — | — |
| 261119-bhk | relocation control in the nightly preflight | 2026-11-19 | cacca532 | — | — |
| 261119-bhj | tool provenance class | 2026-11-19 | 9e3c67bd | — | — |
| 261119-bhp | three-shapes stop rule at 256 B and up | 2026-11-19 | e4dbdcff | — | — |
| 261128-f4x | drive-hook-gaps-3: close the drive guard gaps (quote-aware heredoc scanner with a certainty rule; image rmi/rm/prune refused; launcher judged by its program, every interpreter's script run refused under a live drive, owner ruling 2026-11-28; padded edit path trimmed, Unicode padding refused). Four parallel lanes in worktrees, reviewed and security-reviewed, fix rounds on main. | 2026-11-28 | 686deea4 | verified | [261128-f4x-drive-hook-gaps-3](./quick/261128-f4x-drive-hook-gaps-3/) |
| 261128-isn | Drive guard: more interpreters (php, lua, Rscript, java, tclsh, zsh/dash/ksh/fish, awk on any call) and code runners (make, npm/npx/pnpm/yarn, go, dotnet, cargo, busybox) count as script runs; owner chose extend over allowlist (2026-11-28). | 2026-11-28 | 514a3e0b | verified | [261128-isn-extend-interpreter-list](./quick/261128-isn-extend-interpreter-list/) |
| 261203-gks | Update docs/toolchain.md: per-unit -o rules analysis and KKND/Theme Hospital -o research | 2026-12-03 | 1e6769a2 | verified | [261203-gks-update-docs-toolchain-md-per-unit-o-rule](./quick/261203-gks-update-docs-toolchain-md-per-unit-o-rule/) |

### Roadmap Evolution

- Phase 7 added: Mechanics-first decompilation (owner decision 2026-10-21; DEC-01..06)
- Phase 8 added: Clean-room specs for OpenApoc (owner decision 2026-10-21; SPEC-01..09, CC0-1.0, OpenSpec format)
- Phase 07.1 inserted after Phase 7: Matching tooling (URGENT)
- Phase 07.2 inserted after Phase 7: FNV-inspired matching pipeline: backlog 999.5-999.11 promoted (owner, 2026-11-09) (URGENT)

## Deferred Items

Items acknowledged and deferred at milestone close, most recent first:

| Category | Item | Status | Deferred At | Milestone |
|----------|------|--------|-------------|-----------|
| Phase 6 carry-in | DI-01..DI-37, the items carried into Phase 6 from Phases 1-5 and the owner's 2026-10-24 additions; one row each, with the closing commit or ruling, in [06-DEFERRED-LEDGER.md](phases/06-reporting-and-agent-pilot/06-DEFERRED-LEDGER.md) | every row closed or ruled; checked by the 06-27 phase gate (06e3aa3) | 2026-10-24 (Phase 6 discuss) | v1.0 |

## Session Continuity

Last session: 2026-11-09T17:10:31.896Z
Stopped at: Phase 07.2 context gathered
Resume file: .planning/phases/07.2-fnv-inspired-matching-pipeline/07.2-CONTEXT.md
