"""candidates.proven_non_exact: whether an attempt's own `attempt check` log proves that the
bytes which would land are not exact (spec 2026-11-29-landing-lock-candidates, rules 1-3)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from reverseapoc import candidates
from reverseapoc.candidates import proven_non_exact

LANDING = b"int f(void) { return 1; }\n"
OTHER = b"int f(void) { return 2; }\n"


def _attempt(tmp_path: Path, checks: list[tuple[int, bytes, bool]], **fields) -> Path:
    """An attempt dir with one checks/NNNN.c and one checks.jsonl line per (exit, bytes, sweep),
    each line as attempt.CheckLogLine writes it (the claimed function at 50%), `fields` over it."""
    (tmp_path / "checks").mkdir()
    lines = []
    for number, (code, data, sweep) in enumerate(checks, start=1):
        source = f"checks/{number:04d}.c"
        (tmp_path / source).write_bytes(data)
        lines.append(
            {"exit": code, "sweep": sweep, "best_percent": 50.0, "reloc_ok": False,
             "bytes_ok": False, "splice_ok": None if sweep else True, "source": source,
             "sweep_hit": None, **fields}  # fmt: skip
        )
    (tmp_path / "checks.jsonl").write_text(
        "".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8"
    )
    return tmp_path


def test_exit_one_of_the_landing_bytes_is_proof(tmp_path: Path):
    assert proven_non_exact(_attempt(tmp_path, [(1, LANDING, False)]), LANDING)


def test_exit_one_with_the_claimed_function_exact_is_a_candidate(tmp_path: Path):
    """Exit 1 from a failed splice (or another function, or `problems`) while the claimed
    function itself passed proves nothing about the claimed function."""
    attempt_dir = _attempt(tmp_path, [(1, LANDING, False)], best_percent=100.0, reloc_ok=True,
                           bytes_ok=True, splice_ok=False)  # fmt: skip
    assert not proven_non_exact(attempt_dir, LANDING)


@pytest.mark.parametrize("failed", [{"best_percent": None, "reloc_ok": None, "bytes_ok": None},
                                    {"best_percent": 99.5, "reloc_ok": True, "bytes_ok": True},
                                    {"best_percent": 100.0, "reloc_ok": False, "bytes_ok": True},
                                    {"best_percent": 100.0, "reloc_ok": True, "bytes_ok": False}])
def test_exit_one_with_the_claimed_function_failing_is_proof(tmp_path: Path, failed: dict):
    assert proven_non_exact(_attempt(tmp_path, [(1, LANDING, False)], **failed), LANDING)


@pytest.mark.parametrize("field", ["best_percent", "reloc_ok", "bytes_ok"])
def test_exit_one_missing_a_claimed_field_is_no_proof(tmp_path: Path, field: str):
    attempt_dir = _attempt(tmp_path, [(1, LANDING, False)])
    log = attempt_dir / "checks.jsonl"
    line = json.loads(log.read_text(encoding="utf-8"))
    del line[field]
    log.write_text(json.dumps(line) + "\n", encoding="utf-8")
    assert not proven_non_exact(attempt_dir, LANDING)


def test_unchecked_edit_is_a_candidate(tmp_path: Path):
    assert not proven_non_exact(_attempt(tmp_path, [(1, OTHER, False)]), LANDING)


def test_an_exact_check_of_the_same_bytes_wins(tmp_path: Path):
    attempt_dir = _attempt(tmp_path, [(1, LANDING, False), (0, LANDING, False)])
    assert not proven_non_exact(attempt_dir, LANDING)


def test_tool_error_is_no_evidence(tmp_path: Path):
    assert not proven_non_exact(_attempt(tmp_path, [(2, LANDING, False)]), LANDING)


def test_a_tool_error_after_a_mismatch_keeps_the_proof(tmp_path: Path):
    attempt_dir = _attempt(tmp_path, [(1, LANDING, False), (2, LANDING, False)])
    assert proven_non_exact(attempt_dir, LANDING)


def test_a_sweep_line_never_counts(tmp_path: Path):
    assert not proven_non_exact(_attempt(tmp_path, [(1, LANDING, True)]), LANDING)


def test_no_log_is_a_candidate(tmp_path: Path):
    assert not proven_non_exact(tmp_path, LANDING)


def test_a_malformed_log_is_a_candidate(tmp_path: Path):
    (tmp_path / "checks.jsonl").write_text("not json\n", encoding="utf-8")
    assert not proven_non_exact(tmp_path, LANDING)


def test_a_missing_source_is_a_candidate(tmp_path: Path):
    attempt_dir = _attempt(tmp_path, [(1, LANDING, False)])
    (attempt_dir / "checks" / "0001.c").unlink()
    assert not proven_non_exact(attempt_dir, LANDING)


def test_a_linked_source_is_a_candidate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    attempt_dir = _attempt(tmp_path, [(1, LANDING, False)])
    assert proven_non_exact(attempt_dir, LANDING)
    monkeypatch.setattr(candidates, "is_link", lambda path: path.suffix == ".c")
    assert not proven_non_exact(attempt_dir, LANDING)


# ---- replay over recorded attempts (spec "Proving it") ----


def _recorded(root: Path, n: int, outcome: str, view: bytes, checks, *, func: str = "f") -> Path:
    """build/driver/run1/EXE/<func>/attempt-<n> with its view unit and checks, and the record."""
    attempt_dir = root / "build" / "driver" / "run1" / "EXE" / func / f"attempt-{n}"
    unit_dir = attempt_dir / "view" / "src" / "EXE"
    unit_dir.mkdir(parents=True)
    (unit_dir / "u.c").write_bytes(view)
    if checks:
        _attempt(attempt_dir, checks)
    record = {"kind": "attempt", "run": "run1", "exe": "EXE", "function": func, "unit": "u",
              "attempt": n, "outcome": outcome}  # fmt: skip
    log = root / "progress" / "attempts.jsonl"
    log.parent.mkdir(exist_ok=True)
    with log.open("a", encoding="utf-8") as out:
        out.write(json.dumps(record) + "\n")
    return attempt_dir


def _three(root: Path) -> Path:
    _recorded(root, 1, "GAVE_UP", LANDING, [(1, LANDING, False)])
    _recorded(root, 2, "PARTIAL", LANDING, [(1, OTHER, False)])
    return _recorded(root, 3, "MATCHED", LANDING, [(1, LANDING, False)])


def test_replay_counts_skips_and_matched_skips(tmp_path: Path):
    matched = _three(tmp_path)
    log = tmp_path / "progress" / "attempts.jsonl"
    report = candidates.replay(tmp_path / "build" / "driver", log)
    assert report.attempts == 3
    assert report.with_checks == 3
    assert report.skipped == 2
    assert report.matched_skipped == (str(matched),)
    assert report.per_run == {"run1": (3, 2)}


def test_replay_skips_what_it_cannot_read_and_counts_it(tmp_path: Path):
    _three(tmp_path)
    stray = tmp_path / "build" / "driver" / "run1" / "EXE" / "g" / "attempt-1"
    stray.mkdir(parents=True)  # no record, no view
    log = tmp_path / "progress" / "attempts.jsonl"
    report = candidates.replay(tmp_path / "build" / "driver", log)
    assert report.attempts == 3
    assert report.unusable == 1
    assert candidates.replay(tmp_path / "none", tmp_path / "none.jsonl").attempts == 0


def test_replay_cli_exits_one_on_a_matched_skip(tmp_path: Path, capsys: pytest.CaptureFixture):
    from reverseapoc import cli

    _three(tmp_path)
    assert cli.main(["candidates-replay", "--repo", str(tmp_path)]) == 1
    assert "matched_skipped: 1" in capsys.readouterr().out


def test_replay_counts_matched_seen_and_unreadable(tmp_path: Path):
    _three(tmp_path)
    gone = _recorded(tmp_path, 4, "MATCHED", LANDING, None, func="gone")
    shutil.rmtree(gone)  # a MATCHED record whose attempt dir is missing
    bare = _recorded(tmp_path, 5, "MATCHED", LANDING, None, func="bare")
    shutil.rmtree(bare / "view")  # a MATCHED record whose view is missing
    log = tmp_path / "progress" / "attempts.jsonl"
    report = candidates.replay(tmp_path / "build" / "driver", log)
    assert report.matched_seen == 1
    assert report.matched_unreadable == 2
    out = report.format()
    assert "matched_seen: 1" in out
    assert "matched_unreadable: 2" in out


def test_replay_cli_exits_one_when_no_matched_attempt_was_evaluated(
    tmp_path: Path, capsys: pytest.CaptureFixture
):
    from reverseapoc import cli

    _recorded(tmp_path, 1, "GAVE_UP", LANDING, [(1, LANDING, False)])
    assert cli.main(["candidates-replay", "--repo", str(tmp_path)]) == 1
    assert "vacuous" in capsys.readouterr().err
