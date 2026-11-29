"""candidates.proven_non_exact: whether an attempt's own `attempt check` log proves that the
bytes which would land are not exact (spec 2026-11-29-landing-lock-candidates, rules 1-3)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from reverseapoc import candidates
from reverseapoc.candidates import proven_non_exact

LANDING = b"int f(void) { return 1; }\n"
OTHER = b"int f(void) { return 2; }\n"


def _attempt(tmp_path: Path, checks: list[tuple[int, bytes, bool]]) -> Path:
    """An attempt dir with one checks/NNNN.c and one checks.jsonl line per (exit, bytes, sweep)."""
    (tmp_path / "checks").mkdir()
    lines = []
    for number, (code, data, sweep) in enumerate(checks, start=1):
        source = f"checks/{number:04d}.c"
        (tmp_path / source).write_bytes(data)
        lines.append(
            {"exit": code, "sweep": sweep, "best_percent": 50.0, "source": source,
             "sweep_hit": None}  # fmt: skip
        )
    (tmp_path / "checks.jsonl").write_text(
        "".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8"
    )
    return tmp_path


def test_exit_one_of_the_landing_bytes_is_proof(tmp_path: Path):
    assert proven_non_exact(_attempt(tmp_path, [(1, LANDING, False)]), LANDING)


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
