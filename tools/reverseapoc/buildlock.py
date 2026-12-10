# SPDX-License-Identifier: GPL-3.0-or-later
"""One build per checkout at a time (todo build-lock; docs/toolchain.md).

`hold(build_dir)` takes <build_dir>/build.lock, a locks.ProcessLock (the kernel frees it when
its holder exits), writes the holder's pid next to it in build.lock.pid and marks the
environment (REVERSEAPOC_BUILD_LOCK = the lock's resolved path) for the holder's children.
`ninja verify` (configure.py's build_lock edge runs the `build-lock` verb, which holds the lock
around a nested ninja), `gate` and the committed-tree `check` hold it; a second one is refused
with BuildLockHeld naming the holder's pid.

`refuse_if_held(build_dir)` is the check the cc, rebuild and land edges make: they never hold the
lock (ninja runs them in parallel inside one build), they only refuse to run while another
build holds it. A step whose environment names this lock belongs to the holder's build and is
let through, as is a nested `hold` of the same lock.

The pid is written to its own file because Windows' byte lock on build.lock blocks reads of the
byte it covers. It is the holder's pid in the holder's own pid namespace (a container's pid when
the holder runs in one).
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from .fileio import write_atomic
from .locks import ProcessLock, is_held

LOCK_NAME = "build.lock"
PID_SUFFIX = ".pid"
ENV = "REVERSEAPOC_BUILD_LOCK"  # set by the holder for its children: the lock's resolved path


class BuildLockHeld(RuntimeError):
    """Another build in this checkout holds the build lock."""


def lock_path(build_dir: Path | str) -> Path:
    return Path(build_dir) / LOCK_NAME


def _pid_path(path: Path) -> Path:
    return path.with_name(path.name + PID_SUFFIX)


def _refusal(path: Path) -> BuildLockHeld:
    try:
        pid = _pid_path(path).read_text(encoding="ascii").strip() or "unknown"
    except OSError:
        pid = "unknown"
    return BuildLockHeld(f"another build in this checkout holds {path.as_posix()} (pid {pid}); "
                         "wait for it to finish, or build in a clone")  # fmt: skip


def _ours(path: Path) -> bool:
    return os.environ.get(ENV) == str(path.resolve())


def refuse_if_held(build_dir: Path | str) -> None:
    """BuildLockHeld when another build holds <build_dir>/build.lock; never takes the lock."""
    path = lock_path(build_dir)
    if not _ours(path) and is_held(path):
        raise _refusal(path)


@contextmanager
def hold(build_dir: Path | str) -> Iterator[None]:
    """Hold <build_dir>/build.lock for the block, or raise BuildLockHeld."""
    path = lock_path(build_dir)
    if _ours(path):  # a step of the build that already holds it
        yield
        return
    lock = ProcessLock(path)
    if not lock.try_acquire():
        raise _refusal(path)
    previous = os.environ.get(ENV)
    try:
        write_atomic(_pid_path(path), f"{os.getpid()}\n".encode("ascii"))
        os.environ[ENV] = str(path.resolve())
        yield
    finally:
        if previous is None:
            os.environ.pop(ENV, None)
        else:
            os.environ[ENV] = previous
        lock.release()
