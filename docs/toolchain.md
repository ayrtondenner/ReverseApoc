# Toolchain

What the targets are, what built them, and what each part of our toolchain does. Facts marked "local scan" come from read-only Python scans of the Steam install on 2026-10-19. Everything else cites the research notes in [research/](research/). Items marked **to be confirmed in Phase N** are hypotheses, not facts.

## Targets

Steam and GOG installs are byte-identical for the game executables (local scan).

| File | Size (bytes) | md5 | Module name | CRC32 | Entry point | Scope |
|---|---:|---|---|---|---|---|
| `UFOEXE/UFO2P.EXE` | 1,705,790 | `d2e874a76344cb9c48afce57357aab31` | `ufo24` | `0xDBD3B41D` | obj1:0xB0784 | Target |
| `TACEXE/TACP.EXE` | 3,161,594 | `644382a6caa787cff613c50a170b5152` | `tac4` | `0x3EC9C268` | obj1:0xB28B0 | Target |
| `UFOEXE/SMKP.EXE` | 271,436 | `2d7933f255348a60536d811391b461ba` | `SMKP` | `0x93A0E620` | obj1:0x6CB0 (confirmed 2026-10-25, see below) | Deferred (Smacker player, v2 requirement SMKP-01) |
| `XCOMAPOC.EXE` | 18,171 | `867f7997fae1714313b873f15359c4fb` | n/a | n/a (not ingested) | n/a | Out of scope (16-bit launcher) |

- SHA-1 values are recorded in `config/targets.toml` (Phase 2).
- SMKP.EXE's entry point was confirmed on 2026-10-25 with `uv run reverseapoc parse-le orig/SMKP.EXE --json`
  (read-only): `"entry": {"object": 1, "offset": 27824, "linear": 93360}`, that is obj1:0x6CB0, linear 0x16CB0
  (obj1 base 0x10000). Phase 1 could not check it without `orig/`.
- `SETUP.EXE` is Borland C++ 1991 and out of scope.
- The two targets have separate module names, which suggests separate link scripts. Expect two decomp targets with largely shared engine code, possibly compiled with slightly different flags.

### OpenApoc CRC mismatch (resolved 2026-10-19)

OpenApoc's extractor expects UFO2P.EXE CRC32 `0x4749ffc1` ("the crc32 of the ufo2p.exe found on my steam version", [ufo2p.cpp](https://github.com/OpenApoc/OpenApoc/blob/master/tools/extractors/common/ufo2p.cpp), added 2016-11-05). OpenApoc reads game files from the CD image (`data/cd.iso`, see its [README](https://github.com/OpenApoc/OpenApoc/blob/master/README.md)), not from the installed folder. Hashing the executables inside the Steam `cd.iso` and the GOG `CD/XCOM.BIN` (MODE1/2352, converted to 2048-byte sectors) shows two builds of each program, both available to every Steam and GOG owner:

| Build | File | Size (bytes) | CRC32 | md5 | sha1 |
|---|---|---:|---|---|---|
| CD v1.00 (inside the disc image, `XCOM3/UFOEXE/`) | UFO2P.EXE | 1,702,206 | `0x4749FFC1` | `2345cd4d39807fadaff36792f622466d` | `6be861d611548f5a00b0b3bc49a82ed29d25fd4a` |
| CD v1.00 (`XCOM3/TACEXE/`) | TACP.EXE | 3,170,298 | `0xFEBBE39E` | `cf329277d52968ec26b408caa2856600` | `af32ccc371c153c514fb8e3cc80e765de380aef9` |
| Installed (`XCOMA/` on Steam, root on GOG) | UFO2P.EXE | 1,705,790 | `0xDBD3B41D` | `d2e874a76344cb9c48afce57357aab31` | `e7488bf3de2efeaa3c1c72d3763eeeb35f727c56` |
| Installed | TACP.EXE | 3,161,594 | `0x3EC9C268` | `644382a6caa787cff613c50a170b5152` | `48ef00969d8880a0a152de1b652853fa7ac27393` |

SMKP.EXE and XCOMAPOC.EXE are identical in both places. The Steam ISO and the GOG disc image contain byte-identical files. The disc's README.TXT says "Version 1.00, 11th June 1997". The installed executables are not a patch added by the store installers: both builds are pressed on the 1997 disc. The disc also carries `XCOM3/UFOEXE/UFO2P4.EXE` and `XCOM3/TACEXE/TACP4.EXE`, which are byte-identical to the installed UFO2P.EXE and TACP.EXE (trailer spike, [`.planning/spikes/003-trailer/`](../.planning/spikes/003-trailer/README.md), Investigation Trail step 4), and their module names are `ufo24` and `tac4`. So the installer copies the "4" build under the plain names; its copy rule was not traced (probably inside a compressed archive). Which of the two builds is newer, and what changed between them, is unknown; a build-to-build diff may tell, and D-42 revisits twin matching of the CD build after Phase 7. Consequences:

- OpenApoc's table offsets and the `FUN_` addresses in its PRs describe the **CD build**. The data object is byte-equal at the same addresses in both builds except 258 bytes (cd-map, 2026-11-18), so the table offsets carry over; the `FUN_` addresses need `config/<exe>/cd-map.csv`, and many have no mapped row.
- The project's primary target stays the **installed build** (what players run, what `uv run reverseapoc ingest` collects). The CD build is recorded in `config/targets.toml` under `[[cd_builds]]` for cross-reference and as a second, smaller matching target once the pipeline exists. The owner decided this in Phase 6 (D-42): the installed build stays primary, the CD build is for cross-reference only, and twin matching of the CD build is revisited after Phase 7.
- A build-to-build diff (same compiler, small source delta) is a cheap source of matching evidence in later phases.

`uv run reverseapoc ingest --cd IMAGE` extracts the CD v1.00 builds (ISO9660 or MODE1/2352) into orig/cd/. `reverseapoc cd-map EXE --write` maps installed rows to the CD build (config/<exe>/cd-map.csv). On 2026-11-18 the map placed 632 of 1,892 UFO2P rows (4 identical, 628 moved) and 660 of 1,874 TACP rows (8 identical, 652 moved); the rest were compiled differently between the builds. The data object is byte-equal at the same addresses except 258 bytes, so OpenApoc's data offsets carry over. Its function addresses need the map. FUN_0005faf0 has no masked twin; installed func_0005F830 is its counterpart by shape.

## LE layout

All three 32-bit EXEs are LE executables bound with DOS/4GW Professional (local scan). The facts below were confirmed on 2026-10-20 with an independent raw reader by the LE edge-case spike ([`.planning/spikes/001-le-pages-and-fixups/`](../.planning/spikes/001-le-pages-and-fixups/README.md) and [`.planning/spikes/002-le-region-tiling/`](../.planning/spikes/002-le-region-tiling/README.md)) and the trailer spike ([`.planning/spikes/003-trailer/`](../.planning/spikes/003-trailer/README.md)). `tests/test_splice_real.py` pins them as real-file tests.

| Fact | UFO2P.EXE | TACP.EXE | SMKP.EXE |
|---|---|---|---|
| Bound DOS/4GW Pro kernel | first 217,764 bytes (LE program's MZ stub at 0x352A4): an MZ loader followed by two BW modules | same | first 157,268 bytes (stub at 0x26654): an MZ loader followed by one BW module |
| LE header offset | 0x37F34 | 0x37F34 | 0x292E4 |
| Objects | 2 | 2 | 2 |
| obj1 (code) | base 0x10000, vsize 0xBFADD, flags 0x2045 | base 0x10000, vsize 0xC254F | base 0x10000, vsize 0x11380 |
| obj2 (data, includes BSS) | base 0xD0000, vsize 0x181E20, flags 0x2043 | base 0xE0000, vsize 0x25F0B0 | base 0x30000, vsize 0xFA70 |
| Page size | 4096 | 4096 | 4096 |
| Pages | 303, all physical, identity page map | 666, all physical, identity page map | 21, all physical, identity page map |
| Fixups (off32 / sel16 / ptr16:32 / rel32) | 28,183 / 10 / 4 / 0, all internal | 24,424 / 10 / 4 / 0, all internal | 2,297 / 0 / 0 / 0, all internal |
| Page-straddling fields | 14 off32, all in obj1 | 11 off32, all in obj1 | 2 off32, all in obj1 |
| Field cut by the end of page data | off32 at 0x13E27C in obj2: 3 bytes backed, 1 in BSS | off32 at 0x2B6538 in obj2: 3 backed, 1 in BSS | off32 at 0x32FF6 in obj2: 2 backed, 2 in BSS |
| obj1 page bytes past vsize | 0x523, all zero | 0xAB1, all zero | 0xC80, all zero |
| Debug info | none (offset and length 0) | none | none |
| Non-resident name table | empty | empty | empty |
| Bytes after the last page | 27 bytes at 0x1A0723, starts `64 00 9B FF`, sha1 `33a69cacf0a929fa9a104844a933273b4d0e4ee0` | 27 bytes at 0x303DDF, starts `64 00 9B FF`, sha1 `28ad5c4593a0080fd58cd8a627a996472e68fa34` | none (the pages run to the end of the file) |

- SMKP.EXE's DOS/4GW blob has a different size (one BW module instead of two), so it was bound separately.
- No symbol names come for free. Naming relies on RE, OpenApoc knowledge and string references.
- Mapping objects at their preferred bases keeps community Ghidra addresses (`FUN_000xxxxx`, `0x0016xxxx`) usable, once the build question above is settled.
- Edge cases (LE edge-case spike): every page is physical and the page map is the identity (303 / 666 / 21 pages), so the iterated and zero pages that KKND's and Theme Hospital's readers raise on do not occur. Every fixup is internal: off32 / sel16 / ptr16:32 counts are 28,183 / 10 / 4, 24,424 / 10 / 4 and 2,297 / 0 / 0, with no rel32, no other kind (no byte, off16 or 16:16 fixups) and no import, additive or chained records. 14 / 11 / 2 off32 fields straddle a 4 KiB page boundary and are listed on both pages. One off32 field per file is cut by the short last page of obj2, with 3 / 3 / 2 bytes backed by the page and the rest in BSS. The declared loader section includes the fixup section (both end at the same offset). 362 / 403 / 223 bytes of zero padding sit between the fixup section and the pages. obj1's page bytes past its vsize (0x523 / 0xAB1 / 0xC80) are all zero, and the rebuild carries them anyway.
- The 27 bytes after the last page (trailer spike, verdict partial): they are a structured record, with u16 value/complement pairs at trailer offsets 0, 4 and 8, and the 1997 CD builds carry one too. They are not any tested checksum or CRC of the file, pages or objects, not a DOS/4GW bind record (SMKP.EXE is bound the same way and has none) and not an install-time stamp. What they mean is unknown. The table gives their offset, length, first 4 bytes and SHA-1 only. The rebuild carries them unchanged as their own region, and nothing regenerates them.

Byte-region map. Every byte of each file lies in exactly one region; the boundaries come from the file's own LE header (half-open file offsets):

| Region | UFO2P.EXE (1,705,790 bytes) | TACP.EXE (3,161,594 bytes) | SMKP.EXE (271,436 bytes) |
|---|---|---|---|
| extender (MZ loader + BW modules) | [0x0, 0x352A4) | [0x0, 0x352A4) | [0x0, 0x26654) |
| MZ stub | [0x352A4, 0x37F34), 11,408 bytes | [0x352A4, 0x37F34), 11,408 bytes | [0x26654, 0x292E4), 11,408 bytes |
| LE header | [0x37F34, 0x37FF8), 196 bytes | [0x37F34, 0x37FF8), 196 bytes | [0x292E4, 0x293A8), 196 bytes |
| loader tables | [0x37FF8, 0x384EE), 1,270 bytes | [0x37FF8, 0x38A99), 2,721 bytes | [0x293A8, 0x29435), 141 bytes |
| fixup section | [0x384EE, 0x7233A), 237,132 bytes | [0x38A99, 0x6A711), 203,896 bytes | [0x29435, 0x2D375), 16,192 bytes |
| padding (all zero) | [0x7233A, 0x724A4), 362 bytes | [0x6A711, 0x6A8A4), 403 bytes | [0x2D375, 0x2D454), 223 bytes |
| pages 1..N | [0x724A4, 0x1A0723) | [0x6A8A4, 0x303DDF) | [0x2D454, 0x4244C) |
| trailer | [0x1A0723, 0x1A073E), 27 bytes | [0x303DDF, 0x303DFA), 27 bytes | none |

`uv run reverseapoc rebuild` (or `ninja verify` in the container) rebuilds `build/<NAME>` from exactly these regions, with each page placed through the page map, and checks the whole-file SHA-1 against `config/targets.toml`.
- The lx-loader README lists "X-Com: Apocalypse (UFO2P.EXE - DOS/16 LE and unbound LE-style)" as tested (a line inherited from upstream). That conflicts with the local scan, which shows a bound DOS/4GW Pro file. Checked in Phase 5: "DOS/16 LE" is the loader's name for the DOS/4GW BW binding, and the loader imports both bound EXEs (see [Ghidra and loaders](#ghidra-and-loaders)).

## Compiler

### Evidence

- Each 32-bit EXE carries two Watcom banners: `WATCOM C/C++16 Run-Time system ... 1988-1994` (in the 16-bit DOS/4GW part) and `WATCOM C/C++32 Run-Time system ... 1988-1995` (in the 32-bit program), plus Rational Systems copyrights (local scan).
- Banner dating ([mosura watcom-detection](https://github.com/jdmichaud/mosura/blob/main/docs/watcom-detection.md)): 10.5, 10.6 and 11.0/11.0A/11.0B all ship the same `1988-1995` banner. The banner excludes only 10.0/10.0a.
- Codegen fingerprint, the published reference ([mosura codegen fingerprint](https://github.com/jdmichaud/mosura/blob/main/docs/watcom-codegen-fingerprint.md)). Our own clean-room probe (`probe/cg_basic.c`, plan 04-08) reproduced the byte-compare row but not the register row: on our counted loop 10.6 kept the bound in `ecx` and 11.0 in `ebx`, so register choice depends on the construct and is not used as evidence. Switch compare order did not separate 10.6 from 11.0 on our probe either (one ascending chain in both). Every idiom we use is calibrated from our own probe objects instead (`uv run reverseapoc probe calibrate`, see [probe/README.md](../probe/README.md)).

| Construct | 10.5 / 10.6 | 11.0 | Open Watcom 2.0 |
|---|---|---|---|
| `return c == 5;` on a byte | `cmp al,5; sete al; and eax,0FFh` | `cmp al,5; jne ...; mov eax,1` (branch, no setcc) | `cmp al,5; sete al; movzx eax,al` |
| Counted loop bound register | `ebx` | `ecx` | `ecx` |
| Switch compare order | ascending | ascending | descending |

- Idiom counts in **non-library** code (every runtime row of `config/<exe>/runtime.csv` excluded, every LE fixup byte masked; `uv run reverseapoc probe scan <EXE>`, plan 04-10). The 2026-10-19 whole-file counts (33 / 61 `and`-form hits) included the runtime library.

| Idiom | UFO2P | TACP |
|---|---:|---:|
| non-library / runtime-row code bytes | 741,159 / 43,958 | 749,928 / 46,055 |
| `setcc al; and eax,0FFh` (setcc_and) | 30 | 58 |
| `setcc al; movzx eax,al` (setcc_movzx) | 0 | 0 |
| unrolled `movsd` runs (movsd_unrolled) | 75 | 35 |
| `mov ecx,1..16` .. `rep movsd`, register moves between (rep_movsd_small) | 4 | 2 |
| rotated / top-tested loops (byte level, not decisive) | 357 / 194 | 262 / 223 |
| ascending / descending switch chains (eax/al compares only, not decisive) | 10 / 7 | 12 / 10 |
| `push imm32; call __CHK` | 40 | 32 |

- Theme Hospital (1997) settled on 10.6, found 10.5/10.5a/10.6 identical on what it tested, and saw 11.0 match only 2 of 10 demo functions ([MATCHING.md](https://github.com/matteo-pacini/theme-hospital-decomp/blob/master/docs/MATCHING.md)).
- Open Watcom does not match classic 10.x: it "threads jumps on conditions it can prove on loop entry, and it lays out loops differently. No flag tested fixes this" ([KKND COMPILER_ANALYSIS.md](https://github.com/Wyrelade/KKND-Decomp/blob/main/COMPILER_ANALYSIS.md)). KKND now patches OW's `wcc386` to work around it.

### Result

Phase 4 measured each EXE separately (D-09). The game-code compiler comes from the codegen probe and the linked runtime library from the library match; they are reported separately (D-07), and ties are written as ties (D-10). Measured 2026-10-21 on the owner's trees (10.5 with the decoded compiler, 10.6, 11.0).

| | UFO2P (`ufo24`) | TACP (`tac4`) | Evidence |
|---|---|---|---|
| Game-code compiler | **Watcom C 10.6** (10.5 byte-identical on the probe), with **11.0 tied at `-4r`** on the decisive idioms | same as UFO2P | `probe calibrate`: 10.5 and 10.6 give the same object in all 10 flag sets (`tie:` lines). `probe scan`: 18 of 30 calibration cells consistent, the same 18 in both EXEs: eight 10.5 and the same eight 10.6 cells, plus 11.0 `-4r -s` and 11.0 `-4r -s -ox`. No `-3r` cell (no `movzx` form) and no 11.0 `-5` cell (11.0 branches at `-5`) is consistent. |
| Linked runtime library | **10.6**, no mix | **10.6**, no mix | `libmatch` summary (and `config/<exe>/runtime.csv`): 11 rows match only 10.6 in each EXE, every other row lists 10.6 too (UFO2P: 58 in all three versions, 51 in 10.5+10.6, 1 in 10.6+11.0; TACP: 62, 57, 2), and no row matches only 10.5 or only 11.0. The 10.6-only modules: chk8087, cinit, close, efgfmt, ftell, ftos, grownear, initargv, memalloc, prtf, sprintf. |
| Runtime libraries | DOS/CLIB3R.LIB (106 rows), MATH387R.LIB (15), MATH3R.LIB (1), DOS/EMU387.LIB (1), DOS/GRAPH.LIB (1) | DOS/CLIB3R.LIB (113), MATH387R.LIB (19), MATH3R.LIB (1), DOS/EMU387.LIB (1), DOS/GRAPH.LIB (1) | `libmatch` summary. A row lists every library holding the same body, so the NT/, OS2/, WIN/ and NETWARE/ copies of a CLIB module are not separate evidence. The 3S rows (CLIB3S 16, MATH387S 3, MATH3S 1) all list a 3R library too: `probe scan` "calling convention" counts 3S-only rows as 0. |
| Library-match coverage | 121 ranges, 43,958 of 785,117 code bytes (5.60%); 14 ambiguous | 132 ranges, 46,055 of 795,983 code bytes (5.79%); 12 ambiguous | `libmatch` summary; committed as `config/ufo2p/runtime.csv` and `config/tacp/runtime.csv`. An ambiguous row names its alternative module, and its publics may include the alternative's names, so Phase 5 treats them as candidates. |
| C or C++ | `C (wcc386): no XI priority 64, no YI priority 40, no C++-only runtime module, no __wcpp_ or W? strings; 5 vtable-shaped candidate runs` | `C (wcc386): ...` the same, with 3 vtable-shaped candidate runs | `cppscan` verdict line; see [C, not C++](#c-not-c) |

Reading the result:

- **10.5 vs 10.6.** Byte-identical on every probe cell, so the probe cannot separate them and no time is spent on it (D-10). The default rule names 10.6 because it is the version consistent with both the probe and the linked runtime library.
- **10.6 vs 11.0.** At `-4r` both emit the `and`-form byte compare and the `rep movsd` struct copy, so the decisive idioms tie. The probe's counted loop separates them (10.x rotates it, 11.0 tests at the top), but the game has both loop shapes (rotated / top-tested 357 / 194 in UFO2P, 262 / 223 in TACP; byte-level counts, and `-oneatx` removes both shapes on the probe), so loop shape is not decisive. 11.0 stays a **candidate, tied after the two Phase 5 leaf matches** (both matched under 10.6 with no sweep, so 10.5, 10.6 and 11.0 stay tied on game code); Phase 6 records the evidence of each pilot match. What separates them: a game function that compiles byte-identical under `wcc386@10.6` and not under `wcc386@11.0` with the same flags (or the reverse). **11.0a and 11.0b were not swept** (D-02 admits them only if 11.0 turns out to be a candidate): 11.0 is only a codegen tie at `-4r`, while the linked runtime is 10.6 with zero 11.0-only rows, so sweeping its point releases would not change the result now. They are swept if a later match favours 11.0 over 10.6 (the two Phase 5 leaf matches did not); their trees (`third_party/watcom/11.0a`, `11.0b`) and `config/watcom.toml` entries already exist. The 10.6-only runtime modules say the game was linked against the 10.6 library; that is library evidence, not game-code evidence (D-07).
- The consistent-cell list reads only the decisive idiom families (byte compare and struct copy). The other evidence lines contradict two of its cells: `-5s -s` (no 3S-only runtime row) and `-5r -s -fpi87` (an EMU387 row, see Flags). The `-5r` cells stay in the list only because both EXEs show both struct-copy shapes; the sized struct-copy count below speaks against `-5`.

How to reproduce (the logs live in `build/gate/04-evidence/`, gitignored; they hold counts, addresses, names and hashes only):

1. `uv run reverseapoc check-watcom 10.5 10.6 11.0` (every key file OK; older installs first run `uv run reverseapoc install-watcom 10.5 --force`)
2. `uv run reverseapoc libmatch UFO2P.EXE` and `uv run reverseapoc libmatch TACP.EXE` (summary at the end; `--write` regenerates `config/<exe>/runtime.csv`, and refuses unless every swept version loads an OMF library, since the map does not record which versions were swept)
3. `uv run reverseapoc probe calibrate --output build/probe/calibration.json`
4. `uv run reverseapoc probe scan UFO2P.EXE --calibration build/probe/calibration.json`, then `TACP.EXE`
5. `uv run reverseapoc cppscan UFO2P.EXE`, then `TACP.EXE`

Modules may still mix versions (Theme Hospital used 10.0a for some CRT modules), so the build keeps `compiler@version` per file and a per-glob rule overrides the default where a match says so (none exists yet: both Phase 5 matches held under the default).

### Flags

Per-flag evidence for each EXE (D-08, D-09). "Proven (scan)" means a whole-binary scan of non-library code shows it; the `-o*`, `-zp*`, `-zm` and `-fp3`/`-fp5` candidates need matched functions.

| Flag | UFO2P | TACP | Evidence | Status |
|---|---|---|---|---|
| Calling convention: `-3r`/`-4r`/`-5r` (register) vs `-3s`/`-5s` (stack) | register (`r`) | register (`r`) | `probe scan` "calling convention": rows only in 3R libraries 102 / 113, only in 3S libraries 0 / 0, in both 18 / 18 (shared asm modules) | proven (scan) |
| Stack checks: `-s` | `-s` for most code; 40 functions without it, `__CHK` calls in block 0x00010000 (37) and 0x000b0000 (3) | `-s` for most code; 32 functions without it, block 0x00010000 (26) and 0x000b0000 (6) | `probe scan` "stack checks": each `push imm32; call __CHK` is one function built without `-s` (the probe emits one per function without `-s` and none with it); 40 / 32 calls in 741,159 / 749,928 non-library bytes. "Most code" rests on a count of 1,330 / 1,377 distinct near-call targets in non-library code, 714 / 801 of them called from two or more sites (scratch check, not logged) | proven for most code (scan; the function count is a scratch check, not logged); the `__CHK` functions get a per-glob rule without `-s` once a match reaches one (neither Phase 5 match calls `__CHK`) |
| FPU: `-fpi` vs `-fpi87` vs `-fpc` | `-fpi` | `-fpi` | `probe scan` "fpu": EMU387 1 row, NOEMU387 0; MATH387 15 / 19 rows and MATH3 1 row (shared, 0 only in MATH3), so inline x87 code, not `-fpc` calls | proven (scan), with one caveat: one `-fpi` object anywhere links the emulator, so `-fpi87` modules beside it would not show (research A3). The code is identical (the LEDATA and FIXUPP records of the probe's `5r_s` and `5r_s_fpi87` objects are equal in 10.5, 10.6 and 11.0; scratch check, not logged), but the `-fpi` object also requests `emu387` and declares the extern `__init_387_emulator`, which is what pulls EMU387 in; the calibration log shows only the default-library column |
| CPU target: `-4` vs `-5` (and `-3`) | `-4` | `-4` | `probe scan` "cpu": setcc_and 30 / 58, setcc_movzx 0 / 0, so not `-3`. "struct-copy sizes": 5-dword rep copies UFO2P 2 (`5+2`), TACP 6 (`5` x5, `5+1` x1), and no unrolled run of 5 or more `movsd` in either EXE. On the probe only a 5-dword copy (20-23 bytes) separates `-4` (rep) from `-5` (unrolled under every `-5r` option tried) | scan evidence: no `-5` evidence in either EXE. A module built at `-5` that copies no 5-dword struct would not show. Tied after the two Phase 5 leaf matches (neither copies a 5-dword struct); Phase 6 records the evidence of each pilot match |
| Memory model: `-mf` | flat 32-bit | flat 32-bit | `probe scan` "memory model": 2 objects, both with the 32-bit flag | consistent with `-mf`, wcc386's 386 default; this is what the data shows, not a flag proof, so the rule does not write it |
| Target: `-bt=dos` | DOS | DOS | DOS CLIB modules linked (`runtime.csv`); the NT-hosted compilers define `__NT__` without it | wrapper-owned: `uv run reverseapoc cc` always passes `-bt=dos` |
| Optimization: `-o*` | per unit, not settled | per unit, not settled | 54 approved per-unit rules: 36 `-oneatx`, 13 `-ox`, 5 `-ot`; no single set of the five swept reproduces every one of them (see [What the per-unit `-o` rules say](#what-the-per-unit--o-rules-say)) | open: the studio's real set is probably not one of our five cells; the next experiments are listed in that section |
| Structure packing: `-zp*` | not known yet | not known yet | field offsets of structs used by matched code | candidate: the two Phase 5 leaf matches touch no struct field. Phase 6 records the evidence of each pilot match |
| One segment per function: `-zm` | not known yet | not known yet | padding and order between functions in the code object | candidate: the two Phase 5 leaf matches compare one function per object. Phase 6 records the evidence of each pilot match |
| FP scheduling: `-fp3`/`-fp5` | not known yet | not known yet | `fxch` placement in x87 code | candidate: the two Phase 5 leaf matches have no x87 code. Phase 6 records the evidence of each pilot match |

Notes:

- The `-4` reading rests on few sites: UFO2P's two recognised 5-dword copies plus two likely ones the recogniser skips (an unaccepted instruction between `mov ecx,5` and `rep movsd`), in two code regions; TACP's six plus two likely ones ([04-10-SUMMARY.md](../.planning/phases/04-compiler-identification/04-10-SUMMARY.md), fix rounds 1 and 2). The size table behind it was measured on 10.6 and 11.0; 10.5 gives the same object as 10.6 on the probe's 5-dword copy in every cell.
- Switch compare forms are counted for `eax`/`al` only; the switch and loop counts are shapes, never evidence for a flag.
- Both EXEs give the same answer for every flag: a measured finding, not an assumption (D-09).
- **What the first UFO2P match says (05-18, func_000A3980, see [Phase 5 match evidence](#phase-5-match-evidence)).** It matches under the default rule, so the rule holds for it, but it separates no candidate: no sweep ran (D-17 sweeps only after a miss), so 10.6, 10.5 and 11.0 stay tied; it has no 5-dword struct copy, so `-4` vs `-5` stays tied; it has no loop, branch or stack frame for an `-o` set to change, so `-o*` stays a candidate; and it loads a byte declared `signed char`, which reads the same with or without `-j`. One match changes nothing in the `*` default: D-18 needs 3 functions from different regions of both EXEs that agree.
- **What the two first matches say together (05-18 UFO2P func_000A3980, 05-19 TACP func_00055080).** Both match under the default rule on the first draft, with no sweep (D-17 sweeps only after a miss), in different code regions (UFO2P block 0x000a0000, TACP block 0x00050000). They are both leaf-sized: one call, one global access, no loop, branch, stack frame, struct or x87 code. So, per Phase 4 candidate:
  - **10.6 vs 10.5:** tied, as on the probe (byte-identical in all ten flag sets). Settled only by a matched function whose 10.5 and 10.6 sweep cells differ; none is known.
  - **10.6 vs 11.0:** tied. Settled by a match whose sweep log shows the 10.6 cells at 100.0 and the 11.0 cells below it, or the reverse; the likely function has a counted loop (10.x rotates it, 11.0 tests at the top) or a branch at `-5`.
  - **`-4` vs `-5`:** tied; neither function copies a 5-dword struct. Settled by a matched function with a 20-23 byte struct copy (`rep movsd` at `-4`, unrolled at `-5`).
  - **`-o*`:** still a candidate; neither function has anything an `-o` set reorders. Settled by a function with a loop or a branch that matches under `-4r -s` and not under `-4r -s -ox`, or the reverse.
  - **`-s`:** tied, not separated: no cell without `-s` was compared (no sweep ran), so the two matches do not separate the flag set. Neither original function has a `__CHK` call, which is consistent with `-s` for those two functions. The 40 / 32 `__CHK` functions still need their own per-glob rules.
  - **`-zp*`, `-zm`, `-fp3`/`-fp5`:** not touched (no struct field, one function per compared object, no x87 code).

  Two functions are fewer than the three D-18 requires, so the `*` default stays `*  wcc386@10.6  -4r -s -fpi` and `__WATCOMC__` stays 1060 (D-14) until three functions from different regions of both EXEs agree. Neither match needed a per-glob rule.

The default rule in `config/cflags.txt` is `*  wcc386@10.6  -4r -s -fpi`, written explicitly. It is consistent with the scans above and supported by them; it is not proven by them. The version is 10.6 because that is the one consistent with the probe (10.5 byte-identical, 11.0 tied with it at `-4r`, see Result) and with the linked runtime library (10.6, D-07). `-4r` carries the register convention (no 3S-only runtime row) and the CPU target `-4` (no `-5` evidence: the 5-dword struct copies use `rep`). `-s` is the stack-check default, and `-fpi` is wcc386's default made explicit (the probe gives the same object with and without it (scratch check, not logged); research A3 caveat in the FPU row). The candidates stay out of the rule until a match proves them. The two Phase 5 leaf matches hold under the rule but separate no candidate (10.5, 10.6 and 11.0 stay tied on game code), and D-18 needs three functions from different regions of both EXEs before the `*` default changes; Phase 6 records the evidence of each pilot match.

References from other Watcom games, not evidence for ours:

| Project | Compiler | Flags |
|---|---|---|
| KKND | patched OW `wcc386` (10.0/10.0a target) | `-s -of+ -5r -omilert -zm -zp1` (one global set since commit 1feced5; `-omiler` before it) |
| Theme Hospital | `wpp386` 10.6 | game: `-s -ot -d2 -zm`, in that order; libraries per glob (`-d2 -otx`, `-oneatx`, `-oxat -4`, `-ox -ms -r`) |
| NHL95PC | 10.0 GA | `-5r -fpi -zp1` |

How the two projects settled their `-o` sets (read 2026-12-03 from their repositories; quotes are theirs):

- **KKND** ([COMPILER_ANALYSIS.md](https://github.com/Wyrelade/KKND-Decomp/blob/main/COMPILER_ANALYSIS.md), [DECOMPILATION_LEARNINGS.md](https://github.com/Wyrelade/KKND-Decomp/blob/main/DECOMPILATION_LEARNINGS.md), [configs/DOS/cflags.txt](https://github.com/Wyrelade/KKND-Decomp/blob/main/configs/DOS/cflags.txt)).
  - **Grid, then probe score.** A grid of `-3r`..`-6r` by eleven `-o` sets gave `-ox` first. On a probe set of struct and field functions, `-ox` matched 10 of 14 and `-omiler` 13 of 14.
  - **Letters one at a time.** `-ob` was dropped because Open Watcom's branch prediction moves an `if` body behind the epilogue and retail never does: "`-omiler` (everything in `-ox` except `b`) matches all three and keeps every earlier match". Leaving out one letter at a time showed that "`-or` is the one letter that is required".
  - **Overrides folded into the global set.** They had 28 per-file overrides. "`-omiler` builds everything in EAX first", and the overrides fixed argument set-up order. Adding `t` to the global set did the same, "every earlier match still builds OK and the 28 per-file overrides were removed". A letter is adopted only if no earlier match is lost.
  - **Patch, not flags.** Idioms that no letter changes (loop-entry jump threading, jump tables through `cs:`, switch costs, register order) went into their compiler patch.
- **Theme Hospital** ([theme-hospital-decomp](https://github.com/matteo-pacini/theme-hospital-decomp): README, docs/MATCHING.md, config/cflags.txt).
  - **Flag order matters.** `-d2` (full debug info) turns optimisation off (`-od` gives identical code) and keeps dead loads, such as the value of a discarded `i++`, that the original has. Their sweeps only appended options after `-d2` and found nothing for register choice. Putting `-ot` before `-d2` keeps the "optimise for time" preference, which decides register allocation. Game matches went from 585 to 1112 functions (commit f2ac3c55). Their cflags.txt: "must come first: -d2 turns optimisation off but keeps the 'optimise for time' preference".
  - **Letter order within one `-o` does not matter.** MATCHING.md: "letter order never matters".
  - **Per-glob rules, each with a reason.** Every library glob has its own `-o` set and a comment naming the byte-level reason. Game code stays at `-ot -d2`: "every `-o` set scores far worse there".
  - **Byte signals they used.** Dead loads mean `-d2`/`-od`. A kept `ebp` frame means `-of`. A global cached in a register means `-oa`. Unscheduled immediates mean no `-or`. Loop alignment padding means `-4`, not `-5`. `-oe=N` limits come from inlining behaviour.
  - **Version.** Their optimised demo build matches 10.5, 10.5a and 10.6 with `-s -oneatx` in 9 of 10 functions and 11.0 in 2, which puts the game compiler in the 10.5 to 10.6 range.

What this means for us is in [What the per-unit `-o` rules say](#what-the-per-unit--o-rules-say).

For scratches, start from the default rule above and work through [Fallbacks and candidates](#fallbacks-and-candidates) below.

### Phase 5 match evidence

Every hand match, with the cell that proved it. A row is written only from `reverseapoc check EXE/UNIT --json` exiting 0: objdiff 100.0, the relocation check, the byte compare and both EXEs landed SHA-1 identical to `config/targets.toml` (D-16). "default" is the `*` rule of `config/cflags.txt`; a sweep cell names its number and its log under `build/logs/` (gitignored).

| EXE | Function | Unit | Compiler | Flags | Evidence cell | objdiff | Reloc check | SHA-1 |
|---|---|---|---|---|---|---|---|---|
| UFO2P.EXE | func_000A3980 (13 bytes: one call, one `signed char` load) | u_000a34f0 (`src/ufo2p/u_000a34f0.c`, 2 INCLUDE_ASM stubs) | wcc386@10.6 | `-4r -s -fpi` | default | 100.0 | ok | UFO2P.EXE and TACP.EXE identical |
| TACP.EXE | func_00055080 (11 bytes: one call, its result stored to a 32-bit global) | u_00054f20 (`src/tacp/u_00054f20.c`, 10 INCLUDE_ASM stubs) | wcc386@10.6 | `-4r -s -fpi` | default | 100.0 | ok | UFO2P.EXE and TACP.EXE identical, both units landed |

Before any game C, plan 05-18 re-proved spike 005 through the production writers (`tests/test_check_real.py`): `check_source` on Watcom's own CMAIN386.C against the `__CMain` runtime row gives objdiff 100.0, a passing relocation check and equal bytes in both EXEs, landing it alone keeps both SHA-1s, and a planted wrong call target fails the relocation check. `tests/test_objdiff_real.py` repeats the objdiff blind spot (a wrong 2nd relocation of one instruction scores 100.0) through omf2elf, the target writer and objdiff-cli.

### Phase 6 match evidence

Every match of the owner-run pilot (run 20261026-005209, plan 06-26), each its own `Matched-By: reverseapoc drive` commit. Plan 06-27 re-gated each commit in order in the container (`gate --all` exit 0 after every commit, both EXEs SHA-1 identical to `config/targets.toml`), then swept each function with `reverseapoc check EXE/UNIT --sweep FUNC --json`. A sweep never lands and never edits `config/cflags.txt`. It runs 30 cells: 10.6, 10.5 and 11.0, times `-4r` and `-5r`, times no `-o`, `-ox`, `-os`, `-ot` and `-oneatx`, all with `-s -fpi`; cell 1 is the default rule. "Cells at 100.0" counts the cells with objdiff 100.0 and a passing relocation check. The evidence is `build/gate/06-evidence/11-regate-*.log` and `20-sweep-<function>.json`, and `build/logs/sweep-*.log` (all gitignored).

| EXE | Function | Unit | Compiler | Flags | Evidence cell | Cells at 100.0 | objdiff | Reloc check | SHA-1 |
|---|---|---|---|---|---|---|---|---|---|
| UFO2P.EXE | func_0008A0E0 (27 bytes: one call with two constant arguments, then a 16-bit global set to 0) | u_00089980 (`src/ufo2p/u_00089980.c`, 14 INCLUDE_ASM stubs) | wcc386@10.6 | `-4r -s -fpi` | default (cell 1), commit 07e3ecc | 24 of 30: every cell except `-os` (cells 3, 8, 13, 18, 23, 28 at 80.0, relocation check fails) | 100.0 | ok | UFO2P.EXE and TACP.EXE identical |
| TACP.EXE | func_0006EE30 (15 bytes: `free` of a global pointer, then one call) | u_0006ee30 (`src/tacp/u_0006ee30.c`, no stubs) | wcc386@10.6 | `-4r -s -fpi` | default (cell 1), commit 3d005bb | 30 of 30 | 100.0 | ok | UFO2P.EXE and TACP.EXE identical |
| UFO2P.EXE | func_0008A100 (27 bytes: the same shape as func_0008A0E0, with another constant) | u_00089980 (`src/ufo2p/u_00089980.c`, 14 INCLUDE_ASM stubs) | wcc386@10.6 | `-4r -s -fpi` | default (cell 1), commit 558f35a | 18 of 30: not `-os` at either CPU (80.0), and not `-ot` or `-oneatx` at `-4r` (cells 4, 5, 14, 15, 24, 25 at 75.0); at `-5r` those two reach 100.0 | 100.0 | ok | UFO2P.EXE and TACP.EXE identical |

**What the sweeps separate.**
- **Versions:** not separated. In all three sweeps, 10.6, 10.5 and 11.0 give the same result for every flag set.
- **`-4r` vs `-5r` under the default rule:** not separated. The default cell reaches 100.0 at both CPU targets (cells 1 and 6) for every function.
- **`-o` sets:**
  - `-os` reproduces neither UFO2P function.
  - `-4r -ot` and `-4r -oneatx` do not reproduce func_0008A100. This is the first `-4`/`-5` difference measured on game code, but it shows up only under those `-o` sets, not under the default.

All five matched functions agree with the `*` default (two from Phase 5, three from the pilot). It therefore stays `*  wcc386@10.6  -4r -s -fpi`; changing it is the owner's call.

### Phase 7 flag rules

The D-13 batch (plan 07-29) covers the six never-matched functions of pilot run 20261026-005209 that had a sweep hit. `flags.pilot_hits` re-derived them from `progress/attempts.jsonl` (D-16).
- `reverseapoc flags propose --from-attempts 20261026-005209` turned each one into a proposed per-unit rule in `config/cflags-proposals.toml`, built from the C that hit (`checks/NNNN.c`, D-28). No hitting C was missing, so nothing was re-queued.
- `flags regate` ran in the container on a copy of `src/`: the whole unit under the committed rules plus one exact-path rule, with both EXEs required to stay SHA-1 identical. It tried the file as written first, then D-28's reduced variant (the co-defined neighbour turned back into `INCLUDE_ASM`).
- The owner approved the two proposals that passed with `reverseapoc flags approve F-0001 F-0003 --by ayrtondenner` (D-12). Each landed as its own match commit with `Matched-By: reverseapoc drive` and `Flags-Approved-By:`.
- Plan 07-29 then re-gated each approval commit in the container (`gate --all` exit 0, both EXEs SHA-1 identical to `config/targets.toml`), and then the final tree.

The evidence is `build/gate/07-evidence/29-*.log`, `29-batch-summary.txt` and `build/flags/F-000n/regate.json` (all gitignored). Percentages are objdiff under the proposed rule; a sibling's status and percent come from status.csv under the base rule `wcc386@10.6 -4r -s -fpi`.

| Proposal | EXE | Function | Unit | Rule | Variant | Siblings (D-32) | Re-gate | Commit |
|---|---|---|---|---|---|---|---|---|
| F-0001 | TACP.EXE | func_0006FBD0 (48 bytes) | u_0006fbd0 | `wcc386@10.6 -4r -oneatx -s -fpi` | as written: the target and the co-defined func_0006FC00 (64 bytes) both at 100.0 | func_0006FC00 unattempted (matched by this commit), func_0006FC40 unattempted | proposal exit 0; commit `gate --all` exit 0 | 9c95c07 |
| F-0002 | TACP.EXE | func_000779C0 (32 bytes) | u_000778d0 | `wcc386@10.6 -4r -ot -s -fpi` | none passed: as written, func_000779E0 at 1.03; reduced, the target at 66.67 | 11, all unattempted | exit 1 | not approved (failed the re-gate) |
| F-0003 | UFO2P.EXE | func_00026FD0 (32 bytes) | u_00026dd0 | `wcc386@10.6 -4r -oneatx -s -fpi` | as written: the target and the co-defined func_00026FF0 (43 bytes) both at 100.0 | func_00026FF0 unattempted (matched by this commit); func_00026DD0, func_00026E20, func_00026FB0, func_00026FB2, func_00026FC0, func_00027020 unattempted | proposal exit 0; commit `gate --all` exit 0 | 21edaca |
| F-0004 | UFO2P.EXE | func_0004DFD0 (32 bytes) | u_0004dfd0 | `wcc386@10.6 -4r -ot -s -fpi` | none passed: as written, func_0004DFF0 at 33.19; reduced, the target at 66.67 | func_0004DFF0 partial 33.19, func_0004E0C0 unattempted | exit 1 | not approved (failed the re-gate) |
| F-0005 | UFO2P.EXE | func_00061F30 (32 bytes) | u_00060c50 | `wcc386@10.6 -4r -ot -s -fpi` | none passed: as written, func_00061F50 at 53.50; reduced, the target at 68.57 | 15: func_00061F50 partial 46.45, func_00061FA0 partial 67.50, 13 unattempted | exit 1 | not approved (failed the re-gate) |
| F-0006 | UFO2P.EXE | func_0009C3A0 (32 bytes) | u_0009c1a0 | `wcc386@10.6 -4r -oneatx -s -fpi` | none passed: as written, func_0009C3C0 at 85.64; reduced, the target at 75.00 | 10, all unattempted | exit 1 | not approved (failed the re-gate) |

**What the re-gates showed.**
- **The reduced variant never helped** (research open question 8). In all four failures, the target matched only while its neighbour's C definition was in the same file. With the neighbour back as `INCLUDE_ASM`, the target fell to 66.67-75.00 with a failing relocation check. So Watcom's same-module knowledge changes the caller's code (research A13), and a hit is a property of the whole file, not of the one function.
- **Both passing proposals matched their neighbour as well.** The two approvals therefore landed four functions in two commits: func_0006FBD0, func_0006FC00, func_00026FD0 and func_00026FF0. All four are now matched under `-4r -oneatx` per-unit rules.

**D-33 (the `*` default).** These pilot hits are 32-48-byte functions. Like their co-defined neighbours, they count toward per-unit rules only. D-33 lets a change of the `*` default go ahead only with at least 3 re-gated agreeing functions with a branch or loop, or of a minimum size the planner sets, from different regions of both EXEs (D-14, D-33). The planner set that size at 64 bytes (`flags default`, plan 07-24). The `*` default is unchanged by this batch.

Plan 07-33 printed the evidence with `flags default --rule "wcc386@10.6 -4r -oneatx -s -fpi" --evidence`. It found four agreeing functions, but only func_00026FF0 (branch) and func_0006FC00 (64 bytes) qualify, and they come from just two EXE regions, so the bar is not met. The `*` default `wcc386@10.6 -4r -s -fpi` was kept by owner ruling 2026-10-31 for Phase 7 (D-14, D-33).

### What the per-unit `-o` rules say

State on 2026-12-04 (GitHub main d841007c, after the 21 approvals of 2026-12-04): `config/cflags-proposals.toml` holds 128 proposals, 75 landed, 40 failed their re-gate and 13 still proposed. `config/cflags.txt` holds the 75 landed ones as per-unit rules beside the `*` default. Every landed rule is `wcc386@10.6 -4r <o-set> -s -fpi`, and they differ only in the `-o` set: 46 `-oneatx`, 23 `-ox`, 6 `-ot`. No proposal, landed or not, carries any flag outside `-4r`/`-5r`, the `-o` set, `-s` and `-fpi`. The second-stage letters (`-zp*`, `-zm`, `-fp3`/`-fp5`, single `-o` letters) have produced no rule. Each proposal's `alternatives` field lists the other sweep cells that also reached 100.0. The counts below come from that field, counted by a read-only scratch script (not committed). On 2026-12-03 (main 206017da) there were 54 landed rules: 36, 13 and 5.

| Landed `-o` set | Count | Alternatives recorded | Also hits under `-4r -oneatx` (10.6) |
|---|---:|---|---|
| `-oneatx` | 46 | 30 (sweep); the 14 batch landings and 2 sweep ones record none | the rule itself; in those 30, no other `-o` set hits |
| `-ox` | 23 | 21 (sweep); F-0093 and F-0096 came from batches and record none | 17 of 21; **F-0074** (TACP func_0004C530, only `-4r -ox`), **F-0078** (TACP func_00087090) and **F-0125** (UFO2P func_00091A00) hit only under `-ox`; **F-0120** (UFO2P func_0004A1E0) hits `-oneatx` only at `-5r` |
| `-ot` | 6 | 6 (sweep) | 5 of 6; **F-0009** (TACP func_000443F0, unit u_000443f0) hits only under `-ot` |

What follows from it:

- **The rules overstate the variety.** 22 of the 27 `-ox`/`-ot` landings with recorded alternatives also match under `-4r -oneatx`. The sweep picks the first cell that hits, so the rule names `-ox` or `-ot` where `-oneatx` would do too. 68 of the 75 landed functions are consistent with `-4r -oneatx`; F-0093 and F-0096 record no alternatives and are unknown.
- **Still, none of our five cells covers every function, and now each of three sets has its own.** 30 functions hit only under `-oneatx`, F-0074, F-0078 and F-0125 only under `-ox` (not `-ot`, not `-oneatx`; F-0078 and F-0125 at either CPU flag, F-0074 only at `-4r`), and F-0009 only under `-ot`. Until 2026-12-03 F-0009 was the only exception. If the studio built the game code with one set, as KKND turned out to be built, that set is not one of none, `-ox`, `-os`, `-ot` and `-oneatx`. It would contain what `-oneatx` needs for the 30 and lack whatever breaks F-0009 (the letters `-oneatx` adds to `-ot` are `n`, `e`, `a` and `x`) and the three `-ox`-only functions (`-oneatx` adds `n`, `e`, `a` and `t` to `-ox`). It may also need letters our cells never vary.
- **Version stays tied; the CPU flag separated two functions.** Wherever alternatives were recorded, the same `-o` set also hits under 10.5 (57 of 57) and, in 11 of them, under 11.0 (not every sweep ran 11.0 cells). 26 landings also hit at `-5r` with the same version and `-o` set. No landed rule separates 10.6 from 10.5. F-0120 was the first landed function whose cells differ by CPU flag (its `-oneatx` cell hits at `-5r`, not at `-4r`), and F-0074 the second (its `-ox` cell hits at `-4r`, not at `-5r`); both rules are `-4r -ox`. Two proposals asked for `-5r`, F-0072 (`-5r -oneatx`) and F-0127, and both failed their re-gate.

What would settle it (none of this has run yet):

1. **Ablate letters on F-0009, F-0074, F-0078, F-0125 and on a few of the 30 `-oneatx`-only functions.** Try `-oneatx` minus one letter at a time (`-oeatx`, `-onatx`, `-onetx`, `-oneat`), and `-ot` plus one letter at a time, under `judge --cell`. The set that keeps all of them, if one exists, is the candidate global set. This is KKND's method: adopt a letter only when no earlier match is lost, and find the required letters by leaving each one out.
2. **Re-judge every landed unit under the candidate set**, as KKND did before removing its 28 per-file overrides. Fold rules into the `*` default only under D-33 and by owner ruling.
3. **Try letters and orders our cells never vary.** These are `-ol+`, `-oe=N` levels, `-oc`, `-ob`, `-oh` and `-ok`, and `-d1`/`-d2` placed *after* the `-o` set. Theme Hospital found that `-d2` turns optimisation off while keeping the `-o` time preference, and that only the order `-ot -d2` reproduced their register choice. Our sweep has never passed a `-d` flag, so we do not know whether the same holds for wcc386. The stage-2 sweep only swaps or adds single `-o` letters on the best cell, so it cannot find an order effect either.
4. **Keep the version question separate.** No `-o` experiment above separates 10.6 from 10.5. That still needs a function whose 10.5 and 10.6 cells differ.

Open flag questions besides `-o`, in the order we would look at them. They are still candidates in [Fallbacks and candidates](#fallbacks-and-candidates); none is proven:

- **`-s` and the `__CHK` functions.** 40 (UFO2P) and 32 (TACP) functions carry stack checks in two address blocks, and none is matched yet. One per-glob rule without `-s` per block may cover them, or they may come from a separate build of those modules.
- **`-zp*`.** KKND and NHL95PC use `-zp1`. KKND marks it a hypothesis with no code difference yet. Theme Hospital states 1-byte packing without saying how it was established.
- **`-4` vs `-5`.** Theme Hospital separates them by loop alignment padding (`-4` inserts it). We have only the 5-dword struct copy and func_0008A100's `-ot`/`-oneatx` difference.
- **`-j` and `-zm`.** No matched function has separated either. Theme Hospital uses `-zm` and turns it off per file for a function that falls into its neighbour; KKND uses it for the 16-byte zero fill between functions.

### Fallbacks and candidates

The owner accepted Phase 4 under D-08/D-10 on 2026-10-22 (override in `04-VERIFICATION.md`): the version and flags below are a preference order and a candidate list, not a proof. A match proves or drops an entry; record what each match proves in the Flags table above.

The two Phase 5 leaf matches (05-18 UFO2P func_000A3980, 05-19 TACP func_00055080) did not separate any entry below: both matched under the default rule on the first draft with no sweep, and neither has a loop, branch, struct copy or x87 code, so every version and flag here stays tied or a candidate (see the Flags notes). Phase 6 records the evidence of each pilot match, taken from different code regions (D-10), so that a later match can separate them.

Game-code compiler versions, in the order to try:

1. **10.6, preferred.** The linked runtime library is 10.6 (11 modules per EXE match only 10.6, see Result), and a team building one game most likely used one toolchain for runtime and game code. The probe cannot separate 10.6 from 10.5, or from 11.0 at `-4r`, so this is a choice backed by the runtime evidence, not a codegen proof.
2. **10.5, first fallback.** Byte-identical to 10.6 on every probe cell, so it only matters if a real function compiles differently under the two. Try it when a 10.6 build misses and no flag change explains the miss.
3. **11.0, candidate.** Tied with 10.6 at `-4r` on the decisive idioms, with no 11.0-only runtime row, and still tied after the two Phase 5 leaf matches. If a later match favours it, sweep 11.0a and 11.0b too (see Result).

Candidate flags. Each axis lists the default-rule value first; the alternatives stay candidates until a match proves one. When a function misses, change one axis at a time first, then combine axes (the version above is one more axis):

| Axis | Default rule | Alternatives to try | What proves it |
|---|---|---|---|
| CPU target | `-4` | `-5` | a 5-dword struct copy unrolled (`-5`) or `rep` (`-4`) in a matched function; a module with no such copy does not show it |
| Stack checks | `-s` | no `-s` (per function: the 40 UFO2P / 32 TACP `__CHK` functions) | a `push imm32; call __CHK` prologue in the original function |
| FPU | `-fpi` | `-fpi87` (per module) | the object's default-library request (`emu387` vs `noemu387`); the code bytes are equal on the probe, and one `-fpi` object anywhere hides `-fpi87` neighbours (research A3) |
| FP scheduling | none | `-fp3`, `-fp5` | `fxch` placement in matched x87 code |
| Optimization | none | `-ox`; subsets `-ot`, `-os`, `-oneatx`; single letters `-od -of+ -or -oi -om -ol -on -op` (decomp.me's set); KKND used `-of+ -omiler`, now `-of+ -omilert`; Theme Hospital `-ot` before `-d2`; untried here: `-ol+`, `-oe=N`, `-oc`, `-ob`, `-oh`, `-ok` | a function that matches under one `-o` set and not another; the 75 per-unit rules so far (2026-12-04) are mostly ties with `-oneatx`, see [What the per-unit `-o` rules say](#what-the-per-unit--o-rules-say). On the probe, `-ox` ties with no `-o` at `-4r`; `-os` at `-5r` emitted the `movzx` byte compare the game lacks (not probed at `-4r`); `-oneatx` removes both loop shapes |
| Structure packing | none (compiler default) | `-zp1`, `-zp2`, `-zp4`, `-zp8` (KKND and NHL95PC used `-zp1`) | field offsets of structs used by matched code |
| One segment per function | off | `-zm` (KKND and Theme Hospital used it) | padding and order between functions in the code object |
| Char signedness | none (unsigned `char`) | `-j` | sign- vs zero-extension of `char` loads in matched code |
| Debug info | none | `-d1`, `-d2` (Theme Hospital used `-d2`, after `-ot`) | untested on our code. In Theme Hospital's `wpp386` 10.6, `-d2` turned optimisation off and kept dead loads, and an `-o` set placed before it still decided register choice, so flag order matters (see [What the per-unit `-o` rules say](#what-the-per-unit--o-rules-say)) |

Ruled out by the Phase 4 scans, so not permuted unless new evidence appears: `-3` (no `movzx` byte compare), the stack calling convention `-3s`/`-4s`/`-5s` (0 3S-only runtime rows), `-fpc` (inline x87 via MATH387), and any memory model other than flat `-mf`.

The second-stage sweep (D-15, Phase 7) tries these candidates automatically when `check --sweep` (and so `attempt check --sweep`) misses narrowly: no first-stage cell is perfect (objdiff 100.0, relocation check passing, 0 differing bytes) and the best one reaches 90% with its relocation check passing. It keeps that cell's CPU, stack and `-fpi` flags under 10.6 and runs at most 24 cells: the single `-o` letters in place of its `-o` set, and KKND's `-of+ -omiler`; each letter added to its `-o` set; `-zp1/2/4/8`; `-zm`; `-fp3`/`-fp5`. `-zm` is in because a synthetic one-segment-per-function object passes check's unit accounting (`tests/test_check.py::test_zm_object_accounting`). The same test pins its limit: a call into another function's own segment fails the relocation check ("local segment reference"), so a `-zm` cell of a function that calls a function of its own unit cannot be a hit. A stage-2 hit is a proposal for the owner (D-12), never a match. The sweep never edits `config/cflags.txt`, and no agent chooses flags.

### C, not C++

Both EXEs are C compiled with `wcc386` (CID-06). `uv run reverseapoc cppscan <EXE>` (plan 04-09) prints, per EXE:

- UFO2P: `C (wcc386): no XI priority 64, no YI priority 40, no C++-only runtime module, no __wcpp_ or W? strings; 5 vtable-shaped candidate runs (C dispatch tables look the same)`
- TACP: `C (wcc386): no XI priority 64, no YI priority 40, no C++-only runtime module, no __wcpp_ or W? strings; 3 vtable-shaped candidate runs (C dispatch tables look the same)`

| Signal | UFO2P | TACP |
|---|---|---|
| XI init table (found through the matched `inirt386` module) | 0x0013E11C..0x0013E158, 10 entries: priority 1 (thread) x1, 2 (fpu) x1, 3 x1, 32 (library) x7; 8 routines in the runtime map | 0x002B63D6..0x002B6412, the same 10-entry profile; 8 in the runtime map |
| YI exit table | 0x0013E158..0x0013E164, 2 entries: priority 1 x1, 32 x1; 1 in the runtime map | 0x002B6412..0x002B641E, the same profile; 1 in the runtime map |
| XI priority 64 (C++ static constructors) / YI priority 40 (module destructors) | 0 / 0 | 0 / 0 |
| Runtime rows only in C++ libraries | none | none |
| `__wcpp_` / `W?` strings | 0 / 0 | 0 / 0 |
| Vtable-shaped candidate runs (weak: C function-pointer tables look the same) | 5 | 3 |

What the scan does not cover:

- The C++-only module signal reads CODE segments only, like `libmatch`; code that sits only in COMDATs is not matched (in the 10.5/10.6 PLIB3R about 13% of the C++ code bytes, measured in plan 04-09).
- An ambiguous runtime row whose candidates are all C++ libraries would not be counted; there is none in either EXE.
- Only a verdict starting `C (wcc386): ` is a full C verdict. `C (wcc386) on partial evidence:` means the C++ library sweep had a gap.

Older local-scan facts that agree: UFO2P embeds `source\grafix.c` (next to PCX-loading error strings) and `source/pixlpath.c` (next to `rawdata/pixlpath.pcx`), and TACP contains neither; neither binary holds "pure virtual" or RTTI strings; the `assertion "%s" failed` string lives in the DOS/4GW extender region, not the game. Keep `wpp386` available per file anyway, because Theme Hospital found that `wcc386` "generates different code for the same source" when the original was C++.

## What the Docker image contains, and what you supply

The image is built locally and never pushed with proprietary bytes in it.

| In the image | Supplied by you (gitignored, mounted read-only) | Outside the container |
|---|---|---|
| Python 3.14 + uv (image tag pinned) | `third_party/watcom/`: Watcom 10.5, 10.6, 11.0, 11.0a and 11.0b trees, mounted at `/work/watcom:ro` (see [Getting the Watcom compilers](#getting-the-watcom-compilers)) | decomp.wtf v0.10.6 in WSL2, its own venv (Python 3.12+) |
| ninja | `orig/`: UFO2P.EXE, TACP.EXE and SMKP.EXE from your install, mounted at `/work/orig:ro` | |
| clang-format, clangd | `.env`: install paths and API keys | |
| binutils (`as`) | | |
| `objdiff-cli` (pinned release binary) | | |
| wibo 1.2.0 (`COPY --from=ghcr.io/decompals/wibo:1.2.0`, as decomp.me's cromper does) | | |
| Open Watcom v2 Linux build (`wdis`, `wlink`, `wlib` only) | | |
| OpenJDK 21 (`openjdk-21-jdk-headless`, 21.0.12.1, apt-pinned; Phase 5) | | |
| Ghidra 12.1.4 with the lastonesky LE loader v12.1.4-1, headless, in its own cached `ghidra` stage at `/opt/ghidra` (`GHIDRA_INSTALL_DIR`); run it with `uv run reverseapoc ghidra-export` (Phase 5) | | |
| clang 18 (18.1.3, apt-pinned), the C89 lint gate `uv run reverseapoc lint` (D-14; Phase 5) | | |

capstone 5.0.9 is not an image package: it is a Python dependency (`[project].dependencies`) and comes with `uv sync`. Ghidra, the JDK and clang took the image from 300,640,359 to 898,389,257 bytes, after the D-20 strip of Ghidra's `docs/` and its uninstalled top-level `Extensions/` zips (plan 05-12; the unstripped image was 1,067,599,391 bytes). GhidraMCP is not installed: it is Later (see [tools.md](tools.md)).

Watcom 10.x/11.0 is proprietary and its current IP owner was not verified, so it is never baked into an image layer. Open Watcom's licence permits redistribution, but it cannot match.

Do not build the image while a drive runs. The compose image name is fixed (`reverseapoc-build:local`), not per checkout, so a build in any clone moves the tag that the running drive recorded in its STARTED record. On 2026-11-20 (run 20261120-codex) a clone's `docker compose build` moved it from `79f99708…` to `48d709f2…` with the same config, and the old image was gone, so the tag could not be put back. While `build/driver/drive.lock` is held, the reverseapoc hook refuses every image build, retag or removal from any directory, a clone included: `docker compose build`, `run`/`up --build`, `docker build`, `buildx`, `image build`, `docker tag` onto `reverseapoc-build`, `docker rmi` or `image rm` naming it, and `image prune` or `system prune` with `-a`/`--all`. `docker compose run --rm -T build ...`, `docker ps` and `docker images` from a clone still work. Build after the drive process exits.

The same guard refuses the other commands that can move the tag (owner ruling 2026-11-24): `docker commit`, `docker import` and `docker pull` that name `reverseapoc-build` (also as `docker container commit`, `docker image import` and `docker image pull`), and every `docker load` or `docker image load`, since a load takes its tags from the tarball and the command text does not show them. `docker compose pull`, and `run`, `up` or `create` with `--pull`, are refused as well (compose pulls every service image, ours too), and so is a tag, commit, import or pull whose target, or a docker subcommand, hides behind an expansion (`$VAR`, `$(...)`, a backtick, `%VAR%`, a leading `~`), since the hook cannot read it. The same holds behind a launcher such as `nohup`, `env` or `time`. A commit, import or pull of another image, written out, still works from a clone.

## Clone work

Every clone directory is its own compose project: compose names the project after the
directory. The first `docker compose run` in a new clone creates a `<dir>_default` network and
`<dir>_uv-venv` and `<dir>_uv-cache` volumes, and they stay after the clone is gone. Docker's
address pools run out after about 30 such networks. On 2026-11-21 a clone's `docker compose run`
failed with "all predefined address pools have been fully subnetted"; the owner approved
`docker network prune`, which took 32 networks down to 3.

When a clone's work is done, run `docker compose down -v` in the clone, then delete it. Run
`docker network prune` only with the owner's OK.

There is deliberately no fixed `name:` in the compose file and no `-p` for clones. The driver's
container cleanup filters on the directory-derived project (`driver.compose_project`), so a
shared name would let a drive's cleanup remove a clone's containers, and every clone would share
one uv-venv. Never touch the checkout's own project (its network, volumes or containers) while a
drive runs.

### One build per checkout at a time

`ninja verify`, `gate --all` and `reverseapoc check` on the committed tree all write the same
`build/<exe>/obj|base|target` paths, and `cc` deletes an object before it recompiles it. Two of
them running at once in one checkout (two sessions, or a session and a drive's end-of-run checks)
delete each other's objects, and the other one's next step fails with "No such file or
directory". Parallel ninja on its own is safe: every unit has its own `.obj`, `.err` and
`.prov.json`, and `write_atomic` gives each writer its own temporary name. On 2026-12-03 three
`ninja verify` runs failed this way (OMF2ELF on `u_00089060.obj`, then `u_000c3777.obj`) while
another session ran `ninja -t clean && ninja verify` and `gate --all` in the same checkout from
14:52 to 14:56 UTC; the `ninja -j1 verify` that "fixed" it started after that session finished.
Six from-clean parallel `ninja verify` runs in a clone on 2026-12-08, with a drive running on the
same machine, all passed. `-j` is not capped. Run a second build in a clone, or wait for the first.

The build lock enforces this. `build/build.lock` is a `locks.ProcessLock`, the lock the drive
uses: a non-blocking OS lock that the kernel frees when its holder exits, however it exits.
`tools/reverseapoc/buildlock.py` wraps it. The holder writes its pid to `build/build.lock.pid`
(a separate file, because on Windows the byte lock blocks reads of the byte it covers). A second
build is refused with "another build in this checkout holds build/build.lock (pid N)". These
take the lock:

- `ninja verify`. Its only input is the `build_lock` edge, which runs
  `uv run reverseapoc build-lock ninja verify-steps`. The `build-lock` verb holds the lock while a
  nested ninja builds `verify-steps`: rebuild, land, and the cc and omf2elf edges land needs. A
  second `ninja verify` fails at its own `build_lock` edge, before any of its cc edges start.
  The lock cannot sit on an ordinary edge, because an edge exits when its step ends and the
  kernel frees its lock with it. Inside the build, cc edges still run in parallel. The nested
  ninja uses its default `-j`: `ninja -j1 verify` does not reach it, so use
  `ninja -j1 verify-steps` for a serial build. That target takes no lock. Both ninjas write
  `build/.ninja_log`. The outer one writes after the inner one exits, but if the outer one
  recompacts the log it can drop the inner one's entries. The cost is a rebuild of those
  objects on the next run, not a wrong result.
- `reverseapoc gate` (`--all` and EXE/UNIT), and `reverseapoc check EXE/UNIT`, only when they
  compile into ninja's own `build/<exe>/` paths with the committed options. `gate --partial`,
  `check --sweep` and a check with another `--cflags`, `--src`, `--config` or Watcom tree write
  under `build/check-custom/` or `build/sweep/`. They take no lock, so a drive's sessions never
  wait on one another.
- The real-file tests that build under `build/` (`test_check_real.py`, `test_gate_real.py`,
  `test_check_tables_real.py`) use conftest's `build_lock` fixture.

The cc, rebuild and land verbs never hold the lock, because ninja runs them in parallel inside one
build. They refuse to run while another build holds it, so a plain `ninja objects` or objdiff's
per-object ninja cannot delete a running `ninja verify`'s objects. The holder sets
`REVERSEAPOC_BUILD_LOCK` to the lock's resolved path, and its children inherit it. A step whose
environment names this lock belongs to the holder's build and goes ahead, and so does a nested
hold of the same lock. The check is a momentary probe (`locks.is_held`). Many cc edges starting
at once outside a locked build can probe at the same instant. `is_held` retries three times
10 ms apart, so a false refusal needs all three tries to collide.

The pid is the one in the holder's own pid namespace: a container's pid when the build runs in
the container. Tested on 2026-12-10 (Docker Desktop, WSL2 backend, one bind-mounted checkout):
while one container held the lock (`reverseapoc build-lock sleep 60`), a second container's
`build-lock` was refused naming the holder's container pid, but the same command on the Windows
host ran. The two containers share the Docker VM's kernel; the host's msvcrt lock and the VM's
`flock` do not see each other. So the lock guards container builds against container builds,
which is how `ninja verify` and `gate` run here. Do not run a build on the host while one runs
in the container.

## Getting the Watcom compilers

The original compilers are not distributed here. Three opt-in commands fetch, install and check them on your machine. They are never run by the Dockerfile or CI.

### Sources

- **Internet Archive (preferred).** Uploader cdroms@textfiles.com, 2018: [Watcom_C_10.5](https://archive.org/details/Watcom_C_10.5), [Watcom_C_10.6](https://archive.org/details/Watcom_C_10.6), [Watcom_C_11.0](https://archive.org/details/Watcom_C_11.0).
- **Collection item.** [watcom-c-cpp-compilers-collection](https://archive.org/details/watcom-c-cpp-compilers-collection) holds 11.0a (`watcom-11.0a/WatcomC11a.iso`) and 11.0b (`watcom-11.0b/WATCOM_C11B.iso`). It publishes SHA256SUMS and cross-verification notes. It also holds files Phase 4 may need: the 10.5a patch (`watcom-10.5/patches/c105_a.zip`), the 11.0c update, 10.6a and the QNX 10.6b patches. Its 10.5, 10.6 and 11.0 ISOs are byte-identical to the three items above.
- **WinWorld (mirror).** [10.5](https://winworldpc.com/product/watcom-c-c/105), [10.6](https://winworldpc.com/product/watcom-c-c/106), [11.0, 11.0a, 11.0b](https://winworldpc.com/product/watcom-c-c/110b). The same ISO bytes inside `.7z` archives, but WinWorld caps downloads at 25 a day. To use them, extract the ISO from the `.7z`, rename it to the file name in the table below (WinWorld's 10.6 archive, for example, calls it `watcom10.6.iso`) and put it in `third_party/watcom-media/`; `fetch-watcom` then verifies it and skips the download.

### ISOs

| Version | File | Size (bytes) | SHA-1 |
|---|---|---:|---|
| 10.5 | `Watcom_C++_10.5.iso` | 515,213,312 | `0722e7494647cd5e9a66bd106aa80a620f7ee999` |
| 10.6 | `Watcom_C++_10.6.iso` | 664,373,248 | `211f4e7acecf89cf8af26e12099e1aec5a255f65` |
| 11.0 | `Watcom_C++_11.0.iso` | 669,603,840 | `1708a29f7209b9d29aff18aba8923a0ddd5d97cc` |
| 11.0a | `WatcomC11a.iso` | 670,785,536 | `8361779a2c7fb395eedff82d4f6207a819292f87` |
| 11.0b | `WATCOM_C11B.iso` | 649,111,552 | `da67b5b249357b120e20d8580043ead319f2a91b` |

`config/watcom.toml` is the source of truth: md5, CRC32 and key-file hashes live there.

### Commands

`VERSION` is one or more of the versions above; with none given, a command acts on all five.

- `uv run reverseapoc fetch-watcom [VERSION ...]` downloads the ISOs into `third_party/watcom-media/` and verifies them. An already-verified file is skipped, so copying your own ISOs there first works too.
- `uv run reverseapoc install-watcom [VERSION ...] [--force]` extracts each verified ISO verbatim (original upper-case names) into `third_party/watcom/<version>/`, using the repo's stdlib ISO9660 reader. `--force` replaces an existing installation.
- `uv run reverseapoc check-watcom [VERSION ...]` verifies the key files (compiler, linker, CLIB3R/CLIB3S, MATH3R/MATH387R, STDIO.H) against the manifest.

### Layout

- `third_party/watcom-media/`: the ISOs. Outside the container's compiler mount.
- `third_party/watcom/<version>/BINNT, BINW, H, LIB386, ...`: the extracted trees, mounted read-only at `/work/watcom`.

Both are gitignored.

### What is on the discs

- **10.5 and 10.6:** `BINNT/WCC386.EXE` is a 9,216-byte Win32 loader stub ("32-bit DOS programs require the BINW directory to be in your path before BINNT"). The real compiler is `BINW/WCC386.EXE`: an LX image of 567,558 bytes in 10.5 (decoded, see below) and of 567,698 bytes in 10.6. The 11.0 `BINW/WCC386.EXE` (653,342 bytes) is an LX image too: in all three swept versions `e_lfanew` is 0xE38 and the two bytes there are `LX`, so `reverseapoc parse-le` rejects them ("no LE header found"). Only the game EXEs are LE. The loader finds it by itself: it reads its own path and opens `..\BINW\WCC386.EXE` next to it (confirmed under wibo with `WIBO_DEBUG=1`, spike [004](../.planning/spikes/004-wibo-watcom/README.md)), so a tree needs `BINW` next to `BINNT`, and PATH, `WATCOM` and DOS4GW are not needed.
- **11.0, 11.0a, 11.0b:** `BINNT` is native Win32 (`WCC386.EXE` driver plus `WCCD386.DLL`).
- **10.5:** `BINW/WCC386.EXE` on the CD is a damaged 65,536-byte stub. The real 567,558-byte binary is packed in `DISKIMGS/DISK02/PCK00017.1` and `DISKIMGS/DISK03/PCK00017.2` (wpack). `install-watcom 10.5` decodes it from those two parts with the repo's own decoder (D-01; format in [research/wpack-format.md](research/wpack-format.md)) and `config/watcom.toml` pins the decoded file. An install made before that still holds the stub, and `check-watcom 10.5` reports `MISMATCH` for it: run `uv run reverseapoc install-watcom 10.5 --force` once to replace the tree.
- **11.0b:** the only public dump has one damaged directory sector (353) for the 3-file sample folder `SAMPLES/WIN/DATACTL/WIN16`. 7-Zip cannot open the image. `install-watcom` skips that folder (manifest `skip_dirs`). The compiler, headers and libraries are unaffected.

## Tools in detail

### decomp.me

decomp.me's `msdos` platform offers `wcc10.0a`, `wcc10.5`, `wcc10.5a`, `wcc10.6` and `wcc11.0`, plus the `wpp` C++ equivalents ([compilers.py](https://github.com/decompme/decomp.me/blob/main/cromper/cromper/compilers.py)). It runs `binnt/wcc386.exe` under wibo. Try `wcc10.6` and `wcc10.5` first, then `wcc11.0`. Whether `-zm` and `-d2` can be typed as custom flags is unverified.

### Ghidra and loaders

- **Ghidra 12.1.4** (2026-09-21). Stock Ghidra has no LE loader and no `__watcall` ([ghidra#532](https://github.com/NationalSecurityAgency/ghidra/issues/532), [ghidra#156](https://github.com/NationalSecurityAgency/ghidra/issues/156)).
- **lastonesky ghidra-lx-loader v12.1.4-1** (2026-10-10): supports 12.1.x and ships a Watcom cspec with `__watcall` ([release](https://github.com/lastonesky/ghidra-lx-loader/releases/tag/v12.1.4-1)). Upstream yetmorecode v12.0.1 targets 12.0 and breaks on the 12.1 loader API.
- **retrokit** (Apache-2.0): its own LE loader, `watcom`/`watcomreg` cspec auto-detection, Open Watcom library signatures, function export and an MCP server ([nemo22/retrokit](https://github.com/nemo22/retrokit)). Exported sizes are Ghidra body counts and need post-processing into contiguous ranges.
- **Outcome (D-03, Phase 5): lastonesky v12.1.4-1, retrokit not used.** The loader zip and the Ghidra zip are SHA-256-pinned in `docker/Dockerfile`. The loader imports both bound EXEs through its BW-header walk: its `checkFormat` takes `e_lfanew` only when the first MZ has `e_lfarlc == 0x40`, and otherwise walks "DOS/16 BW" headers from `(e_cp-1)*512 + e_cblp`; both EXEs have a `BW` header at 0xF474, so the README's "DOS/16 LE" is its name for that binding, not an unbound file ([05-RESEARCH.md](../.planning/phases/05-split-and-first-matches/05-RESEARCH.md), "Pattern 2: Ghidra headless export"). It places `.object1` at 0x10000 and `.object2` at 0xD0000 (UFO2P) / 0xE0000 (TACP) with the le.py sizes.
- **Bytes and fixups always come from `le.py`** (P3, P4). With every relocation site zeroed on both sides, Ghidra's blocks and `load_flat(relocate=False)` have equal SHA-1s for both objects of both EXEs, so Ghidra's bytes differ only at relocation sites. Its relocation table lists each page-straddling off32 field twice (type 7: 28,197 = 28,183 + 14 in UFO2P, 24,435 = 24,424 + 11 in TACP). Ghidra supplies boundaries, names and drafts only.
- **Headless export.** `uv run reverseapoc ghidra-export EXE` runs `analyzeHeadless -loader LeLoader` with the committed Java GhidraScripts (Jython is an uninstalled extension in 12.1.4 and PyGhidra's bundled JPype wheels stop at cp313, while the project is on 3.14). It finds 1408 functions in UFO2P and 1498 in TACP, about one minute per EXE, and `--drafts ADDR ...` writes decompile drafts. Each export has exactly one one-address "function" in the data object (UFO2P 0x0013BD40, TACP 0x002B405C), which reconcile drops (plan 05-12). The raw exports are cached, gitignored, in `build/ghidra/<exe>/functions.raw.csv`.

### Function boundaries: `reverseapoc functions`

`uv run reverseapoc functions EXE --ghidra-export PATH --write` generates `config/<exe>/functions.csv` and `boundaries.csv` from the LE, `runtime.csv`, the capstone pass and the Ghidra export (D-07, D-08). Never edit `functions.csv` by hand. A start only one of the two tools reports is a `boundaries.csv` row, and a person writes its verdict there. An address both tools report is always a start, and an address neither reports is never one; neither has an override in `boundaries.csv`.

A jump table that follows a function's last `ret` and leads the next function is never part of the function before it: the end rule (`discover._EndScan.ends_here`) stops at the `ret` when only jump tables and alignment padding remain up to the next start, and `reconcile` writes the table as a `data-in-code` row. Behind a table that padding may use any register (the 6-byte `lea edx, [edx+0]`). Until 2026-12-30 only the eax-only short forms counted, so 26 rows (13 per EXE, tacp `func_0004F340` among them) held the next function's table; none was matched. Right after a `ret` with no table the rule still takes the eax-only forms, because widening it there would move matched rows. No ruling in `boundary-fixes.csv` is needed for such a table, and a `split` could not express it: it always makes a game row.

A wrong boundary of that kind is fixed in `config/<exe>/boundary-fixes.csv` (`action,row,at,ruled_on,evidence`). `split` adds the start `at` inside the row starting at `row`, as a game row with evidence `hand`. `merge` removes the start `at` of the row right after `row`, so the two rows become one game row that also takes in any gap between them. A three-row merge is two adjacent pairs, because each fix is checked against the generated rows before any fix applies. `functions --write` applies the file right after reconcile. It refuses a malformed row, an address fixed twice, a `row` that starts no row, an `at` outside the row or not the next row, a runtime or data-in-code row, and any fix that touches a status.csv `matched` row, whose boundaries the gate has proven. An empty or missing file changes nothing. This file is the supported way to fix a boundary. `reverseapoc mechanics interior` proposes the fixes (branches that land inside another row), the owner rules on them, and rows still waiting for a fix sit on `config/handoff.csv` with return rule `boundary fixed`.

### GhidraMCP

**Later (Phase 7 or later)** (deferred in Phase 5; Phase 6 has no MCP server, D-41 and D-44; see [tools.md](tools.md)). LaurieWired GhidraMCP 2.0 (2026-10-10) supports Ghidra 12.1.4 and has a GUI-less `--headless` PyGhidra mode, which needs Python 3.10-3.13 ([GhidraMCP](https://github.com/LaurieWired/GhidraMCP)). It is not installed in the image.

### objdiff and the OMF bridge

- objdiff cannot read OMF. Issue [#97](https://github.com/encounter/objdiff/issues/97) has been open since 2024-08-19; a WIP `omf` branch dates from 2025-09-25; v3.8.2 (2026-09-29) reads ELF and COFF only.
- Bridge: Theme Hospital's `omf2elf.py` (GPLv3, about 590 lines) converts Watcom OMF to ELF32, including COMDAT, LIDATA, FIXUPP threads and BAKPAT. Theme Hospital runs objdiff-cli 3.8.1 through it.
- objdiff compares at most one relocation per x86 instruction, so Theme Hospital's `elfrelocs.py`/`verify.py` check the rest.
- Target objects for objdiff are cut from the LE, with relocations built from LE fixups (Phase 5).
- Fallback: KKND-style compare (cut each function from its OMF object, mask relocations, check their targets), which avoids objdiff entirely. Not needed: spike 005 kept the hybrid pipeline (D-02).

Result (spike [005](../.planning/spikes/005-objdiff-omf-elf/README.md), verdict VALIDATED):

- **The pair.** The `cmain386` runtime row (public `__CMain`, 79 bytes) of UFO2P.EXE and TACP.EXE, against Watcom's own `SRC/STARTUP/386/CMAIN386.C` read in place from the read-only 10.6 tree (never copied, D-19) and compiled by `reverseapoc cc` under the default rule. objdiff-cli 3.8.2 loads both the converted object and the LE cut and reports `match_percent` 100.0 for `__CMain` in both EXEs.
- **The shape objdiff pairs.** Code sections are named `_TEXT` on both sides: a target `.text` against our `_TEXT` is left unpaired. Relocations are REL, with the addend in the field: on our side the Theme Hospital addend rule (`R_386_PC32` field = stored + displacement - 4, `R_386_32` = stored + displacement), on the target side every LE off32 field rewritten to its addend (the raw field holds `target_off`) and every call field to -4. objdiff compares a relocation to an undefined symbol by name and addend only, so the target side uses the exact linker names (`func_X_`, `_D_X`, Watcom publics such as `exit_` and `__CommonInit_`), one name per address; the optional committed `config/<exe>/symbols.csv` (`address,name,kind`, no bytes) supplies names the CSVs cannot derive.
- **The blind spot.** In the spike's plants, a wrong symbol on the 2nd relocation of a `mov dword [abs32], imm32` (its imm32) still scores 100.0, while a wrong call symbol or addend drops the score below 100. That is the one instruction shape observed; whether objdiff misses a 2nd relocation on other shapes was not tested. objdiff is a score and a viewer, not the gate: the relocation check (SPL-09, `tools/reverseapoc/relocs.py`) plus the whole-EXE SHA-1 is the gate.

### wibo

wibo 1.2.0 runs the Win32-hosted `BINNT\wcc386.exe` on Linux ([decompals/wibo](https://github.com/decompals/wibo)). Older wibo (nixpkgs 0.6.14) cannot run Watcom ("Unhandled function LocalAlloc"). Watcom treats `/` as an option switch and splits paths on spaces: decomp.me rewrites `/` to `\`, and KKND compiles from relative paths under `build/tmp`. The BINNT binaries also run natively on the Windows host, which helps debugging.

Result (spike [004](../.planning/spikes/004-wibo-watcom/README.md), verdict VALIDATED): 10.5 (with the decoded BINW compiler), 10.6 and 11.0 all run under wibo 1.2.0 in `docker compose run` from the read-only `third_party/watcom` tree. D-03 compiled `probe/cg_basic.c` natively and under wibo for each version: the raw SHA-1s differ (THEADR holds the absolute source path, COMENT class 0xE9 absolute header paths and timestamps), and the normalized SHA-1s, over every other record, are equal for all three versions (`build/gate/04-native-vs-wibo.txt`: `D-03: normalized equal for 10.5, 10.6, 11.0`).

`uv run reverseapoc cc SRC -o OBJ` encodes the invocation rules, the same on the host and in the container:

- always `-zq -zld -bt=dos` (quiet; no file-dependency entries: `-zld` drops the source and header entries, but each object still ends its dependency list with one empty COMENT 0xE9 record, measured on 10.5, 10.6 and 11.0; DOS target instead of the NT host's `__NT__` default) and `-fr=` naming an error file beside the object, so no stray `.err` file lands in the cwd (10.5 writes no error file at all);
- `-i=<tree>\H` from the selected version's own tree only (`WATCOM=<tree>` alone does not find the headers);
- relative paths with backslashes, refusing any path with a space or a leading `-` (Watcom reads `/` as an option switch);
- an environment built from scratch (PATH, plus SYSTEMROOT, TEMP and TMP on Windows), so `WCC386`, `INCLUDE` or `WATCOM` set in the caller's environment never reach the compiler (`WCC386=-3r` in the environment changes codegen);
- the size and SHA-1 of the compiler binaries checked against `config/watcom.toml` first, and the compiler's banner written to the log; the OK line gives the raw and the normalized SHA-1 of the object;
- one line per call appended to `build/logs/cc.log` (or to the file `--log` names) under an OS lock on the sidecar `cc.log.lock` beside it (`<log>.lock` for another `--log`): `fcntl.flock` in Linux, a non-blocking `msvcrt.locking` loop on Windows. The lock is held from before the log is opened until after it is closed, so parallel `cc` processes in one environment (one `ninja -j`, or several containers at once) leave one intact line per call, in any order, and a killed `cc` frees the lock when it exits. `--log` must name a file: `--log .`, `--log /` and a path ending in `..` (no file name) and an existing folder are refused before the compile, so nothing is compiled or deleted. The log's directory must be writable, because `<log>.lock` is created there; `cc` opens that sidecar before the compile, so a log whose sidecar cannot be opened is refused before the compile too, and the refusal quotes the OS error. For a path that is a folder (such as a `<log>.lock` folder) that error is `[Errno 21] Is a directory` in the container and `[Errno 13] Permission denied` on the Windows host; a directory the user cannot write gives `[Errno 13] Permission denied`. A log that exists but is not a regular file is a device (such as `/dev/null` or `NUL`): it is appended to without the lock and gets no sidecar. `_append_log`'s device branch also covers directories, because a folder is not a regular file either; `cc` never reaches it with one, since the folder is refused first. Every writer of one log must name it by the same path, because the sidecar is derived from the `--log` spelling, not from the file it reaches: a symlink, junction, hard link or `subst` drive to the same file gets a different sidecar, so a different lock, and lines can be lost again (a relative and an absolute spelling of the same path are fine, they open the same sidecar). The Windows host and a container writing the same log at the same time is not supported, because the two OS locks do not see each other: give each its own `--log`. Lines written on the Windows host end in CRLF, those written in the container in LF.

### Batch judge: `reverseapoc judge` and `reverseapoc batch`

`tools/reverseapoc/batch.py` is the spike 010/011 harness, ported. It gates each Watcom version once per batch, compiles in a thread pool with `cc`'s own argv and scrubbed environment (no `cc.log` line, no provenance stamp) and judges like `check`.

- `uv run reverseapoc judge EXE ADDR FILE [--cell FLAGS ...] [--json]` compiles one function file under its unit's committed `config/cflags.txt` rule and under each extra cell (`--cell "-4r -oneatx -s -fpi"`; a one-flag cell is written `--cell=-ox`), then prints one line per cell: exact, score, length ours/row, first differing instruction. Exit 0 when some cell is exact, 1 when none is, 2 for a tool or usage error.
- `uv run reverseapoc batch DIR [--cell FLAGS ...] [--workers N] [--out FILE]` does the same for every `DIR/<exe>/f_<addr8hex>.c` in one compile batch, writes one JSONL record per (file, cell) (exe, address, cell, flags, compiled, exact, exact_trim, score, len, key, class, route, source, source_sha256) and prints counts per cell, then the rows per route. `source` is the input C file (repo-relative inside the repo, absolute otherwise) and `source_sha256` its LF sha256 (empty when the file is not ASCII): `flags propose --from-batch` (07-48c) reads the C a record judged from it and refuses one that changed since, because the compiled cell sources under `build/batch/run/` are overwritten by the next batch. Exit 0 when the run completes, even with nothing exact; 2 for a tool or usage error.
- `class` says what differs in a compiled, not-exact record, from `tools/reverseapoc/classify.py`, which compares `batch.tokens` under wider and wider masks: `tail` (exact up to the trailing filler, or one side's tokens are a strict prefix of the other's), `size` (unexplained: another frame, or another length no mask explains once the row's trailing filler is cut. It says that a row differs, not why, so it is no diagnosis), `slot`, `register` and `branch` (equal once stack offsets, then register names, then jump mnemonics are masked), or `mixed` (none of these, a relocation-only failure included). An exact, refused or failed record has no `class`.
- `route` names the tool for a record, the first that holds: a draft holding a hole goes to `agent`, an exact record to `converter`, class `slot` to `search`, a raw score of at least 90 or a refused record to `converter`, and the rest to `agent`. A row counts once, by its best cell: exact first, then the higher raw score. A class ranks work and decides nothing: `exact` stays `check`'s word.
- Exact means check's relocation check (with the data-in-code row right before the function as its leading table) plus the byte compare. The relocation check accepts the original's trailing Watcom filler under the 07-48 rule ([matching.md "Relocation rules"](matching.md#relocation-rules)), so a byte-correct function that is shorter than its row only by that filler is exact. The score (difflib over decoded instructions, relocated fields masked), the key and `exact_trim` only rank and diagnose: `exact_trim` (exact once the row's trailing filler is cut) flags a filler tail the rule refused, such as a row end off 16-byte alignment, more than 15 bytes of filler, an LE fixup in the tail, or our last instruction not terminal (our code would run into the filler). `check --sweep` cuts a filler-accepted cell's objdiff target at our length as `check` does. The ninja `target` edge behind objdiff.json still cuts whole rows, so objdiff's GUI shows a function matched with kept filler below 100%; `check` and the whole-EXE SHA-1 are the verdict.
- A cell holding `-ot` or `-oneatx`, for a row whose original bytes end in filler, gets a pad function `reverseapoc_pad` appended, so Watcom aligns the function as the original does (spike 010). Every cell goes through cflags' own flag checks, so a wrapper-owned flag such as `-fo=` is refused.
- A source holding a `#pragma` other than `#pragma intrinsic` of library functions (or a `%:pragma`), `_asm`, `__asm`, `_Pragma`, `__pragma`, `__emit` or a `#`/`##` operator in its code, or one that is not ASCII, is refused before anything compiles (`judge` exit 2, a `refused` record in `batch`). The scan is the matching hook's and gate's own (`hooks.asm_problem`, strict), so comments and string literals do not count and the reason names the line.
- Sources, objects and the JSONL go under `build/batch/`; `--out` outside `build/` is refused.
- Neither verb lands, writes `status.csv` or edits `config/cflags.txt`. A match is still claimed only by `reverseapoc check` / `gate` (D-16). No new dependency.
- `uv run reverseapoc search EXE ADDR FILE` searches one function's C for a better variant along five axes, in this order: type, rewrite (Echo's meaning-keeping branch, loop and expression rewrites; one walk spends at most a third of the budget), statement order, scope and declaration order. Before the walk it compiles up to three seeds beside the base, the best candidate of each class from `build/batch/archive/<exe>/<addr8>.jsonl` and the driver's agent checks, and afterwards it records its base, seeds, each new base and the winner there. It runs at most 600 compile jobs through the same compile and judge, under the unit's committed rule and `-4r -oneatx -s -fpi`, and ranks by exact, then the stack-masked score, then the raw score. A better variant becomes the base, and a round that improved brings another while budget remains. A statement-order variant stands only when it is exact, because reordering can change behaviour. The declaration axis asks `slots.py` first: where the model knows the order of the memory locals it tries the one order the original's slots need, and where it cannot say, the plain declaration moves stand. It writes `v<nnnn>/`, `best.c` and `results.jsonl` under `build/batch/search/<exe>/<addr8>/`, and prints a summary line, both frame sizes, whether the slot map is a bijection, each slot that differs and, when it can tell, which slots hold scalars that declaration moves cannot reach. Exit 0 when a cell is exact, 1 when none is, 2 for a refusal or a tool error. It never lands and never writes `status.csv`; [workflow.md](workflow.md) says how a result reaches the flag queue.
- `uv run reverseapoc lift EXE ADDR` prints one function's C draft from the converter (`tools/reverseapoc/lift.py`) to the terminal. With no valid `build/lift/result-used-<stem>.json` (one built for the current functions.csv rows, function names and lifter code: the file carries a key) it first builds that census, walking every game row of the EXE, and caches it there; it writes nothing else. A game function's C is never committed: it reaches `src/` only through the gate. A draft can carry two hints: a stack slot read only as a sign-extended word is declared `short`, and `/* IDIOM ... */` comment lines at the top name each inlined boolean helper and written-out MIN/MAX with its address, without changing the code below them. The verb is strict, so it never prints a hole: a row the converter cannot express whole is refused, with its reason on stderr. Exit 0 printed, 1 refused, 2 for a tool error. Drafts with `/* HOLE ... */` lines come only from `Lifter(holes=True)`, which the phase 7.1 measurement gate uses to count them apart as `hole-draft`: no C stands for a hole, so such a draft can never be exact.
- `reverseapoc attempt asm` prints two kinds of note beside the listing, after a `  ; `. A table jump shows `cases: 0: <name>, 1: <name>, ...`, read from the off32 fixups of its table when a data-in-code row holds it, and a bent table gets no note. A call shows `eax=<expr> edx=<expr>` for each argument register the converter knows and something still reads there; a hole reads `h_<address>`, an unknown register is left out, and a byte or word write shows at the width written, as `al=<expr>`, because the rest of the register is not in the text. A value worked out from bytes past that width is left out, unless the write landed on a known zero. A value reading a stack name is left out once the converter cannot vouch for `esp`: after a hole that moves it, a call with an unknown signature, `mov esp, r` or `lea esp, [..]`, or in a block entered off the frame. `r_<reg>` in a note is the value that register held at the last point the converter named it, not the register now: `eax=5 edx=r_eax` says `edx` holds what `eax` held before the 5. A row the converter refuses partway keeps the notes before the refusal, and a converter fault costs the call notes and one stderr line, never the listing. The notes reach the terminal only: `write_listings`, the listing files and the context pack do not carry them, and a session reads a census built under the current key but never builds one for them, so without one a void callee can read as taking `eax`.

### Open Watcom v2

Used for `wdis`, `wlink` and `wlib` only, as Theme Hospital does. Never for matching.

### Python

Pinned to 3.14 for host and container parity. Python 3.15.0 shipped on 2026-10-09; the move is a one-line change once dependencies have wheels. 3.15 makes UTF-8 the default encoding, so tools always pass `encoding=` explicitly when reading DOS-era files (latin-1 or CP437).

## Model API keys and sign-ins

`reverseapoc drive` can run sessions on several model families (Phase 07.2, `--night-model` and `--arm`). No key is
kept in the repo, in `.env`, or in any log or record (CLAUDE.md, hard rules). Each credential is one of two kinds:

| Arm | Credential | Where it lives |
|---|---|---|
| Claude (Haiku, Sonnet, Opus) | the Claude Code login | Claude Code itself; no variable |
| OpenRouter (DeepSeek V4.1-Flash, GLM-5.3, GLM-4.7-Flash, GPT-OSS 20B, Muse Spark Open, hosted Qwen3.6-35B-A3B, the Gemini fallback) | `OPENROUTER_API_KEY` | Windows user environment variable |
| DeepSeek direct | `DEEPSEEK_API_KEY`: not used. DeepSeek runs through OpenRouter since 2026-11-10 | none; the driver strips it from every session |
| z.ai direct | `ZAI_API_KEY`: not used. GLM runs through OpenRouter since 2026-11-10 | none; the driver strips it from every session |
| GPT-6 Luna, GPT-6.1 Sol, GPT-6.1 Terra, GPT-6 Astra | the ChatGPT sign-in of the Codex CLI (`codex login`) | the Codex CLI's own store |
| Gemini 3.8 Flash, GPT-OSS 120B, Claude Sonnet 4.6, Claude Opus 4.6 (through agy) | the Google sign-in of the Antigravity CLI (run `agy` once) | the Antigravity CLI's own store |
| Claude Haiku 5.5, Claude Sonnet 5.5, GPT-6 Luna (through Copilot) | the GitHub sign-in of the Copilot CLI (`copilot login`, Copilot Pro) | the OS credential store (the owner's `~/.copilot/config.json` holds no account); each session runs under its own `COPILOT_HOME` in build/, and every session loses `GH_TOKEN`, `GITHUB_TOKEN` and every `COPILOT_*` variable |
| Local Qwen3.6-35B-A3B | none | llama.cpp on localhost |

Set a variable once, in PowerShell, then restart the shell or launcher that runs `drive`:

```powershell
[Environment]::SetEnvironmentVariable('OPENROUTER_API_KEY', '<key>', 'User')
```

`config/driver/backends.toml` names the variable each arm reads, never its value. The driver copies the key into
that one session's environment only. It refuses an arm whose variable is missing or empty before any session starts.
That guard is not just a convenience: Claude Code pointed at a base URL with no key would send the owner's claude.ai
login to that endpoint. Which arms send game disassembly to which provider is listed in `docs/legal.md`. The same
pattern already holds `TAVILY_API_KEY` for `.mcp.json`. `.env.example` lists the variable names.

## Version pins

| Component | Version | Status |
|---|---|---|
| Python | 3.14 (`.python-version`) | Phase 2 |
| uv | 0.12.23 on the host and in the image (`ghcr.io/astral-sh/uv:0.12.23`) | Phase 2 |
| wibo | 1.2.0 | Phase 2 |
| objdiff-cli | v3.8.2 (sha256-pinned in `docker/Dockerfile`) | Phase 2 |
| Open Watcom v2 | `2026-10-01-Build` (sha256-pinned in `docker/Dockerfile`) | Phase 2 |
| Watcom C | game code: 10.6 preferred (10.5 byte-identical on the probe, first fallback; 11.0 tied at `-4r`, still tied after the two Phase 5 leaf matches; Phase 6 records per-match evidence; see [Fallbacks and candidates](#fallbacks-and-candidates)); linked runtime library: 10.6 (see [Result](#result)) | Phase 4 |
| Ghidra | 12.1.4 (sha256-pinned in `docker/Dockerfile`) + OpenJDK 21.0.12.1 | Phase 5 |
| ghidra-lx-loader | lastonesky v12.1.4-1 (sha256-pinned in `docker/Dockerfile`) | Phase 5 |
| clang | 18.1.3 (`clang-18=1:18.1.3-1ubuntu1`, lint gate) | Phase 5 |
| capstone | 5.0.9 (`[project].dependencies`) | Phase 5 |
| GhidraMCP | 2.0, headless, Python 3.13 | Later |
| decomp.wtf | v0.10.6 (archived) | Phase 6 |
