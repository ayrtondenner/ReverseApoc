# Spike Manifest

## Ideas

### le-round-trip-facts
Confirm, on the real UFO2P.EXE, TACP.EXE and SMKP.EXE, the LE layout facts the Phase 3
byte-identical round trip relies on: page map, fixup records and straddlers, the byte-region
tiling, and the 27 bytes after the last page. Each spike cross-checks `tools/reverseapoc/le.py`
against an independent raw reader. The spikes feed plan 03-05 Task 2, which pins only confirmed
facts as regression tests and in docs/toolchain.md. Spikes 001 + 002 together are "the LE
edge-case spike" named in that task's precondition, and spike 003 is "the 27-byte trailer spike".

**Requirements:**

- Read orig/ only and write nothing.
- Print only offsets, lengths, counts, booleans, the first 4 trailer bytes and SHA-1s, never
  game bytes.
- Cross-check le.py with an independent raw reader (`001-le-pages-and-fixups/rawle.py`, struct
  only), not with le.py's own view.
- Take expected SHA-1s from `targets.load_manifest`, never from a copied string.
- Whatever spike 003 finds, the trailer stays opaque and is carried unchanged (D-10).

### compiler-identification
Confirm that the original Watcom compilers (10.5, 10.6, 11.0) run under wibo 1.2.0 in the
reverseapoc-build container from the read-only `third_party/watcom` trees, and that the objects
they produce equal the native Windows host compile after normalization (D-03). Spike 004 is the
Phase 4 roadmap spike; its results are logged by plan 04-11 in `build/gate/04-native-vs-wibo.txt`.

**Requirements:**

- The compilers and the game are user-supplied and stay out of the image and the repo.
- Compare raw and normalized SHA-1s (THEADR and COMENT class 0xE9 dropped); gate on normalized.
- Record SHA-1s and banners only, never compiler or object bytes.
- 10.5 runs only with the BINW compiler that `install-watcom 10.5` decodes (D-01).

### split-and-first-matches
Confirm, before any Ghidra or splitter work (D-01), that objdiff-cli 3.8.2 in the
reverseapoc-build container diffs a Watcom OMF object converted to ELF32 against a target ELF cut
from the LE, using the known-good `cmain386` runtime row of both EXEs and Watcom's own
`SRC/STARTUP/386/CMAIN386.C`. The verdict follows D-02, with the target-side address-to-name map
counted as normal relocation mapping (D-19), and decides hybrid pipeline vs fallback. Spike 005
is the Phase 5 roadmap spike; the production writers (plans 05-02, 05-06, 05-08) re-prove the pair
in plan 05-18.

**Requirements:**

- Print and record names, addresses, counts, booleans, percentages and SHA-1s only, never game
  bytes, Watcom source text, object bytes or disassembly; objects stay in gitignored build/.
- Read CMAIN386.C in place from the owner's read-only `third_party/watcom/10.6/` tree; never
  copy it, or any other Watcom file, into a tracked path.
- Take target bytes from `le.load_flat(relocate=False)` and relocations from `le.fixups()` only
  (P4), never from Ghidra or a relocated image.

### reporting-and-agent-pilot
Confirm whether decomp.wtf v0.10.6 fork mode, unpatched, accepts the repo's stub convention: a
bare `INCLUDE_ASM(func_X);` marker per function not matched yet, objdiff linker names `func_X_`,
and the D-12 check in configure.py. The checks are code evidence from the pinned source plus a
half-day WSL2 smoke run that submits func_000A3980's known C through `compile_and_diff` (D-01).
The verdict follows D-02, and D-03 decides the AGT-10 agent layer for the Phase 6 pilot. Spike
006 is the Phase 6 roadmap spike.

**Requirements:**

- Read the decomp.wtf source as text only (Path.read_text, ast.parse) in a scratch directory
  under the gitignored build/. Never import, execute or vendor it on the host, and never commit
  any of it (docs/legal.md).
- Install and run decomp.wtf only inside the WSL2 distro, from the pinned v0.10.6 tag tarball.
  Do not patch it, and do not build the WSL2 toolchain (ninja, wibo, objdiff-cli, Watcom) to make
  it pass.
- Record tool messages, names and addresses only, never listing or object bytes.

### mechanics-first-decompilation
Locate, before any Tier 1 matching, the code behind the OpenApoc checklist items of Phase 7
(D-01): the #997 tick rate and the #263-1 battle-to-agent training rule first, then entry rows
for most remaining items, by the BIOS-tick readers (D-26), UI strings through `get_text`, file
and hand-off-file xrefs, OpenApoc data-table offsets re-located by VA identity, and the call
graph. Spike 007 is the Phase 7 roadmap spike (D-03); its verdict decides how the Tier 2-4 drafts
(07-25, 07-28, 07-32) locate entries, and any #997 finding goes to the owner at once.

**Requirements:**

- Read orig/, the Steam `cd.iso` and any OpenApoc headers read-only, in memory; write nothing.
- Print and commit addresses, counts, booleans, rates, protocol or rate constants and keyword
  labels only, never game strings, game bytes or instruction text.
- OpenApoc offsets and headers are locators only: read from the gitignored
  `build/openapoc-extractors/`, never committed (GPL; D-21). No OpenApoc contact: findings go to
  the owner, who alone decides any #997 comment.
- Rebuild what is tested (edges, caller counts) from rawle.py bytes and fixups; cross-check
  `reverseapoc` modules, never take a fact from them as its own proof.

### night-economics
What a matching or readability night buys per unit of the owner's Ultra usage: whether Fable
(claude-fable-5-1) matches functions Opus left PARTIAL at a better cost per match (`drive
--fable-trial`, quick task 261101-b5f), and what a first readability night costs and lands on the
units already matched. The owner authorized the orchestrator to run these nights (2026-11-01).

**Requirements:**

- Owner-authorized real nights only; nothing else writes under the checkout while one runs.
- Compare on the committed attempt log (model, outcome, cost, minutes), with Opus retries after
  a PARTIAL as the baseline for the Fable trial.
- Record counts, rates, dollars, addresses and flag cells only; no game bytes or C source.

- Spike 015 (owner, 2026-12-15): the Codex and Copilot arms may get egress (D-11) for the large-function sample; the Copilot budget for it is up to about 950 credits.
- A held comparison freezes one pick sample first and runs every arm on the same picks once (`--hold --attempts 1`), with a same-sample control arm.

### deterministic-matching
Can Phase 7 go tool-first, as Daggerfall, Theme Hospital and NHL95PC did, with Claude sessions
only for the long tail? A batch harness compiles with the real wcc386 10.6 and judges like
`check`. A converter turns assembly into C89, a fix loop works the biggest failure group, a
scripted variant search tries Watcom's sensitivities, and the matches go through the real gate.
Unreadable C comes first; readability comes later (owner decision, 2026-11-01).

**Requirements:**

- Tool-first; Claude sessions only for the tail. No `uv run reverseapoc drive` and no
  `claude -p` in a spike. Check that no drive is running before writing under the checkout.
- The real compiler is the judge, with `check`'s relocation masking. A control (every matched
  Tier 1 function exact, plus a planted mutant that fails) runs before any converter number
  counts.
- A seeded, committed sample, stratified by size bucket. Every number comes from a command
  that was run.
- Generated C and logs live under build/spike-NNN/. No inline asm, no `#pragma`, C89 only.
  config/cflags.txt is never edited: other flag cells go through temporary rule files, as
  `check --sweep` does.
- The rule for restructuring matched code is only drafted; the owner applies it.

## Spikes

| # | Idea | Name | Type | Validates | Verdict | Tags |
|---|------|------|------|-----------|---------|------|
| 001 | le-round-trip-facts | le-pages-and-fixups | standard | Given the three EXEs, when every page-map entry and fixup record is walked raw, then pages are physical/identity, fixups internal, 14/11/2 straddlers on both pages, one off32 per file cut into BSS, le.fixups() agrees | VALIDATED | le, fixups, page-map, straddlers, dos4gw |
| 002 | le-round-trip-facts | le-region-tiling | standard | Given the LE header fields, when each file is cut into extender/stub/header/loader/fixups/padding/pages/trailer, then the regions tile [0, size), loader section ends at fixup end, padding is zero, and reassembly reproduces the load_manifest() SHA-1 | VALIDATED | le, region-map, tiling, reassembly, sha1 |
| 003 | le-round-trip-facts | trailer | standard | Given the 27 bytes after the last page in UFO2P/TACP, when checksum, installer-stamp and DOS/4GW-bind hypotheses are tested and the CD v1.00 build compared, then the trailer is identified or stays opaque (D-10) | PARTIAL | le, trailer, dos4gw, cd-build, d-10 |
| 004 | compiler-identification | wibo-watcom | standard | Given wibo 1.2.0 in the reverseapoc-build image and the read-only third_party/watcom trees, when each version's BINNT/WCC386.EXE compiles a C89 probe, then 10.5 (decoded BINW), 10.6 and 11.0 produce objects whose normalized SHA-1 equals the native host compile | VALIDATED | watcom, wibo, compiler, d-01, d-03 |
| 005 | split-and-first-matches | objdiff-omf-elf | standard | Given the cmain386 rows of UFO2P/TACP, CMAIN386.C read from the owner's 10.6 tree and objdiff-cli 3.8.2, when the reverseapoc cc object is converted to ELF32 and diffed against a target cut from le.py bytes with LE-fixup relocations, synthesized PC32 calls and an address-to-name map, then objdiff reports match_percent 100.0 for __CMain | VALIDATED | objdiff, omf, elf, d-01, d-02, d-19 |
| 006 | reporting-and-agent-pilot | decompwtf-fork-stub | standard | Given pinned decomp.wtf v0.10.6 and the repo's bare INCLUDE_ASM(func_X); markers with objdiff names func_X_, when fork mode opens a clone in WSL2 and func_000A3980's C is sent through compile_and_diff, then it replaces the marker, builds with our ninja and objdiff and check exits 0 | INVALIDATED | decomp.wtf, fork-mode, d-01, d-02 |
| 007 | mechanics-first-decompilation | locate-997-training | standard | Given UFO2P/TACP, their fixups and functions.csv, when the BIOS-tick readers, get_text strings, data-table and hand-off xrefs and the call graph are followed, then the #997 tick rule and the #263-1 training rule are located and most D-01 items get an entry row | PARTIAL (tick rule located; the #263-1 TACP accrual is not; the plan's formula alone reads VALIDATED) | mechanics, 997, training, get_text, bios-tick, d-03, d-26 |
| 008 | night-economics | fable-trial-matching | comparison | Given functions Opus left PARTIAL, when a drive --fable-trial night runs them on claude-fable-5-1, then its match rate, cost per match and minutes per session beat Opus retries | INVALIDATED (0/24 Fable vs 0/134 Opus retries; the backlog is a flags problem: 55 of 102 partials hit 100% under another flag cell) | fable, opus, d-09, d-12, cost, flags |
| 009 | night-economics | readability-pilot | standard | Given the units with matched functions, when a small drive --session readability night runs, then units land readlint-clean with bytes unchanged, renames go through proposals, and the cost per unit is known | VALIDATED (12/12 LANDED, 20 renames, $4.48, gate --all SHA-1 identical) | readability, readlint, d-17, d-19, d-30, renames |
| 010 | deterministic-matching | deterministic-matching | standard | Given Tier 1's unmatched must-match functions, when a converter plus a scripted variant search compiles every candidate with the real wcc386 10.6 and judges it like check, then 60%+ of a seeded stratified sample matches and Tier 1 compiles and compares in 10 minutes or less | PARTIAL (throughput GO: Tier 1 in 10 s host, 25 s container; converter plus variants 23/200 = 11.5%, 0/100 at 256 B and up; 532 of 886 rows end in filler that only -ot/-oneatx produce, so most of Tier 1 likely compiles under wrong flags) | converter, lifter, batch, variants, flags, filler, oneatx, d-12 |
| 011 | deterministic-matching | flags-from-filler | standard | Given Tier 1 rows ending in Watcom alignment filler, when compiled under the inferred -oneatx cell by the converter (all 886 rows) and by 3 parallel subagents (14 seeded rows), then the match rate rises and the filler is evidence of the flags | PARTIAL (converter 6 to 52/886, of which 32 are alignment only and 13 need -oneatx; agents 6/14 exact, 4/6 at 64-255, 2/5 at 256-1023, 0/3 at 1 KB+; the filler is mostly one-function-object linker alignment, not flags: -oneatx breaks 12 of 66 matched functions) | flags, filler, oneatx, alignment, agents, check-length-rule |
| 012 | night-economics | model-routing | comparison | Given one frozen 20-pick list stratified 7/7/6 by size, when every model arm (Claude 5.5 on the subscription, GPT-6.x through Codex, Gemini and Claude 4.6 through agy, open-weight through OpenRouter) runs it as a --hold drive and --land-held lands each function once from the cheapest arm, then we know the matched bytes per token and per dollar by size | PARTIAL (13 arms; 7 distinct functions held, 6 landed, +489 B, combined 0.5465% to 0.5808%; under 64 B Haiku 5.5 matches what Opus does at 1/22 the list cost; 64-255 B thin; nothing at 256 B+; quotas cut Gemini, agy Claude and Codex short) | model-routing, multi-arm, codex, agy, openrouter, haiku, quota, d-21, d-22 |
| 013 | night-economics | copilot-cli | standard | Given the owner's Copilot CLI 1.0.111 on Copilot Pro, when one headless `copilot -p --output-format json` session is captured doing allowed and forbidden steps, then its stream, permission rules and denial forms, credit accounting and config reads are known well enough for a fail-closed drive harness whose canary proves the rest | PARTIAL (harness built test-first; BOM first line, no tokens in the stream, credits from --usage-output-file; shell rules cannot name the wrapper forms, the audit is the guard; the login under a per-session COPILOT_HOME, the long-command tool shapes and the probes await the live canary) | copilot, harness, permissions, ai-credits, config-isolation, canary |
| 015a | night-economics | large-function-matching (codex-sol) | comparison | Given a frozen 20-pick sample of Tier 1 must-match rows of 256 B and up, when Codex GPT-6.1 Sol runs each once held, then exact matches and plan cost are known | PARTIAL (1 of 15 exact, tacp 0x0005CA80 640 B, landed e5e77bfc; below the bar of 3; best up 5, down 9; the pack cap cut the earlier best C in 15 of 15 sessions and blocks 9 of 9 drawn 1 KB+ rows) | 256b, codex, hold, pack-cap |
| 015b | night-economics | large-function-matching (copilot-sonnet) | comparison | The same picks on Copilot Claude Sonnet 5.5 | OPEN (STOPPED guardrail after 1 session: the Copilot audit refused the wrapper piped through head (`reverseapoc-attempt diff`, then `head -60`); widening is an owner ruling) | 256b, copilot, hold, audit |
| 015c | night-economics | large-function-matching (codex-terra control) | comparison | The same picks on Codex GPT-6.1 Terra, the same-sample baseline | INVALIDATED as useful (0 of 15 exact; best up 3, down 12; best C cut 15 of 15) | 256b, codex, control, pack-cap |
| 015d | night-economics | large-function-matching r2 (codex-sol, best C kept) | comparison | The same picks (15) with the earlier best C kept in the pack (2d4802ca), on Codex GPT-6.1 Sol | INVALIDATED as useful (0 of 15 exact; best up 6, equal 4, down 5 against 5/0/9 in round 1; the 1 KB+ row ran at last, 63.32%) | 256b, codex, hold, pack-cap |
| 015e | night-economics | large-function-matching r2 (codex-terra, best C kept) | comparison | The same picks on Codex GPT-6.1 Terra | INVALIDATED as useful (0 of 12 exact, then the 5-hour window ran out; best up 3, equal 6, down 3 against 3/0/12) | 256b, codex, control, pack-cap |
| 015f | night-economics | large-function-matching r2 (copilot-sonnet) | comparison | The same picks on Copilot Claude Sonnet 5.5 after the head -N audit ruling | OPEN (STOPPED guardrail twice: Select-Object -First N, ruled in 205b2acd, then Select-Object -Skip 40 -First 30 and a stray plan2.json; 0 exact in 4 recorded Copilot sessions) | 256b, copilot, hold, audit |
| 016 | night-economics | near-miss-region-stitching | standard | Given the saved checks of Tier 1 near-miss rows of 256 B and up, when each 0x100 region's exact C is stitched from the check that got it exact, then coverable rows compile to an exact function | INVALIDATED (51 of 62 near-miss rows have no exact region in any check; on the one real stitch candidate, tacp 0x000A87C0, all 8 variants reproduce a source check: register allocation couples regions; length shifts are 41% of remaining runs, in 64 of 66 rows; 2 unlanded exact checks found and landed by hand, ufo2p 0x00047D70 and 0x00051BE0) | 256b, near-miss, regions, stitching, length-shift, unlanded, no-quota |
