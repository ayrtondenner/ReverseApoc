---
title: One build per checkout, enforced by a build lock
created: 2026-12-09
area: build
files: tools/reverseapoc/buildlock.py, tools/reverseapoc/cli.py, configure.py, tests/conftest.py, tests/test_buildlock.py, docs/toolchain.md
source: docs/toolchain.md "One build per checkout at a time" (the 2026-12-03 concurrent-build failures, todo ninja-parallel-missing-obj)
---

# One build per checkout, enforced by a build lock

**Why.** docs/toolchain.md only stated the rule. On 2026-12-03 two builds in one checkout
deleted each other's objects: `cc` deletes an object before it recompiles it.

**Built.** `build/build.lock` is a `locks.ProcessLock`, which the kernel frees when its holder
exits. `buildlock.hold` takes it, writes the holder's pid to `build/build.lock.pid` and sets
`REVERSEAPOC_BUILD_LOCK` for the holder's children. `buildlock.refuse_if_held` only checks it. A
second build is refused with "another build in this checkout holds build/build.lock (pid N)".

- `ninja verify` is now a phony of one `build_lock` edge, which runs
  `uv run reverseapoc build-lock ninja verify-steps`. A nested ninja runs rebuild, land and their
  cc and omf2elf edges while the verb holds the lock, so a second `ninja verify` is refused before
  any of its cc edges start. The lock cannot be held from an ordinary edge, because an edge
  exits when its step ends.
- `gate` (`--all` and EXE/UNIT) and `check EXE/UNIT` hold the lock only when they compile into
  ninja's `build/<exe>/` paths (`object_root(build, options) == build`). `gate --partial`, sweeps
  and custom-option checks take no lock.
- The cc, rebuild and land verbs refuse while another build holds the lock and pass inside their
  own build (the environment mark). Parallel cc inside one build is unchanged.
- conftest's `build_lock` fixture holds the checkout's lock. `test_check_real.py`,
  `test_gate_real.py` and `test_check_tables_real.py` use it.

**Open.** Whether `flock` on a Docker Desktop bind mount is seen by a second container, or by
the Windows host, is untested. `ninja -j N verify` no longer passes `-j` to the nested ninja; use
`ninja -j N verify-steps`, which takes no lock.

## Cross-side test (2026-12-10)

Container against container: refused, naming the holder's container pid (pid 9). Host against
container: not seen, the host's `build-lock` ran while a container held it. docs/toolchain.md
now says so; builds run in the container.
