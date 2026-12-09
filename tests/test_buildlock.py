"""The build lock (todo build-lock): one build per checkout at a time (docs/toolchain.md "One build
per checkout at a time"). `ninja verify` (through configure.py's locked edge), `gate`, the
committed-tree `check` and the real-file test fixture hold build/build.lock; a second build is
refused naming the holder's pid. Liveness is the OS lock alone (locks.ProcessLock)."""

from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

import configure
from conftest import REPO_ROOT
from reverseapoc import buildlock
from reverseapoc.cli import main as cli_main
from reverseapoc.locks import is_held

HOLDER = """
import os, sys
from reverseapoc.buildlock import hold
with hold(sys.argv[1]):
    print(os.getpid(), flush=True)
    sys.stdin.readline()
    os._exit(0)  # no release, no finalizer: only the kernel can free the lock
"""


@pytest.fixture
def holder(tmp_path) -> Iterator[tuple[Path, int]]:
    """Another process holding tmp_path/build's build lock: (the build dir, its pid)."""
    build = tmp_path / "build"
    child = subprocess.Popen([sys.executable, "-c", HOLDER, str(build)], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, text=True)  # fmt: skip
    try:
        yield build, int(child.stdout.readline())
    finally:
        child.stdin.close()
        child.wait(timeout=60)


def test_lock_lives_in_the_build_dir():
    assert buildlock.lock_path(Path("build")) == Path("build", "build.lock")


def test_second_build_is_refused_naming_the_holder_pid(holder):
    build, pid = holder
    with pytest.raises(buildlock.BuildLockHeld, match=rf"pid {pid}\b"):
        with buildlock.hold(build):
            pass
    with pytest.raises(buildlock.BuildLockHeld, match=rf"pid {pid}\b"):
        buildlock.refuse_if_held(build)


def test_lock_is_freed_when_its_holder_exits(tmp_path):
    build = tmp_path / "build"
    child = subprocess.Popen([sys.executable, "-c", HOLDER, str(build)], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, text=True)  # fmt: skip
    try:
        int(child.stdout.readline())
        assert is_held(buildlock.lock_path(build))
        child.stdin.close()  # the child exits without releasing
        assert child.wait(timeout=60) == 0
        with buildlock.hold(build):
            assert is_held(buildlock.lock_path(build))
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=60)


def test_hold_marks_its_children_and_restores_the_environment(tmp_path, monkeypatch):
    """The holder's children (ninja and its edges) see their own build's lock in the environment
    and are not refused by it; the mark goes when the lock does."""
    monkeypatch.delenv(buildlock.ENV, raising=False)
    build = tmp_path / "build"
    with buildlock.hold(build):
        assert os.environ[buildlock.ENV] == str(buildlock.lock_path(build).resolve())
        buildlock.refuse_if_held(build)  # our own build: allowed
        with buildlock.hold(build):  # a nested build step of the same build: allowed
            pass
        assert os.environ[buildlock.ENV] == str(buildlock.lock_path(build).resolve())
    assert buildlock.ENV not in os.environ
    assert not is_held(buildlock.lock_path(build))


def test_refuse_if_held_passes_when_nobody_holds_it(tmp_path):
    buildlock.refuse_if_held(tmp_path / "build")
    assert not (tmp_path / "build").exists()  # a probe never creates the lock


def test_build_lock_verb_runs_the_command_under_the_lock(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv(buildlock.ENV, raising=False)
    probe = ("import os, sys; from reverseapoc.locks import is_held; "
             "sys.exit(0 if os.environ.get('REVERSEAPOC_BUILD_LOCK') and "
             "is_held(__import__('pathlib').Path('build', 'build.lock')) else 7)")  # fmt: skip
    assert cli_main(["build-lock", sys.executable, "-c", probe]) == 0
    assert cli_main(["build-lock", sys.executable, "-c", "raise SystemExit(3)"]) == 3
    assert not is_held(Path("build", "build.lock"))


def test_build_lock_verb_is_refused_while_another_build_runs(holder, monkeypatch, capsys):
    build, pid = holder
    monkeypatch.chdir(build.parent)
    monkeypatch.delenv(buildlock.ENV, raising=False)
    assert cli_main(["build-lock", sys.executable, "-c", "raise SystemExit(0)"]) == 1
    assert f"pid {pid}" in capsys.readouterr().err


# ---- the build verbs: ninja's cc, rebuild and land edges, check and gate ----------------------


def test_cc_edge_is_refused_while_another_build_runs(holder, monkeypatch, capsys):
    """A plain `ninja objects` (or objdiff's per-object ninja) while `ninja verify` runs."""
    build, pid = holder
    monkeypatch.chdir(build.parent)
    monkeypatch.delenv(buildlock.ENV, raising=False)
    (build.parent / "a.c").write_text("int a;\n", encoding="ascii")
    assert cli_main(["cc", "a.c", "-o", "build/x/obj/a.obj"]) == 1
    assert f"pid {pid}" in capsys.readouterr().err
    assert not (build / "x").exists()


def test_rebuild_and_land_edges_are_refused_while_another_build_runs(holder, monkeypatch, capsys):
    build, pid = holder
    monkeypatch.delenv(buildlock.ENV, raising=False)
    assert cli_main(["rebuild", "--orig", str(build.parent / "orig"), "--out", str(build)]) == 1
    assert f"pid {pid}" in capsys.readouterr().err
    assert cli_main(["land", "--build", str(build)]) == 1
    assert f"pid {pid}" in capsys.readouterr().err


def test_committed_tree_check_and_gate_are_refused_while_another_build_runs(holder, monkeypatch,
                                                                          capsys):  # fmt: skip
    build, pid = holder
    monkeypatch.delenv(buildlock.ENV, raising=False)
    assert cli_main(["check", "ufo2p/u_00010000", "--build", str(build)]) == 2
    assert f"pid {pid}" in capsys.readouterr().err
    assert cli_main(["gate", "--all", "--build", str(build)]) == 2
    assert f"pid {pid}" in capsys.readouterr().err
    assert cli_main(["gate", "ufo2p/u_00010000", "--build", str(build)]) == 2
    assert f"pid {pid}" in capsys.readouterr().err


def test_custom_check_and_partial_gate_do_not_take_the_lock(holder, monkeypatch, capsys):
    """check --cflags OTHER and gate --partial compile into build/check-custom, which no other
    build writes: they never wait for, or refuse, a running build."""
    build, _ = holder
    monkeypatch.delenv(buildlock.ENV, raising=False)
    other = build.parent / "other.txt"
    other.write_text("*  wcc386@10.6  -4r\n", encoding="ascii")
    cli_main(["check", "ufo2p/u_00010000", "--build", str(build), "--cflags", str(other)])
    assert "build.lock" not in capsys.readouterr().err
    saved = build.parent / "saved" / "u_00010000.c"
    saved.parent.mkdir()
    saved.write_text("int a;\n", encoding="ascii")
    cli_main(["gate", "ufo2p/u_00010000", "--partial", "--src", str(saved), "--build", str(build)])
    assert "build.lock" not in capsys.readouterr().err


# ---- configure.py: `ninja verify` takes the lock before any cc edge runs ----------------------


def test_verify_runs_its_steps_in_a_nested_ninja_under_the_lock():
    text = configure.render([], units=())
    lines = text.splitlines()
    assert "build verify: phony $builddir/always/verify-locked" in lines
    assert "build $builddir/always/verify-locked: build_lock" in lines
    assert "build verify-steps: phony $builddir/always/verify $builddir/always/land" in lines
    block = text.split("rule build_lock\n", 1)[1].split("\n\n", 1)[0]
    assert "command = uv run reverseapoc build-lock ninja verify-steps" in block
    assert "pool = console" in block
    # verify depends on nothing but the locked edge, so no cc edge starts before the lock is held
    assert [line for line in lines if line.startswith("build verify:")] == [
        "build verify: phony $builddir/always/verify-locked"
    ]


# ---- the real-file tests' fixture ---------------------------------------------------------------


def test_real_file_fixture_holds_the_checkout_build_lock(build_lock):
    """conftest's `build_lock` (used by the real-file tests that build) holds the checkout's
    build/build.lock for the test and marks it as this build's own."""
    path = buildlock.lock_path(REPO_ROOT / "build")
    assert build_lock == path.resolve()
    assert os.environ[buildlock.ENV] == str(path.resolve())
    assert is_held(path)  # a second handle, even in this process, sees it held
