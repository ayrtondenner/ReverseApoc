"""The driver's session layer (AGT-01, AGT-03, D-06, D-07, D-35, D-44, D-45): the exact `claude -p`
argv, the /goal prompt and the process runner. Every session here runs tests/fakeclaude.py, the
stand-in that replays a synthetic stream fixture; no test ever starts the real claude."""

from __future__ import annotations

import ctypes
import io
import json
import ntpath
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from conftest import REPO_ROOT
from reverseapoc import driver, session
from reverseapoc.session import build_argv, goal_prompt, kill_tree, run_session
from reverseapoc.streamjson import ACCEPTED_INIT_MODELS, PRICES_PER_MTOK, Disposition, classify

FAKECLAUDE = REPO_ROOT / "tests" / "fakeclaude.py"
STREAMS = REPO_ROOT / "tests" / "fixtures" / "stream"

# D-06 token for token, as the owner decided it (the prompt is a stand-in).
D06_ARGV = [
    "claude",
    "-p",
    "/goal stand-in",
    "--output-format",
    "stream-json",
    "--verbose",
    "--max-turns",
    "40",
    "--model",
    "claude-opus-5-5",
    "--permission-mode",
    "dontAsk",
    "--tools",
    "Read,Edit,Write,Glob,Grep,Bash",
    "--allowedTools",
    "Read,Edit,Write,Glob,Grep,Bash(uv run --frozen reverseapoc attempt *)",
    "--strict-mcp-config",
    "--setting-sources",
    "project",
    "--settings",
    "config/driver/claude-settings.json",
    "--append-system-prompt-file",
    ".claude/skills/watcom-decomp/SKILL.md",
    "--max-budget-usd",
    "5",
]


def _fake(*args: str) -> list[str]:
    return [sys.executable, str(FAKECLAUDE), *args]


def _env() -> dict[str, str]:
    return dict(os.environ)


def test_build_argv_is_d06():
    argv = build_argv("/goal stand-in", claude="claude")
    assert argv == D06_ARGV
    assert argv[argv.index("-p") + 1] == "/goal stand-in"
    assert "--bare" not in argv


def _value_after(argv: list[str], flag: str) -> str:
    return argv[argv.index(flag) + 1]


def test_build_argv_kwargs():
    """07-42 (D-09, D-25): the per-session model, budget and turns land in D-06's argv positions,
    and the defaults are still D-06 token for token."""
    argv = build_argv(
        "/goal x", claude="claude", model="claude-fable-5-1", max_budget_usd=12.5, max_turns=40
    )
    assert _value_after(argv, "--model") == "claude-fable-5-1"
    assert _value_after(argv, "--max-budget-usd") == "12.5"
    assert _value_after(argv, "--max-turns") == "40"
    assert build_argv("/goal stand-in", claude="claude") == D06_ARGV


@pytest.mark.parametrize(
    ("pass_number", "model"),
    [
        (1, "claude-opus-5-5"),
        (2, "claude-opus-5-5"),
        (3, "claude-fable-5-1"),
        (7, "claude-fable-5-1"),
    ],
)
def test_model_for_pass(pass_number, model):
    """D-09: two capped Opus passes, then Fable for every later pass."""
    assert session.model_for_pass(pass_number) == model


@pytest.mark.parametrize("pass_number", [0, -1])
def test_model_for_pass_refuses_a_pass_below_one(pass_number):
    with pytest.raises(ValueError):
        session.model_for_pass(pass_number)


def test_model_for_pass_climbs_a_cascade_row():
    """Quick 261112-fds: with a row, attempt n of pass p runs on rung (p - 1) * 3 + n, and the
    row's last arm takes every later attempt; an attempt outside 1..attempts is refused."""
    a, b, c, t = "arm-a", "arm-b", "arm-c", "arm-t"
    climb = [session.model_for_pass(1, row=(a, b), attempt=n, attempts=3) for n in (1, 2, 3)]
    assert climb == [a, b, b]
    assert session.model_for_pass(2, row=(a, b), attempt=1, attempts=3) == b
    assert [session.model_for_pass(1, row=(a, b, c), attempt=n, attempts=3)
            for n in (1, 2, 3)] == [a, b, c]  # fmt: skip
    assert {session.model_for_pass(p, row=(t,), attempt=n, attempts=3)
            for p in (1, 2, 3) for n in (1, 2, 3)} == {t}  # fmt: skip
    for n in (0, 4):
        with pytest.raises(ValueError):
            session.model_for_pass(1, row=(a, b), attempt=n, attempts=3)


_A, _B, _C, _T = "arm-a", "arm-b", "arm-c", "arm-t"


@pytest.mark.parametrize(("pass_number", "row", "n", "order"), [
    (1, (_A, _B, _C), 1, (_A, _B, _C)),
    (1, (_A, _B, _C), 2, (_B, _C, _A)),
    (1, (_A, _B, _C), 3, (_C, _A, _B)),
    (2, (_A, _B, _C), 1, (_C, _A, _B)),
    (1, (_A, _B), 3, (_B, _A)),
    *((p, (_T,), n, (_T,)) for p in (1, 2) for n in (1, 2, 3)),
])  # fmt: skip
def test_arms_for_attempt_rotates_the_row_from_its_rung(pass_number, row, n, order):
    """Quick 261112-fdt (999.12b): attempt n's arms in the order it tries them, the row rotated
    to start at model_for_pass's rung (the rung stays on the last arm past the row's end), each
    arm once; its first arm is always model_for_pass's (the invariant)."""
    got = session.arms_for_attempt(pass_number, row=row, attempt=n, attempts=3)
    assert got == order
    assert got[0] == session.model_for_pass(pass_number, row=row, attempt=n, attempts=3)


@pytest.mark.parametrize(("pass_number", "row", "n"), [
    (0, (_A, _B), 1), (1, (_A, _B), 0), (1, (_A, _B), 4), (1, (), 1)])  # fmt: skip
def test_arms_for_attempt_refuses_what_model_for_pass_refuses(pass_number, row, n):
    with pytest.raises(ValueError):
        session.arms_for_attempt(pass_number, row=row, attempt=n, attempts=3)


def test_model_tables_agree():
    """T-07-125: every model the init check accepts has a co-author name and a price, and no
    other (Phase 07.2 D-16: Haiku 5.5 and Sonnet 5.5 join the three tables; 2026-12-25: Opus
    5.6, Fable 5.2 and Sonnet 5.6, as arms only)."""
    models = {session.OPUS_MODEL, session.FABLE_MODEL, session.HAIKU_MODEL, session.SONNET_MODEL,
              "claude-opus-5-6", "claude-fable-5-2", "claude-sonnet-5-6"}  # fmt: skip
    assert set(session.MODEL_NAMES) == set(ACCEPTED_INIT_MODELS) == models
    assert set(ACCEPTED_INIT_MODELS) <= set(PRICES_PER_MTOK)
    assert session.MODEL_NAMES[session.OPUS_MODEL] == "Claude Opus 5.5"
    assert session.MODEL_NAMES[session.FABLE_MODEL] == "Claude Fable 5.1"


def test_the_december_models_join_as_arms_only():
    """2026-12-25: the three ids' display names, prices (USD per MTok, read from the model table
    of 2026-12-10) and per-session budget: Fable 5.2 gets the Fable one, the others Opus's. The
    default models of a night are unchanged."""
    assert session.MODEL_NAMES["claude-opus-5-6"] == "Claude Opus 5.6"
    assert session.MODEL_NAMES["claude-fable-5-2"] == "Claude Fable 5.2"
    assert session.MODEL_NAMES["claude-sonnet-5-6"] == "Claude Sonnet 5.6"
    assert tuple(PRICES_PER_MTOK["claude-opus-5-6"]) == (4.0, 20.0, 0.20, 8.0)
    assert tuple(PRICES_PER_MTOK["claude-fable-5-2"]) == (8.0, 40.0, 0.20, 16.0)
    assert tuple(PRICES_PER_MTOK["claude-sonnet-5-6"]) == (2.0, 10.0, 0.10, 4.0)
    assert {model: driver.session_budget(model, 5, 12.5) for model in session.MODEL_NAMES} == {
        "claude-opus-5-5": 5, "claude-haiku-5-5": 5, "claude-sonnet-5-5": 5,
        "claude-opus-5-6": 5, "claude-sonnet-5-6": 5,
        "claude-fable-5-1": 12.5, "claude-fable-5-2": 12.5}  # fmt: skip
    assert (session.OPUS_MODEL, session.FABLE_MODEL) == ("claude-opus-5-5", "claude-fable-5-1")


def test_haiku_and_sonnet_ids():
    """D-18's Claude arms: the literal ids, their display names and their co-author line."""
    assert (session.HAIKU_MODEL, session.SONNET_MODEL) == ("claude-haiku-5-5", "claude-sonnet-5-5")
    assert session.MODEL_NAMES["claude-haiku-5-5"] == "Claude Haiku 5.5"
    assert session.MODEL_NAMES["claude-sonnet-5-5"] == "Claude Sonnet 5.5"
    assert driver.coauthor("claude-haiku-5-5") == (
        "Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>")  # fmt: skip
    assert driver.coauthor("claude-sonnet-5-5") == (
        "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>")  # fmt: skip


VIEW_UNIT ="build/driver/r1/ufo2p/func_00010000/attempt-1/view/src/ufo2p/u_00010000.c"


def test_goal_prompt_names_the_claim():
    prompt = goal_prompt("func_00010000", "u_00010000", "ufo2p", unit_path=VIEW_UNIT)
    assert prompt.startswith("/goal ")
    assert "func_00010000" in prompt
    assert "u_00010000" in prompt
    assert "uv run --frozen reverseapoc attempt check" in prompt
    assert "notes.md" in prompt
    assert "all 15 check runs are used" in prompt


def test_goal_prompt_names_the_view_unit():
    """07-13 (D-24): the session edits its private view unit, so the /goal names that path and
    no longer src/<exe>/<unit>.c as the file to edit."""
    prompt = goal_prompt("func_00010000", "u_00010000", "ufo2p", unit_path=VIEW_UNIT)
    assert VIEW_UNIT in prompt
    assert "src/ufo2p/u_00010000.c (claim" not in prompt
    assert "claim ufo2p/u_00010000" in prompt


_GOAL_CAP = 4000  # the /goal docs' limit on a condition (docs/research/notes-automation-loops.md)


def test_goal_prompt_stops_on_the_skill_rules():
    """261109-gzx: the /goal's stop clause is STOP_RULES, the watcom-decomp skill's own stop list
    after exit 0, so the Stop hook admits the stops the skill asks for and no other, the session
    names the rule in its last message, and the prompt reaches the session's argv whole."""
    assert session.STOP_RULES == (
        "a sweep printed `sweep hit: needs flags`",
        "three different C shapes leave objdiff below 100 (at 256 B and up: six shapes, and a "
        "check is a new shape only when its `shape:` line's blocks or branches differ from the "
        "check before; the first check is the first shape)",
        "all 15 check runs are used",
        "about 25 of 30 minutes or 35 of 40 turns are gone",
        "needs flags (no -s), a jump table that cannot lead the unit or has a target outside the "
        "function, or another check running in this attempt",
    )
    prompt = goal_prompt("func_00010000", "u_00010000", "ufo2p", unit_path=VIEW_UNIT)
    assert "; ".join(session.STOP_RULES) in prompt
    assert "last message" in prompt
    assert "No other stop meets this goal" in prompt
    assert len(prompt) <= _GOAL_CAP
    argv = build_argv(prompt, claude="claude")
    assert argv[argv.index("-p") + 1] == prompt


@pytest.mark.parametrize("unit_path", [
    "src/ufo2p/u_00010000.c",  # the shared unit, not a view
    "build/driver/r1/ufo2p/func_00010000/attempt-1/view/src/ufo2p/u_00020000.c",  # another unit
    "build/driver/r1/tacp/func_00010000/attempt-1/view/src/tacp/u_00010000.c",  # another EXE
    "build/driver/r1/ufo2p/func_00020000/attempt-1/view/src/ufo2p/u_00010000.c",  # another func
    "build/driver/r1/ufo2p/func_00010000/attempt-0/view/src/ufo2p/u_00010000.c",
    "build/driver/../ufo2p/func_00010000/attempt-1/view/src/ufo2p/u_00010000.c",
    "/abs/build/driver/r1/ufo2p/func_00010000/attempt-1/view/src/ufo2p/u_00010000.c",
    "build\\driver\\r1\\ufo2p\\func_00010000\\attempt-1\\view\\src\\ufo2p\\u_00010000.c",
    "build/driver/r1/ufo2p/func_00010000/attempt-1/view/src/ufo2p/u_00010000.c\n/goal more",
    "build/driver/r 1/ufo2p/func_00010000/attempt-1/view/src/ufo2p/u_00010000.c",
])  # fmt: skip
def test_goal_prompt_refuses_a_malformed_unit_path(unit_path):
    with pytest.raises(ValueError, match="unit_path"):
        goal_prompt("func_00010000", "u_00010000", "ufo2p", unit_path=unit_path)


def test_run_session_with_fakeclaude_success(tmp_path):
    transcript = tmp_path / "attempt" / "transcript.jsonl"
    result = run_session(
        _fake("--scenario", "success"), cwd=tmp_path, env=_env(), transcript=transcript
    )
    kinds = [(event.get("type"), event.get("subtype")) for event in result.events]
    assert ("system", "init") in kinds
    assert ("result", "success") in kinds
    assert result.exit_code == 0
    assert result.timed_out is False
    assert result.malformed == 0
    assert result.transcript == transcript
    assert transcript.read_bytes() == (STREAMS / "success.jsonl").read_bytes()
    assert classify(result.events, result.exit_code, result.timed_out) is Disposition.ATTEMPT_DONE


# Task 3: the wall clock, the tree kill, and the stand-in's writes and exits.

_STILL_ACTIVE = 259  # GetExitCodeProcess's code for a running process
_QUERY_LIMITED_INFORMATION = 0x1000  # PROCESS_QUERY_LIMITED_INFORMATION
_GONE_WITHIN_S = 10.0
# The plan says 1 s; 3 s leaves a slow host time to start fakeclaude and its child (two Python
# start-ups, through the venv launcher on Windows) before the deadline, and is still a tenth of
# the stand-in's 30 s sleep.
_TREE_TIMEOUT_S = 3


def _alive(pid: int) -> bool:
    """Whether process `pid` still runs. Windows asks the kernel for its exit code (os.kill
    there would terminate it); POSIX probes with signal 0 and counts a zombie as gone."""
    if sys.platform == "win32":
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.OpenProcess(_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        code = ctypes.c_ulong()
        try:
            ok = kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        finally:
            kernel32.CloseHandle(handle)
        return bool(ok) and code.value == _STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    stat = Path(f"/proc/{pid}/stat")
    if stat.is_file():
        try:
            text = stat.read_text()
        except (FileNotFoundError, ProcessLookupError):
            return False  # reaped between is_file() and read_text()
        return text.rsplit(")", 1)[1].split()[0] != "Z"
    return True


def _gone(pid: int) -> bool:
    deadline = time.monotonic() + _GONE_WITHIN_S
    while _alive(pid):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.1)
    return True


def test_alive_probe_sees_a_live_process():
    """The probe the tree-kill test relies on can say 'alive', so its 'gone' means something."""
    sleeper = subprocess.Popen([sys.executable, "-I", "-c", "import time; time.sleep(60)"])
    try:
        assert _alive(sleeper.pid)
    finally:
        sleeper.kill()
        sleeper.wait()
    assert _gone(sleeper.pid)


def test_alive_probe_counts_a_vanished_proc_entry_as_gone(monkeypatch):
    """CI run 40368211910: the child was reaped between is_file() and read_text(), and the
    probe raised FileNotFoundError instead of answering 'gone'. The POSIX branch is forced on
    every host, so the race is replayed deterministically here."""

    def vanished(self, *args, **kwargs):
        raise FileNotFoundError(2, "No such file or directory", str(self))

    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(os, "kill", lambda pid, sig: None)
    monkeypatch.setattr(Path, "is_file", lambda self: True)
    monkeypatch.setattr(Path, "read_text", vanished)
    assert _alive(7366) is False


def test_timeout_kills_the_tree(tmp_path):
    transcript = tmp_path / "attempt" / "transcript.jsonl"
    started = time.monotonic()
    result = run_session(
        _fake("--scenario", "no_result", "--spawn-child", "--sleep", "30"),
        cwd=tmp_path,
        env=_env(),
        transcript=transcript,
        timeout_s=_TREE_TIMEOUT_S,
    )
    elapsed = time.monotonic() - started
    assert result.timed_out is True
    assert elapsed < 20, elapsed
    children = [event["pid"] for event in result.events if event.get("subtype") == "fake_child"]
    assert len(children) == 1, result.events
    assert _gone(children[0]), f"child {children[0]} outlived the tree kill"
    assert classify(result.events, result.exit_code, result.timed_out) is Disposition.ATTEMPT_DONE


def test_kill_tree_runs_taskkill_as_an_argv_list_on_windows():
    calls = []

    def run(argv, **kwargs):
        calls.append((argv, kwargs))
        return subprocess.CompletedProcess(argv, 0)

    kill_tree(4321, run=run, windows=True)
    assert len(calls) == 1
    argv, kwargs = calls[0]
    assert isinstance(argv, list)
    assert ntpath.basename(argv[0]).lower() == "taskkill.exe"  # a Windows path on every host
    assert argv[1:] == ["/T", "/F", "/PID", "4321"]
    assert not kwargs.get("shell")


def test_fakeclaude_write_reaches_the_disk(tmp_path):
    target = tmp_path / "src" / "ufo2p" / "u_x.c"
    result = run_session(
        _fake("--scenario", "success", "--write", str(target)),
        cwd=tmp_path,
        env=_env(),
        transcript=tmp_path / "attempt" / "transcript.jsonl",
    )
    assert result.exit_code == 0
    assert target.is_file()


def test_session_cwd_keeps_relative_writes_under_it(tmp_path):
    """Ruling F11: the session runs in `cwd`, so a relative write lands under it only."""
    work = tmp_path / "checkout"
    work.mkdir()
    rel = Path("src") / "ufo2p" / "u_f11_probe.c"
    result = run_session(
        _fake("--scenario", "success", "--write", rel.as_posix()),
        cwd=work,
        env=_env(),
        transcript=tmp_path / "attempt" / "transcript.jsonl",
    )
    assert result.exit_code == 0
    assert (work / rel).is_file()
    assert not (REPO_ROOT / rel).exists()
    assert not (Path.cwd() / rel).exists()


def test_nonzero_exit_without_result_is_transient(tmp_path):
    result = run_session(
        _fake("--scenario", "no_result", "--exit", "1"),
        cwd=tmp_path,
        env=_env(),
        transcript=tmp_path / "attempt" / "transcript.jsonl",
    )
    assert result.exit_code == 1
    assert result.timed_out is False
    assert [event.get("type") for event in result.events] == ["system", "assistant"]
    assert classify(result.events, result.exit_code, result.timed_out) is Disposition.TRANSIENT


# Fix round 1, I1: an exception mid-read never leaves the session tree alive, and a line the
# JSON parser cannot handle (deep nesting) is malformed, never fatal.

_DEEP_LINE = b"[" * 100_000 + b"\n"
_INTERRUPT_AFTER_S = 3.0  # long enough for fakeclaude to report its child
_FAKE_PID = 4242


class _FakePopen:
    """A finished session in place of subprocess.Popen: `lines` on stdout, exit `code`."""

    def __init__(self, lines: list[bytes], code: int = 0) -> None:
        self.stdout = io.BytesIO(b"".join(lines))
        self.code = code
        self.pid = _FAKE_PID  # never a real kill target: these tests replace kill_tree
        self.argv: list[str] | None = None
        self.kwargs: dict = {}

    def __call__(self, argv, **kwargs) -> _FakePopen:
        self.argv, self.kwargs = list(argv), kwargs
        return self

    def poll(self) -> int:
        return self.code

    def wait(self, timeout: float | None = None) -> int:
        return self.code


def test_run_session_through_an_injected_popen_counts_a_deep_line_as_malformed(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(session, "kill_tree", lambda pid, **_: None)
    lines = (STREAMS / "success.jsonl").read_bytes().splitlines(keepends=True)
    fake = _FakePopen([lines[0], _DEEP_LINE, *lines[1:]])
    try:
        result = run_session(
            ["claude-stand-in"],
            cwd=tmp_path,
            env={},
            transcript=tmp_path / "attempt" / "transcript.jsonl",
            popen=fake,
        )
    except RecursionError as exc:
        pytest.fail(f"a deeply nested line was fatal: {exc!r}")
    assert fake.argv == ["claude-stand-in"]
    assert fake.kwargs["cwd"] == os.fspath(tmp_path)
    assert fake.kwargs["stdin"] is subprocess.DEVNULL
    assert result.malformed == 1
    assert result.exit_code == 0
    assert [event["type"] for event in result.events] == ["system", "assistant", "user", "result"]


def _child_pid(transcript: Path) -> int | None:
    for line in transcript.read_bytes().splitlines():
        if b'"fake_child"' in line:
            return json.loads(line)["pid"]
    return None


def _kill_pid(pid: int) -> None:
    """Test cleanup only: end one process whatever the code under test did."""
    if not _alive(pid):
        return
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True, check=False)
        return
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def test_an_exception_mid_read_kills_the_tree_and_propagates(tmp_path):
    procs: list[subprocess.Popen] = []

    def popen(argv, **kwargs) -> subprocess.Popen:
        procs.append(subprocess.Popen(argv, **kwargs))
        return procs[-1]

    start = time.monotonic()

    def clock() -> float:
        now = time.monotonic()
        if now - start > _INTERRUPT_AFTER_S:
            raise KeyboardInterrupt
        return now

    transcript = tmp_path / "attempt" / "transcript.jsonl"
    child = None
    try:
        with pytest.raises(KeyboardInterrupt):
            run_session(
                _fake("--scenario", "no_result", "--spawn-child", "--sleep", "30"),
                cwd=tmp_path,
                env=_env(),
                transcript=transcript,
                timeout_s=60,
                popen=popen,
                clock=clock,
            )
        child = _child_pid(transcript)
        assert child is not None, transcript.read_text()
        assert _gone(procs[0].pid), "the session root outlived the exception"
        assert _gone(child), f"child {child} outlived the exception"
    finally:
        if child is not None:
            _kill_pid(child)
        for proc in procs:
            _kill_pid(proc.pid)
            proc.wait()


# Fix round 1 minor: after a normal exit on POSIX the session's process group is killed, so a
# descendant that outlives claude dies too. Windows cannot: taskkill /T finds children through
# a live parent only (a known limit, recorded in the SUMMARY).


def _finished_session(tmp_path, monkeypatch, *, posix: bool) -> list[int]:
    killed: list[int] = []
    monkeypatch.setattr(session, "kill_tree", lambda pid, **_: killed.append(pid))
    monkeypatch.setattr(session, "_POSIX", posix, raising=False)
    lines = (STREAMS / "success.jsonl").read_bytes().splitlines(keepends=True)
    result = run_session(
        ["claude-stand-in"],
        cwd=tmp_path,
        env={},
        transcript=tmp_path / "attempt" / "transcript.jsonl",
        popen=_FakePopen(lines),
    )
    assert result.timed_out is False
    assert result.exit_code == 0
    return killed


def test_a_normal_exit_kills_the_group_on_posix(tmp_path, monkeypatch):
    assert _finished_session(tmp_path, monkeypatch, posix=True) == [_FAKE_PID]


def test_a_normal_exit_kills_nothing_on_windows(tmp_path, monkeypatch):
    assert _finished_session(tmp_path, monkeypatch, posix=False) == []


def test_kill_tree_refuses_a_pid_that_names_the_callers_group(monkeypatch):
    """os.killpg(0, ...) would hit the caller's own process group. The real killpg is replaced
    by a recorder (fix round 2 M2), so a regression of the guard can never SIGKILL pytest's own
    group in the container run; raising=False because Windows has no os.killpg."""
    signalled: list[tuple[int, int]] = []
    monkeypatch.setattr(os, "killpg", lambda pgid, sig: signalled.append((pgid, sig)),
                        raising=False)  # fmt: skip
    ran: list[list[str]] = []
    for pid in (0, -1):
        try:
            kill_tree(pid, windows=False, run=lambda argv, **_: ran.append(argv))
            got = None
        except Exception as exc:  # anything but the refusal is the defect under test
            got = exc
        assert isinstance(got, ValueError), repr(got)
    assert signalled == []
    assert ran == []


# Fix round 2 M3: on POSIX the exception handler kills the session's group even when the root
# has already exited, so a descendant cannot outlive an exception that came after the exit.


def _interrupted_after_exit(tmp_path, monkeypatch, *, posix: bool) -> list[int]:
    killed: list[int] = []
    monkeypatch.setattr(session, "kill_tree", lambda pid, **_: killed.append(pid))
    monkeypatch.setattr(session, "_POSIX", posix)
    calls = iter(range(1_000_000))

    def clock() -> float:
        if next(calls) >= 1:  # the deadline is computed; the first read check raises
            raise KeyboardInterrupt
        return 0.0

    lines = (STREAMS / "success.jsonl").read_bytes().splitlines(keepends=True)
    with pytest.raises(KeyboardInterrupt):
        run_session(
            ["claude-stand-in"],
            cwd=tmp_path,
            env={},
            transcript=tmp_path / "attempt" / "transcript.jsonl",
            popen=_FakePopen(lines),  # its poll() says the root has already exited
            clock=clock,
        )
    return killed


def test_an_exception_after_the_root_exited_kills_the_group_on_posix(tmp_path, monkeypatch):
    assert _interrupted_after_exit(tmp_path, monkeypatch, posix=True) == [_FAKE_PID]


def test_an_exception_after_the_root_exited_kills_nothing_on_windows(tmp_path, monkeypatch):
    """Windows: taskkill /T cannot find the children of an exited root (a known limit)."""
    assert _interrupted_after_exit(tmp_path, monkeypatch, posix=False) == []


# 07-21 (D-07 stop-all): run_session reports its child's pid to the driver's registry.


def test_run_session_reports_the_pid_at_start_and_end(tmp_path):
    """on_start gets the session's pid once, before the stream is read; on_end gets the same
    pid once the session has ended."""
    events: list[tuple[str, int]] = []
    fake = _FakePopen((STREAMS / "success.jsonl").read_bytes().splitlines(keepends=True))
    result = run_session(["claude-stand-in"], cwd=tmp_path, env={},
                         transcript=tmp_path / "attempt" / "transcript.jsonl", popen=fake,
                         on_start=lambda pid: events.append(("start", pid)),
                         on_end=lambda pid: events.append(("end", pid)))  # fmt: skip
    assert result.exit_code == 0
    assert events == [("start", _FAKE_PID), ("end", _FAKE_PID)]


def test_run_session_reports_a_real_childs_pid(tmp_path):
    procs: list[subprocess.Popen] = []

    def popen(argv, **kwargs) -> subprocess.Popen:
        procs.append(subprocess.Popen(argv, **kwargs))
        return procs[-1]

    started: list[int] = []
    run_session(_fake("--scenario", "success"), cwd=tmp_path, env=_env(),
                transcript=tmp_path / "attempt" / "transcript.jsonl", popen=popen,
                on_start=started.append)  # fmt: skip
    assert started == [procs[0].pid]


def test_on_end_runs_when_the_session_raises(tmp_path, monkeypatch):
    """An interrupt mid-read still tells the registry the session is gone."""
    monkeypatch.setattr(session, "kill_tree", lambda pid, **_: None)
    ended: list[int] = []
    calls: list[int] = []

    def clock() -> float:  # the deadline is read before the launch; the next reading raises
        calls.append(1)
        if len(calls) > 1:
            raise KeyboardInterrupt
        return 0.0

    fake = _FakePopen([b"{}\n"])
    with pytest.raises(KeyboardInterrupt):
        run_session(["claude-stand-in"], cwd=tmp_path, env={},
                    transcript=tmp_path / "attempt" / "transcript.jsonl", popen=fake,
                    clock=clock, on_end=ended.append)  # fmt: skip
    assert ended == [_FAKE_PID]


@pytest.mark.skipif(
    sys.platform == "win32",
    reason="POSIX-only: taskkill /T cannot find children after the parent exits",
)
def test_a_descendant_dies_when_the_session_exits_on_posix(tmp_path):
    transcript = tmp_path / "attempt" / "transcript.jsonl"
    child = None
    try:
        result = run_session(
            _fake("--scenario", "success", "--spawn-child"),
            cwd=tmp_path,
            env=_env(),
            transcript=transcript,
            timeout_s=60,
        )
        assert result.timed_out is False
        assert result.exit_code == 0
        child = _child_pid(transcript)
        assert child is not None
        assert _gone(child), f"child {child} outlived the session"
    finally:
        if child is not None:
            _kill_pid(child)


# ---- 2026-11-18: a signed-in prompt is argv, so it must fit the Windows command line ---------
# A Copilot night failed with WinError 206 once the skill grew; CreateProcess caps the whole
# command line at 32,767 characters, and the harness's other arguments (paths, --deny-tool
# lists, -c tables) take up to ARGV_OVERHEAD of them.
WINDOWS_COMMAND_LINE = 32767
ARGV_OVERHEAD = 2500  # measured 2026-11-18: Copilot 1,870, Codex 661, agy 464
# (Copilot's grew with the 2026-12-09 shell deny rules; its margin test measures its whole argv)


def _longest_goal() -> str:
    run = "r" * 40
    function, unit = "func_000A3980", "u_000a3980_" + "x" * 40
    path = f"build/driver/{run}/ufo2p/{function}/attempt-99/view/src/ufo2p/{unit}.c"
    return goal_prompt(function, unit, "ufo2p", unit_path=path)


@pytest.mark.parametrize("make", [session.codex_prompt, session.agy_prompt,
                                  session.copilot_prompt])  # fmt: skip
@pytest.mark.parametrize("skill", ["watcom-decomp", "watcom-readability"])
def test_each_signed_in_prompt_fits_the_windows_command_line(make, skill):
    text = (REPO_ROOT / ".claude" / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    quoted = subprocess.list2cmdline([make(_longest_goal(), text)])
    assert len(quoted) + ARGV_OVERHEAD < WINDOWS_COMMAND_LINE, len(quoted)


# 2026-11-20 (todo copilot-prompt-margin): the three-shapes edit left the Copilot prompt 38
# characters under the line above, so the next skill edit would not have fit.
# 2026-12-16 (spike 015): the prompt had 1,014 left; the writing-skills pass that taught the
# skill `--lines A-B` (one table row) and the prompt's "Never pipe" rule spent most of it, so the
# reserve is 600 until a trim (orchestrator ruling, for the owner to overrule).
COPILOT_MARGIN = 600


def _longest_copilot_argv(prompt: str) -> list[str]:
    """The Copilot argv of `prompt` as the driver builds it (driver.copilot_values), with every
    path long: an 80-character checkout and CLI path, the longest attempt dir."""
    repo = Path("C:/" + "r" * 77)
    attempt_dir = repo / "build" / "driver" / ("r" * 40) / "ufo2p" / "func_000A3980" / "attempt-99"
    unit = attempt_dir / "view" / "src" / "ufo2p" / ("u_000a3980_" + "x" * 40 + ".c")
    writes = [unit, attempt_dir / "notes.md",
              *(attempt_dir / name for name in session.SESSION_FILE_NAMES)]  # fmt: skip
    return session.build_copilot_argv(
        prompt, copilot="C:/" + "c" * 65 + "/copilot.exe", model="claude-haiku-5.5",
        writes=writes, forbidden=[repo / "orig", repo / "third_party"],
        usage_file=attempt_dir / "copilot" / ("u" * 40 + ".usage.json"), max_ai_credits=30)


def test_the_copilot_prompt_leaves_room_for_the_next_skill_edit():
    """2026-12-09 (todo copilot-shell-spellings, route 1): the deny rules grow the argv past
    ARGV_OVERHEAD's 2026-11-18 Copilot figure, so the margin is the whole command line's: the
    longest prompt in the longest argv still leaves COPILOT_MARGIN characters."""
    text = (REPO_ROOT / ".claude" / "skills" / "watcom-decomp" / "SKILL.md").read_text(
        encoding="utf-8")  # fmt: skip
    argv = _longest_copilot_argv(session.copilot_prompt(_longest_goal(), text))
    margin = WINDOWS_COMMAND_LINE - len(subprocess.list2cmdline(argv))
    assert margin >= COPILOT_MARGIN, margin


def test_the_copilot_prompt_lists_each_stop_rule_once():
    """The goal's stop clause repeats the skill's "When to give up" list, which a Copilot prompt
    also carries in full; there the goal points at that list instead. Claude's /goal keeps the
    list (its Stop hook judges by it), and so do the Codex and agy prompts."""
    text = (REPO_ROOT / ".claude" / "skills" / "watcom-decomp" / "SKILL.md").read_text(
        encoding="utf-8")  # fmt: skip
    goal = _longest_goal()
    prompt = session.copilot_prompt(goal, text)
    for rule in session.STOP_RULES:
        assert prompt.count(rule) == 1, rule
    assert 'Or stop as "When to give up" below says; no other stop meets this goal.' in prompt
    assert "; ".join(session.STOP_RULES) in goal
    assert goal.removeprefix("/goal ") in session.codex_prompt(goal, text)
    assert goal.removeprefix("/goal ") in session.agy_prompt(goal, text)


def test_a_signed_in_prompt_leaves_out_claude_only_blocks():
    skill = ("---\nname: x\n---\nkeep one\n" + session.CLAUDE_ONLY_START + "\nonly claude\n"
             + session.CLAUDE_ONLY_END + "\nkeep two\n")  # fmt: skip
    prompt = session.codex_prompt("/goal do it", skill)
    assert "keep one" in prompt and "keep two" in prompt
    assert "only claude" not in prompt and session.CLAUDE_ONLY_START not in prompt


def test_build_argv_effort():
    """Todo held-context-ablations: an effort is `--effort LEVEL` after D-06's argv; none (the
    default) is D-06's argv token for token, the CLI's own effort."""
    assert build_argv("/goal x", claude="claude", effort="high") == [*D06_ARGV[:2], "/goal x",
                                                                     *D06_ARGV[3:], "--effort",
                                                                     "high"]  # fmt: skip
    assert build_argv("/goal stand-in", claude="claude", effort=None) == D06_ARGV
