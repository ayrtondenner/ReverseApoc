# Sibling C for F-0073 and F-0119 (owner ruling 2026-12-08)

Prepared 2026-12-08 in a clone at 40174514 while a drive held the checkout. Each unit file is the
proposal's candidate (`build/flags/<id>/<unit>.c` in the checkout, read only) with the matched
sibling's C replaced by the spike's E4/E5 change. Nothing else in the file differs from the
candidate. The coordinator copies the unit file into `build/flags/<id>/` and lands it with the rule
in one `flags approve` commit (docs/matching.md "Sibling C in a flags landing").

| ID | Unit | Old rule -> new rule | Sibling | Change |
|---|---|---|---|---|
| F-0073 | tacp/u_000414d0 | `-4r -s -fpi` -> `-4r -ot -s -fpi` | func_00041720 | `int i; int j;` becomes `int j; int i;`. Under -ot, i and j swapped EBX and EDX |
| F-0119 | ufo2p/u_000383f0 | `-4r -s -fpi` -> `-4r -oneatx -s -fpi` | func_00038510 | `s16 n; n = p->f_66;`, then `n` in the test and the sum. Under -oneatx, sVar1 sat in EDX where the original uses ESI |

`cflags-old.txt` and `cflags-new.txt` hold each rule for the file's path here. `judge` resolves the
committed rule from `config/cflags.txt` by unit, and `--cell` adds the new rule.

## Host judge (Watcom 10.6 copied from the checkout's third_party/watcom; relocation check + byte compare)

```
uv run reverseapoc judge TACP <addr> .planning/spikes/014-flag-neighbours/siblings/F-0073/u_000414d0.c --cell "-4r -ot -s -fpi"
uv run reverseapoc judge UFO2P <addr> .planning/spikes/014-flag-neighbours/siblings/F-0119/u_000383f0.c --cell "-4r -oneatx -s -fpi"
```

| Function | Role | Old rule | New rule |
|---|---|---|---|
| tacp func_00041720 | sibling, new C | exact 93/93 | exact 93/93 |
| tacp func_00041660 | hit | not exact (83/96, `xor edx, edx`) | exact 96/96 |
| tacp func_00041530 | matched | exact (177/192 + trailing filler) | exact 192/192 |
| tacp func_000415F0 | matched | exact (100/112 + trailing filler) | exact 112/112 |
| ufo2p func_00038510 | sibling, new C | exact 61/61 | exact 61/61 |
| ufo2p func_000383F0 | hit | not exact (134/160) | exact 160/160 |

func_000414D0, func_000416C0 (tacp) and func_00038490 (ufo2p) are INCLUDE_ASM. So every C function
of both units is exact under the new rule, and both new sibling C bodies are exact under the old rule
as well.

## Container check (objdiff + relocation check + landing + whole-EXE SHA-1)

**New rule, candidate units.** Both unit files were copied into `src/` for the runs and restored
with `git checkout` afterwards. The cflags file was `config/cflags.txt` (at 40174514) plus the
proposal line(s), under gitignored `build/sib/`. `check` lands every unit it finds compiled, so the
F-0073 run (only F-0073's line) refused the F-0119 hit on the UFO2P side, as expected. The second
run carried both lines (`both-cflags.txt`):

```
docker compose run --rm -T build uv run --frozen reverseapoc check tacp/u_000414d0 --cflags build/sib/F-0073-cflags.txt
docker compose run --rm -T build uv run --frozen reverseapoc check ufo2p/u_000383f0 --cflags build/sib/both-cflags.txt
```

```
check tacp/u_000414d0  wcc386@10.6 -4r -ot -s -fpi
OK  func_00041530  192 bytes  objdiff 100%  reloc ok  bytes ok
OK  func_000415F0  112 bytes  objdiff 100%  reloc ok  bytes ok
OK  func_00041660   96 bytes  objdiff 100%  reloc ok  bytes ok
OK  func_00041720   93 bytes  objdiff 100%  reloc ok  bytes ok
splice OK TACP.EXE sha1 48ef00969d8880a0a152de1b652853fa7ac27393 landed 200

check ufo2p/u_000383f0  wcc386@10.6 -4r -oneatx -s -fpi
OK  func_000383F0  149 bytes  objdiff 100%  reloc ok  bytes ok, 11 bytes of trailing filler kept
OK  func_00038510   61 bytes  objdiff 100%  reloc ok  bytes ok
splice OK UFO2P.EXE sha1 e7488bf3de2efeaa3c1c72d3763eeeb35f727c56 landed 187
splice OK TACP.EXE  sha1 48ef00969d8880a0a152de1b652853fa7ac27393 landed 200
```

**Old rule, committed units with only the sibling change** (the hit stays INCLUDE_ASM, default
`config/cflags.txt`):

```
docker compose run --rm -T build uv run --frozen reverseapoc check tacp/u_000414d0
docker compose run --rm -T build uv run --frozen reverseapoc check ufo2p/u_000383f0
```

```
check tacp/u_000414d0  wcc386@10.6 -4r -s -fpi
OK  func_00041530  177 bytes  objdiff 100%  reloc ok  bytes ok, 15 bytes of trailing filler kept
OK  func_000415F0  100 bytes  objdiff 100%  reloc ok  bytes ok, 12 bytes of trailing filler kept
OK  func_00041720   93 bytes  objdiff 100%  reloc ok  bytes ok
splice OK UFO2P.EXE / TACP.EXE (landed 186 / 199)

check ufo2p/u_000383f0  wcc386@10.6 -4r -s -fpi
OK  func_00038510   61 bytes  objdiff 100%  reloc ok  bytes ok
splice OK UFO2P.EXE / TACP.EXE (landed 186 / 199)
```

Verdict: both proposals meet condition 1 of the ruling. Every C function of each unit is exact
under the new rule, the whole-EXE SHA-1 holds, and the new sibling C is exact under the old rule.
`judge` counts 160/160 for func_000383F0 where `check` counts 149 bytes plus 11 of trailing filler.
The two tools measure the same row differently, and both verdicts are exact.

For the `flags approve` commit (condition 3): F-0073 changes tacp func_00041720 (declaration order
`int j; int i;`, so under -ot i and j get the original's EBX/EDX assignment back), and F-0119
changes ufo2p func_00038510 (reads `p->f_66` into a local `n` once, so under -oneatx sVar1 gets
the original's ESI instead of EDX).
