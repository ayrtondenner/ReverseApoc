"""Landing only candidate matches through the full gate under the landing lock (spec
docs/superpowers/specs/2026-11-29-landing-lock-candidates-design.md, "The non-candidate path"
and "Where the decision runs").

An attempt whose own `attempt check` log proves the bytes that would land are not exact (rules
1-3, candidates.proven_non_exact), at an unchanged unit, include/ and config/cflags.txt since its
view head (rule 4) and an unchanged HEAD under the lock, lands with no lint and no gate. Every
other attempt lands as before. The fixtures are test_driver's Night fakes: every name and SHA-1
is made up.
"""

from __future__ import annotations

import subprocess

import pytest

from reverseapoc import driver
from test_driver import FEED_NAME, UNIT_REL, Night, Sess, _one, check_line

# The view unit a session leaves is byte for byte the C of its check 1 (Night._session writes
# each check's source as this text), and that check exited 1: proven not exact.
LANDING = "/* made-up C of check 1 */\n"
STATUS_REL = "config/ufo2p/status.csv"
INPUTS = (UNIT_REL, "include", "config/cflags.txt", "config/watcom.toml",
          "config/ufo2p/functions.csv")  # fmt: skip
FAKE_HEAD = "f" * 40  # made up: a commit that landed after the decision


def _proven(**over) -> Sess:
    return Sess(unit_text=LANDING, checks=(check_line(1, 50.0),), **over)


def _night(tmp_path, *, sessions=None, gate_exits=(1,)) -> Night:
    return Night(tmp_path, sessions=sessions or [_proven()], gate_exits=list(gate_exits))


def _run(night: Night, **deps):
    return night.run(config={"attempts_per_function": 1}, **deps)


def _rule4_call(call: list[str]) -> bool:
    return call[-len(INPUTS):] == list(INPUTS) and "diff" in call


def test_proven_non_match_skips_lint_and_gate(tmp_path):
    night = _night(tmp_path)
    _run(night)
    assert night.lint_calls == [] and night.gate_calls == []
    ((_, src, _, saved),) = night.partial_calls
    assert saved == LANDING  # gate --partial on the best C, check 1
    record = _one(night.kinds("attempt"))
    assert (record["outcome"], record["gated"], record["gate"]) == ("PARTIAL", False, None)
    assert "decide" in record["step_seconds"]
    driver.validate_record(record)
    head = (night.attempt_dir(1) / driver.VIEW_HEAD).read_text(encoding="ascii").strip()
    assert [driver.LITERAL, "diff", "--quiet", head, "HEAD", "--", *INPUTS] in night.git_calls


def test_non_candidate_writes_the_same_partial_as_today(tmp_path, monkeypatch):
    """The rule off (every attempt a candidate: gated True) and on (gated False) give the same
    status.csv, feed and record but for `gated`, `gate` and `step_seconds`."""
    off = _night(tmp_path / "off")
    with monkeypatch.context() as patch:
        patch.setattr(driver, "proven_non_exact", lambda attempt_dir, landing: False)
        _run(off)
    on = _night(tmp_path / "on")
    _run(on)
    assert len(off.gate_calls) == 1 and on.gate_calls == []
    for rel in (STATUS_REL, FEED_NAME):
        assert (off.repo / rel).read_bytes() == (on.repo / rel).read_bytes(), rel
    gated_off, gated_on = _one(off.kinds("attempt")), _one(on.kinds("attempt"))
    assert (gated_off["gated"], gated_on["gated"]) == (True, False)
    drop = ("gated", "gate", "step_seconds")
    assert ({k: v for k, v in gated_off.items() if k not in drop}
            == {k: v for k, v in gated_on.items() if k not in drop})  # fmt: skip


def test_candidate_lands_as_today(tmp_path):
    """An exact check of the landing bytes is a candidate: lint, gate, then the match."""
    exact = Sess(unit_text=LANDING, checks=(check_line(1, 100.0, exit_code=0),))
    night = _night(tmp_path, sessions=[exact], gate_exits=[0])
    report = _run(night)
    assert report.matched == 1, report.detail
    assert len(night.lint_calls) == 1 and len(night.gate_calls) == 1
    record = _one(night.kinds("attempt"))
    assert (record["outcome"], record["gated"]) == ("MATCHED", True)
    driver.validate_record(record)


def _gated(night: Night) -> None:
    assert len(night.lint_calls) == 1 and len(night.gate_calls) == 1
    record = _one(night.kinds("attempt"))
    assert (record["outcome"], record["gated"]) == ("PARTIAL", True)


def test_exit_one_from_a_failed_splice_is_a_candidate(tmp_path):
    """The claimed function passed (100%, relocations and bytes ok) and the check exited 1 on a
    splice: no proof, so the gate runs."""
    splice = {**check_line(1, 100.0), "splice_ok": False}
    night = _night(tmp_path, sessions=[Sess(unit_text=LANDING, checks=(splice,))])
    _run(night)
    _gated(night)


def test_head_moved_under_the_lock_is_a_candidate(tmp_path, monkeypatch):
    """The decision skips the gate, but the first `rev-parse HEAD` after it (the re-check
    under the lock) names another commit: the gate runs."""
    night = _night(tmp_path)
    decided: list[str | None] = []
    real = driver._Night._non_candidate

    def non_candidate(self, session):
        decided.append(real(self, session))
        return decided[-1]

    def git(args, input=None):
        args = list(args)
        if len(decided) == 1 and "rev-parse" in args and "HEAD^{commit}" in args:
            decided.append(FAKE_HEAD)
            night.git_calls.append(args)
            return subprocess.CompletedProcess(args, 0, f"{FAKE_HEAD}\n".encode(), b"")
        return night._recorded_git(args, input=input)

    monkeypatch.setattr(driver._Night, "_non_candidate", non_candidate)
    _run(night, git=git)
    assert decided == [night.base, FAKE_HEAD]  # decided as a skip, then HEAD moved
    _gated(night)


@pytest.mark.parametrize("changed", INPUTS[2:])
def test_flags_or_table_change_since_view_head_is_a_candidate(tmp_path, changed):
    """config/cflags.txt, config/watcom.toml or the claim's functions.csv changed since the
    view head (git diff exits 1 on that path): the gate runs."""
    night = _night(tmp_path)

    def git(args, input=None):
        if _rule4_call(list(args)) and changed in args:
            night.git_calls.append(list(args))
            return subprocess.CompletedProcess(list(args), 1, b"", b"")
        return night._recorded_git(args, input=input)

    _run(night, git=git)
    _gated(night)


def test_view_head_absent_from_the_checkout_is_a_candidate(tmp_path):
    """git diff exits 128 when the view head is not a commit of this checkout: no evidence."""
    night = _night(tmp_path)

    def git(args, input=None):
        if _rule4_call(list(args)):
            night.git_calls.append(list(args))
            return subprocess.CompletedProcess(list(args), 128, b"", b"fatal: bad object\n")
        return night._recorded_git(args, input=input)

    _run(night, git=git)
    _gated(night)


def test_a_decision_error_of_any_kind_is_a_candidate(tmp_path, monkeypatch):
    """Spec: any read error fails toward today's path, so a ValueError in the decision leaves
    the attempt a candidate and the gate runs."""

    def boom(attempt_dir, landing):
        raise ValueError("made-up read error")

    monkeypatch.setattr(driver, "proven_non_exact", boom)
    night = _night(tmp_path)
    _run(night)
    _gated(night)


def test_missing_view_head_is_a_candidate(tmp_path):
    night = _night(tmp_path)

    def session(argv, **kw):
        result = night._session(argv, **kw)
        (night.attempt_dir(1) / driver.VIEW_HEAD).unlink()
        return result

    _run(night, session=session)
    _gated(night)


def test_hold_and_readability_records_carry_no_gated(tmp_path):
    from test_readability import READABLE, RdNight

    hold = _night(tmp_path / "hold")
    hold.run(config={"hold": True})
    assert "gated" not in _one(hold.kinds("attempt"))
    readability = RdNight(tmp_path / "rd", sessions=[Sess(unit_text=READABLE)], gate_exits=[0])
    readability.readability()
    (record,) = readability.attempts()
    assert record["outcome"] == driver.LANDED and "gated" not in record


def test_records_with_gated_and_decide_validate(tmp_path):
    night = _night(tmp_path)
    _run(night)
    record = _one(night.kinds("attempt"))
    driver.validate_record({**record, "gated": True})
    driver.validate_record({**record, "step_seconds": {"decide": 0.5, "land": 1.0}})
    driver.validate_record({k: v for k, v in record.items() if k != "gated"})
    for bad in ({"gated": 1}, {"gated": None}, {"step_seconds": {"made_up": 1.0}}):
        with pytest.raises(driver.RecordError):
            driver.validate_record({**record, **bad})


# ---- the gate's phases in the record (Task 3) ----

def _exact() -> Sess:
    return Sess(unit_text=LANDING, checks=(check_line(1, 100.0, exit_code=0),))


GATE_TIMINGS = {"check": 40.0, "cross": 0.5, "write": 0.2, "total": 41.0,
                "compile": 10.0, "land": 20.0, "diff": 8.0}  # made up


def test_record_carries_gate_phases(tmp_path):
    night = _night(tmp_path, sessions=[_exact()],
                   gate_exits=(1,))
    night.gate_timings, night.gate_seconds = GATE_TIMINGS, 60.0
    _run(night)
    record = _one(night.kinds("attempt"))
    steps = record["step_seconds"]
    assert steps["gate_compile"] == 10.0 and steps["gate_land"] == 20.0
    assert steps["gate_diff"] == 8.0 and steps["gate_cross"] == 0.5
    assert steps["gate_write"] == 0.2
    assert steps["gate_startup"] == round(max(0, steps["gate"] - 41.0), 1) == 19.0
    driver.validate_record(record)


def test_a_non_numeric_timing_is_skipped(tmp_path):
    night = _night(tmp_path, sessions=[_exact()], gate_exits=(1,))
    night.gate_timings = {**GATE_TIMINGS, "land": "20.0", "total": True}  # made up
    night.gate_seconds = 60.0
    _run(night)
    record = _one(night.kinds("attempt"))
    steps = record["step_seconds"]
    assert "gate_land" not in steps and "gate_startup" not in steps
    assert steps["gate_compile"] == 10.0
    driver.validate_record(record)


def test_gate_without_timings_still_records(tmp_path):
    night = _night(tmp_path, sessions=[_exact()],
                   gate_exits=(1,))
    _run(night)
    record = _one(night.kinds("attempt"))
    assert not [k for k in record["step_seconds"] if k.startswith("gate_")]
    driver.validate_record(record)


# ---- the match commit's seconds on the console (Task 4) ----

def test_match_line_shows_commit_seconds(tmp_path, monkeypatch):
    night = _night(tmp_path, sessions=[_exact()], gate_exits=(0,))
    commit = driver._Night._commit_with_retry

    def timed(this, **kwargs):
        night.now += 2.5  # the fake clock advances across the commit
        return commit(this, **kwargs)

    monkeypatch.setattr(driver._Night, "_commit_with_retry", timed)
    lines: list[str] = []
    report = _run(night, say=lines.append)
    assert report.matched == 1, report.detail
    (line,) = [text for text in lines if " MATCHED after " in text]
    assert line.endswith(" (commit 2.5 s)"), line
    record = _one(night.kinds("attempt"))
    assert "commit" not in " ".join(record["step_seconds"])  # the record is unchanged
