"""`reverseapoc stats` (DEC-07, plan 07-37): the attempt log read through the driver's own
validator, every match classed from git trailers (unattended, human-hints, tool, human-written; the
flag-approved subset of research R4 shown on its own), and the research metrics.

Every git test runs on a synthetic repository; only test_committed_history_classes reads the
real history (ruling F13)."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

import reverseapoc
from reverseapoc import cli, flags, twins  # cli imports reverseapoc.stats with the verb
from reverseapoc.attempt import ATTEMPT_LOG
from reverseapoc.functions import FunctionRow, format_functions_csv
from reverseapoc.mechanics import MemberRow, write_members
from reverseapoc.status import StatusRow, format_status
from reverseapoc.targets import REPO_ROOT
from test_driver import _git, _git_env, _write

_SHA = "0" * 64  # a made-up source_sha256
_DRIVE = "Matched-By: reverseapoc drive"
DEEPSEEK_MODEL = "deepseek/deepseek-v4.1-flash"  # the deepseek-flash arm's OpenRouter model id


# ---- synthetic repositories ----


def _repo(tmp_path: Path) -> tuple[Path, dict]:
    env = _git_env(tmp_path)
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, env, "init", "-q")
    return repo, env


def _status_text(rows: dict[int, str]) -> str:
    """A status.csv with one row per start: `matched` or `partial`."""
    return format_status(
        StatusRow(start, f"func_{start:08X}", "u_00010000", status,
                  100.0 if status == "matched" else 50.0, 1, _SHA, "2026-10-30")
        for start, status in rows.items())  # fmt: skip


def _commit(repo: Path, env: dict, exe: str, rows: dict[int, str], subject: str,
            *trailers: str) -> str:  # fmt: skip
    """Write config/<exe>/status.csv with `rows` and commit it; returns the commit's hash."""
    _write(repo / "config" / exe / "status.csv", _status_text(rows))
    _git(repo, env, "add", "--", f"config/{exe}/status.csv")
    message = subject + ("\n\nbody line\n\n" + "\n".join(trailers) if trailers else "")
    _git(repo, env, "commit", "-q", "-m", message)
    return _git(repo, env, "rev-parse", "HEAD").strip()


def _classed_repo(tmp_path: Path) -> Path:
    """Four commits, one match each: drive, drive with Match-Hints, drive with
    Flags-Approved-By, and a hand match with no trailer."""
    repo, env = _repo(tmp_path)
    rows = {0x10010: "matched"}
    _commit(repo, env, "ufo2p", rows, "feat(ufo2p): match one", _DRIVE)
    rows[0x10020] = "matched"
    _commit(repo, env, "ufo2p", rows, "feat(ufo2p): match two", _DRIVE, "Match-Hints: owner note")
    rows[0x10030] = "matched"
    _commit(repo, env, "ufo2p", rows, "feat(ufo2p): match three", _DRIVE,
            "Flags-Approved-By: NAME (F-0001, 2026-11-01)")  # fmt: skip
    _commit(repo, env, "tacp", {0x20010: "matched"}, "feat(tacp): a hand match")
    return repo


def _empty_log(tmp_path: Path) -> Path:
    log = tmp_path / "attempts.jsonl"
    log.write_bytes(b"")
    return log


def _run(repo: Path, log: Path, *extra: str, config: Path | None = None) -> int:
    argv = ["stats", "--repo", str(repo), "--log", str(log),
            "--config", str(config or repo / "config"), *extra]  # fmt: skip
    return cli.main(argv)


def _json(capsys, repo: Path, log: Path, *extra: str, config: Path | None = None) -> dict:
    assert _run(repo, log, "--json", *extra, config=config) == 0
    return json.loads(capsys.readouterr().out)


# ---- Task 1: classes from trailers, AGT-11, refusals, the empty report ----


def test_classes_from_trailers(tmp_path, capsys):
    repo = _classed_repo(tmp_path)
    report = _json(capsys, repo, _empty_log(tmp_path))
    assert report["classes"] == {"human-hints": 1, "human-written": 1, "tool": 0, "unattended": 2}
    assert report["flags_approved"] == 1
    events = report["events"]
    assert [(e["exe"], e["start"], e["class"], e["flags_approved"]) for e in events] == [
        ("ufo2p", "0x00010010", "unattended", False),
        ("ufo2p", "0x00010020", "human-hints", False),
        ("ufo2p", "0x00010030", "unattended", True),
        ("tacp", "0x00020010", "human-written", False),
    ]


def test_match_history_events(tmp_path):
    repo = _classed_repo(tmp_path)
    events = reverseapoc.stats.match_history(repo)
    assert [e.cls for e in events] == ["unattended", "human-hints", "unattended", "human-written"]
    assert [e.flags_approved for e in events] == [False, False, True, False]
    assert all(len(e.commit) == 40 for e in events)


def test_partial_rows_are_no_match(tmp_path):
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10010: "partial"}, "chore(driver): attempt log", _DRIVE)
    assert reverseapoc.stats.match_history(repo) == []
    _commit(repo, env, "ufo2p", {0x10010: "matched"}, "feat(ufo2p): match", _DRIVE)
    assert [(e.start, e.cls) for e in reverseapoc.stats.match_history(repo)] == [
        (0x10010, "unattended")
    ]


def test_classify_hosted_arm_match_is_unattended(tmp_path):
    """07.2-12 (D-26, RULINGS "Matched-By"): a hosted arm's match message keeps the driver's
    Matched-By beside its own model id and vendor line, so it stays an unattended match."""
    from reverseapoc import backends, driver
    from reverseapoc.streamjson import Usage

    message = driver.commit_message(exe="ufo2p", function="func_00010010", unit="u_00010000",
                                    attempt_n=1, attempts=3, model=DEEPSEEK_MODEL,
                                    usage=Usage(1, 1, 1, 1, 1, 0.0, 1), seconds=1.0, sha1s=[],
                                    requested_model=DEEPSEEK_MODEL,
                                    arm=backends.load_arms()["deepseek-flash"])  # fmt: skip
    trailers = message.rstrip("\n").splitlines()[-3:]
    assert trailers[0] == _DRIVE and trailers[1] == f"Matched-By: {DEEPSEEK_MODEL}"
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10010: "matched"}, "feat(ufo2p): match", *trailers)
    assert [e.cls for e in reverseapoc.stats.match_history(repo)] == ["unattended"]


def test_matched_by_must_name_the_driver(tmp_path):
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10010: "matched"}, "feat: x", "Matched-By: someone else")
    assert [e.cls for e in reverseapoc.stats.match_history(repo)] == ["human-written"]


def test_text_names_the_classes(tmp_path, capsys):
    repo = _classed_repo(tmp_path)
    assert _run(repo, _empty_log(tmp_path)) == 0
    out = capsys.readouterr().out
    assert "unattended: 2 (flag-approved 1)" in out
    assert "human-hints: 1" in out
    assert "human-written: 1" in out


def test_min_unattended(tmp_path, capsys):
    repo = _classed_repo(tmp_path)
    log = _empty_log(tmp_path)
    assert _run(repo, log, "--min-unattended", "3") == 1
    assert "below --min-unattended 3" in capsys.readouterr().err
    assert _run(repo, log, "--min-unattended", "2") == 0


def test_min_unattended_with_json(tmp_path, capsys):
    repo = _classed_repo(tmp_path)
    assert _run(repo, _empty_log(tmp_path), "--json", "--min-unattended", "3") == 1
    assert json.loads(capsys.readouterr().out)["classes"]["unattended"] == 2


# ---- todo stats-tool-class (ruling 2026-11-19): twin and lift landings are "tool" ----

_TWINS = twins.MATCHED_BY  # "Matched-By: reverseapoc twins"
_LIFT = f"Matched-By: {flags.AUTHORS[0]}"  # "Matched-By: reverseapoc lift"
_FLAGGED = "Flags-Approved-By: NAME (F-0001, 2026-11-01)"


def _tool_repo(tmp_path: Path) -> Path:
    """One match each: a twin landing, a lift landing under approved flags, a spike subagent's
    and a search's batch landings, a drive match that also names lift (the driver wins) and a
    plain drive match."""
    repo, env = _repo(tmp_path)
    rows: dict[int, str] = {}
    for start, trailers in [(0x10010, (_TWINS,)), (0x10020, (_LIFT, _FLAGGED)),
                            (0x10030, ("Matched-By: claude subagent (spike 011)", _FLAGGED)),
                            (0x10040, ("Matched-By: reverseapoc search", _FLAGGED)),
                            (0x10050, (_DRIVE, _LIFT)), (0x10060, (_DRIVE,))]:  # fmt: skip
        rows[start] = "matched"
        _commit(repo, env, "ufo2p", dict(rows), f"feat(ufo2p): match {start:x}", *trailers)
    return repo


def test_twin_and_lift_landings_are_the_tool_class(tmp_path, capsys):
    """Only `reverseapoc twins` and `reverseapoc lift` without the driver's Matched-By are
    tool-written; a spike subagent's or a search's landing stays human-written, and the
    driver's trailer wins over a tool's. Flags-Approved-By stays the orthogonal flag of the
    event; the top-level flag-approved count stays the unattended subset (R4)."""
    assert reverseapoc.stats.CLASSES == ("unattended", "human-hints", "tool", "human-written")
    report = _json(capsys, _tool_repo(tmp_path), _empty_log(tmp_path))
    assert [(e["start"], e["class"], e["flags_approved"]) for e in report["events"]] == [
        ("0x00010010", "tool", False),
        ("0x00010020", "tool", True),
        ("0x00010030", "human-written", True),
        ("0x00010040", "human-written", True),
        ("0x00010050", "unattended", False),
        ("0x00010060", "unattended", False),
    ]
    assert report["classes"] == {"unattended": 2, "human-hints": 0, "tool": 2, "human-written": 2}
    assert report["flags_approved"] == 0


def test_tool_needs_the_exact_value(tmp_path):
    """A Matched-By that only starts like a tool's, or a driver match with hints that names a
    tool, is not the tool class."""
    assert reverseapoc.stats.classify([("Matched-By", "reverseapoc twins2")])[0] == "human-written"
    assert reverseapoc.stats.classify([("matched-by", " reverseapoc lift ")])[0] == "tool"
    hinted = [("Matched-By", "reverseapoc drive"), ("Match-Hints", "x"),
              ("Matched-By", "reverseapoc twins")]  # fmt: skip
    assert reverseapoc.stats.classify(hinted) == ("human-hints", False)


def test_text_names_the_tool_class(tmp_path, capsys):
    assert _run(_tool_repo(tmp_path), _empty_log(tmp_path)) == 0
    lines = capsys.readouterr().out.splitlines()
    i = lines.index("  human-hints: 0")
    assert lines[i + 1 : i + 3] == ["  tool: 2", "  human-written: 2"]


def test_min_unattended_does_not_count_tool_matches(tmp_path, capsys):
    """AGT-11: --min-unattended counts unattended matches only, never tool ones."""
    repo = _tool_repo(tmp_path)
    log = _empty_log(tmp_path)
    assert _run(repo, log, "--min-unattended", "3") == 1
    assert "unattended 2 is below --min-unattended 3" in capsys.readouterr().err
    assert _run(repo, log, "--min-unattended", "2") == 0


def _attempt_v1(**change) -> dict:
    record = {
        "kind": "attempt", "run": "night1", "exe": "ufo2p", "function": "func_00010010",
        "unit": "u_00010000", "start": "0x00010010", "attempt": 1, "outcome": "PARTIAL",
        "abort_reason": None, "turns": 3,
        "tokens": {"input": 10, "output": 20, "cache_read": 30, "cache_creation": 40},
        "cost_usd": 0.25, "seconds": 45.0, "model": "claude-opus-5-5", "cli_version": "2.1.240",
        "check": {"runs": 2, "best_percent": 73.5, "sweep_hit": None, "needs": None},
        "pack_bytes": 2048, "truncated": [], "date": "2026-10-25",
    }  # fmt: skip
    record.update(change)
    return record


def _attempt_v2(**change) -> dict:
    record = _attempt_v1()
    record.update({
        "schema": 2, "session": "matching", "pass": 1, "model_requested": "claude-opus-5-5",
        "budget_usd": 12.5, "worker": 0, "hook_blocks": 0,
        "gate": {"exit": 0, "claimed_ok": False, "regressions": 0, "problems": []},
        "sweep_source": None, "sweep_cells_100": [],
    })  # fmt: skip
    record.update(change)
    return record


def _attempt_v3(**change) -> dict:
    record = _attempt_v2()
    record.update({"schema": 3, "effort": None, "harness": "claude", "backend": "anthropic",
                   "duration_ms": 1000, "cost_source": "cli", "giveup": None,
                   "hold_run": False})  # fmt: skip
    record.update(change)
    return record


def _log(tmp_path: Path, *records: dict, name: str = "attempts.jsonl") -> Path:
    log = tmp_path / name
    log.write_bytes(b"".join((json.dumps(r) + "\n").encode("ascii") for r in records))
    return log


@pytest.mark.parametrize(
    "bad",
    ["{not json", "[1, 2]", json.dumps(_attempt_v1(turns=-1))],
    ids=["not-json", "a-list", "fails-its-schema"],
)
def test_malformed_lines(tmp_path, capsys, bad):
    repo, _ = _repo(tmp_path)
    log = tmp_path / "attempts.jsonl"
    log.write_bytes((json.dumps(_attempt_v1()) + "\n" + bad + "\n").encode("ascii"))
    assert _run(repo, log) == 2
    assert "line 2" in capsys.readouterr().err


def test_read_attempts_names_the_line(tmp_path):
    log = tmp_path / "attempts.jsonl"
    log.write_bytes(b'{"kind": "attempt"}\n')
    with pytest.raises(reverseapoc.stats.StatsError, match="line 1"):
        reverseapoc.stats.read_attempts(log)


def test_a_missing_log_is_refused(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    assert _run(repo, tmp_path / "nowhere.jsonl") == 2
    assert "nowhere.jsonl" in capsys.readouterr().err


def test_v1_and_v2_lines_read_together(tmp_path):
    log = _log(tmp_path, _attempt_v1(), _attempt_v2())
    assert [("schema" in r) for r in reverseapoc.stats.read_attempts(log)] == [False, True]


def test_v3_records_counted(tmp_path, capsys):
    """Phase 07.2: v3_records counts schema-3 lines and v2_records schema 2 only; the model
    split reads v2 and v3 alike (both carry model_requested)."""
    records = (_attempt_v1(), _attempt_v2(), _attempt_v3(), _attempt_v3(attempt=2))
    report = _report(capsys, tmp_path, *records)
    assert {k: report["attempts"][k] for k in ("v1_records", "v2_records", "v3_records")} == {
        "v1_records": 1, "v2_records": 1, "v3_records": 2}  # fmt: skip
    assert report["by_model"]["models"]["claude-opus-5-5"]["sessions"] == 3
    assert _run(tmp_path / "repo", tmp_path / "attempts.jsonl", config=tmp_path / "config") == 0
    assert "(v1 1, v2 1, v3 2)" in capsys.readouterr().out


def _landing(start: int, outcome: str = "MATCHED") -> dict:
    """A schema-3 landing record (Phase 07.2, D-26): no tokens and no cost of its own."""
    return {"kind": "landing", "schema": 3, "run": "land1", "date": "2026-11-09", "exe": "ufo2p",
            "unit": "u_00010000", "start": f"0x{start:08X}", "function": f"func_{start:08X}",
            "from_run": "night1", "from_attempt": 1, "model": "claude-opus-5-5",
            "backend": "anthropic", "harness": "claude", "outcome": outcome,
            "reason": None if outcome == "MATCHED" else "gate failed",
            "gate": {"exit": 0, "claimed_ok": True, "regressions": 0, "problems": []},
            "commit": "0123456789abcdef0123456789abcdef01234567" if outcome == "MATCHED"
            else None}  # fmt: skip


def test_landing_counts_as_logged_match_once(tmp_path, capsys):
    """A held attempt (cost 1.0) and its MATCHED landing: one matched function, and the cost
    counted once, in the attempt record (the landing has none). 07.2-06: a hold run's records
    are read through `--run` (the default report leaves them out)."""
    held = _attempt_v3(outcome="HOLD_EXACT", hold_run=True, cost_usd=1.0)
    repo, _ = _repo(tmp_path)
    report = _json(capsys, repo, _log(tmp_path, held, _landing(0x10010)), "--run", "night1",
                   config=tmp_path / "config")  # fmt: skip
    assert report["per_match"]["matched_functions"] == 1
    assert report["per_match"]["cost_usd"] == "1.00"
    assert report["totals"]["cost_usd"] == "1.00"
    assert (report["attempts"]["records"], report["attempts"]["sessions"]) == (2, 1)


def test_a_refused_landing_is_no_match(tmp_path, capsys):
    held = _attempt_v3(outcome="HOLD_EXACT", hold_run=True)
    report = _report(capsys, tmp_path, held, _landing(0x10010, "REFUSED"))
    assert report["per_match"]["matched_functions"] == 0


def test_empty(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    report = _json(capsys, repo, _empty_log(tmp_path))
    assert report["classes"] == {"human-hints": 0, "human-written": 0, "tool": 0, "unattended": 0}
    assert report["flags_approved"] == 0
    assert report["events"] == []
    assert report["attempts"]["records"] == 0
    assert report["totals"]["turns"] == 0
    assert report["totals"]["cost_usd"] == "0.00"


def test_help_lists_the_flags(capsys):
    with pytest.raises(SystemExit):
        cli.main(["stats", "--help"])
    out = capsys.readouterr().out
    for flag in ("--json", "--min-unattended", "--log", "--repo", "--config"):
        assert flag in out


# ---- Task 2: the metrics ----


def _functions(config: Path, exe: str, sizes: dict[int, int]) -> None:
    """config/<exe>/functions.csv with one game row of each size."""
    rows = [FunctionRow(start, start + size, f"func_{start:08X}", "game", "u_00010000", "call")
            for start, size in sorted(sizes.items())]  # fmt: skip
    _write(config / exe / "functions.csv", format_functions_csv(rows, f"{exe.upper()}.EXE"))


def _on(start: int, **change) -> dict:
    """A v1 attempt record of the ufo2p function at `start`."""
    return _attempt_v1(start=f"0x{start:08X}", function=f"func_{start:08X}", **change)


def _on_v2(start: int, **change) -> dict:
    return _attempt_v2(start=f"0x{start:08X}", function=f"func_{start:08X}", **change)


def _on_v3(start: int, **change) -> dict:
    return _attempt_v3(start=f"0x{start:08X}", function=f"func_{start:08X}", **change)


def _report(capsys, tmp_path: Path, *records: dict, config: Path | None = None) -> dict:
    repo, _ = _repo(tmp_path)
    return _json(capsys, repo, _log(tmp_path, *records), config=config or tmp_path / "config")


@pytest.mark.parametrize(
    ("size", "bucket"), [(0, 0), (63, 0), (64, 1), (255, 1), (256, 2), (1023, 2), (1024, 3)]
)
def test_size_bucket_edges(size, bucket):
    assert reverseapoc.stats.size_bucket(size) == bucket


def test_size_buckets(tmp_path, capsys):
    starts = {0x10000: 63, 0x10100: 64, 0x10200: 255, 0x10400: 256, 0x10800: 1024}
    _functions(tmp_path / "config", "ufo2p", starts)
    records = [_on(start) for start in starts]
    records += [_on(0x10100, outcome="MATCHED"), _on(0x10400, outcome="MATCHED")]
    by_size = _report(capsys, tmp_path, *records)["by_size"]
    assert [(b["bucket"], b["attempted"], b["matched"], b["rate_percent"]) for b in by_size] == [
        ("[0, 64)", 1, 0, "0.0"),
        ("[64, 256)", 2, 1, "50.0"),
        ("[256, 1024)", 1, 1, "100.0"),
        ("[1024, inf)", 1, 0, "0.0"),
    ]


def test_a_function_without_a_size_is_unknown(tmp_path, capsys):
    by_size = _report(capsys, tmp_path, _on(0x10000))["by_size"]
    assert by_size[-1] == {"bucket": "unknown", "attempted": 1, "matched": 0,
                           "rate_percent": "0.0"}  # fmt: skip


def test_per_match_figures(tmp_path, capsys):
    a, b = 0x10000, 0x10100
    records = [
        _on(a, turns=4, cost_usd=0.5, seconds=10.0),
        _on_v2(a, outcome="MATCHED", turns=6, cost_usd=1.25, seconds=20.5),
        _on(b, turns=10, cost_usd=2.0, seconds=30.0),
        _on_v2(b, attempt=2, turns=2, cost_usd=0.25, seconds=4.0),
    ]
    report = _report(capsys, tmp_path, *records)
    per = report["per_match"]
    assert per["matched_functions"] == 1
    assert per["attempts"] == "4.0"
    assert per["turns"] == "22.0"
    assert per["tokens"] == {"cache_creation": "160.0", "cache_read": "120.0",
                             "input": "40.0", "output": "80.0"}  # fmt: skip
    assert per["cost_usd"] == "4.00"
    assert per["seconds"] == "64.5"
    assert report["totals"]["cost_usd"] == "4.00"


def test_per_match_figures_without_a_match_are_none(tmp_path, capsys):
    per = _report(capsys, tmp_path, _on(0x10000))["per_match"]
    assert per["matched_functions"] == 0
    assert per["attempts"] is None and per["cost_usd"] is None


def test_a_git_match_counts_for_the_attempted_function(tmp_path, capsys):
    """A flag-approved match lands with no MATCHED record: the attempted function is still
    matched (its match comes from git)."""
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10000: "matched"}, "feat: approve", _DRIVE,
            "Flags-Approved-By: NAME (F-0001, 2026-11-01)")  # fmt: skip
    report = _json(capsys, repo, _log(tmp_path, _on(0x10000)), config=tmp_path / "config")
    assert report["per_match"]["matched_functions"] == 1


def test_v1_fields_na(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path, _on(0x10000), _on(0x10100))
    report = _json(capsys, repo, log, config=tmp_path / "config")
    assert report["hook_blocks"] == {"v1_records": 2, "value": None}
    assert report["regressions_stopped"] == {"v1_records": 2, "value": None}
    assert report["by_session"] == {"kinds": {}, "v1_records": 2}
    assert _run(repo, log, config=tmp_path / "config") == 0
    out = capsys.readouterr().out
    assert "hook blocks: n/a for v1" in out
    assert "regressions the gate stopped: n/a for v1" in out
    assert "per session kind: n/a for v1" in out
    assert "per model: n/a for v1" in out


def test_v2_fields_summed(tmp_path, capsys):
    gate = {"exit": 1, "claimed_ok": False, "regressions": 2, "problems": ["x"]}
    records = [_on(0x10000), _on_v2(0x10000, hook_blocks=3, gate=gate),
               _on_v2(0x10000, hook_blocks=1, gate=None)]  # fmt: skip
    report = _report(capsys, tmp_path, *records)
    assert report["hook_blocks"] == {"v1_records": 1, "value": 4}
    assert report["regressions_stopped"] == {"v1_records": 1, "value": 2}


def test_model_and_kind_splits(tmp_path, capsys):
    opus, fable = "claude-opus-5-5", "claude-fable-5-1"
    records = [
        _on_v2(0x10000, model_requested=opus, outcome="MATCHED", cost_usd=1.0),
        _on_v2(0x10100, model_requested=opus, cost_usd=0.5),
        _on_v2(0x10200, model_requested=fable, outcome="MATCHED", cost_usd=3.0),
        _on_v2(0x10300, model_requested=fable, session="readability", outcome="LANDED",
               cost_usd=0.25),
    ]  # fmt: skip
    report = _report(capsys, tmp_path, _on(0x10400), *records)
    assert report["by_model"] == {
        "models": {
            fable: {"cost_usd": "3.25", "matched": 1, "sessions": 2},
            opus: {"cost_usd": "1.50", "matched": 1, "sessions": 2},
        },
        "v1_records": 1,
    }
    assert report["by_session"] == {
        "kinds": {
            "matching": {"cost_usd": "4.50", "matched": 2, "sessions": 3},
            "readability": {"cost_usd": "0.25", "matched": 0, "sessions": 1},
        },
        "v1_records": 1,
    }


def test_readability_sessions_are_no_matching_attempts(tmp_path, capsys):
    records = [_on_v2(0x10000, outcome="MATCHED"),
               _on_v2(0x10000, session="readability", outcome="LANDED", turns=50)]  # fmt: skip
    per = _report(capsys, tmp_path, *records)["per_match"]
    assert per["attempts"] == "1.0"
    assert per["turns"] == "3.0"


def _members(config: Path, rows: list[tuple[int, tuple[int, ...]]]) -> None:
    write_members(config / "mechanics-members.csv", [
        MemberRow("ufo2p", address, ("263-1",), tiers, (), "direct", "closure")
        for address, tiers in rows])  # fmt: skip


def test_tier_split(tmp_path, capsys):
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10000: "matched", 0x10100: "matched", 0x10200: "matched"},
            "feat: three matches", _DRIVE)  # fmt: skip
    _members(repo / "config", [(0x10000, (2, 3)), (0x10100, (1,))])
    report = _json(capsys, repo, _empty_log(tmp_path))
    zero = dict.fromkeys(("human-hints", "tool", "human-written"), 0)
    assert report["by_tier"] == {
        "1": {**zero, "unattended": 1},
        "2": {**zero, "unattended": 1},
        "none": {**zero, "unattended": 1},
    }


def test_no_members_file_no_tier_split(tmp_path, capsys):
    assert _report(capsys, tmp_path)["by_tier"] is None


def test_precision(tmp_path, capsys):
    assert reverseapoc.stats.money(Decimal("0.125")) == "0.12"
    assert reverseapoc.stats.money(Decimal("0.135")) == "0.14"
    assert _report(capsys, tmp_path, _on(0x10000, cost_usd=0.125))["totals"]["cost_usd"] == "0.12"
    (tmp_path / "repo").rename(tmp_path / "old")
    assert _report(capsys, tmp_path, _on(0x10000, cost_usd=0.135))["totals"]["cost_usd"] == "0.14"


def test_precision_rate_and_text(tmp_path, capsys):
    _functions(tmp_path / "config", "ufo2p", {0x10000: 8, 0x10100: 8, 0x10200: 8})
    records = [
        _on(0x10000, outcome="MATCHED", cost_usd=0.125),
        _on(0x10100, cost_usd=0.0),
        _on(0x10200, cost_usd=0.0),
    ]
    report = _report(capsys, tmp_path, *records)
    assert report["by_size"][0]["rate_percent"] == "33.3"
    assert _run(tmp_path / "repo", tmp_path / "attempts.jsonl", config=tmp_path / "config") == 0
    out = capsys.readouterr().out
    assert "33.3%" in out
    assert "$0.12" in out


def test_full_precision_sums(tmp_path, capsys):
    """Ten records of 0.1 add to exactly 1.00 (floats would give 0.9999999999999999)."""
    records = [_on(0x10000, cost_usd=0.1, attempt=n) for n in range(1, 11)]
    assert _report(capsys, tmp_path, *records)["totals"]["cost_usd"] == "1.00"


def test_rematch_counted_once(tmp_path, capsys):
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10000: "matched"}, "feat: match", _DRIVE)
    _commit(repo, env, "ufo2p", {}, "revert: the match")
    _commit(repo, env, "ufo2p", {0x10000: "matched"}, "feat: match again by hand")
    report = _json(capsys, repo, _empty_log(tmp_path))
    assert [e["class"] for e in report["events"]] == ["unattended", "human-written"]
    assert report["classes"] == {"human-hints": 0, "human-written": 1, "tool": 0, "unattended": 0}
    assert report["re_matched"] == ["ufo2p 0x00010000"]
    assert report["reverted"] == []


def test_a_reverted_match_is_not_counted(tmp_path, capsys):
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10000: "matched"}, "feat: match", _DRIVE)
    _commit(repo, env, "ufo2p", {0x10000: "partial"}, "revert: back to partial")
    report = _json(capsys, repo, _empty_log(tmp_path))
    assert report["classes"]["unattended"] == 0
    assert report["reverted"] == ["ufo2p 0x00010000"]


def test_one_commit_matching_two_functions(tmp_path, capsys):
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10000: "matched", 0x10100: "matched"}, "feat: two", _DRIVE)
    report = _json(capsys, repo, _empty_log(tmp_path))
    assert [(e["start"], e["class"]) for e in report["events"]] == [
        ("0x00010000", "unattended"),
        ("0x00010100", "unattended"),
    ]
    assert report["classes"]["unattended"] == 2


# ---- Task 3: shallow clones, determinism, the committed log and history ----


def _two_matches(tmp_path: Path) -> Path:
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10000: "matched"}, "feat: match a", _DRIVE)
    _commit(repo, env, "ufo2p", {0x10000: "matched", 0x10100: "matched"}, "feat: match b", _DRIVE)
    return repo


def _clone(tmp_path: Path, repo: Path, depth: int) -> Path:
    clone = tmp_path / "clone"
    _git(tmp_path, _git_env(tmp_path), "clone", "-q", "--depth", str(depth), repo.as_uri(),
         str(clone))  # fmt: skip
    return clone


def test_a_shallow_boundary_is_a_baseline(tmp_path):
    """In a shallow clone the oldest commit's parent is missing: its table is the baseline and
    gives no events (it would class every row it holds by its own trailers)."""
    repo = _two_matches(tmp_path)
    clone = _clone(tmp_path, repo, 1)
    hist = reverseapoc.stats.history(clone)
    assert hist.shallow is True
    assert hist.events == ()
    assert hist.matched == {("ufo2p", 0x10000), ("ufo2p", 0x10100)}
    assert reverseapoc.stats.is_shallow(repo) is False


def test_a_shallow_clone_sees_the_matches_after_its_boundary(tmp_path, capsys):
    repo = _two_matches(tmp_path)
    clone = _clone(tmp_path, repo, 2)
    report = _json(capsys, clone, _empty_log(tmp_path))
    assert [e["start"] for e in report["events"]] == ["0x00010100"]
    assert report["shallow"] is True


def test_a_failing_git_is_an_error_not_shallow(tmp_path):
    with pytest.raises(reverseapoc.stats.StatsError, match="git"):
        reverseapoc.stats.is_shallow(tmp_path / "not-a-repo")


def test_deterministic(tmp_path, capsys):
    repo = _classed_repo(tmp_path)
    _functions(repo / "config", "ufo2p", {0x10010: 8, 0x10020: 100})
    gate = {"exit": 0, "claimed_ok": True, "regressions": 0, "problems": []}
    log = _log(tmp_path, _on(0x10010, outcome="MATCHED"),
               _on_v2(0x10020, model_requested="m-b", gate=gate),
               _on_v2(0x10030, model_requested="m-a", session="readability",
                      outcome="LANDED"))  # fmt: skip
    outputs = []
    for _ in range(2):
        assert _run(repo, log, "--json") == 0
        outputs.append(capsys.readouterr().out)
    assert outputs[0] == outputs[1]
    assert json.dumps(json.loads(outputs[0]), indent=2, sort_keys=True) + "\n" == outputs[0]
    texts = []
    for _ in range(2):
        assert _run(repo, log) == 0
        texts.append(capsys.readouterr().out)
    assert texts[0] == texts[1]


def test_committed_log_reads():
    """Every committed record passes the driver's own validator (read_attempts) and is a kind one
    of its schema tables defines. Spike 012: the first `drive --land-held` wrote schema-3
    `landing` records, which a hard-coded kind list here did not know, and CI went red; the
    kinds now come from the driver's tables, so a new record kind cannot be missed again."""
    from reverseapoc import driver

    known = {*driver.RECORD_FIELDS, *driver.RECORD_FIELDS_V2, *driver.RECORD_FIELDS_V3}
    assert driver.KIND_LANDING in known
    records = reverseapoc.stats.read_attempts(REPO_ROOT / ATTEMPT_LOG)
    assert records, "the committed attempt log holds the Phase 6 pilot"
    assert {r["kind"] for r in records} <= known
    landings = [r for r in records if r["kind"] == driver.KIND_LANDING]
    assert landings, "the committed attempt log holds spike 012's --land-held landings"
    assert all(r["schema"] == 3 for r in landings)


def test_stats_runs_on_the_committed_data(capsys):
    assert cli.main(["stats", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["attempts"]["records"] > 0


# The Phase 6 pilot's unattended matches (research R2 section 7) and the Phase 5 hand matches
# seeded into status.csv by 58eba4d (UFO2P func_000A3980, TACP func_00055080).
_PILOT = ("07e3ecc", "3d005bb", "558f35a")
_PHASE5 = (("ufo2p", "0x000A3980"), ("tacp", "0x00055080"))


def test_committed_history_classes():
    """Inclusion, not totals, so later matches do not break it (ruling F13: the only test
    that reads the real history; a shallow clone skips it, a failing probe is an error)."""
    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the committed match history is cut")
    events = reverseapoc.stats.match_history(REPO_ROOT)
    unattended = {e.commit[:7] for e in events if e.cls == "unattended"}
    assert set(_PILOT) <= unattended
    written = {(e.exe, f"0x{e.start:08X}") for e in events if e.cls == "human-written"}
    assert set(_PHASE5) <= written
    seed = [e for e in events if (e.exe, f"0x{e.start:08X}") in _PHASE5]
    assert {e.commit[:7] for e in seed} == {"58eba4d"}


# ---- fix round 1: a merged status.csv history ----


def _dated(env: dict, seconds: int) -> dict:
    """`env` with author and committer dates fixed, so the date order is known."""
    when = f"{1_800_000_000 + seconds} +0000"
    return {**env, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}


def _head_matched(repo: Path, env: dict) -> set[tuple[str, int]]:
    """HEAD's matched rows, read straight from its status.csv."""
    text = _git(repo, env, "show", "HEAD:config/ufo2p/status.csv")
    return {("ufo2p", int(line.split(",")[0], 16)) for line in text.splitlines()
            if ",matched," in line}  # fmt: skip


def _merged_repo(tmp_path: Path) -> tuple[Path, dict]:
    """status.csv changes on two branches, then a merge. The side branch adds 0x300 (drive);
    main adds 0x108 by hand, dated after the side commit, so the last commit in date order
    lacks the side branch's row. Eight partial rows keep the two edits apart (no conflict)."""
    repo, env = _repo(tmp_path)
    base = {0x100: "matched", **{0x110 + 0x10 * i: "partial" for i in range(8)}}
    _commit(repo, _dated(env, 0), "ufo2p", base, "feat: base", _DRIVE)
    _git(repo, env, "checkout", "-q", "-b", "side")
    _commit(repo, _dated(env, 10), "ufo2p", {**base, 0x300: "matched"}, "feat: side", _DRIVE)
    _git(repo, env, "checkout", "-q", "main")
    _commit(repo, _dated(env, 20), "ufo2p", {**base, 0x108: "matched"}, "feat: main by hand")
    _git(repo, _dated(env, 30), "merge", "-q", "--no-ff", "-m", "merge side", "side")
    return repo, env


def test_a_merged_history_ends_with_heads_tables(tmp_path):
    repo, env = _merged_repo(tmp_path)
    expected = {("ufo2p", 0x100), ("ufo2p", 0x108), ("ufo2p", 0x300)}
    assert _head_matched(repo, env) == expected
    assert reverseapoc.stats.history(repo).matched == expected


def test_a_merged_history_classes_every_match(tmp_path, capsys):
    repo, _ = _merged_repo(tmp_path)
    report = _json(capsys, repo, _empty_log(tmp_path))
    classes = {e["start"]: e["class"] for e in report["events"]}
    assert classes == {"0x00000100": "unattended", "0x00000108": "human-written",
                       "0x00000300": "unattended"}  # fmt: skip
    assert report["classes"] == {"human-hints": 0, "human-written": 1, "tool": 0, "unattended": 2}
    assert report["reverted"] == []


def test_a_revert_on_one_branch_is_not_counted(tmp_path, capsys):
    """Main reverts 0x100; a side commit dated later still holds the row. HEAD (the merge)
    has no 0x100, so it is reverted, not counted."""
    repo, env = _repo(tmp_path)
    base = {0x100: "matched", **{0x110 + 0x10 * i: "partial" for i in range(8)}}
    _commit(repo, _dated(env, 0), "ufo2p", base, "feat: base", _DRIVE)
    _git(repo, env, "checkout", "-q", "-b", "side")
    _commit(repo, _dated(env, 20), "ufo2p", {**base, 0x300: "matched"}, "feat: side", _DRIVE)
    _git(repo, env, "checkout", "-q", "main")
    reverted = {**base, 0x100: "partial"}
    _commit(repo, _dated(env, 10), "ufo2p", reverted, "revert: 0x100")
    _git(repo, _dated(env, 30), "merge", "-q", "--no-ff", "-m", "merge side", "side")
    assert ("ufo2p", 0x100) not in _head_matched(repo, env)
    report = _json(capsys, repo, _empty_log(tmp_path))
    assert report["reverted"] == ["ufo2p 0x00000100"]
    assert report["classes"] == {"human-hints": 0, "human-written": 0, "tool": 0, "unattended": 1}


# ---- Phase 07.2 (D-16, D-22): stats --run and the model x size-bucket table ----


def test_run_selected():
    selected = reverseapoc.stats.run_selected
    assert selected("a", ["a"]) and not selected("ab", ["a"])
    assert selected("spike012-haiku", ["spike012-*"]) and not selected("a", ["spike012-*"])
    assert selected("spike012-", ["spike012-*"])
    assert selected("b", ["a", "b"]) and not selected("c", ["a", "b"])


def _three_runs() -> tuple[dict, ...]:
    return (_on_v3(0x10000, run="a"),
            _attempt_v3(run="spike012-haiku", model_requested="claude-haiku-5-5"),
            _attempt_v3(run="spike012-sonnet", model_requested="claude-sonnet-5-5"))  # fmt: skip


def test_run_filter(tmp_path, capsys):
    """--run keeps the records of the named runs; a trailing `*` names a prefix and the flag
    repeats; an unknown run gives an empty report, not an error."""
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path, *_three_runs())
    config = tmp_path / "config"
    spike = _json(capsys, repo, log, "--run", "spike012-*", config=config)
    assert spike["attempts"]["records"] == 2
    assert set(spike["by_model"]["models"]) == {"claude-haiku-5-5", "claude-sonnet-5-5"}
    assert _json(capsys, repo, log, "--run", "a", config=config)["attempts"]["records"] == 1
    both = _json(capsys, repo, log, "--run", "a", "--run", "spike012-haiku", config=config)
    assert both["attempts"]["records"] == 2
    none = _json(capsys, repo, log, "--run", "nope", config=config)
    assert (none["attempts"]["records"], none["by_model_size"]) == (0, {})
    assert _json(capsys, repo, log, config=config)["attempts"]["records"] == 3


def test_run_filter_keeps_a_landing_of_its_run(tmp_path, capsys):
    """A landing record is kept when its own run or the run it lands from is selected."""
    repo, _ = _repo(tmp_path)
    held = _attempt_v3(run="spike012-haiku", outcome="HOLD_EXACT", hold_run=True)
    landing = {**_landing(0x10010), "from_run": "spike012-haiku"}
    log = _log(tmp_path, held, landing, _attempt_v3(run="other", attempt=2))
    config = tmp_path / "config"
    by_from = _json(capsys, repo, log, "--run", "spike012-*", config=config)
    assert by_from["attempts"]["records"] == 2
    assert by_from["per_match"]["matched_functions"] == 1
    by_own = _json(capsys, repo, log, "--run", "land1", config=config)
    assert by_own["attempts"]["records"] == 1


def test_by_model_size(tmp_path, capsys):
    """Per requested model and size bucket: the distinct functions attempted, matched (a MATCHED
    attempt or landing) and held exact (a HOLD_EXACT attempt); readability sessions are out.
    07.2-06: the hold runs' records are read through `--run`. Quick 261110-f30: Sonnet's
    landing of the 300 B function is matched for Haiku too, which also held it exact."""
    _functions(tmp_path / "config", "ufo2p", {0x10000: 32, 0x10100: 300})
    haiku, sonnet = "claude-haiku-5-5", "claude-sonnet-5-5"
    records = (
        _on_v3(0x10000, model_requested=haiku, outcome="MATCHED"),
        _on_v3(0x10100, model_requested=haiku, outcome="HOLD_EXACT", hold_run=True),
        _on_v3(0x10100, model_requested=haiku, outcome="HOLD_EXACT", hold_run=True, attempt=2),
        _on_v3(0x10000, model_requested=sonnet),
        _on_v3(0x10100, model_requested=sonnet, outcome="HOLD_EXACT", hold_run=True),
        {**_landing(0x10100), "model": sonnet},
        _on_v3(0x10000, model_requested=sonnet, session="readability", outcome="LANDED"),
    )  # fmt: skip
    repo, _ = _repo(tmp_path)
    log, config = _log(tmp_path, *records), tmp_path / "config"
    report = _json(capsys, repo, log, "--run", "night1", config=config)
    small, large = "[0, 64)", "[256, 1024)"
    assert report["by_model_size"] == {
        _arm(haiku): {small: {"attempted": 1, "matched": 1, "hold_exact": 0},
                      large: {"attempted": 1, "matched": 1, "hold_exact": 1}},
        _arm(sonnet): {small: {"attempted": 1, "matched": 0, "hold_exact": 0},
                       large: {"attempted": 1, "matched": 1, "hold_exact": 1}},
    }  # fmt: skip
    assert _run(repo, log, "--run", "night1", config=config) == 0
    lines = capsys.readouterr().out.splitlines()
    block = lines[lines.index("per arm and size:") + 1:][:2]
    assert [line.split(": ")[0].strip() for line in block] == [_arm(haiku), _arm(sonnet)]
    assert "[0, 64) 1 of 1 matched, 0 hold exact" in block[0]


def _arm(model: str, backend: str = "anthropic", harness: str = "claude") -> str:
    """07.2-16 (D-22): the arm key of stats' split by arm."""
    return f"{backend}/{harness}/{model}"


def test_by_model_size_names_an_unsized_function_unknown(tmp_path, capsys):
    report = _report(capsys, tmp_path, _on_v3(0x10000))
    assert report["by_model_size"] == {
        _arm("claude-opus-5-5"): {"unknown": {"attempted": 1, "matched": 0, "hold_exact": 0}}}


def test_run_filter_uses_run_outcomes(tmp_path, capsys):
    """With --run, `matched` is the runs' own logged matches, not the git history of other
    runs; the class lines still come from git."""
    repo, env = _repo(tmp_path)
    _commit(repo, env, "ufo2p", {0x10000: "matched"}, "feat: an earlier night's match", _DRIVE)
    log = _log(tmp_path, _on_v3(0x10000, run="a"))
    config = tmp_path / "config"
    assert _json(capsys, repo, log, config=config)["per_match"]["matched_functions"] == 1
    mine = _json(capsys, repo, log, "--run", "a", config=config)
    assert mine["per_match"]["matched_functions"] == 0
    assert mine["classes"]["unattended"] == 1


def test_help_lists_run(capsys):
    with pytest.raises(SystemExit):
        cli.main(["stats", "--help"])
    out = capsys.readouterr().out
    assert "--run" in out and "*" in out


def _hold_runs() -> tuple[dict, ...]:
    """An ordinary night's attempt and two hold-run attempts (07.2-06, D-17)."""
    haiku = "claude-haiku-5-5"
    return (_on_v3(0x10000, run="night1", cost_usd=0.25),
            _on_v3(0x10100, run="spike012-haiku", model_requested=haiku, outcome="HOLD_EXACT",
                   hold_run=True, cost_usd=0.10),
            _on_v3(0x10200, run="spike012-haiku", model_requested=haiku, hold_run=True,
                   cost_usd=0.40))  # fmt: skip


def test_default_report_leaves_hold_runs_out(tmp_path, capsys):
    """D-17: without --run, a hold run's attempts are not attempted and add nothing to the sums
    or the splits."""
    repo, _ = _repo(tmp_path)
    report = _json(capsys, repo, _log(tmp_path, *_hold_runs()), config=tmp_path / "config")
    assert (report["attempts"]["records"], report["attempts"]["sessions"]) == (1, 1)
    assert report["totals"]["cost_usd"] == "0.25"
    assert [b["attempted"] for b in report["by_size"] if b["attempted"]] == [1]
    assert set(report["by_model"]["models"]) == {"claude-opus-5-5"}
    assert set(report["by_model_size"]) == {_arm("claude-opus-5-5")}
    assert set(report["by_arm"]) == {_arm("claude-opus-5-5")}


def test_run_filter_keeps_hold_runs(tmp_path, capsys):
    """`--run spike012-*`: the hold runs' attempts are in, HOLD_EXACT under hold_exact."""
    repo, _ = _repo(tmp_path)
    report = _json(capsys, repo, _log(tmp_path, *_hold_runs()), "--run", "spike012-*",
                   config=tmp_path / "config")  # fmt: skip
    assert (report["attempts"]["records"], report["attempts"]["sessions"]) == (2, 2)
    assert report["totals"]["cost_usd"] == "0.50"
    cells = report["by_model_size"][_arm("claude-haiku-5-5")]["unknown"]
    assert cells == {"attempted": 2, "matched": 0, "hold_exact": 1}


# ---- 07.2-16 (D-22): stats --run splits by arm ----

GEMINI = "gemini-3.8-flash"


def _arm_runs() -> tuple[dict, ...]:
    """A multi-arm night: two Gemini arms that share the model id (agy on Google, the Claude
    harness on OpenRouter), a Haiku arm with a match and its landing, plus a v1 and a v2 record
    of Opus."""
    agy = {"backend": "google", "harness": "agy", "model_requested": GEMINI, "hold_run": True}
    routed = {"backend": "openrouter", "harness": "claude", "model_requested": GEMINI,
              "hold_run": True}  # fmt: skip
    haiku = "claude-haiku-5-5"
    return (
        _on_v3(0x10000, run="spike012-gemini-flash", outcome="HOLD_EXACT", cost_usd=0.0, **agy),
        _on_v3(0x10100, run="spike012-gemini-flash", cost_usd=0.0, **agy),
        _on_v3(0x10000, run="spike012-gemini-or", cost_usd=0.5, **routed),
        _on_v3(0x10200, run="spike012-haiku", model_requested=haiku, outcome="HOLD_EXACT",
               hold_run=True, cost_usd=0.1),
        {**_landing(0x10200), "run": "spike012-land", "from_run": "spike012-haiku",
         "model": haiku},
        _attempt_v2(run="spike012-v2"),
        _attempt_v1(run="spike012-v1"),
    )  # fmt: skip


def test_by_arm(tmp_path, capsys):
    """D-22: `stats --run spike012-*` splits by arm, keyed `backend/harness/model`: arms that
    share a model id but differ in backend or harness are two arms. Each holds the distinct
    functions attempted, matched (an attempt or a landing credited to that arm) and held exact,
    and its tokens and cost; v1 and v2 records group under anthropic/claude/<model>."""
    repo, _ = _repo(tmp_path)
    log, config = _log(tmp_path, *_arm_runs()), tmp_path / "config"
    report = _json(capsys, repo, log, "--run", "spike012-*", config=config)
    one = {"input": 10, "output": 20, "cache_read": 30, "cache_creation": 40}
    two = {key: 2 * value for key, value in one.items()}
    assert report["by_arm"] == {
        _arm(GEMINI, "google", "agy"): {"attempted": 2, "matched": 0, "hold_exact": 1,
                                         "tokens": two, "cost_usd": "0.00"},
        _arm("claude-haiku-5-5"): {"attempted": 1, "matched": 1, "hold_exact": 1,
                                   "tokens": one, "cost_usd": "0.10"},
        _arm("claude-opus-5-5"): {"attempted": 1, "matched": 0, "hold_exact": 0,
                                  "tokens": two, "cost_usd": "0.50"},
        _arm(GEMINI, "openrouter", "claude"): {"attempted": 1, "matched": 0, "hold_exact": 0,
                                                "tokens": one, "cost_usd": "0.50"},
    }  # fmt: skip
    assert list(report["by_arm"]) == sorted(report["by_arm"])
    assert _run(repo, log, "--run", "spike012-*", config=config) == 0
    lines = capsys.readouterr().out.splitlines()
    block = lines[lines.index("per arm:") + 1:][:4]
    assert [line.split(": ")[0].strip() for line in block] == list(report["by_arm"])
    assert block[2] == (f"  {_arm(GEMINI, 'google', 'agy')}: attempted 2, matched 0, hold exact "
                        "1, tokens input 20, output 40, cache_read 60, cache_creation 80, "
                        "cost $0.00")  # fmt: skip


def test_a_resumed_hold_function_counts_once_per_arm(tmp_path, capsys):
    """Owner approval 2026-11-10 (hold resume): an arm's uncounted attempt of a function (GAVE_UP
    guardrail, attempt 1) and its redo (HOLD_EXACT, attempt 2) are two sessions, but one
    function attempted and held exact, in the split by arm and in the comparison."""
    haiku, run = "claude-haiku-5-5", "spike012-claude-haiku-5-5"
    mine = {"run": run, "model_requested": haiku, "hold_run": True}
    records = (_on_v3(0x10000, outcome="GAVE_UP", abort_reason="guardrail", **mine),
               _on_v3(0x10000, outcome="HOLD_EXACT", attempt=2, **mine))  # fmt: skip
    repo, _ = _repo(tmp_path)
    log, config = _log(tmp_path, *records), tmp_path / "config"
    report = _json(capsys, repo, log, "--run", "spike012-*", config=config)
    arm = report["by_arm"][_arm(haiku)]
    assert (arm["attempted"], arm["hold_exact"], arm["matched"]) == (1, 1, 0)
    total = report["comparison"]["arms"][_arm(haiku)]["cells"]["total"]
    assert (total["attempted"], total["exact"], total["sessions"]) == (1, 1, 2)


def test_by_model_size_by_arm(tmp_path, capsys):
    """D-22: the model x size table splits by arm: one model id on two backends is two rows."""
    repo, _ = _repo(tmp_path)
    log, config = _log(tmp_path, *_arm_runs()), tmp_path / "config"
    by_model_size = _json(capsys, repo, log, "--run", "spike012-*",
                          config=config)["by_model_size"]  # fmt: skip
    assert set(by_model_size) == {_arm(GEMINI, "google", "agy"),
                                  _arm(GEMINI, "openrouter", "claude"),
                                  _arm("claude-haiku-5-5"), _arm("claude-opus-5-5")}  # fmt: skip
    assert by_model_size[_arm(GEMINI, "google", "agy")] == {
        "unknown": {"attempted": 2, "matched": 0, "hold_exact": 1}}
    assert by_model_size[_arm("claude-haiku-5-5")] == {
        "unknown": {"attempted": 1, "matched": 1, "hold_exact": 1}}


def test_by_arm_of_no_run_is_empty(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path, *_arm_runs())
    report = _json(capsys, repo, log, "--run", "nonexistent-*", config=tmp_path / "config")
    assert report["by_arm"] == {}
    assert _run(repo, log, "--run", "nonexistent-*", config=tmp_path / "config") == 0
    assert "per arm: none" in capsys.readouterr().out.splitlines()


# ---- quick 261110-f30 (spike 012, owner ruling 2026-11-10): the comparison table ----

HAIKU = "claude-haiku-5-5"
SONNET = "claude-sonnet-5-5"
COLUMNS = ["under 64 B", "64 to 255 B", "256 B and up", "total"]
SMALL, MIDDLE, LARGE, TOTAL = COLUMNS
SUBSCRIPTION_WORDS = ("real paid $0.00: a subscription arm (the Claude Code login, ChatGPT Plus "
                      "or Google AI Plus) pays no per-token price")  # fmt: skip
_TOKEN_KINDS = ("input", "output", "cache_read", "cache_creation")


def _tok(i: int = 0, o: int = 0, r: int = 0, c: int = 0) -> dict:
    return {"input": i, "output": o, "cache_read": r, "cache_creation": c}


def _plus(*tokens: dict) -> dict:
    return {k: sum(t[k] for t in tokens) for k in _TOKEN_KINDS}


def _api(tokens: dict, price) -> Decimal:
    """The API-equivalent by plain arithmetic over the loaded Price's fields."""
    total = sum(Decimal(tokens[k]) * Decimal(str(getattr(price, k))) for k in _TOKEN_KINDS)
    return total / 1_000_000


def _usd(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01")))


def _hk(start: int, **change) -> dict:
    """A Haiku v3 attempt of a spike012 hold run."""
    fields = {"run": "spike012-haiku", "model_requested": HAIKU, "model": HAIKU,
              "hold_run": True}  # fmt: skip
    fields.update(change)
    return _on_v3(start, **fields)


DEEPSEEK_ARM = {"backend": "openrouter", "harness": "claude", "model_requested": DEEPSEEK_MODEL,
                "model": DEEPSEEK_MODEL, "cost_source": "estimate"}  # fmt: skip
LOCAL_ARM = {"backend": "local", "harness": "claude", "model_requested": "qwen3.6-35b-a3b",
             "model": "qwen3.6-35b-a3b", "cost_source": "estimate"}  # fmt: skip
T1, T2, T3, T4 = (_tok(1_000_000, 200_000, 3_000_000, 400_000), _tok(500_000, 100_000),
                  _tok(2_000_000, 300_000, 1_000_000, 100_000), _tok(100_000, 10_000))  # fmt: skip
TD = _tok(2_000_000, 500_000, 1_000_000)


def _spike_records() -> tuple[dict, ...]:
    """Haiku: HOLD_EXACT at 32 B, PARTIAL and (on an ordinary night) MATCHED at 100 B, PARTIAL
    at 300 B; deepseek-flash: HOLD_EXACT at 300 B."""
    return (
        _hk(0x10000, outcome="HOLD_EXACT", tokens=T1, turns=5, duration_ms=60_000),
        _hk(0x10100, outcome="PARTIAL", tokens=T2, turns=4, duration_ms=30_000),
        _hk(0x10100, outcome="MATCHED", tokens=T3, turns=6, duration_ms=90_000,
            run="spike012-night", hold_run=False, attempt=2),
        _hk(0x10200, outcome="PARTIAL", tokens=T4, turns=2, duration_ms=10_000),
        _on_v3(0x10200, run="spike012-deepseek", outcome="HOLD_EXACT", hold_run=True, tokens=TD,
               turns=7, duration_ms=120_000, **DEEPSEEK_ARM),
    )  # fmt: skip


def _spike(tmp_path: Path, *records: dict, sizes: dict | None = None) -> tuple[Path, Path, Path]:
    config = tmp_path / "config"
    _functions(config, "ufo2p", {0x10000: 32, 0x10100: 100, 0x10200: 300} if sizes is None
               else sizes)  # fmt: skip
    repo, _ = _repo(tmp_path)
    return repo, _log(tmp_path, *records), config


def _cell(cell: dict) -> dict:
    keep = ("attempted", "exact", "hold_exact", "matched", "sessions", "turns", "wall_ms",
            "tokens")  # fmt: skip
    return {k: cell[k] for k in keep}


def test_comparison_row_per_arm(tmp_path, capsys):
    """The tracer: one row per arm over every selected run, the three STRATA size columns and
    a total; API-equivalent is the tokens at the arm's list price, real paid 0 on a
    subscription arm and the API-equivalent on a metered one."""
    from reverseapoc import backends

    repo, log, config = _spike(tmp_path, *_spike_records())
    comparison = _json(capsys, repo, log, "--run", "spike012-*", config=config)["comparison"]
    assert comparison["columns"] == COLUMNS
    haiku_key, deepseek_key = _arm(HAIKU), _arm(DEEPSEEK_MODEL, "openrouter")
    assert list(comparison["arms"]) == sorted([haiku_key, deepseek_key])
    haiku = comparison["arms"][haiku_key]
    assert (haiku["arm"], haiku["billing"]) == (HAIKU, "subscription")
    cells = haiku["cells"]
    zero = {"attempted": 0, "exact": 0, "hold_exact": 0, "matched": 0, "sessions": 0, "turns": 0,
            "wall_ms": 0, "tokens": _tok()}  # fmt: skip
    assert _cell(cells[SMALL]) == {"attempted": 1, "exact": 1, "hold_exact": 1, "matched": 0,
                                   "sessions": 1, "turns": 5, "wall_ms": 60_000, "tokens": T1}
    assert _cell(cells[MIDDLE]) == {"attempted": 1, "exact": 1, "hold_exact": 0, "matched": 1,
                                    "sessions": 2, "turns": 10, "wall_ms": 120_000,
                                    "tokens": _plus(T2, T3)}  # fmt: skip
    assert _cell(cells[LARGE]) == {"attempted": 1, "exact": 0, "hold_exact": 0, "matched": 0,
                                   "sessions": 1, "turns": 2, "wall_ms": 10_000, "tokens": T4}
    assert _cell(cells[TOTAL]) == {"attempted": 3, "exact": 2, "hold_exact": 1, "matched": 1,
                                   "sessions": 4, "turns": 17, "wall_ms": 190_000,
                                   "tokens": _plus(T1, T2, T3, T4)}  # fmt: skip
    arms = backends.load_arms()
    price = arms[HAIKU].list_price
    for column, tokens in ((SMALL, T1), (MIDDLE, _plus(T2, T3)), (TOTAL, _plus(T1, T2, T3, T4))):
        assert cells[column]["api_usd"] == _usd(_api(tokens, price)), column
        assert cells[column]["paid_usd"] == "0.00", column
    deepseek = comparison["arms"][deepseek_key]
    assert (deepseek["arm"], deepseek["billing"]) == ("deepseek-flash", "metered")
    total = deepseek["cells"][TOTAL]
    assert _cell(total) == {"attempted": 1, "exact": 1, "hold_exact": 1, "matched": 0,
                            "sessions": 1, "turns": 7, "wall_ms": 120_000, "tokens": TD}
    assert total["api_usd"] == _usd(_api(TD, arms["deepseek-flash"].prices))
    assert total["paid_usd"] == total["api_usd"] != "0.00"
    assert _cell(deepseek["cells"][SMALL]) == zero


def _block(out: str) -> list[str]:
    """The comparison's title line and the indented lines under it."""
    lines = out.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("comparison per arm"))
    end = next((i for i in range(start + 1, len(lines)) if not lines[i].startswith("  ")),
               len(lines))  # fmt: skip
    return lines[start:end]


def test_comparison_text(tmp_path, capsys):
    """The text: the title, one head line per arm with the real-paid case in words, then one
    line per column."""
    local = _on_v3(0x10000, run="spike012-qwen-local", hold_run=True, tokens=_tok(1000),
                   **LOCAL_ARM)  # fmt: skip
    repo, log, config = _spike(tmp_path, *_spike_records(), local)
    assert _run(repo, log, "--run", "spike012-*", config=config) == 0
    block = _block(capsys.readouterr().out)
    assert block[0] == ("comparison per arm (columns: under 64 B, 64 to 255 B, 256 B and up, "
                        "total; API-equivalent: tokens at the arm's list price):")  # fmt: skip
    heads = [line for line in block if line.startswith("  ") and not line.startswith("    ")]
    assert heads == [
        f"  {_arm(HAIKU)} ({HAIKU}, subscription): {SUBSCRIPTION_WORDS}",
        f"  {_arm('qwen3.6-35b-a3b', 'local')} (qwen-local, free): real paid $0.00: a local arm "
        "pays nothing",
        f"  {_arm(DEEPSEEK_MODEL, 'openrouter')} (deepseek-flash, metered): real paid: its "
        "tokens at its list price (a metered arm)",
    ]  # fmt: skip
    assert len(block) == 1 + 3 * (1 + len(COLUMNS))
    deepseek = block[block.index(heads[2]) + 1:][:len(COLUMNS)]
    assert [line.split(":")[0].strip() for line in deepseek] == COLUMNS
    assert deepseek[2] == (
        "    256 B and up: attempted 1, exact 1 (hold exact 1, matched 0), sessions 1, turns 7, "
        "wall 2.0 min, tokens input 2000000, output 500000, cache_read 1000000, cache_creation "
        "0, API-equivalent $1.50, real paid $1.50, per try no saved checks, exact per "
        "API-equivalent $ 0.67, per wall hour 30.00, per million tokens 0.29")  # fmt: skip
    assert deepseek[0].endswith("per try no saved checks, exact per API-equivalent $ n/a, "
                                "per wall hour n/a, per million tokens n/a")  # fmt: skip


def test_comparison_per_try_rates(tmp_path, capsys):
    """Per-try rates from the attempts' saved checks.jsonl, by causes' own rule; an arm with
    no saved evidence has none."""
    held = _hk(0x10000, outcome="HOLD_EXACT")
    other = _on_v3(0x10000, run="spike012-sonnet", model_requested=SONNET, model=SONNET,
                   hold_run=True)  # fmt: skip
    repo, log, config = _spike(tmp_path, held, other)
    checks = repo / "build" / "driver" / "spike012-haiku" / "ufo2p" / "func_00010000"
    lines = [{"sweep": False, "exit": 2}, {"sweep": False, "exit": 1},
             {"sweep": False, "exit": 0}, {"sweep": True, "exit": 0}]  # fmt: skip
    _write(checks / "attempt-1" / "checks.jsonl", "".join(json.dumps(x) + "\n" for x in lines))
    arms = _json(capsys, repo, log, "--run", "spike012-*", config=config)["comparison"]["arms"]
    per_try = arms[_arm(HAIKU)]["cells"][SMALL]["per_try"]
    assert (per_try["checks"], per_try["sweeps"], per_try["malformed"]) == (3, 1, 0)
    assert [per_try[f"{k}_percent"] for k in ("build_failure", "mismatch", "match")] == [
        "33.3"] * 3  # fmt: skip
    assert "run" not in per_try
    assert arms[_arm(HAIKU)]["cells"][TOTAL]["per_try"] == per_try
    none = arms[_arm(SONNET)]["cells"][TOTAL]["per_try"]
    assert none["checks"] == 0
    assert [none[f"{k}_percent"] for k in ("build_failure", "mismatch", "match")] == [None] * 3
    assert _run(repo, log, "--run", "spike012-*", config=config) == 0
    block = _block(capsys.readouterr().out)
    haiku = block[block.index(next(x for x in block if x.startswith(f"  {_arm(HAIKU)}"))) + 1]
    assert "per try (3 checks) build failure 33.3%, mismatch 33.3%, match 33.3%," in haiku
    sonnet = next(x for x in block if x.startswith(f"  {_arm(SONNET)}"))
    assert "per try no saved checks" in block[block.index(sonnet) + 4]


def test_comparison_counts_repeated_checks(tmp_path, capsys):
    """refuse-repeated-check: the checks an attempt answered as repeats (its
    checks/repeats.jsonl) are counted beside the per-try rates, and spend no try."""
    held = _hk(0x10000, outcome="HOLD_EXACT")
    other = _on_v3(0x10000, run="spike012-sonnet", model_requested=SONNET, model=SONNET,
                   hold_run=True)  # fmt: skip
    repo, log, config = _spike(tmp_path, held, other)
    attempt_dir = (repo / "build" / "driver" / "spike012-haiku" / "ufo2p" / "func_00010000"
                   / "attempt-1")  # fmt: skip
    _write(attempt_dir / "checks.jsonl", json.dumps({"sweep": False, "exit": 1}) + "\n")
    _write(attempt_dir / "checks" / "repeats.jsonl", '{"of": 1, "sweep": false}\n' * 2)
    arms = _json(capsys, repo, log, "--run", "spike012-*", config=config)["comparison"]["arms"]
    per_try = arms[_arm(HAIKU)]["cells"][TOTAL]["per_try"]
    assert (per_try["checks"], per_try["repeats"]) == (1, 2)
    assert arms[_arm(SONNET)]["cells"][TOTAL]["per_try"]["repeats"] == 0
    assert _run(repo, log, "--run", "spike012-*", config=config) == 0
    block = _block(capsys.readouterr().out)
    haiku = block[block.index(next(x for x in block if x.startswith(f"  {_arm(HAIKU)}"))) + 1]
    assert "mismatch 100.0%, match 0.0%, repeats 2, exact per" in haiku
    sonnet = next(x for x in block if x.startswith(f"  {_arm(SONNET)}"))
    assert "repeats" not in block[block.index(sonnet) + 4]


def test_comparison_ratios_and_wall(tmp_path, capsys):
    """exact per API-equivalent $, per wall hour and per million tokens, from the unrounded
    figures; wall time from duration_ms, the record's seconds when it is null or absent (v2),
    counted; a zero denominator gives null."""
    from reverseapoc import backends

    tokens = _tok(1_000_000, 0, 1_000_000)
    held = _hk(0x10000, outcome="HOLD_EXACT", tokens=tokens, duration_ms=1_800_000)
    timed_out = _on_v3(0x10100, run="spike012-sonnet", model_requested=SONNET, model=SONNET,
                       hold_run=True, duration_ms=None, cost_source="estimate", seconds=90.0)
    v2 = _on_v2(0x10200, run="spike012-sonnet-v2", model_requested=SONNET, seconds=45.0)
    idle = _on_v3(0x10000, run="spike012-qwen-local", hold_run=True, tokens=_tok(),
                  duration_ms=0, **LOCAL_ARM)  # fmt: skip
    repo, log, config = _spike(tmp_path, held, timed_out, v2, idle)
    arms = _json(capsys, repo, log, "--run", "spike012-*", config=config)["comparison"]["arms"]
    haiku = arms[_arm(HAIKU)]["cells"][TOTAL]
    assert (haiku["exact_per_wall_hour"], haiku["exact_per_mtok"]) == ("2.00", "0.50")
    api = _api(tokens, backends.load_arms()[HAIKU].list_price)
    assert haiku["exact_per_api_usd"] == _usd(Decimal(1) / api)
    assert haiku["wall_estimated_sessions"] == 0
    sonnet = arms[_arm(SONNET)]["cells"][TOTAL]
    assert (sonnet["wall_ms"], sonnet["wall_estimated_sessions"]) == (135_000, 2)
    assert arms[_arm(SONNET)]["cells"][MIDDLE]["wall_ms"] == 90_000
    local = arms[_arm("qwen3.6-35b-a3b", "local")]["cells"][TOTAL]
    assert (local["api_usd"], local["paid_usd"]) == ("0.00", "0.00")
    assert [local[k] for k in ("exact_per_api_usd", "exact_per_wall_hour", "exact_per_mtok")] == [
        None] * 3  # fmt: skip


def test_comparison_unknown_arm(tmp_path, capsys):
    """An arm with no backends.toml entry has no list price: no API-equivalent and no real
    paid figure, and the text says why."""
    gemini = _on_v3(0x10000, run="spike012-gemini", backend="google", harness="agy",
                    model_requested=GEMINI, model=GEMINI, hold_run=True)  # fmt: skip
    repo, log, config = _spike(tmp_path, gemini)
    row = _json(capsys, repo, log, "--run", "spike012-*",
                config=config)["comparison"]["arms"][_arm(GEMINI, "google", "agy")]  # fmt: skip
    assert (row["arm"], row["billing"]) == (None, None)
    total = row["cells"][TOTAL]
    assert (total["api_usd"], total["paid_usd"], total["exact_per_api_usd"]) == (None,) * 3
    assert _run(repo, log, "--run", "spike012-*", config=config) == 0
    block = _block(capsys.readouterr().out)
    assert block[1] == (f"  {_arm(GEMINI, 'google', 'agy')} (no backends.toml arm, no price): "
                        "no list price, so no API-equivalent or real paid figure")  # fmt: skip
    assert "API-equivalent n/a, real paid n/a," in block[2]


def test_comparison_unknown_size(tmp_path, capsys):
    """An attempted function functions.csv does not size adds an `unknown` column before
    `total`; without one there is none."""
    repo, log, config = _spike(tmp_path, _hk(0x10000), _hk(0x10300))
    comparison = _json(capsys, repo, log, "--run", "spike012-*", config=config)["comparison"]
    assert comparison["columns"] == [SMALL, MIDDLE, LARGE, "unknown", TOTAL]
    assert comparison["arms"][_arm(HAIKU)]["cells"]["unknown"]["attempted"] == 1
    sized = _json(capsys, repo, _log(tmp_path, _hk(0x10000), name="sized.jsonl"), "--run",
                  "spike012-*", config=config)["comparison"]  # fmt: skip
    assert sized["columns"] == COLUMNS


def test_comparison_only_with_run(tmp_path, capsys):
    """The default report has no comparison (JSON null, no text line); a --run that selects
    nothing has an empty one."""
    repo, log, config = _spike(tmp_path, *_spike_records())
    assert _json(capsys, repo, log, config=config)["comparison"] is None
    assert _run(repo, log, config=config) == 0
    assert "comparison per arm" not in capsys.readouterr().out
    empty = _json(capsys, repo, log, "--run", "nonexistent-*", config=config)["comparison"]
    assert (empty["columns"], empty["arms"]) == (COLUMNS, {})
    assert _run(repo, log, "--run", "nonexistent-*", config=config) == 0
    assert "comparison per arm: none" in capsys.readouterr().out.splitlines()


def test_comparison_prices_a_subscription_arm_at_list_price(tmp_path, capsys):
    """Task 2: a Codex session records cost 0 on ChatGPT Plus, but the comparison prices its
    tokens at the arm's list price; real paid stays 0."""
    from reverseapoc import backends

    tokens = _tok(3_000_000, 400_000, 2_000_000, 0)
    luna = _on_v3(0x10000, run="spike012-gpt-6-luna", backend="openai", harness="codex",
                  model_requested="gpt-6-luna", model=None, cost_usd=0.0,
                  cost_source="estimate", hold_run=True, outcome="HOLD_EXACT", tokens=tokens)
    repo, log, config = _spike(tmp_path, luna)
    key = _arm("gpt-6-luna", "openai", "codex")
    row = _json(capsys, repo, log, "--run", "spike012-*", config=config)["comparison"]["arms"][key]
    expected = _usd(_api(tokens, backends.load_arms()["gpt-6-luna"].prices))
    assert row["cells"][TOTAL]["api_usd"] == expected and Decimal(expected) > 0
    assert row["cells"][TOTAL]["paid_usd"] == "0.00"
    assert _run(repo, log, "--run", "spike012-*", config=config) == 0
    assert f"  {key} (gpt-6-luna, subscription): {SUBSCRIPTION_WORDS}" in _block(
        capsys.readouterr().out)  # fmt: skip


def test_landing_credited_to_every_holder(tmp_path, capsys):
    """Task 3: a MATCHED landing counts as matched for its own arm and for every arm with a
    HOLD_EXACT attempt of the function among the selected records, never for an arm whose
    attempt was not exact; the function still counts once. The default report leaves the hold
    runs out, so there the landing is its own arm's only."""
    luna_fields = {"backend": "openai", "harness": "codex", "model_requested": "gpt-6-luna",
                   "model": None, "cost_source": "estimate", "cost_usd": 0.0}  # fmt: skip
    records = (
        _hk(0x10000, outcome="HOLD_EXACT"),
        _on_v3(0x10000, run="spike012-gpt-6-luna", outcome="HOLD_EXACT", hold_run=True,
               **luna_fields),
        _on_v3(0x10000, run="spike012-sonnet", model_requested=SONNET, model=SONNET,
               hold_run=True),
        {**_landing(0x10000), "run": "spike012-land", "from_run": "spike012-haiku",
         "model": HAIKU, "start": "0x00010000", "function": "func_00010000"},
    )  # fmt: skip
    repo, log, config = _spike(tmp_path, *records)
    report = _json(capsys, repo, log, "--run", "spike012-*", config=config)
    haiku, luna, sonnet = _arm(HAIKU), _arm("gpt-6-luna", "openai", "codex"), _arm(SONNET)
    assert {arm: report["by_arm"][arm]["matched"] for arm in (haiku, luna, sonnet)} == {
        haiku: 1, luna: 1, sonnet: 0}  # fmt: skip
    for arm in (haiku, luna):
        assert report["by_model_size"][arm]["[0, 64)"]["matched"] == 1, arm
        assert report["comparison"]["arms"][arm]["cells"][TOTAL]["matched"] == 1, arm
        assert report["comparison"]["arms"][arm]["cells"][SMALL]["exact"] == 1, arm
    assert report["by_model_size"][sonnet]["[0, 64)"]["matched"] == 0
    assert report["comparison"]["arms"][sonnet]["cells"][TOTAL]["matched"] == 0
    assert report["per_match"]["matched_functions"] == 1
    default = _json(capsys, repo, log, config=config)
    assert {arm: row["matched"] for arm, row in default["by_arm"].items()} == {haiku: 1}


def test_comparison_arm_table_error(tmp_path, capsys, monkeypatch):
    """A broken backends.toml stops `stats --run` with exit 2 and the table's message."""
    from reverseapoc import backends, stats

    def broken(*_args, **_kwargs):
        raise backends.ArmError("made-up table problem")

    monkeypatch.setattr(stats.backends, "load_arms", broken)
    repo, log, config = _spike(tmp_path, _hk(0x10000))
    assert _run(repo, log, "--run", "x", config=config) == 2
    err = capsys.readouterr().err
    assert "reverseapoc stats: error:" in err and "made-up table problem" in err


# ---- U7 (todo check-budget-from-data): checks to an exact match per size bucket ----


def _checked(start: int, runs: int, outcome: str = "PARTIAL", total: int = 100) -> dict:
    """A v3 matching attempt of the ufo2p function at `start` that used `runs` checks, with
    `total` tokens (all input)."""
    return _on_v3(start, outcome=outcome,
                  check={"runs": runs, "best_percent": 100.0 if outcome != "PARTIAL" else 50.0,
                         "sweep_hit": None, "needs": None},
                  tokens={"input": total, "output": 0, "cache_read": 0,
                          "cache_creation": 0})  # fmt: skip


def _curve_report(capsys, tmp_path: Path) -> dict:
    """Small functions (16 B) and one of 300 B: matched at checks 1, 1, 2 and 10; partial
    sessions at 0, 3 and 25 checks."""
    config = tmp_path / "config"
    _functions(config, "ufo2p", {0x10000: 16, 0x10010: 16, 0x10020: 16, 0x10030: 16,
                                 0x10040: 16, 0x10050: 16, 0x10060: 300})  # fmt: skip
    records = (_checked(0x10000, 1, "MATCHED", 100), _checked(0x10010, 1, "MATCHED", 100),
               _checked(0x10020, 2, "MATCHED", 200), _checked(0x10030, 0, total=50),
               _checked(0x10040, 3, total=150), _checked(0x10050, 25, total=400),
               _checked(0x10060, 10, "MATCHED", 1000))  # fmt: skip
    return _report(capsys, tmp_path, *records, config=config)


def test_check_curves_per_bucket(tmp_path, capsys):
    curves = _curve_report(capsys, tmp_path)["check_curves"]
    small = curves["[0, 64)"]
    assert (small["sessions"], small["exact"]) == (6, 3)
    assert small["exact_at"] == [[1, 2], [2, 1]]  # [checks, sessions], in check order
    assert small["cumulative_percent"] == [[1, "66.7"], [2, "100.0"]]
    assert (small["p50"], small["p95"], small["latest"]) == (1, 2, 2)
    bands = {b["checks"]: b for b in small["bands"]}
    assert list(bands) == ["0", "1-3", "4-6", "7-10", "11-15", "16+"]
    assert (bands["1-3"]["sessions"], bands["1-3"]["exact"]) == (4, 3)
    assert bands["1-3"]["tokens_percent"] == "55.0"  # 550 of the bucket's 1000 tokens
    assert (bands["16+"]["sessions"], bands["16+"]["exact"]) == (1, 0)
    assert bands["16+"]["tokens_percent"] == "40.0"
    assert curves["[256, 1024)"]["exact_at"] == [[10, 1]]
    empty = curves["[64, 256)"]
    assert (empty["sessions"], empty["p50"], empty["latest"]) == (0, None, None)
    assert empty["bands"][0]["tokens_percent"] is None
    total = curves["total"]
    assert (total["sessions"], total["exact"], total["latest"]) == (7, 4, 10)
    assert "unknown" not in curves


def test_check_curves_text(tmp_path, capsys):
    _curve_report(capsys, tmp_path)
    assert _run(tmp_path / "repo", tmp_path / "attempts.jsonl", config=tmp_path / "config") == 0
    out = capsys.readouterr().out
    assert "checks to an exact match per size bucket" in out
    assert ("  [0, 64): 3 exact of 6 sessions; p50 1, p95 2, latest 2; exact by check: "
            "1 66.7%, 2 100.0%") in out
    assert "    sessions by checks used: 0: 1 (0 exact, 5.0% of tokens);" in out
    assert "  [64, 256): no matching session" in out


def test_check_curves_count_a_held_exact_under_run(tmp_path, capsys):
    """A hold run's HOLD_EXACT session is exact too; the default report leaves hold runs out,
    so it shows under `--run`."""
    held = {**_checked(0x10000, 4, "HOLD_EXACT"), "hold_run": True}
    repo, _ = _repo(tmp_path)
    report = _json(capsys, repo, _log(tmp_path, held), "--run", "night1",
                   config=tmp_path / "config")  # fmt: skip
    assert report["check_curves"]["unknown"]["exact_at"] == [[4, 1]]


# ---- todo check-budget-from-data: exit reasons and stages reached per size bucket ----

_GIVEUP_FLAGS = {"category": "flags", "tried": "three shapes", "still_differs": "a frame size",
                 "suspected_cause": "a flag", "best_code": "checks/0001.c"}  # fmt: skip


def _ended(start: int, outcome: str, runs: int, best: float | None, **change) -> dict:
    return _on_v3(start, outcome=outcome, check={"runs": runs, "best_percent": best,
                                                 "sweep_hit": None, "needs": None},
                  **change)  # fmt: skip


def _funnel_report(capsys, tmp_path: Path) -> dict:
    """Eight 16-byte functions, one session each, and one of 300 B (one partial session)."""
    config = tmp_path / "config"
    _functions(config, "ufo2p", {**{0x10000 + 0x10 * i: 16 for i in range(8)}, 0x10100: 300})
    budget = reverseapoc.attempt.CHECK_BUDGET
    records = (_ended(0x10000, "MATCHED", 1, 100.0), _ended(0x10010, "PARTIAL", 0, None),
               _ended(0x10020, "PARTIAL", 2, None), _ended(0x10030, "PARTIAL", budget, 96.0),
               _ended(0x10040, "PARTIAL", 3, 85.0, abort_reason="timeout"),
               _ended(0x10050, "GAVE_UP", 4, 50.0, giveup=_GIVEUP_FLAGS),
               _ended(0x10060, "GAVE_UP", 2, 81.0),
               _ended(0x10070, "GAVE_UP", 1, 70.0, abort_reason="guardrail"),
               _ended(0x10100, "PARTIAL", 5, 60.0))  # fmt: skip
    return _report(capsys, tmp_path, *records, config=config)


def test_funnel_stages_and_exits_per_bucket(tmp_path, capsys):
    funnel = _funnel_report(capsys, tmp_path)["funnel"]
    small = funnel["[0, 64)"]
    assert small["sessions"] == 8
    assert small["stages"] == {"checked": 7, "compiled": 6, "best_80": 4, "best_95": 2,
                               "exact": 1}  # fmt: skip
    assert small["exits"] == [["partial under 15 checks", 2], ["abort (guardrail)", 1],
                              ["abort (timeout)", 1], ["exact", 1],
                              ["gave up (flags)", 1], ["gave up (no category)", 1],
                              ["partial at 15+ checks", 1]]  # fmt: skip
    assert funnel["[256, 1024)"]["exits"] == [["partial under 15 checks", 1]]
    assert funnel["[64, 256)"] == {"sessions": 0, "stages": {
        "checked": 0, "compiled": 0, "best_80": 0, "best_95": 0, "exact": 0}, "exits": []}
    assert funnel["total"]["sessions"] == 9 and funnel["total"]["stages"]["compiled"] == 7
    assert "unknown" not in funnel


def test_funnel_text(tmp_path, capsys):
    _funnel_report(capsys, tmp_path)
    assert _run(tmp_path / "repo", tmp_path / "attempts.jsonl", config=tmp_path / "config") == 0
    out = capsys.readouterr().out
    assert "exit reasons and stages reached per size bucket" in out
    assert ("  [0, 64): 8 sessions; reached: checked 7, compiled 6, 80+ 4, 95+ 2, exact 1; "
            "exits: partial under 15 checks 2, abort (guardrail) 1, abort (timeout) 1, "
            "exact 1, gave up (flags) 1, gave up (no category) 1, "
            "partial at 15+ checks 1") in out  # fmt: skip
    assert "  [64, 256): no matching session" in out


# ---- U7 (todo errata-ledger): progress/errata.toml, applied and listed ----


def _errata(log_dir: Path, text: str) -> None:
    """The ledger next to the attempt log (_log writes it under tmp_path)."""
    _write(log_dir / "errata.toml", text)


_COST_ERRATUM = """
[[correction]]
run = "night1"
field = "cost_usd"
old = 0.25
new = 1.5
reason = "the CLI's figure was a made-up undercount"
date = "2026-11-18"

[[correction]]
run = "night1"
field = "check.runs"
old = 2
new = 3
reason = "a sweep went unlogged"
date = "2026-11-18"
"""


def test_errata_applied_and_listed_under_run(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    _errata(tmp_path, _COST_ERRATUM)
    log = _log(tmp_path, _on_v3(0x10000), _on_v3(0x10010, run="night2"))
    report = _json(capsys, repo, log, "--run", "night1", config=tmp_path / "config")
    assert report["totals"]["cost_usd"] == "1.50"
    assert report["check_curves"]["total"]["bands"][1]["sessions"] == 1  # 3 checks: 1-3
    assert report["errata"] == [
        {"run": "night1", "field": "cost_usd", "old": 0.25, "new": 1.5,
         "reason": "the CLI's figure was a made-up undercount", "date": "2026-11-18",
         "records": 1},
        {"run": "night1", "field": "check.runs", "old": 2, "new": 3,
         "reason": "a sweep went unlogged", "date": "2026-11-18", "records": 1},
    ]  # fmt: skip
    assert _run(repo, log, "--run", "night1", config=tmp_path / "config") == 0
    out = capsys.readouterr().out
    assert "errata applied (errata.toml next to the attempt log):" in out
    assert ("  night1 cost_usd: 0.25 -> 1.5 on 1 record (2026-11-18): the CLI's figure was a "
            "made-up undercount") in out  # fmt: skip


def test_errata_of_an_unselected_run_are_not_listed(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    _errata(tmp_path, _COST_ERRATUM)
    log = _log(tmp_path, _on_v3(0x10000), _on_v3(0x10010, run="night2"))
    report = _json(capsys, repo, log, "--run", "night2", config=tmp_path / "config")
    assert report["errata"] == []
    assert report["totals"]["cost_usd"] == "0.25"
    assert _run(repo, log, "--run", "night2", config=tmp_path / "config") == 0
    assert "errata applied: none" in capsys.readouterr().out


def test_no_ledger_no_errata(tmp_path, capsys):
    assert _report(capsys, tmp_path, _on_v3(0x10000))["errata"] == []


def test_the_ledger_is_read_next_to_the_log(tmp_path, capsys):
    """A ledger in the repo does not apply to a --log elsewhere (its corrections would match
    nothing there)."""
    repo, _ = _repo(tmp_path)
    _write(repo / "progress" / "errata.toml", _COST_ERRATUM)
    other = tmp_path / "elsewhere"
    other.mkdir()
    log = _log(other, _on_v3(0x10000, run="night9"))
    assert _json(capsys, repo, log, config=tmp_path / "config")["errata"] == []


def test_errata_of_records_the_report_leaves_out_are_not_listed(tmp_path, capsys):
    """The default report leaves hold runs out, so it lists no correction of one."""
    repo, _ = _repo(tmp_path)
    _errata(tmp_path, _COST_ERRATUM)
    log = _log(tmp_path, _on_v3(0x10000, hold_run=True))
    assert _json(capsys, repo, log, config=tmp_path / "config")["errata"] == []
    assert len(_json(capsys, repo, log, "--run", "night1",
                     config=tmp_path / "config")["errata"]) == 2  # fmt: skip


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (_COST_ERRATUM.replace("old = 0.25", "old = 0.5"), "changes no record"),
        (_COST_ERRATUM.replace("new = 3", "new = -1"), "fails its schema"),
        (_COST_ERRATUM.replace('reason = "a sweep went unlogged"\n', ""), "reason"),
        (_COST_ERRATUM.replace('date = "2026-11-18"\n', 'date = "18 Nov"\n', 1), "date"),
        (_COST_ERRATUM + 'extra = "x"\n', "extra"),
        ("[[correction]\n", "not TOML"),
    ],
    ids=["stale", "breaks-schema", "no-reason", "bad-date", "unknown-key", "not-toml"],
)
def test_a_bad_erratum_is_refused(tmp_path, capsys, text, message):
    repo, _ = _repo(tmp_path)
    _errata(tmp_path, text)
    assert _run(repo, _log(tmp_path, _on_v3(0x10000)), "--run", "night1",
                config=tmp_path / "config") == 2  # fmt: skip
    err = capsys.readouterr().err
    assert "errata.toml" in err and message in err


def test_committed_errata_ledger_reads():
    errata = reverseapoc.stats.read_errata(REPO_ROOT / "progress" / reverseapoc.stats.ERRATA)
    records = reverseapoc.stats.read_attempts(REPO_ROOT / ATTEMPT_LOG)
    reverseapoc.stats.apply_errata(records, errata)  # every entry still changes a record


# ---- U7 (todo held-benchmark-statistics): stats --compare RUN_A RUN_B ----


def _paired_log(tmp_path: Path) -> Path:
    """Run A: 9 functions, none exact. Run B: 8 of them and one more, 6 of the 8 shared exact
    (HOLD_EXACT twice in one function counts once), the extra one exact too."""
    a = [_on_v3(0x10000 + 16 * i, run="held-a", hold_run=True) for i in range(9)]
    b = [_on_v3(0x10000 + 16 * i, run="held-b", hold_run=True,
                outcome="HOLD_EXACT" if i < 6 else "PARTIAL") for i in range(8)]  # fmt: skip
    b += [_on_v3(0x10000, run="held-b", hold_run=True, outcome="HOLD_EXACT", attempt=2),
          _on_v3(0x20000, run="held-b", hold_run=True, outcome="HOLD_EXACT")]  # fmt: skip
    return _log(tmp_path, *a, *b, _on_v3(0x10000, run="other", outcome="MATCHED"))


def test_compare_intervals_and_mcnemar(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    doc = _json(capsys, repo, _paired_log(tmp_path), "--compare", "held-a", "held-b",
                config=tmp_path / "config")  # fmt: skip
    assert (doc["a"]["functions"], doc["a"]["exact"]) == (9, 0)
    assert (doc["b"]["functions"], doc["b"]["exact"]) == (9, 7)
    assert doc["a"]["arms"] == ["anthropic/claude/claude-opus-5-5"]
    paired = doc["paired"]
    assert paired["functions"] == 8
    assert (paired["both"], paired["a_only"], paired["b_only"], paired["neither"]) == (0, 0, 6, 2)
    assert paired["a"]["wilson_percent"] == ["0.0", "32.4"]  # 0 of 8
    assert paired["b"]["wilson_percent"] == ["40.9", "92.9"]  # 6 of 8
    assert paired["mcnemar_p"] == "0.0312"  # 2 * (1/2)^6


def test_compare_text(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    assert _run(repo, _paired_log(tmp_path), "--compare", "held-a", "held-b",
                config=tmp_path / "config") == 0  # fmt: skip
    out = capsys.readouterr().out
    assert "  A held-a (anthropic/claude/claude-opus-5-5): 0 exact of 9 functions, 0.0% " in out
    assert ("paired A and B: 8 functions both runs finished; both exact 0, A only 0, B only 6, "
            "neither 2") in out
    assert "  B: 6 exact of 8, 75.0% [40.9%, 92.9%]" in out
    assert ("exact McNemar test (two-sided, 6 discordant pairs): p = 0.0312, Holm p = 0.0312 "
            "(Holm-Bonferroni over 1 pair)") in out


def test_compare_without_discordant_pairs_is_p_one(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path, _on_v3(0x10000, run="x"), _on_v3(0x10000, run="y"))
    doc = _json(capsys, repo, log, "--compare", "x", "y", config=tmp_path / "config")
    assert doc["paired"]["mcnemar_p"] == "1.0000"


def test_compare_an_unknown_run_is_refused(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    assert _run(repo, _paired_log(tmp_path), "--compare", "held-a", "nowhere",
                config=tmp_path / "config") == 2  # fmt: skip
    assert "nowhere" in capsys.readouterr().err


def test_compare_is_not_combined_with_run(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    with pytest.raises(SystemExit):
        _run(repo, _paired_log(tmp_path), "--compare", "held-a", "held-b", "--run", "held-a")


def test_wilson_and_mcnemar_values():
    from reverseapoc.stats import mcnemar_exact, wilson

    assert wilson(0, 0) is None
    low, high = wilson(1, 2)
    assert abs(low - 0.0945) < 1e-4 and abs(high - 0.9055) < 1e-4
    assert mcnemar_exact(0, 0) == 1.0
    assert mcnemar_exact(1, 4) == 0.375  # 2 * (1 + 5) / 32
    assert mcnemar_exact(5, 0) == 0.0625


# ---- quick 261119-bho (RULINGS "Held comparisons"): finished picks, Holm across pairs ----

_COPILOT = {"harness": "copilot", "backend": "github", "credits": 2.0}


def _held(start: int, **change) -> dict:
    return _on_v3(start, hold_run=True, **change)


def _cut_log(tmp_path: Path) -> Path:
    """Run A finishes 0x10000 (timeout), 0x10010 (lint) and 0x10020 (a Copilot session a denied
    write ended), and is cut short on 0x10030 (guardrail) and 0x10040 (tool); run B finishes
    0x10000 to 0x10040, exact on 0x10000, and never reaches 0x10050, which A finishes exact."""
    a = [_held(0x10000, run="a", abort_reason="timeout"),
         _held(0x10010, run="a", abort_reason="lint"),
         _held(0x10020, run="a", outcome="GAVE_UP", abort_reason="guardrail", hook_blocks=1,
               **_COPILOT),
         _held(0x10030, run="a", outcome="GAVE_UP", abort_reason="guardrail"),
         _held(0x10040, run="a", outcome="GAVE_UP", abort_reason="tool"),
         _held(0x10050, run="a", outcome="HOLD_EXACT")]  # fmt: skip
    b = [_held(0x10000 + 16 * i, run="b", outcome="HOLD_EXACT" if i == 0 else "PARTIAL")
         for i in range(5)]  # fmt: skip
    return _log(tmp_path, *a, *b)


def test_compare_pairs_only_picks_both_runs_finished(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    doc = _json(capsys, repo, _cut_log(tmp_path), "--compare", "a", "b",
                config=tmp_path / "config")  # fmt: skip
    assert (doc["a"]["functions"], doc["a"]["exact"]) == (4, 1)  # 0x10030 and 0x10040 cut
    assert (doc["b"]["functions"], doc["b"]["exact"]) == (5, 1)
    paired = doc["paired"]
    assert paired["functions"] == 3
    assert (paired["both"], paired["a_only"], paired["b_only"], paired["neither"]) == (0, 0, 1, 2)
    assert paired["left_out"] == {"functions": 3,
                                  "a": {"cut_short": 2, "no_record": 0},
                                  "b": {"cut_short": 0, "no_record": 1}}  # fmt: skip


def test_compare_a_copilot_guardrail_without_a_refused_call_is_cut_short(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path,
               _held(0x10000, run="a", outcome="GAVE_UP", abort_reason="guardrail",
                     hook_blocks=0, **_COPILOT),
               _held(0x10000, run="b"))  # fmt: skip
    doc = _json(capsys, repo, log, "--compare", "a", "b", config=tmp_path / "config")
    assert doc["paired"]["functions"] == 0
    assert doc["paired"]["left_out"]["a"] == {"cut_short": 1, "no_record": 0}


def test_compare_a_finished_record_beside_a_cut_one_finishes_the_pick(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path,
               _held(0x10000, run="a", outcome="GAVE_UP", abort_reason="guardrail"),
               _held(0x10000, run="a", attempt=2, outcome="HOLD_EXACT"),
               _held(0x10000, run="b"))  # fmt: skip
    paired = _json(capsys, repo, log, "--compare", "a", "b", config=tmp_path / "config")["paired"]
    assert (paired["functions"], paired["a_only"]) == (1, 1)
    assert paired["left_out"]["functions"] == 0


def test_two_runs_give_a_holm_p_equal_to_the_raw_p(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    doc = _json(capsys, repo, _paired_log(tmp_path), "--compare", "held-a", "held-b",
                config=tmp_path / "config")  # fmt: skip
    assert doc["paired"]["holm_p"] == doc["paired"]["mcnemar_p"] == "0.0312"
    assert [pair["paired"] for pair in doc["pairs"]] == [doc["paired"]]
    assert [side["run"] for side in doc["runs"]] == ["held-a", "held-b"]


def _three_run_log(tmp_path: Path) -> Path:
    """Eight picks every run finishes: A none exact, B exact on 0-5, C exact on 0-4."""
    records = [_on_v3(0x10000 + 16 * i, run=run, hold_run=True,
                      outcome="HOLD_EXACT" if i < exact else "PARTIAL")
               for run, exact in (("a", 0), ("b", 6), ("c", 5)) for i in range(8)]  # fmt: skip
    return _log(tmp_path, *records)


def test_compare_three_runs_holm_adjusts_every_pair(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    doc = _json(capsys, repo, _three_run_log(tmp_path), "--compare", "a", "b", "c",
                config=tmp_path / "config")  # fmt: skip
    assert "paired" not in doc and "a" not in doc
    assert [(p["a"]["run"], p["b"]["run"]) for p in doc["pairs"]] == [
        ("a", "b"), ("a", "c"), ("b", "c")]
    assert [(p["paired"]["a_only"], p["paired"]["b_only"]) for p in doc["pairs"]] == [
        (0, 6), (0, 5), (1, 0)]
    assert [p["paired"]["mcnemar_p"] for p in doc["pairs"]] == ["0.0312", "0.0625", "1.0000"]
    # Holm over 3: 3 x 0.03125, then max(that, 2 x 0.0625), then max(that, 1 x 1)
    assert [p["paired"]["holm_p"] for p in doc["pairs"]] == ["0.0938", "0.1250", "1.0000"]


def test_compare_three_runs_text(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    assert _run(repo, _three_run_log(tmp_path), "--compare", "a", "b", "c",
                config=tmp_path / "config") == 0  # fmt: skip
    out = capsys.readouterr().out
    assert "  C c (anthropic/claude/claude-opus-5-5): 5 exact of 8 functions" in out
    assert ("paired A and C: 8 functions both runs finished; both exact 0, A only 0, C only 5, "
            "neither 3") in out
    assert "  C: 5 exact of 8, 62.5% " in out
    assert ("exact McNemar test (two-sided, 5 discordant pairs): p = 0.0625, Holm p = 0.1250 "
            "(Holm-Bonferroni over 3 pairs)") in out


def test_compare_text_names_the_left_out_picks(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    assert _run(repo, _cut_log(tmp_path), "--compare", "a", "b",
                config=tmp_path / "config") == 0  # fmt: skip
    out = capsys.readouterr().out
    assert ("  left out: 3 functions not finished by both (A: 2 cut short, 0 no record; "
            "B: 0 cut short, 1 no record)") in out


def test_compare_needs_two_runs(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    assert _run(repo, _paired_log(tmp_path), "--compare", "held-a",
                config=tmp_path / "config") == 2  # fmt: skip
    assert "at least two runs" in capsys.readouterr().err


def test_holm_values():
    from reverseapoc.stats import holm

    assert holm([]) == []
    assert holm([0.04]) == [0.04]
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])  # monotone step-down
    assert holm([0.5, 0.6]) == [1.0, 1.0]  # capped at 1


# ---- U7 (todo held-benchmark-statistics): the frozen held pick set ----

HELD_V1 = REPO_ROOT / "config" / "benchmarks" / "held-v1.txt"
_HELD_V1_BASE = "e93afb69"  # the commit whose status.csv partial rows were sampled
_HELD_V1_SEED = 20261118
_HELD_V1_PER_STRATUM = 20


def _held_v1_sample(base: Path) -> list[tuple[str, int]]:
    """The header's recipe: the partial rows of each config/<exe>/status.csv at the base
    commit, in driver.STRATA groups by that commit's functions.csv size, sorted; one
    random.Random(seed) draws `sample(group, 20)` from each group in STRATA order. `base`
    receives the base commit's config files."""
    import random
    import subprocess

    from reverseapoc import driver
    from reverseapoc.status import read_status

    for exe in ("ufo2p", "tacp"):
        for name in ("status.csv", "functions.csv"):
            shown = subprocess.run(
                ["git", "-c", "safe.directory=*", "show", f"{_HELD_V1_BASE}:config/{exe}/{name}"],
                cwd=REPO_ROOT, capture_output=True, check=True).stdout  # fmt: skip
            (base / exe).mkdir(parents=True, exist_ok=True)
            (base / exe / name).write_bytes(shown)
    sizes = reverseapoc.stats.read_sizes(base)
    groups: list[list[tuple[str, int]]] = [[] for _ in driver.STRATA]
    for exe in ("ufo2p", "tacp"):
        for row in read_status(base / exe / "status.csv"):
            if row.status == "partial":
                groups[driver._stratum(sizes[(exe, row.start)])].append((exe, row.start))
    rng = random.Random(_HELD_V1_SEED)
    return [key for group in groups for key in rng.sample(sorted(group), _HELD_V1_PER_STRATUM)]


def test_held_v1_reads_as_a_picks_file():
    from reverseapoc import driver

    assert len(driver.read_picks(HELD_V1)) == 3 * _HELD_V1_PER_STRATUM
    header = HELD_V1.read_text(encoding="utf-8")
    assert f"seed {_HELD_V1_SEED}" in header and _HELD_V1_BASE in header


def test_held_v1_is_the_recorded_sample(tmp_path):
    """The header's seed and base commit reproduce the file, 20 picks per size group; a clone
    without that commit (a shallow CI checkout) skips."""
    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the base commit may be missing")
    listed = [line for line in HELD_V1.read_text(encoding="utf-8").splitlines()
              if line and not line.startswith("#")]  # fmt: skip
    assert listed == [f"{exe} 0x{start:08X}" for exe, start in _held_v1_sample(tmp_path)]


# ---- todos held-benchmark-statistics, held-context-ablations (owner ruling 2026-11-24) ----
# held-v1b: held-v1 without the picks matched since its freeze, frozen at _HELD_V1B_BASE.

HELD_V1B = REPO_ROOT / "config" / "benchmarks" / "held-v1b.txt"
_HELD_V1B_BASE = "9b98ecc7"  # the commit whose status.csv decided which picks were dropped
_HELD_V1B_DROPPED = ("ufo2p 0x0008A0C0", "tacp 0x000A3790", "ufo2p 0x00060BD0",
                     "tacp 0x00097370")  # fmt: skip


def _listed(path: Path) -> list[str]:
    return [line for line in path.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")]  # fmt: skip


def test_held_v1b_is_held_v1_without_the_dropped_picks():
    """Same order as held-v1, the dropped picks left out; the header names the date, the
    source set, the base commit and every dropped pick."""
    from reverseapoc import driver

    kept = [line for line in _listed(HELD_V1) if line not in _HELD_V1B_DROPPED]
    assert _listed(HELD_V1B) == kept
    assert len(driver.read_picks(HELD_V1B)) == 3 * _HELD_V1_PER_STRATUM - len(_HELD_V1B_DROPPED)
    header = HELD_V1B.read_text(encoding="utf-8")
    assert "2026-11-24" in header and "held-v1.txt" in header and _HELD_V1B_BASE in header
    assert all(pick in header for pick in _HELD_V1B_DROPPED)


def test_held_v1b_dropped_exactly_the_matched_picks(tmp_path):
    """At the base commit every dropped pick is matched and every kept one is not; a clone
    without that commit (a shallow CI checkout) skips."""
    import subprocess

    from reverseapoc.status import read_status

    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the base commit may be missing")
    matched = set()
    for exe in ("ufo2p", "tacp"):
        shown = subprocess.run(
            ["git", "-c", "safe.directory=*", "show", f"{_HELD_V1B_BASE}:config/{exe}/status.csv"],
            cwd=REPO_ROOT, capture_output=True, check=True).stdout  # fmt: skip
        (tmp_path / f"{exe}.csv").write_bytes(shown)
        matched |= {f"{exe} 0x{row.start:08X}" for row in read_status(tmp_path / f"{exe}.csv")
                    if row.status == "matched"}  # fmt: skip
    assert {line for line in _listed(HELD_V1) if line in matched} == set(_HELD_V1B_DROPPED)


# held-v1c (owner ruling 2026-11-25): held-v1b without its one pick on the hand-off board, which
# a drive refuses in a --picks file (the four ablation runs of 2026-11-25 were refused on it).

HELD_V1C = REPO_ROOT / "config" / "benchmarks" / "held-v1c.txt"
_HELD_V1C_DROPPED = ("tacp 0x00021440",)


def test_held_v1c_is_held_v1b_without_its_hand_off_pick():
    from reverseapoc import driver

    kept = [line for line in _listed(HELD_V1B) if line not in _HELD_V1C_DROPPED]
    assert _listed(HELD_V1C) == kept
    assert len(driver.read_picks(HELD_V1C)) == 55
    header = HELD_V1C.read_text(encoding="utf-8")
    assert "2026-11-25" in header and "held-v1b.txt" in header
    assert all(pick in header for pick in _HELD_V1C_DROPPED)


def test_no_held_v1c_pick_is_on_the_hand_off_board():
    import csv

    with (REPO_ROOT / "config" / "handoff.csv").open(encoding="utf-8") as handle:
        board = {f"{r['exe']} 0x{int(r['address'], 16):08X}" for r in csv.DictReader(handle)}
    assert set(_listed(HELD_V1C)) & board == set()


# ---- todo held-v2-lookalikes (owner rulings 2026-11-25): a held set of never-attempted rows ----
# Every row under 256 B that the tier queue serves (a member with a member item, or a hub) and
# that no session ever tried, at _HELD_V2_BASE: a census, listed sorted.

HELD_V2 = REPO_ROOT / "config" / "benchmarks" / "held-v2.txt"
_HELD_V2_BASE = "6e55ae16"  # the commit whose config and attempt log the census was read from
_HELD_V2_BELOW = 256  # functions.csv size, bytes
_HELD_V2_COUNT = 274
_HELD_V2_CONFIG = ("mechanics.toml", "mechanics-members.csv", "asm-functions.csv", "handoff.csv",
                   "ufo2p/status.csv", "ufo2p/functions.csv", "tacp/status.csv",
                   "tacp/functions.csv")  # fmt: skip


def _show(commit: str, path: str) -> bytes:
    import subprocess

    return subprocess.run(["git", "-c", "safe.directory=*", "show", f"{commit}:{path}"],
                          cwd=REPO_ROOT, capture_output=True, check=True).stdout  # fmt: skip


def _attempted(log: bytes) -> set[tuple[str, int]]:
    records = (json.loads(line) for line in log.decode("utf-8").splitlines() if line)
    return {(r["exe"], int(r["start"], 16)) for r in records if r.get("kind") == "attempt"}


def _held_v2_census(root: Path, tried: set[tuple[str, int]]) -> list[tuple[str, int]]:
    """The header's population, sorted: config/mechanics-members.csv rows the tier queue serves
    (picker._group_rows: role member with a member item, or role hub; all tiers are signed),
    not a held row of the signed asm list, not on the hand-off board, with no status.csv row
    and no attempt record, under _HELD_V2_BELOW bytes by functions.csv size."""
    skip = tried | set(_status_rows(root))
    sizes = reverseapoc.stats.read_sizes(root)
    return sorted(key for key in _queued(root)
                  if key not in skip and sizes[key] < _HELD_V2_BELOW)  # fmt: skip


def _queued(root: Path) -> list[tuple[str, int]]:
    """The config/mechanics-members.csv rows the tier queue serves (picker._group_rows: role
    member with a member item, or role hub), less the held rows of the signed asm list and the
    hand-off board, in the members file's order."""
    from reverseapoc import driver, mechanics

    mech, rows = mechanics.read_committed(root)
    skip = mechanics.signed_held(root, mech) | driver.handoff_keys(root)
    queued = [row for row in rows if row.role == mechanics.ROLE_HUB
              or (row.role == mechanics.ROLE_MEMBER and row.member_items)]  # fmt: skip
    return [key for key in ((row.exe, row.address) for row in queued) if key not in skip]


def _status_rows(root: Path) -> dict[tuple[str, int], str]:
    """Each config/<exe>/status.csv row's status by (exe, start)."""
    from reverseapoc.status import read_status

    return {(exe, row.start): row.status for exe in ("ufo2p", "tacp")
            for row in read_status(root / exe / "status.csv")}  # fmt: skip


def _held_v2_at_base(root: Path) -> list[tuple[str, int]]:
    for name in _HELD_V2_CONFIG:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(_show(_HELD_V2_BASE, f"config/{name}"))
    return _held_v2_census(root, _attempted(_show(_HELD_V2_BASE, "progress/attempts.jsonl")))


def test_held_v2_reads_as_a_picks_file():
    from reverseapoc import driver

    assert len(driver.read_picks(HELD_V2)) == _HELD_V2_COUNT
    header = HELD_V2.read_text(encoding="utf-8")
    assert _HELD_V2_BASE in header and "2026-11-25" in header and "census" in header


def test_held_v2_is_the_recorded_census(tmp_path):
    """The header's recipe at the base commit reproduces the file; a clone without that commit
    (a shallow CI checkout) skips."""
    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the base commit may be missing")
    assert _listed(HELD_V2) == [f"{exe} 0x{start:08X}" for exe, start in _held_v2_at_base(tmp_path)]


def test_no_held_v2_pick_is_on_the_hand_off_board():
    import csv

    with (REPO_ROOT / "config" / "handoff.csv").open(encoding="utf-8") as handle:
        board = {f"{r['exe']} 0x{int(r['address'], 16):08X}" for r in csv.DictReader(handle)}
    assert set(_listed(HELD_V2)) & board == set()


def test_held_v2_is_released():
    """Reserved from 2026-11-25 until its runs ended; released after `drive --land-held
    '20261127-v2-*'` (2026-12-10), as the pre-registration says."""
    from reverseapoc import driver

    assert "held-v2.txt" not in driver.reserved_sets(REPO_ROOT / "config")


# held-v2b (2026-12-08, the pre-registration's "Ineligible picks" rule): held-v2 without the
# picks matched since its freeze, frozen at _HELD_V2B_BASE; the 2026-12-08 dry run refused
# held-v2 on them (twin and flag landings of 2026-11-28 matched them; reserved.txt does not
# reach those landings).

HELD_V2B = REPO_ROOT / "config" / "benchmarks" / "held-v2b.txt"
_HELD_V2B_BASE = "d45a03d5"  # the commit whose status.csv decided which picks were dropped
_HELD_V2B_DROPPED = ("tacp 0x0003A760", "ufo2p 0x000B76D0", "ufo2p 0x000B76F0")
_HELD_V2B_GROUPS = (31, 118, 122)  # under 64 B, 64 to 127 B, 128 to 255 B


def test_held_v2b_is_held_v2_without_the_dropped_picks():
    """Same order as held-v2, the dropped picks left out; the header names the date, the
    source set, the base commit and every dropped pick."""
    from reverseapoc import driver

    kept = [line for line in _listed(HELD_V2) if line not in _HELD_V2B_DROPPED]
    assert _listed(HELD_V2B) == kept
    assert len(driver.read_picks(HELD_V2B)) == _HELD_V2_COUNT - len(_HELD_V2B_DROPPED) == 271
    header = HELD_V2B.read_text(encoding="utf-8")
    assert "2026-12-08" in header and "held-v2.txt" in header and _HELD_V2B_BASE in header
    assert all(pick in header for pick in _HELD_V2B_DROPPED)


def test_held_v2b_dropped_exactly_the_matched_picks(tmp_path):
    """At the base commit every dropped pick is matched and every kept one is not; a clone
    without that commit (a shallow CI checkout) skips."""
    from reverseapoc.status import read_status

    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the base commit may be missing")
    matched = set()
    for exe in ("ufo2p", "tacp"):
        (tmp_path / f"{exe}.csv").write_bytes(_show(_HELD_V2B_BASE, f"config/{exe}/status.csv"))
        matched |= {f"{exe} 0x{row.start:08X}" for row in read_status(tmp_path / f"{exe}.csv")
                    if row.status == "matched"}  # fmt: skip
    assert {line for line in _listed(HELD_V2) if line in matched} == set(_HELD_V2B_DROPPED)


def test_held_v2b_size_groups(tmp_path):
    """All three dropped picks were under 64 B: 31, 118 and 122 picks remain, by the sizes at the
    base commit (a later boundary fix moves a row's size, never the frozen set)."""
    from reverseapoc import driver

    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the base commit may be missing")
    for exe in ("ufo2p", "tacp"):
        (tmp_path / exe).mkdir()
        (tmp_path / exe / "functions.csv").write_bytes(
            _show(_HELD_V2B_BASE, f"config/{exe}/functions.csv"))
    sizes = reverseapoc.stats.read_sizes(tmp_path)
    groups = [0, 0, 0]
    for key in driver.read_picks(HELD_V2B):
        groups[0 if sizes[key] < 64 else 1 if sizes[key] < 128 else 2] += 1
    assert tuple(groups) == _HELD_V2B_GROUPS and max(sizes[k] for k in
                                                     driver.read_picks(HELD_V2B)) < 256


def test_no_held_v2b_pick_is_on_the_hand_off_board():
    import csv

    with (REPO_ROOT / "config" / "handoff.csv").open(encoding="utf-8") as handle:
        board = {f"{r['exe']} 0x{int(r['address'], 16):08X}" for r in csv.DictReader(handle)}
    assert set(_listed(HELD_V2B)) & board == set()


def test_held_v2b_is_released():
    """Released with held-v2 in one commit after `drive --land-held '20261127-v2-*'`
    (2026-12-10): no row of either set is reserved any more."""
    from reverseapoc import driver

    assert "held-v2b.txt" not in driver.reserved_sets(REPO_ROOT / "config")
    assert not driver.read_picks(HELD_V2B) & driver.reserved_keys(REPO_ROOT / "config")


# ---- held-v3 (docs/benchmarks/held-v3-structs-outline-order.md, owner rulings 2026-12-11) ----
# S: the held-v2b picks the held-v2 pair left unmatched, every one taken; L: never-attempted
# rows of 256 to 1023 B, a seeded sample sized so each of the two runs costs at most
# _HELD_V3_RUN_CENTS hundredths of a %week at 1 (S) and 2 (L) hundredths a session.

_HELD_V3_SEED = 20261209
_HELD_V3_BASE = "HEAD"  # the freeze amendment sets the freeze commit here
_HELD_V2_RUNS = ("20261127-v2-base", "20261127-v2-lookalike-off")
_HELD_V3_LARGE = (256, 1024)  # L: functions.csv size, bytes, from and below
_HELD_V3_RUN_CENTS = 500  # 5.0%week a run, 10% for base and structs-off together
_HELD_V3_CENTS = (1, 2)  # hundredths of a %week per session, S and L


def _held_v3_strata(queued: list[tuple[str, int]], sizes: dict, status: dict,
                    records: list[dict], v2b: frozenset) -> tuple[list, list]:  # fmt: skip
    """S and L, each sorted. S: a queued held-v2b row under 256 B, not matched, with no exact
    record in a held-v2 run and no attempt record of any other run. L: a queued row of
    _HELD_V3_LARGE size with no status.csv row and no attempt record."""
    from reverseapoc import driver

    attempts = [r for r in records if r.get("kind") == "attempt"]
    tried = {(r["exe"], int(r["start"], 16)) for r in attempts}
    out_of_s = {(r["exe"], int(r["start"], 16)) for r in attempts
                if r.get("run") not in _HELD_V2_RUNS
                or r["outcome"] in (driver.MATCHED, driver.HOLD_EXACT)}  # fmt: skip
    low, high = _HELD_V3_LARGE
    small = sorted(key for key in queued if key in v2b and sizes[key] < low
                   and status.get(key) != "matched" and key not in out_of_s)  # fmt: skip
    large = sorted(key for key in queued if low <= sizes[key] < high
                   and key not in status and key not in tried)  # fmt: skip
    return small, large


def _held_v3_sample(small: list, large: list) -> list[tuple[str, int]]:
    """Every S row, then the L sample: random.Random(_HELD_V3_SEED).sample(large, n) with n
    the most L sessions a run's budget leaves after S's, each part sorted."""
    import random

    per_s, per_l = _HELD_V3_CENTS
    n = min(len(large), max(0, _HELD_V3_RUN_CENTS - per_s * len(small)) // per_l)
    return sorted(small) + sorted(random.Random(_HELD_V3_SEED).sample(sorted(large), n))


def _held_v3_budget(small: int, large: int) -> Decimal:
    """A run's --arm-budget in %week: its sessions' cost rounded up to the next 0.1."""
    per_s, per_l = _HELD_V3_CENTS
    return Decimal(-(-(per_s * small + per_l * large) // 10)) / 10


def _held_v3_at(root: Path, commit: str) -> tuple[list, list, list]:
    """S, L and the draw from `commit`'s config, attempt log and held-v2b.txt."""
    from reverseapoc import driver

    for name in _HELD_V2_CONFIG:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(_show(commit, f"config/{name}"))
    (root / "held-v2b.txt").write_bytes(_show(commit, "config/benchmarks/held-v2b.txt"))
    records = [json.loads(line) for line in
               _show(commit, "progress/attempts.jsonl").decode("utf-8").splitlines() if line]
    small, large = _held_v3_strata(_queued(root), reverseapoc.stats.read_sizes(root),
                                   _status_rows(root), records,
                                   driver.read_picks(root / "held-v2b.txt"))  # fmt: skip
    return small, large, _held_v3_sample(small, large)


def _v3_attempt(key: tuple[str, int], run: str, outcome: str = "GAVE_UP") -> dict:
    return {"kind": "attempt", "exe": key[0], "start": f"0x{key[1]:08X}", "run": run,
            "outcome": outcome}  # fmt: skip


def test_held_v3_strata_follow_the_population_rules():
    from reverseapoc import driver

    s = [("ufo2p", 0x10000 + i) for i in range(6)]
    big = [("tacp", 0x20000 + i) for i in range(6)]
    off_queue = ("ufo2p", 0x30000)
    sizes = {**dict.fromkeys(s, 100), off_queue: 100, big[0]: 255, big[1]: 256, big[2]: 1023,
             big[3]: 1024, big[4]: 600, big[5]: 600}  # fmt: skip
    status = {s[1]: "matched", s[2]: "partial", big[4]: "partial"}
    records = [_v3_attempt(s[2], "20261127-v2-base"),  # a held-v2 failure: still S
               _v3_attempt(s[3], "20261127-v2-lookalike-off", driver.HOLD_EXACT),
               _v3_attempt(s[4], "20261212-night"),  # a non-held-v2 record
               _v3_attempt(big[5], "20261212-night")]  # fmt: skip
    v2b = frozenset([*s, off_queue, big[0]])
    small, large = _held_v3_strata([*s, *big], sizes, status, records, v2b)
    assert small == [big[0], s[0], s[2], s[5]]  # sorted: tacp before ufo2p
    assert large == [big[1], big[2]]


def test_held_v3_sample_takes_every_s_row_and_fills_the_budget_with_l():
    small = [("ufo2p", 0x10000 + i) for i in range(210)]
    large = [("tacp", 0x20000 + i) for i in range(300)]
    drawn = _held_v3_sample(list(reversed(small)), large)
    n = (500 - 210) // 2
    assert drawn[:210] == small and len(drawn) == 210 + n == 355
    import random

    assert drawn[210:] == sorted(random.Random(20261209).sample(large, n))
    assert _held_v3_budget(210, n) == Decimal("5.0")
    assert _held_v3_budget(211, 144) == Decimal("5.0")
    assert _held_v3_budget(3, 1) == Decimal("0.1")
    assert _held_v3_sample(small, large[:10]) == small + large[:10]  # L smaller than n
    assert _held_v3_sample(small * 3, large) == sorted(small * 3)  # S alone over the budget


def test_held_v3_draw(tmp_path, capsys):
    """The draw at _HELD_V3_BASE, printed as the picks file's rows with the counts and budget
    (`uv run --frozen pytest -q -s tests/test_stats.py -k held_v3_draw`); a clone without that
    commit (a shallow CI checkout) skips."""
    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the base commit may be missing")
    small, large, drawn = _held_v3_at(tmp_path, _HELD_V3_BASE)
    n_l = len(drawn) - len(small)
    assert drawn[:len(small)] == small and set(drawn[len(small):]) <= set(large)
    assert _held_v3_budget(len(small), n_l) <= Decimal("5.0")
    with capsys.disabled():
        print(f"\n# held-v3 draw at {_HELD_V3_BASE}: |S| {len(small)}, |L| {len(large)}, "
              f"L drawn {n_l}, budget {_held_v3_budget(len(small), n_l):.1f}%week a run")
        print("\n".join(f"{exe} 0x{start:08X}" for exe, start in drawn))


# ---- held-v4 (docs/benchmarks/held-v4-models-55-vs-56.md): Opus and Sonnet 5.5 against 5.6 ----
# Never-attempted rows of 256 to 1023 B the tier queue serves, _HELD_V4_COUNT of them at random:
# the sorted population shuffled with the seed, less the rows whose pack is over the cap.

HELD_V4 = REPO_ROOT / "config" / "benchmarks" / "held-v4.txt"
_HELD_V4_SEED = 20261226
_HELD_V4_BASE = "4cf01e57"  # the commit whose config and attempt log the draw was read from
_HELD_V4_POPULATION = 273
_HELD_V4_COUNT = 120
_HELD_V4_OVER_CAP = (("tacp", 0x00022670),)  # PackOverCap at the base, left out


def _held_v4_shuffled(root: Path, commit: str) -> list[tuple[str, int]]:
    """The population at `commit` (held-v3's L stratum rule), in the draw's shuffled order."""
    import random

    for name in _HELD_V2_CONFIG:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(_show(commit, f"config/{name}"))
    records = [json.loads(line) for line in
               _show(commit, "progress/attempts.jsonl").decode("utf-8").splitlines() if line]
    _, order = _held_v3_strata(_queued(root), reverseapoc.stats.read_sizes(root),
                               _status_rows(root), records, frozenset())  # fmt: skip
    random.Random(_HELD_V4_SEED).shuffle(order)
    return order


def test_held_v4_is_the_recorded_draw(tmp_path):
    """The header's recipe at the base commit reproduces the file; a clone without that commit
    (a shallow CI checkout) skips."""
    if reverseapoc.stats.is_shallow(REPO_ROOT):
        pytest.skip("shallow clone: the base commit may be missing")
    order = _held_v4_shuffled(tmp_path, _HELD_V4_BASE)
    assert len(order) == _HELD_V4_POPULATION
    drawn = [key for key in order if key not in _HELD_V4_OVER_CAP][:_HELD_V4_COUNT]
    assert _listed(HELD_V4) == [f"{exe} 0x{start:08X}" for exe, start in drawn]


def test_held_v4_reads_as_a_picks_file_and_is_released():
    """Reserved from the freeze until run 20261230-v4-models was analysed and landed."""
    from reverseapoc import driver

    picks = driver.read_picks(HELD_V4)
    assert len(picks) == _HELD_V4_COUNT
    header = HELD_V4.read_text(encoding="utf-8")
    assert _HELD_V4_BASE in header and str(_HELD_V4_SEED) in header
    assert "held-v4.txt" not in driver.reserved_sets(REPO_ROOT / "config")


def test_no_held_v4_pick_is_on_the_hand_off_board():
    from reverseapoc import driver

    assert not driver.read_picks(HELD_V4) & driver.handoff_keys(REPO_ROOT / "config")


# ---- todo drive-worker-throughput: the driver's steps per attempt (`stats --run`) ----


def _ended_run(run: str, sessions: int, wall_seconds: float) -> dict:
    """A made-up v3 ENDED run record with `sessions` GAVE_UP sessions over `wall_seconds`."""
    outcomes = dict.fromkeys(("MATCHED", "PARTIAL", "GAVE_UP", "LANDED", "REFUSED",
                              "HOLD_EXACT"), 0)  # fmt: skip
    share = {"sessions": sessions, "matched": 0, "cost_usd": 0.0}
    totals = {"sessions": {**outcomes, "GAVE_UP": sessions}, "turns": 0,
              "tokens": dict.fromkeys(("input", "output", "cache_read", "cache_creation"), 0),
              "cost_usd": 0.0, "session_seconds": 0.0,
              "wall_seconds": wall_seconds, "hook_blocks": 0, "regressions_stopped": 0,
              "limit_waits": {"count": 0, "seconds": 0.0}, "aborts": 0,
              "by_model": {"claude-haiku-5-5": share}, "by_session": {"matching": share},
              "parked": 0}  # fmt: skip
    return {"kind": "run", "schema": 3, "run": run, "event": "ENDED", "reason": "max sessions",
            "detail": None, "sessions": sessions, "matched": 0, "checks_failed": [],
            "uncommitted": [], "date": "2026-11-24", "workers": 4, "recovered": [],
            "totals": totals}  # fmt: skip



def _timed(start: int, seconds: float, **steps: float) -> dict:
    return _on_v3(start, run="ladder-4", seconds=seconds, step_seconds=steps)


def _ladder_records() -> tuple[dict, ...]:
    return (_timed(0x10000, 100.0, cleanup=1.0, audit_wait=0.0, land_wait=10.0, gate=60.0),
            _timed(0x10100, 300.0, cleanup=3.0, audit_wait=4.0, land_wait=50.0, gate=80.0),
            _timed(0x10200, 200.0, cleanup=2.0, audit_wait=2.0, land_wait=30.0),
            _on_v3(0x10300, run="ladder-4", seconds=999.0),  # before the field: not timed
            _timed(0x10400, 50.0, gate=500.0) | {"run": "other"},
            _ended_run("ladder-4", 4, 1800.0))  # fmt: skip


def test_step_seconds_summary(tmp_path, capsys):
    """`stats --run`: over the selected attempts that carry step_seconds, the median and max of
    each step (in driver.STEPS order in the text) and of the session's own seconds, the total
    of every lock wait (the `_wait` steps), and sessions per hour over the selected end
    records' wall clock."""
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path, *_ladder_records())
    steps = _json(capsys, repo, log, "--run", "ladder-4", config=tmp_path / "config")["steps"]
    assert steps == {
        "attempts": 3,
        "session": {"median": "200.0", "max": "300.0"},
        "steps": {"cleanup": {"median": "2.0", "max": "3.0"},
                  "audit_wait": {"median": "2.0", "max": "4.0"},
                  "land_wait": {"median": "30.0", "max": "50.0"},
                  "gate": {"median": "70.0", "max": "80.0"}},
        "lock_wait": "96.0",
        "per_hour": "8.0",
    }  # fmt: skip


def test_step_seconds_text(tmp_path, capsys):
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path, *_ladder_records())
    assert _run(repo, log, "--run", "ladder-4", config=tmp_path / "config") == 0
    lines = capsys.readouterr().out.splitlines()
    start = lines.index("driver steps per attempt (seconds, 3 attempts timed; 8.0 sessions per "
                        "hour):")
    assert lines[start + 1:start + 7] == [
        "  session: median 200.0, max 300.0",
        "  cleanup: median 2.0, max 3.0",
        "  audit_wait: median 2.0, max 4.0",
        "  land_wait: median 30.0, max 50.0",
        "  gate: median 70.0, max 80.0",
        "  lock wait (every _wait step): total 96.0",
    ]  # fmt: skip


def test_step_seconds_only_with_run(tmp_path, capsys):
    """The default report has none (JSON null, no text); a --run with no timed attempt says so,
    and no end record gives no per-hour figure."""
    repo, _ = _repo(tmp_path)
    log = _log(tmp_path, *_ladder_records())
    config = tmp_path / "config"
    assert _json(capsys, repo, log, config=config)["steps"] is None
    assert _run(repo, log, config=config) == 0
    assert "driver steps per attempt" not in capsys.readouterr().out
    old = _json(capsys, repo, _log(tmp_path, _on_v3(0x10000, run="old"), name="old.jsonl"),
                "--run", "old", config=config)["steps"]  # fmt: skip
    assert old == {"attempts": 0, "session": None, "steps": {}, "lock_wait": "0.0",
                   "per_hour": None}  # fmt: skip
    assert _run(repo, tmp_path / "old.jsonl", "--run", "old", config=config) == 0
    assert "driver steps per attempt: none timed" in capsys.readouterr().out.splitlines()
