---
title: Parallel ninja verify loses a compiler .obj now and then
created: 2026-12-03
area: build
files: configure.py, build.ninja rules (wcc), tools/reverseapoc/omf2elf.py
source: checks after run 20261202-terra-nm256 (2026-12-03)
---

# A compile exits 0 but leaves no .obj under parallel ninja

**Why.** After run 20261202-terra-nm256, `ninja -t clean && ninja verify` in the container failed
twice in a row, each time on a different unit (`build/tacp/obj/u_00089060.obj`, then
`u_000c3777.obj`: "No such file or directory" at the OMF2ELF step). `ninja -j1 verify` passed
(UFO2P e7488bf3..., TACP 48ef0096..., landed 162 + 166), and `gate --all` passed after it. The
container suite of 2026-12-02 had a matching flake: `test_probe_real.py::test_calibration_with_10_5`,
"probe compile failed ... exit 0", which passed when run alone. Parallel verify passed on
2026-12-01 and 2026-12-02.

**Do.** Reproduce with `ninja verify` at the default -j a few times; look at how the compiler
step names its temporary and output files (a shared temp name across parallel wcc runs would
explain an exit 0 with no output), and at disk or bind-mount pressure.

**Done when.** The cause is named and parallel `ninja verify` passes repeatedly, or -j is capped
with the reason recorded.

## Resolution

Done 2026-12-08. Parallel ninja was not the cause, and `-j` is not capped. The cause was a second
build in the same checkout at the same time.

- **No shared names under -j.** Each unit's `cc` writes its own `<unit>.obj`, `<unit>.err` (`-fr=`)
  and `<unit>.obj.prov.json`. `write_atomic` gives each writer a random temporary name. wcc386
  runs with cwd = root and an env of PATH alone. A shared wcc386 temp file is ruled out by the
  evidence below, not by reading the compiler: its strings do include ".tmp" and "TMP".
- **cc.log shows the compiles succeeded.** In each failing run the failing unit was compiled in
  the same second, exit 0 and with a SHA-1, so the object existed when `cc` hashed it. Something
  deleted it before OMF2ELF read it. Between 14:52 and 14:56 UTC the checkout's cc.log has 4 to 5
  compiles of each of u_00021a90, u_00089060 and u_000c3777, but session b27f19d1's own runs
  explain only 2 of them.
- **The second writer.** Session 847faf89 (a quick-task session) ran
  `ninja -t clean && ninja verify` and then `gate --all` in the same checkout from 14:52:32 to
  14:56:11 UTC. That overlapped all three failing runs of session b27f19d1: 14:51:28 (clean
  verify, then gate: "u_00021a90.obj not found"), 14:55:07 (u_00089060) and 14:55:42
  (u_000c3777). `docker system df` at 14:56:09 still showed one active container. The
  `ninja -j1 verify` at 14:56:13 started 2 s after the other session finished, which is why it
  passed. `ninja -t clean` and `cc`'s delete-before-compile in one build remove objects the other
  build has just made.
- **Reproduction attempt.** I could not reproduce it without a second writer. Six from-clean
  parallel `ninja verify` runs (default -j) in clone a5-ninja on 2026-12-08, with a drive running
  on the same machine, all passed: UFO2P e7488bf3de2efeaa3c1c72d3763eeeb35f727c56 (landed 186),
  TACP 48ef00969d8880a0a152de1b652853fa7ac27393 (landed 199).
- **Rule recorded.** docs/toolchain.md "One build per checkout at a time": run a second build in a
  clone, or wait for the first.
- **The probe flake (not verified).** The 2026-12-02 `test_probe_real.py::test_calibration_with_10_5`
  flake ("exit 0" and no object) fits the same pattern. That test `rmtree`s the fixed
  `build/test-probe/calibration-10.5` at its start, so a second suite running in the same checkout
  deletes the first suite's objects. I did not check this against that day's transcripts.
