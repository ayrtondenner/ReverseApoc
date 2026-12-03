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
