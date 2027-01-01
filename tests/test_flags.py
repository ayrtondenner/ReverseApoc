"""flags (D-12, D-13, D-16, D-28, D-32): the owner-approval queue of per-unit cflags rules.

`flags propose` turns sweep hits of driver attempts into proposals in config/cflags-proposals.toml,
`flags regate` re-proves a proposal over its whole unit on a copy of src/ under a temporary cflags
file, and `flags list` shows the queue. Every attempt directory, sweep JSON, C text, address and
hash here is made up; the only committed data read is progress/attempts.jsonl (the D-16 list)."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import pytest

from conftest import REPO_ROOT, write_manifest
from reverseapoc import check, contextpack, driver, flags
from reverseapoc.cflags import parse_cflags, select_rule
from reverseapoc.check import CheckError, CheckResult, ExeLand, FunctionCheck
from reverseapoc.cli import main as cli_main
from reverseapoc.functions import FunctionRow, SymbolRow, write_functions_csv, write_symbols_csv
from reverseapoc.land import LandResult
from reverseapoc.relocs import RelocResult
from reverseapoc.status import lf_sha256

RUN = "20261026-005209"
BASE = "wcc386@10.6 -4r -s -fpi"  # the committed `*` rule as a sweep cell names it
CFLAGS_TEXT = "# test cflags\n*  wcc386@10.6  -4r -s -fpi\n"
STATUS_HEAD = ("# written by: uv run reverseapoc gate EXE/UNIT; do not edit\n"
               "start,name,unit,status,best_percent,attempts,source_sha256,date\n")  # fmt: skip
SHA = "a" * 64
F30, F50, FA0 = "func_00061F30", "func_00061F50", "func_00061FA0"
UNIT = "u_00060c50"


def spec(number: int) -> str:
    """The D-17 cell `number` as a sweep names it (30-cell layout, no __CHK toggle)."""
    version, cell_flags = check.sweep_cells(chk=False)[number - 1]
    return " ".join([f"wcc386@{version}", *cell_flags])


def cell(number: int, *, hit: bool, version: str | None = None,
         cell_flags: tuple[str, ...] | None = None) -> dict:  # fmt: skip
    if version is None:
        version, cell_flags = check.sweep_cells(chk=False)[number - 1]
    return {"cell": number, "compiler": f"wcc386@{version}", "flags": list(cell_flags or ()),
            "status": "measured", "objdiff_percent": 100.0 if hit else 50.0,
            "reloc_ok": hit, "differing": 0 if hit else 3}  # fmt: skip


def sweep_doc(function: str, *, hits: set[int], unit: str = UNIT, exe: str = "ufo2p",
              stage2: list[dict] | None = None) -> dict:  # fmt: skip
    cells = [cell(n, hit=n in hits) for n in range(1, 31)]
    doc = {"exe": exe, "unit": unit, "function": function, "chk": False, "cells": cells,
           "best": sorted(hits) or [1], "log": "/work/build/logs/sweep.log"}  # fmt: skip
    if stage2 is not None:
        doc["stage2"] = {"from": 4, "cells": stage2, "best": [c["cell"] for c in stage2]}
    return doc


def check_line(n: int, *, sweep: bool, hit: str | None = None) -> dict:
    return {"best_percent": 100.0 if hit else 71.43, "bytes_ok": bool(hit),
            "exit": 0 if sweep else 1, "n": n, "reloc_ok": bool(hit), "source": f"checks/{n:04d}.c",
            "splice_ok": None if sweep else False, "sweep": sweep, "sweep_hit": hit}  # fmt: skip


def c_text(*defined: str, marked: tuple[str, ...] = (), tag: str = "") -> str:
    """A unit file defining `defined` (made-up bodies) and marking `marked` INCLUDE_ASM."""
    lines = [f"/* {tag} */", '#include "apoc.h"', ""]
    lines += [f"INCLUDE_ASM({name});" for name in marked]
    for name in defined:
        lines += ["", f"int {name}(int a)", "{", f"    return a + {len(tag) + len(name)};", "}"]
    return "\n".join(lines) + "\n"


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "config" / "ufo2p").mkdir(parents=True)
    (repo / "config" / "tacp").mkdir(parents=True)
    (repo / "config" / "cflags.txt").write_text(CFLAGS_TEXT, encoding="utf-8", newline="\n")
    return repo


def write_status(repo: Path, exe: str, rows: list[tuple[int, str, str, str, str]]) -> None:
    body = "".join(f"0x{start:08X},{name},{unit},{status},{percent},3,{SHA},2026-10-26\n"
                   for start, name, unit, status, percent in sorted(rows))  # fmt: skip
    path = repo / "config" / exe / "status.csv"
    path.write_text(STATUS_HEAD + body, encoding="utf-8", newline="\n")


def make_attempt(repo: Path, function: str, *, attempt: int = 1, exe: str = "ufo2p",
                 unit: str = UNIT, run: str = RUN,
                 checks: list[tuple[int, bool, dict | None, str]],
                 best: str | None = None) -> Path:  # fmt: skip
    """build/driver/<run>/<exe>/<function>/attempt-N with one (n, sweep, sweep doc, C) per
    check run; a sweep line's sweep_hit is the first hit cell's spec, as attempt writes it."""
    root = repo / "build" / "driver" / run / exe / function / f"attempt-{attempt}"
    (root / "checks").mkdir(parents=True)
    lines = []
    for n, sweep, doc, text in checks:
        (root / "checks" / f"{n:04d}.c").write_text(text, encoding="utf-8", newline="\n")
        hit = None
        if sweep and doc is not None:
            perfect = [c for c in doc["cells"] + (doc.get("stage2") or {}).get("cells", [])
                       if c["reloc_ok"] and c["objdiff_percent"] == 100.0]  # fmt: skip
            hit = " ".join([perfect[0]["compiler"], *perfect[0]["flags"]]) if perfect else None
        payload = doc if doc is not None else {"functions": [], "ok": False}
        (root / "checks" / f"{n:04d}.json").write_text(json.dumps(payload), encoding="utf-8")
        lines.append(json.dumps(check_line(n, sweep=sweep, hit=hit), sort_keys=True))
    (root / "checks.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    if best is not None:
        (root / "best").mkdir()
        (root / "best" / f"{unit}.c").write_text(best, encoding="utf-8", newline="\n")
    return root


def queue_of(repo: Path) -> Path:
    return repo / flags.QUEUE


# ---- Task 1: pilot_hits, the queue, propose, the verb ----


COMMITTED_LOG = REPO_ROOT / "progress" / "attempts.jsonl"
PILOT_RUNS = frozenset({RUN})  # the Phase 6 pilot: the log's only v1 (no "schema") run
PILOT_HITS = [("tacp", "func_0006FBD0"), ("tacp", "func_000779C0"),
              ("ufo2p", "func_00026FD0"), ("ufo2p", "func_0004DFD0"),
              ("ufo2p", "func_00061F30"), ("ufo2p", "func_0009C3A0")]  # fmt: skip


def pilot_log(tmp_path: Path) -> Path:
    """The committed log's pilot-era records, as written: matching nights append records (and
    sweep hits) of later runs, so the pilot's D-16 facts are read from its own slice."""
    lines = COMMITTED_LOG.read_text(encoding="utf-8").splitlines(keepends=True)
    pilot = [line for line in lines if json.loads(line)["run"] in PILOT_RUNS]
    assert all("schema" not in json.loads(line) for line in pilot), "a pilot record is not v1"
    log = tmp_path / "pilot-attempts.jsonl"
    log.write_text("".join(pilot), encoding="utf-8", newline="\n")
    return log


def test_pilot_hits_from_committed_log(tmp_path):
    """D-16 (ruling F15: from attempts.jsonl alone): the six never-matched pilot sweep hits;
    func_0008A100 hit and later matched, so it is out."""
    hits = flags.pilot_hits(pilot_log(tmp_path))
    assert hits == PILOT_HITS
    assert ("ufo2p", "func_0008A100") not in hits


def test_live_log_keeps_the_unmatched_pilot_hits():
    """Later runs add hits but never hide one: each pilot hit with no MATCHED record in the
    whole committed log is still among the live log's hits."""
    records = map(json.loads, COMMITTED_LOG.read_text(encoding="utf-8").splitlines())
    matched = {(r["exe"], r["function"]) for r in records
               if r["kind"] == driver.KIND_ATTEMPT and r["outcome"] == driver.MATCHED}  # fmt: skip
    live = set(flags.pilot_hits(COMMITTED_LOG))
    assert {hit for hit in PILOT_HITS if hit not in matched} <= live


def _record(function: str, outcome: str, hit: str | None, attempt: int = 1) -> dict:
    start = "0x" + function.removeprefix("func_")
    return {"kind": "attempt", "run": RUN, "exe": "ufo2p", "function": function, "unit": UNIT,
            "start": start, "attempt": attempt, "outcome": outcome, "abort_reason": None,
            "turns": 1, "tokens": {"input": 1, "output": 1, "cache_read": 0, "cache_creation": 0},
            "cost_usd": 0.1, "seconds": 1.0, "model": None, "cli_version": None,
            "check": {"runs": 1, "best_percent": 50.0, "sweep_hit": hit,
                      "needs": f"needs flags {hit}" if hit else None},
            "pack_bytes": 1, "truncated": [], "date": "2026-10-26"}  # fmt: skip


def test_pilot_hits_drops_a_later_match_and_ignores_status(tmp_path):
    """A hit whose function later has a MATCHED record is out; status.csv is never read."""
    log = tmp_path / "attempts.jsonl"
    records = [_record(F30, "PARTIAL", spec(4)), _record(F50, "PARTIAL", spec(5)),
               _record(F50, "MATCHED", None, attempt=2), _record(FA0, "PARTIAL", None)]  # fmt: skip
    log.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    assert flags.pilot_hits(log) == [("ufo2p", F30)]


def _landing(function: str, outcome: str = "MATCHED") -> dict:
    """A schema-3 landing record (Phase 07.2, D-26) of `function`: `--land-held` landed it."""
    return {"kind": "landing", "schema": 3, "run": "land1", "date": "2026-11-09", "exe": "ufo2p",
            "unit": UNIT, "start": "0x" + function.removeprefix("func_"), "function": function,
            "from_run": RUN, "from_attempt": 1, "model": "claude-haiku-5-5",
            "backend": "anthropic", "harness": "claude", "outcome": outcome,
            "reason": None if outcome == "MATCHED" else "gate failed",
            "gate": {"exit": 0, "claimed_ok": True, "regressions": 0, "problems": []},
            "commit": "0123456789abcdef0123456789abcdef01234567" if outcome == "MATCHED"
            else None}  # fmt: skip


def test_pilot_hits_sees_a_landed_match(tmp_path):
    """A function whose hold run hit and then landed through `--land-held` (a MATCHED landing
    record) is no pilot hit; a REFUSED landing leaves the hit in."""
    log = tmp_path / "attempts.jsonl"
    records = [_record(F30, "PARTIAL", spec(4)), _record(F50, "PARTIAL", spec(5)),
               _landing(F30), _landing(F50, "REFUSED")]  # fmt: skip
    log.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    assert flags.pilot_hits(log) == [("ufo2p", F50)]


def test_pilot_hits_refuses_a_malformed_record(tmp_path):
    log = tmp_path / "attempts.jsonl"
    log.write_text(json.dumps({"kind": "attempt"}) + "\n", encoding="utf-8")
    with pytest.raises(flags.FlagsError, match="line 1"):
        flags.pilot_hits(log)


def _proposal(**changes) -> flags.Proposal:
    fields = dict(
        id="F-0001", exe="ufo2p", unit=UNIT, glob=f"src/ufo2p/{UNIT}.c",
        rule="wcc386@10.6 -4r -ot -s -fpi", base=BASE, functions=(F30,), keeps=(),
        siblings=(f"{F50} partial 46.45", f"{FA0} partial 67.50", "func_00061FC0 unattempted"),
        alternatives=("wcc386@10.6 -4r -oneatx -s -fpi",),
        source="sweep", candidate=f"build/flags/F-0001/{UNIT}.c", candidate_sha256=SHA,
        evidence=(f"build/driver/{RUN}/ufo2p/{F30}/attempt-3/checks/0010.json",),
        status="proposed", regate_exit=-1, regate_variant="empty", regate_cflags_sha256="",
        regate_log="", approved_by="", approved_date="", reason="", variant_sha256="",
        reverted=(),
    )  # fmt: skip
    fields.update(changes)
    return flags.Proposal(**fields)


def test_queue_round_trip(tmp_path):
    path = tmp_path / "cflags-proposals.toml"
    proposals = [_proposal(), _proposal(id="F-0002", exe="tacp", unit="u_0006fbd0",
                                        glob="src/tacp/u_0006fbd0.c", functions=("func_0006FBD0",),
                                        siblings=(), alternatives=(),
                                        candidate="build/flags/F-0002/u_0006fbd0.c",
                                        evidence=(), status="failed", regate_exit=1,
                                        regate_variant="reduced", reason='a "quoted" reason'),
                 _proposal(id="F-0003", functions=("func_00026FD0",), unit="u_00026dd0",
                           glob="src/ufo2p/u_00026dd0.c", siblings=("func_00026FF0 unattempted",),
                           candidate="build/flags/F-0003/u_00026dd0.c", status="regated",
                           regate_exit=0, regate_variant="reduced", variant_sha256="b" * 64,
                           reverted=("func_00026FF0",))]  # fmt: skip
    flags.write_queue(path, proposals)
    assert flags.read_queue(path) == proposals
    text = path.read_text(encoding="ascii")
    assert text.count("[[proposal]]") == 3 and "version = 1" in text
    head = text.index("[[proposal]]")
    first = text[head : text.index("[[proposal]]", head + 1)]
    keys = [line.split(" = ")[0] for line in first.splitlines() if " = " in line]
    assert keys == list(flags.FIELDS)
    assert flags.FIELDS[-3:] == ("reason", "variant_sha256", "reverted")  # fix round 1
    flags.write_queue(path, flags.read_queue(path))
    assert path.read_text(encoding="ascii") == text  # byte-stable


@pytest.mark.parametrize("changes", [
    {"variant_sha256": "b" * 64},  # a variant sha without the functions it reverted
    {"reverted": (F50,)},  # reverted functions without the variant's sha
    {"siblings": (f"{F50} 46.45",)},  # a sibling without its status
    {"siblings": (f"{F50} partial",)},  # a status without its percent
])  # fmt: skip
def test_queue_refuses_inconsistent_fields(tmp_path, changes):
    with pytest.raises(flags.FlagsError):
        flags.write_queue(tmp_path / "q.toml", [_proposal(**changes)])


def test_queue_refuses_non_ascii(tmp_path):
    path = tmp_path / "cflags-proposals.toml"
    with pytest.raises(flags.FlagsError, match="ASCII"):
        flags.write_queue(path, [_proposal(reason="café")])
    assert not path.exists()


def test_read_queue_missing_is_empty(tmp_path):
    assert flags.read_queue(tmp_path / "none.toml") == []


def test_read_queue_refuses_an_unknown_status(tmp_path):
    path = tmp_path / "cflags-proposals.toml"
    flags.write_queue(path, [_proposal()])
    path.write_text(path.read_text(encoding="ascii").replace('"proposed"', '"maybe"'),
                    encoding="ascii")  # fmt: skip
    with pytest.raises(flags.FlagsError, match="status"):
        flags.read_queue(path)


def _pilot_attempt(repo: Path) -> Path:
    """func_00061F30's attempt: plain checks 1-4, a sweep 5 that hits 4/5/14/15, best/ differs."""
    hitting = c_text(F30, F50, marked=(FA0,), tag="the C that hit")
    plain = [(n, False, None, c_text(F30, marked=(F50, FA0), tag=f"plain {n}"))
             for n in range(1, 5)]  # fmt: skip
    return make_attempt(repo, F30, attempt=3,
                        checks=[*plain, (5, True, sweep_doc(F30, hits={4, 5, 14, 15}), hitting)],
                        best=c_text(F30, marked=(F50, FA0), tag="best plain"))  # fmt: skip


def test_propose_uses_the_hitting_snapshot(tmp_path):
    """D-28: the candidate is the sweep line's checks/0005.c, never best/."""
    repo = make_repo(tmp_path)
    write_status(repo, "ufo2p", [(0x61F30, F30, UNIT, "partial", "77.14"),
                                 (0x61F50, F50, UNIT, "partial", "46.45"),
                                 (0x61FA0, FA0, UNIT, "partial", "67.50")])  # fmt: skip
    attempt_dir = _pilot_attempt(repo)
    report = flags.propose([RUN], repo=repo)
    assert report.added == ("F-0001",)
    (p,) = flags.read_queue(queue_of(repo))
    hitting = (attempt_dir / "checks" / "0005.c").read_text(encoding="utf-8")
    ordered = contextpack.in_address_order(hitting, STARTS.get)  # spike 014 E2
    assert (repo / p.candidate).read_text(encoding="utf-8") == ordered != hitting
    assert (repo / p.candidate).read_bytes() != (attempt_dir / "best" / f"{UNIT}.c").read_bytes()
    assert p.candidate == f"build/flags/F-0001/{UNIT}.c"
    assert p.candidate_sha256 == lf_sha256(ordered)
    assert (p.exe, p.unit, p.glob, p.functions) == ("ufo2p", UNIT, f"src/ufo2p/{UNIT}.c", (F30,))
    assert p.base == BASE and p.rule == spec(4) and p.alternatives == (spec(5), spec(14), spec(15))
    assert p.source == "sweep" and p.status == "proposed" and p.regate_exit == -1
    assert p.evidence == (f"build/driver/{RUN}/ufo2p/{F30}/attempt-3/checks/0005.json",)
    assert p.keeps == ()


def test_propose_is_idempotent(tmp_path):
    repo = make_repo(tmp_path)
    _pilot_attempt(repo)
    flags.propose([RUN], repo=repo)
    before = queue_of(repo).read_bytes()
    report = flags.propose([RUN], repo=repo)
    assert report.added == () and report.merged == ()
    assert queue_of(repo).read_bytes() == before


def test_propose_skips_a_status_matched_function(tmp_path):
    """Ruling F15: propose, not pilot_hits, skips a function status.csv has matched."""
    repo = make_repo(tmp_path)
    write_status(repo, "ufo2p", [(0x61F30, F30, UNIT, "matched", "100.00")])
    _pilot_attempt(repo)
    report = flags.propose([RUN], repo=repo)
    assert report.added == () and not queue_of(repo).exists()
    assert any(F30 in line and "matched" in line for line in report.skipped)


def test_propose_scans_every_run_by_default(tmp_path):
    repo = make_repo(tmp_path)
    _pilot_attempt(repo)
    assert flags.propose([], repo=repo).added == ("F-0001",)


def test_propose_refuses_an_unknown_run(tmp_path):
    repo = make_repo(tmp_path)
    with pytest.raises(flags.FlagsError, match="no-such-run"):
        flags.propose(["no-such-run"], repo=repo)
    with pytest.raises(flags.FlagsError):
        flags.propose(["../config"], repo=repo)


def test_cli_propose_and_list(tmp_path, capsys):
    repo = make_repo(tmp_path)
    _pilot_attempt(repo)
    assert cli_main(["flags", "propose", "--from-attempts", RUN, "--repo", str(repo)]) == 0
    capsys.readouterr()
    assert cli_main(["flags", "list", "--json", "--repo", str(repo)]) == 0
    doc = json.loads(capsys.readouterr().out)
    (p,) = doc["proposals"]
    assert (p["id"], p["functions"], p["rule"], p["status"]) == ("F-0001", [F30], spec(4),
                                                                   "proposed")  # fmt: skip
    assert cli_main(["flags", "list", "--repo", str(repo)]) == 0
    text = capsys.readouterr().out
    assert "F-0001" in text and F30 in text and spec(4) in text and "proposed" in text


def test_cli_flags_error_exits_2(tmp_path, capsys):
    repo = make_repo(tmp_path)
    assert cli_main(["flags", "propose", "--from-attempts", "nope", "--repo", str(repo)]) == 2
    assert "nope" in capsys.readouterr().err


# ---- Task 2: merging hits per unit, the tie-break, failed proposals, siblings ----


def _two_function_unit(repo: Path, hits_a: set[int], hits_b: set[int]) -> None:
    """func_00061F30 and func_00061F50 of one unit each hit in their own attempt, each snapshot
    defining only its own function."""
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits=hits_a),
                                     c_text(F30, marked=(F50, FA0), tag="A"))])  # fmt: skip
    make_attempt(repo, F50, checks=[(1, True, sweep_doc(F50, hits=hits_b),
                                     c_text(F50, marked=(F30, FA0), tag="B"))])  # fmt: skip


def test_merge_by_intersection(tmp_path):
    """Two functions of one unit: one proposal whose rule is in both functions' 100% cells,
    and whose candidate defines both functions as each one hit."""
    repo = make_repo(tmp_path)
    _two_function_unit(repo, {4, 5, 14}, {5, 15})
    report = flags.propose([RUN], repo=repo)
    assert report.added == ("F-0001",) and report.merged == ("F-0001",)
    (p,) = flags.read_queue(queue_of(repo))
    assert p.functions == (F30, F50) and p.rule == spec(5) and p.alternatives == ()
    assert p.status == "proposed" and len(p.evidence) == 2
    candidate = (repo / p.candidate).read_text(encoding="utf-8")
    assert p.candidate_sha256 == lf_sha256(candidate)
    defs = contextpack.definitions(candidate)
    a = (repo / "build/driver" / RUN / "ufo2p" / F30 / "attempt-1/checks/0001.c").read_text()
    b = (repo / "build/driver" / RUN / "ufo2p" / F50 / "attempt-1/checks/0001.c").read_text()
    assert defs[F30].source == contextpack.definitions(a)[F30].source
    assert defs[F50].source == contextpack.definitions(b)[F50].source
    assert f"INCLUDE_ASM({F50});" not in candidate


def test_merge_by_intersection_keeps_the_rest_as_alternatives(tmp_path):
    repo = make_repo(tmp_path)
    _two_function_unit(repo, {4, 5, 14, 15}, {4, 5, 15})
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert p.rule == spec(4) and p.alternatives == (spec(5), spec(15))


def test_empty_intersection_fails(tmp_path):
    repo = make_repo(tmp_path)
    _two_function_unit(repo, {4}, {5})
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert p.status == "failed" and p.rule == "" and p.alternatives == ()
    assert F30 in p.reason and F50 in p.reason


def test_tie_break(tmp_path):
    """DEC-03 ordering: fewer flags first, then the lower cell number."""
    repo = make_repo(tmp_path)
    # cell 11 is 10.5's `-4r -s -fpi` (three flags), cell 4 10.6's `-4r -ot -s -fpi` (four)
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits={4, 11}), c_text(F30))])
    # cells 5 (10.6 -oneatx) and 14 (10.5 -ot): four flags each, so the lower cell wins
    make_attempt(repo, "func_000779C0", exe="tacp", unit="u_000778d0",
                 checks=[(1, True, sweep_doc("func_000779C0", exe="tacp", unit="u_000778d0",
                                             hits={5, 14}), c_text("func_000779C0"))])  # fmt: skip
    make_attempt(repo, "func_0006FBD0", exe="tacp", unit="u_0006fbd0",
                 checks=[(1, True, sweep_doc("func_0006FBD0", exe="tacp", unit="u_0006fbd0",
                                             hits={4, 5}), c_text("func_0006FBD0"))])  # fmt: skip
    flags.propose([RUN], repo=repo)
    by_unit = {p.unit: p for p in flags.read_queue(queue_of(repo))}
    fewer = by_unit[UNIT]
    assert fewer.rule == "wcc386@10.5 -4r -s -fpi" == spec(11)  # the fewer-flags rule wins
    assert fewer.alternatives == (spec(4),)
    assert by_unit["u_000778d0"].rule == "wcc386@10.6 -4r -oneatx -s -fpi" == spec(5)
    assert by_unit["u_0006fbd0"].rule == "wcc386@10.6 -4r -ot -s -fpi" == spec(4)
    assert by_unit["u_0006fbd0"].alternatives == ("wcc386@10.6 -4r -oneatx -s -fpi",)
    # numbered in the order hits are found, sorted by (exe, start): tacp first
    assert [p.id for p in sorted(by_unit.values(), key=lambda p: p.id)] == ["F-0001", "F-0002",
                                                                            "F-0003"]  # fmt: skip
    assert (by_unit["u_0006fbd0"].id, by_unit["u_000778d0"].id, fewer.id) == (
        "F-0001", "F-0002", "F-0003")


def test_stage2_hit_source(tmp_path):
    repo = make_repo(tmp_path)
    stage2 = [cell(31, hit=False, version="10.6", cell_flags=("-4r", "-od", "-s", "-fpi")),
              cell(32, hit=True, version="10.6", cell_flags=("-4r", "-ot", "-s", "-fpi", "-zp4"))]
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits=set(), stage2=stage2),
                                     c_text(F30))])  # fmt: skip
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert p.source == "sweep2" and p.rule == "wcc386@10.6 -4r -ot -s -fpi -zp4"


def _functions_csv(repo: Path, exe: str, rows: list[tuple[int, str, str, str]]) -> None:
    """functions.csv of (start, name, kind, unit) rows, 0x10 bytes each."""
    manifest = {"ufo2p": "UFO2P.EXE", "tacp": "TACP.EXE"}[exe]
    write_functions_csv(repo / "config" / exe / "functions.csv",
                        [FunctionRow(start, start + 0x10, name, kind, unit, "call")
                         for start, name, kind, unit in sorted(rows)], manifest)  # fmt: skip


def test_siblings_listed(tmp_path):
    """D-32 (fix round 1): every other game and thunk row of the unit, with its status.csv
    status and percent, or `unattempted`; matched rows are also keeps."""
    repo = make_repo(tmp_path)
    write_status(repo, "ufo2p", [(0x60C50, "func_00060C50", UNIT, "matched", "100.00"),
                                 (0x61F30, F30, UNIT, "partial", "77.14"),
                                 (0x61F50, F50, UNIT, "partial", "46.45"),
                                 (0x61FA0, FA0, UNIT, "partial", "67.50"),
                                 (0x70000, "func_00070000", "u_00070000", "partial", "12.00")])
    _functions_csv(repo, "ufo2p", [(0x60C50, "func_00060C50", "game", UNIT),
                                   (0x61F30, F30, "game", UNIT), (0x61F50, F50, "game", UNIT),
                                   (0x61F70, "func_00061F70", "thunk", UNIT),
                                   (0x61FA0, FA0, "game", UNIT),
                                   (0x61FC0, "D_00061FC0", "data-in-code", UNIT),
                                   (0x70000, "func_00070000", "game", "u_00070000")])
    _pilot_attempt(repo)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert p.siblings == ("func_00060C50 matched 100.00", f"{F50} partial 46.45",
                          "func_00061F70 unattempted", f"{FA0} partial 67.50")  # fmt: skip
    assert p.keeps == ("func_00060C50",)
    flags_list = flags.read_queue(queue_of(repo))[0].line()
    assert "sibling func_00061F70 unattempted" in flags_list


def test_siblings_include_the_unattempted_neighbour(tmp_path):
    """tacp u_0006fbd0: no status rows at all, yet D-28's neighbour func_0006FC00 is listed."""
    repo = make_repo(tmp_path)
    unit, func = "u_0006fbd0", "func_0006FBD0"
    _functions_csv(repo, "tacp", [(0x6FBD0, func, "game", unit),
                                  (0x6FC00, "func_0006FC00", "game", unit),
                                  (0x6FC40, "func_0006FC40", "game", unit)])
    make_attempt(repo, func, exe="tacp", unit=unit,
                 checks=[(1, True, sweep_doc(func, exe="tacp", unit=unit, hits={5}),
                          c_text(func, "func_0006FC00"))])  # fmt: skip
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert p.siblings == ("func_0006FC00 unattempted", "func_0006FC40 unattempted")


def test_propose_never_merges_a_driver_hit_into_a_batch_proposal(tmp_path):
    """07-48c review: a batch proposal lands under its author alone (no co-authors, attempts
    0), so a driver hit in the same unit is held back, never merged into it."""
    repo = make_repo(tmp_path)
    batch = _proposal(source="batch", author=LIFT, evidence=("build/batch/x.jsonl",))
    flags.write_queue(queue_of(repo), [batch])
    before = queue_of(repo).read_bytes()
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits={5}), c_text(F30))])
    report = flags.propose([RUN], repo=repo)
    assert report.added == () and report.merged == ()
    assert any("F-0001" in text and "batch" in text for text in report.skipped)
    assert queue_of(repo).read_bytes() == before


def test_merge_into_a_regated_proposal_resets_its_regate(tmp_path):
    repo = make_repo(tmp_path)
    _two_function_unit(repo, {4, 5}, {4, 5})
    make_attempt(repo, F30, run="20261027-000000",
                 checks=[(1, True, sweep_doc(F30, hits={4, 5}), c_text(F30, tag="A"))])
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(
        p, functions=(F30,), status="regated", regate_exit=0, regate_variant="reduced",
        regate_cflags_sha256=SHA, regate_log="build/flags/F-0001/regate.json",
        variant_sha256=SHA, reverted=(F50,))])
    # the evidence of F50's hit is already queued; a new run's F30 hit is the same function
    report = flags.propose(["20261027-000000"], repo=repo)
    (q,) = flags.read_queue(queue_of(repo))
    assert report.merged == ("F-0001",) and len(q.evidence) == 3
    assert (q.status, q.regate_exit, q.regate_variant, q.regate_cflags_sha256, q.regate_log) == (
        "proposed", -1, "empty", "", "")
    assert (q.variant_sha256, q.reverted) == ("", ())
    assert q.candidate_sha256 == p.candidate_sha256  # same function: the candidate stays


# Todo flags-merge-keeps-declarations: each hit's file declares what its own function uses. A's
# extern sits after F50's marker (the scaffold's markers come first, as in F-0088's candidate).
STRUCT_8 = "struct unk_0008 {\n    /* 0x00 */ int f;\n    /* 0x04 */ int g;\n};"
DECL_A = ('/* A */\n#include "apoc.h"\n\nINCLUDE_ASM(func_00061F50);\n\n'
          "extern int D_00100000;\n\nint func_00061F30(int a)\n{\n    return a + D_00100000;\n}\n")
DECL_B = ('/* B */\n#include "apoc.h"\n\nINCLUDE_ASM(func_00061F30);\n\n'
          f"{STRUCT_8}\n\nextern struct unk_0008 D_00200000[];\nextern int D_00100000;\n\n"
          "int func_00061F50(int a)\n{\n    return D_00200000[a].g + D_00100000;\n}\n")


def _decl_unit(repo: Path, a: str = DECL_A, b: str = DECL_B) -> str:
    """F30 then F50 hit under cell 5, each in its own attempt with its own declarations; the
    path of F50's C that hit."""
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits={5}), a)])
    make_attempt(repo, F50, checks=[(1, True, sweep_doc(F50, hits={5}), b)])
    return f"build/driver/{RUN}/ufo2p/{F50}/attempt-1/checks/0001.c"


def test_merge_carries_the_hitting_files_declarations(tmp_path):
    """A merged hit's function keeps the file-scope declarations it uses (E1011, E1031 in the
    re-gates of F-0005..F-0040): each one the candidate lacks goes before the spliced
    definition; one the candidate holds only further down moves up, so each is there once."""
    repo = make_repo(tmp_path)
    _decl_unit(repo)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.functions) == ("proposed", (F30, F50))
    text = (repo / p.candidate).read_text(encoding="utf-8")
    assert p.candidate_sha256 == lf_sha256(text)
    for decl in (STRUCT_8, "extern struct unk_0008 D_00200000[];", "extern int D_00100000;"):
        assert text.count(decl) == 1, decl
        assert text.index(decl) < text.index("int func_00061F50(int a)")
    assert text.index("extern int D_00100000;") < text.index("int func_00061F30(int a)")
    defs = contextpack.definitions(text)
    assert defs[F50].source == contextpack.definitions(DECL_B)[F50].source
    assert defs[F30].source == contextpack.definitions(DECL_A)[F30].source
    assert "INCLUDE_ASM" not in text


@pytest.mark.parametrize(("a_decl", "b_decl", "name"), [
    ("struct unk_0008 {\n    int f;\n    int g;\n};", STRUCT_8.replace("int g", "short g"),
     "unk_0008"),
    ("typedef int T_0008;", "typedef short T_0008;", "T_0008"),
    ("extern int D_00300000;", "extern short D_00300000;", "D_00300000"),
])  # fmt: skip
def test_merge_fails_on_a_name_the_two_files_declare_differently(tmp_path, a_decl, b_decl, name):
    """F-0020's unk_00C0, F-0030's unk_000A: a struct tag, typedef or extern declared one way
    in the candidate and another in the hitting file fails the proposal, naming both files;
    no merge of the two is guessed and the candidate stays as it was."""
    repo = make_repo(tmp_path)
    use = f"    return a + (int)sizeof({'struct ' if 'struct' in a_decl else ''}{name});\n"
    if name.startswith("D_"):
        use = f"    return a + {name};\n"
    a = (f'/* A */\n#include "apoc.h"\n\n{a_decl}\n\nint {F30}(int a)\n{{\n{use}}}\n\n'
         f"INCLUDE_ASM({F50});\n")
    b = (f'/* B */\n#include "apoc.h"\n\n{b_decl}\n\nINCLUDE_ASM({F30});\n\n'
         f"int {F50}(int a)\n{{\n{use}}}\n")
    hitting = _decl_unit(repo, a, b)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.rule) == ("failed", "")
    assert hitting in p.reason and p.candidate in p.reason and name in p.reason
    assert (repo / p.candidate).read_text(encoding="utf-8") == a


def test_rebuild_remakes_a_candidate_from_its_evidence(tmp_path):
    """`flags rebuild`: an open sweep proposal whose candidate was merged without the hitting
    file's declarations (as F-0088's was) is rebuilt from its evidence with the fixed merge, its
    re-gate reset, so `flags regate` measures the C that compiles."""
    repo = make_repo(tmp_path)
    _decl_unit(repo)
    flags.propose([RUN], repo=repo)
    (good,) = flags.read_queue(queue_of(repo))
    fixed = (repo / good.candidate).read_bytes()
    broken = DECL_A.replace(f"INCLUDE_ASM({F50});", contextpack.definitions(DECL_B)[F50].source)
    (repo / good.candidate).write_text(broken, encoding="utf-8", newline="\n")
    flags.write_queue(queue_of(repo), [dataclasses.replace(
        good, status="failed", regate_exit=1, regate_variant="as-written",
        regate_cflags_sha256=SHA, regate_log="build/flags/F-0001/regate.json",
        candidate_sha256=lf_sha256(broken), reason="re-gate exit 1 (as-written): compile failed")])
    (rebuilt,) = flags.rebuild(["F-0001"], repo=repo)
    assert (repo / good.candidate).read_bytes() == fixed
    assert flags.read_queue(queue_of(repo)) == [rebuilt] == [good]


def test_cli_rebuild(tmp_path, capsys):
    repo = make_repo(tmp_path)
    _decl_unit(repo)
    flags.propose([RUN], repo=repo)
    assert cli_main(["flags", "rebuild", "F-0001", "--repo", str(repo)]) == 0
    assert "F-0001  proposed" in capsys.readouterr().out


@pytest.mark.parametrize(("change", "message"), [
    (dict(status="landed"), "landed"),
    (dict(source="owner"), "owner"),
    (dict(evidence=("build/batch/x.jsonl",)), "build/batch/x.jsonl"),
])  # fmt: skip
def test_rebuild_refusals(tmp_path, change, message):
    """Only an open sweep proposal whose evidence is driver attempts is rebuilt; a refusal
    writes nothing."""
    repo = make_repo(tmp_path)
    _decl_unit(repo)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, **change)])
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match=message):
        flags.rebuild(["F-0001"], repo=repo)
    with pytest.raises(flags.FlagsError, match="F-0002"):
        flags.rebuild(["F-0002"], repo=repo)
    assert queue_of(repo).read_bytes() == before


# `flags adopt` (owner ruling 2026-12-04): a candidate merged by hand, as the "merge them by
# hand" failures ask, is pinned again and its re-gate reset; regate and approval still prove it.
CONFLICT_A = (f'/* A */\n#include "apoc.h"\n\ntypedef int T_0008;\n\nint {F30}(int a)\n{{\n'
              f"    return a + (int)sizeof(T_0008);\n}}\n\nINCLUDE_ASM({F50});\n")
CONFLICT_B = (f'/* B */\n#include "apoc.h"\n\ntypedef short T_0008;\n\nINCLUDE_ASM({F30});\n\n'
              f"int {F50}(int a)\n{{\n    return a + (int)sizeof(T_0008);\n}}\n")
BY_HAND = (f'/* by hand */\n#include "apoc.h"\n\ntypedef int T_0008;\n\nint {F30}(int a)\n{{\n'
           f"    return a + (int)sizeof(T_0008);\n}}\n\nint {F50}(int a)\n{{\n"
           f"    return a + 2;\n}}\n")


def _failed_by_conflict(repo: Path) -> flags.Proposal:
    """F30 and F50 hit under cell 5 with T_0008 typedef'd two ways: the proposal fails."""
    _decl_unit(repo, CONFLICT_A, CONFLICT_B)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.rule) == ("failed", "")
    return p


def test_adopt_pins_a_candidate_merged_by_hand(tmp_path):
    """A proposal that failed on a name two hits declare differently gets its rule and
    functions back from its evidence and the hand-merged candidate's sha256, status proposed and
    no re-gate, so `flags regate` measures the C the owner's approval would land."""
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    ref = make_repo(tmp_path / "ref")  # the same hits without the conflict: the rule to expect
    _decl_unit(ref)
    flags.propose([RUN], repo=ref)
    (agreeing,) = flags.read_queue(queue_of(ref))
    rule = agreeing.rule
    (repo / p.candidate).write_text(BY_HAND, encoding="utf-8", newline="\n")
    (q,) = flags.adopt(["F-0001"], repo=repo)
    assert (q.status, q.rule, q.alternatives) == ("proposed", rule, agreeing.alternatives)
    assert q.functions == (F30, F50) and q.evidence == p.evidence
    assert q.candidate_sha256 == lf_sha256(BY_HAND)
    assert (q.regate_exit, q.regate_variant, q.regate_log) == (flags.NOT_RUN, "empty", "")
    assert "adopted by hand" in q.reason
    assert flags.read_queue(queue_of(repo)) == [q]
    assert (repo / p.candidate).read_text(encoding="utf-8") == BY_HAND


def test_adopt_refuses_a_candidate_missing_a_function(tmp_path):
    """Each function of the evidence must be defined in the candidate; a refusal writes nothing."""
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match=F50):
        flags.adopt(["F-0001"], repo=repo)  # the candidate still marks F50 INCLUDE_ASM
    assert queue_of(repo).read_bytes() == before and p.candidate


@pytest.mark.parametrize(("change", "message"), [
    (dict(status="landed"), "landed"),
    (dict(source="batch", author="reverseapoc lift"), "batch"),
])  # fmt: skip
def test_adopt_refusals(tmp_path, change, message):
    """Only an open sweep or owner proposal is adopted; an unknown id is refused; nothing is
    written."""
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    (repo / p.candidate).write_text(BY_HAND, encoding="utf-8", newline="\n")
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, **change)])
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match=message):
        flags.adopt(["F-0001"], repo=repo)
    with pytest.raises(flags.FlagsError, match="F-0002"):
        flags.adopt(["F-0002"], repo=repo)
    assert queue_of(repo).read_bytes() == before


def test_adopt_keeps_an_owner_proposals_rule_and_functions(tmp_path):
    """Owner ruling 2026-12-09 (F-0124): an owner proposal's rule is the owner's, not one its
    evidence shares, so adopt pins the candidate and keeps the rule, its alternatives and its
    functions."""
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    (repo / p.candidate).write_text(BY_HAND, encoding="utf-8", newline="\n")
    owner = dataclasses.replace(p, source="owner", rule="wcc386@10.6 -4r -ox -s -fpi",
                                alternatives=(), functions=(F30,))  # fmt: skip
    flags.write_queue(queue_of(repo), [owner])
    (q,) = flags.adopt(["F-0001"], repo=repo)
    assert (q.source, q.rule, q.alternatives, q.functions) == ("owner", owner.rule, (), (F30,))
    assert (q.status, q.candidate_sha256) == ("proposed", lf_sha256(BY_HAND))


def test_cli_adopt(tmp_path, capsys):
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    (repo / p.candidate).write_text(BY_HAND, encoding="utf-8", newline="\n")
    assert cli_main(["flags", "adopt", "F-0001", "--repo", str(repo)]) == 0
    assert "F-0001  proposed" in capsys.readouterr().out


# `flags reject` (owner ruling 2026-12-04): F-0014, F-0019, F-0028 and F-0030 proposed only
# functions matched since under the base rule, so the owner closes them with a reason.
def test_reject_closes_an_open_proposal_with_the_owners_reason(tmp_path):
    """The proposal is rejected, its reason names who, when and why, nothing else changes, and
    a rejected proposal is no longer open (a later hit opens a new one)."""
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    (q,) = flags.reject(["F-0001"], "owner", "every function matched since", repo=repo,
                        today="2026-12-04")  # fmt: skip
    why = "rejected by owner on 2026-12-04: every function matched since"
    assert q == dataclasses.replace(p, status="rejected", reason=why)
    assert flags.read_queue(queue_of(repo)) == [q]
    assert q.status not in flags.OPEN_STATUSES


@pytest.mark.parametrize(("ids", "message"), [
    (["F-0002"], "F-0002"),
    (["F-0001", "F-0001"], "once"),
])  # fmt: skip
def test_reject_refusals_write_nothing(tmp_path, ids, message):
    repo = make_repo(tmp_path)
    _failed_by_conflict(repo)
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match=message):
        flags.reject(ids, "owner", "why", repo=repo)
    assert queue_of(repo).read_bytes() == before


def test_reject_refuses_a_closed_proposal_and_an_empty_reason(tmp_path):
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, status="landed")])
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match="landed"):
        flags.reject(["F-0001"], "owner", "why", repo=repo)
    with pytest.raises(flags.FlagsError, match="reason"):
        flags.reject(["F-0001"], "owner", "  ", repo=repo)
    assert queue_of(repo).read_bytes() == before


def test_cli_reject(tmp_path, capsys):
    repo = make_repo(tmp_path)
    _failed_by_conflict(repo)
    assert cli_main(["flags", "reject", "F-0001", "--by", "owner", "--reason", "matched since",
                     "--repo", str(repo)]) == 0  # fmt: skip
    assert "F-0001  rejected" in capsys.readouterr().out


# Owner ruling 2026-11-24 (F-0013): a function's C is taken from its first hit whose
# declarations agree with the committed unit's, else from its latest hit. F30 calls FA0, which
# the committed unit defines as void(void); an old hit prototypes FA0 another way (E1062).
FA0_DEF = f"void {FA0}(void)\n{{\n    return;\n}}\n"
COMMITTED_FA0 = f'/* committed */\n#include "apoc.h"\n\nINCLUDE_ASM({F30});\n\n{FA0_DEF}'


def _calls_fa0(prototype: str, tag: str) -> str:
    return (f'/* {tag} */\n#include "apoc.h"\n\n{prototype}\n\nint {F30}(int a)\n{{\n'
            f"    {FA0}();\n    return a + {len(tag)};\n}}\n\n"
            f"INCLUDE_ASM({F50});\nINCLUDE_ASM({FA0});\n")


STALE = _calls_fa0(f"int {FA0}(int a);", "stale")
AGREES = _calls_fa0(f"void {FA0}(void);", "agrees")
OTHER_STALE = _calls_fa0(f"short {FA0}(short a);", "other stale")


def _f30_hits(repo: Path, *texts: str) -> None:
    """The committed unit, then one F30 attempt per text, in order, each hitting under cell 5."""
    (repo / "src" / "ufo2p").mkdir(parents=True, exist_ok=True)
    _commit_src(repo, COMMITTED_FA0)
    for n, text in enumerate(texts, start=1):
        make_attempt(repo, F30, attempt=n, checks=[(1, True, sweep_doc(F30, hits={5}), text)])


@pytest.mark.parametrize(("texts", "taken"), [
    ((STALE, AGREES), AGREES),  # the first hit that agrees, though it came later
    ((AGREES, STALE), AGREES),  # an agreeing first hit stays
    ((STALE, OTHER_STALE), OTHER_STALE),  # none agrees: the latest
])  # fmt: skip
def test_merge_takes_the_first_hit_that_agrees_with_the_committed_c(tmp_path, texts, taken):
    """The candidate is built from the hit taken for each function: its whole file when that
    function is the first, so no other hit's prototype is left in it; every hit stays evidence."""
    repo = make_repo(tmp_path)
    _f30_hits(repo, *texts)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.functions, len(p.evidence)) == ("proposed", (F30,), 2)
    candidate = (repo / p.candidate).read_text(encoding="utf-8")
    assert candidate == taken and p.candidate_sha256 == lf_sha256(taken)
    (rebuilt,) = flags.rebuild(["F-0001"], repo=repo)
    assert rebuilt == p and (repo / p.candidate).read_text(encoding="utf-8") == taken


def test_rebuild_takes_the_agreeing_hit_and_keeps_the_evidence_order(tmp_path):
    """F-0013's shape: the stale hit of F30 comes first, a second function hits in between and
    the agreeing hit of F30 comes last; the rebuilt candidate holds the agreeing F30 and F50."""
    repo = make_repo(tmp_path)
    _f30_hits(repo, STALE)
    make_attempt(repo, F50, checks=[(1, True, sweep_doc(F50, hits={5}),
                                     c_text(F50, marked=(F30,), tag="B"))])  # fmt: skip
    make_attempt(repo, F30, attempt=2, checks=[(1, True, sweep_doc(F30, hits={5}), AGREES)])
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    stale, agrees = (f"build/driver/{RUN}/ufo2p/{F30}/attempt-{n}/checks/0001.json"
                     for n in (1, 2))  # fmt: skip
    flags.write_queue(queue_of(repo), [dataclasses.replace(
        p, evidence=(stale, f"build/driver/{RUN}/ufo2p/{F50}/attempt-1/checks/0001.json",
                     agrees))])  # fmt: skip
    (q,) = flags.rebuild(["F-0001"], repo=repo)
    assert q.status == "proposed", q.reason
    assert q.evidence[0] == stale and q.evidence[2] == agrees
    text = (repo / q.candidate).read_text(encoding="utf-8")
    assert f"int {FA0}(int a);" not in text and "/* agrees */" in text
    defs = contextpack.definitions(text)
    assert defs[F30].source == contextpack.definitions(AGREES)[F30].source
    assert F50 in defs and q.candidate_sha256 == lf_sha256(text)


# ---- Task 3: flags regate ----

KEEP, OTHER = "func_00060C50", "func_0008A0E0"
STARTS = {KEEP: 0x60C50, F30: 0x61F30, F50: 0x61F50, FA0: 0x61FA0, OTHER: 0x8A0E0}
UNITS = {KEEP: UNIT, F30: UNIT, F50: UNIT, FA0: UNIT, OTHER: "u_00089980"}
SHA1 = "1" * 40


def regate_repo(tmp_path: Path, *, matched: tuple[str, ...] = (OTHER,),
                candidate: str | None = None) -> Path:  # fmt: skip
    """A checkout with a manifest, functions.csv, status.csv (`matched` rows), a committed
    src/ unit of another unit, and F-0001 queued for func_00061F30 of u_00060c50."""
    repo = make_repo(tmp_path)
    write_manifest(repo / "config" / "targets.toml", {"UFO2P.EXE": b"u", "TACP.EXE": b"t"})
    rows = [FunctionRow(start, start + 0x10, name, "game", UNITS[name], "call")
            for name, start in sorted(STARTS.items(), key=lambda item: item[1])]  # fmt: skip
    write_functions_csv(repo / "config" / "ufo2p" / "functions.csv", rows, "UFO2P.EXE")
    write_status(repo, "ufo2p", [(STARTS[n], n, UNITS[n], "matched", "100.00") for n in matched])
    (repo / "src" / "ufo2p").mkdir(parents=True)
    (repo / "src" / "ufo2p" / "u_00089980.c").write_text(c_text(OTHER, tag="committed"),
                                                         encoding="utf-8", newline="\n")
    text = candidate if candidate is not None else c_text(F30, marked=(F50, FA0), tag="hit")
    path = repo / "build" / "flags" / "F-0001" / f"{UNIT}.c"
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    keeps = tuple(n for n in matched if UNITS[n] == UNIT)
    flags.write_queue(queue_of(repo), [_proposal(keeps=keeps, candidate_sha256=lf_sha256(text),
                                                 siblings=())])  # fmt: skip
    return repo


class FakeCheck:
    """check_unit stand-in: every function the unit file defines (contextpack.definitions) is
    scored from `scores` (default 100); the land lands every matched start of other units plus
    the defined ones, minus `drop`."""

    def __init__(self, scores: dict[str, float] | None = None, drop: tuple[str, ...] = ()):
        self.scores = scores or {}
        self.drop = {STARTS[name] for name in drop}
        self.calls: list[dict] = []

    def __call__(self, exe, unit, **kw):
        text = (Path(kw["src_root"]) / exe / f"{unit}.c").read_text(encoding="utf-8")
        cflags_text = Path(kw["cflags"]).read_text(encoding="utf-8")
        self.calls.append({**kw, "exe": exe, "unit": unit, "text": text,
                           "cflags_text": cflags_text})  # fmt: skip
        fns = []
        for name in sorted(contextpack.definitions(text)):
            percent = self.scores.get(name, 100.0)
            ok = percent == 100.0
            fns.append(FunctionCheck(name, STARTS[name], 16, percent,
                                     RelocResult(ok, (), frozenset(), frozenset()), ok,
                                     0 if ok else 3, None))  # fmt: skip
        landed = ({STARTS[OTHER]} | {fn.va for fn in fns}) - self.drop
        good = all(fn.ok for fn in fns) and not self.drop
        land = LandResult(b"", SHA1 if good else "f" * 40, SHA1, tuple(sorted(landed)), 0)
        return CheckResult(exe, unit, "wcc386@10.6", ("-4r",), tuple(fns),
                           (ExeLand("UFO2P.EXE", land),))  # fmt: skip


def _snapshot(repo: Path) -> dict[str, tuple[str, int]]:
    """sha256 and mtime of config/cflags.txt and every file under src/."""
    files = [repo / "config" / "cflags.txt", *sorted((repo / "src").rglob("*"))]
    return {p.as_posix(): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
            for p in files if p.is_file()}  # fmt: skip


def test_regate_writes_nothing_shared(tmp_path):
    repo = regate_repo(tmp_path)
    before = _snapshot(repo)
    fake = FakeCheck()
    report = flags.regate(["F-0001"], repo=repo, check_fn=fake)
    assert _snapshot(repo) == before
    (call,) = fake.calls
    work = repo / "build" / "flags" / "F-0001"
    assert Path(call["cflags"]) == work / "cflags.txt"
    assert Path(call["src_root"]) == work / "src"
    assert call["text"] == (work / f"{UNIT}.c").read_text(encoding="utf-8")
    assert (work / "src" / "ufo2p" / "u_00089980.c").is_file()  # the rest of src/ is copied
    committed = (repo / "config" / "cflags.txt").read_text(encoding="utf-8")
    temp = call["cflags_text"]
    assert temp.startswith(committed) and temp[len(committed) :].count("\n") == 1
    rules = parse_cflags(temp, versions=("10.6", "10.5", "11.0"))
    rule = select_rule(rules, f"src/ufo2p/{UNIT}.c")
    assert " ".join([rule.spec, *rule.flags]) == "wcc386@10.6 -4r -ot -s -fpi"
    assert select_rule(rules, "src/ufo2p/u_00089980.c").flags == ("-4r", "-s", "-fpi")
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit, p.regate_variant) == ("regated", 0, "as-written")
    assert (p.variant_sha256, p.reverted) == ("", ())  # the full candidate passed
    assert not (work / f"{UNIT}.reduced.c").exists()
    assert p.regate_log == "build/flags/F-0001/regate.json" and (repo / p.regate_log).is_file()
    assert report.exit_code == 0


def test_regate_refuses_the_committed_cflags(tmp_path):
    repo = regate_repo(tmp_path)
    committed = repo / "config" / "cflags.txt"
    before = committed.read_bytes()
    (p,) = flags.read_queue(queue_of(repo))
    with pytest.raises(flags.FlagsError, match="committed"):
        flags.temp_cflags(committed, committed, p)
    with pytest.raises(flags.FlagsError, match="committed"):
        flags.temp_cflags(repo / "config" / "." / "cflags.txt", committed, p)
    assert committed.read_bytes() == before


def test_regate_kept_function_drop(tmp_path):
    """DEC-03 adjacency: a kept (matched) function of the unit at 99.99 under the rule."""
    repo = regate_repo(tmp_path, matched=(OTHER, KEEP),
                       candidate=c_text(KEEP, F30, marked=(F50, FA0), tag="hit"))
    report = flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck({KEEP: 99.99}))
    (p,) = flags.read_queue(queue_of(repo))
    assert p.keeps == (KEEP,)
    assert (p.status, p.regate_exit, p.regate_variant) == ("failed", 1, "as-written")
    assert KEEP in p.reason and report.exit_code == 1


def test_regate_cross_check_drop(tmp_path):
    """A landed set one matched start short of status.csv fails the cross-check."""
    repo = regate_repo(tmp_path)
    flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck(drop=(OTHER,)))
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("failed", 1)
    assert OTHER in p.reason


def test_regate_cross_check_drop_with_a_passing_check(tmp_path):
    """The check passes but the cross-check reports a problem: exit 1."""
    repo = regate_repo(tmp_path)
    seen = []

    def cross(splices, matched, defined, *, owners=None):
        seen.append((matched, defined))
        return [f"ufo2p: {OTHER} at 0x0008A0E0 is matched but was not landed"]

    flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck(), cross_check_fn=cross)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("failed", 1)
    matched, defined = seen[0]
    assert set(matched["UFO2P.EXE"]) == {STARTS[OTHER]}
    assert defined == {"UFO2P.EXE": {STARTS[F30]: UNIT}}


def test_regate_reduced_variant(tmp_path):
    """D-28: as written, only the co-defined neighbour misses; the reduced candidate (the
    neighbour back to INCLUDE_ASM) passes."""
    repo = regate_repo(tmp_path, candidate=c_text(F30, F50, marked=(FA0,), tag="hit"))
    fake = FakeCheck({F50: 46.45})
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit, p.regate_variant) == ("regated", 0, "reduced")
    first, second = fake.calls
    assert f"int {F50}(int a)" in first["text"]
    assert f"INCLUDE_ASM({F50});" in second["text"] and f"int {F50}(" not in second["text"]
    assert f"int {F30}(int a)" in second["text"]
    assert (repo / p.candidate).read_text(encoding="utf-8") == first["text"]  # kept as hit
    # fix round 1: the variant that passed is pinned for 07-24's approve
    reduced = repo / "build" / "flags" / "F-0001" / f"{UNIT}.reduced.c"
    assert reduced.read_text(encoding="utf-8") == second["text"]
    assert flags.variant_path(p) == f"build/flags/F-0001/{UNIT}.reduced.c"
    assert p.variant_sha256 == lf_sha256(second["text"]) and p.reverted == (F50,)
    listed = p.line()
    assert "WARNING" in listed and F50 in listed and "INCLUDE_ASM" in listed


def test_regate_failing_reduced_variant_pins_nothing(tmp_path):
    repo = regate_repo(tmp_path, candidate=c_text(F30, F50, marked=(FA0,), tag="hit"))

    class Neighbour(FakeCheck):
        """F50 misses as written; as INCLUDE_ASM, the target misses too (research A13)."""

        def __call__(self, exe, unit, **kw):
            text = (Path(kw["src_root"]) / exe / f"{unit}.c").read_text(encoding="utf-8")
            self.scores = {F50: 46.45} if f"int {F50}(" in text else {F30: 87.5}
            return super().__call__(exe, unit, **kw)

    flags.regate(["F-0001"], repo=repo, check_fn=Neighbour())
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_variant, p.variant_sha256, p.reverted) == (
        "failed", "reduced", "", ())
    assert not (repo / "build" / "flags" / "F-0001" / f"{UNIT}.reduced.c").exists()


def test_regate_no_reduced_retry_when_the_target_misses(tmp_path):
    repo = regate_repo(tmp_path, candidate=c_text(F30, F50, marked=(FA0,), tag="hit"))
    fake = FakeCheck({F30: 90.0, F50: 46.45})
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    # one as-written check per rule tried (the rule, then its one alternative), none reduced
    assert len(fake.calls) == 2 and (p.status, p.regate_variant) == ("failed", "as-written")


def test_reduced_swaps_the_neighbour_for_include_asm():
    text = c_text(F30, F50, marked=(FA0,), tag="hit")
    reduced = flags._reduced(text, F50)
    assert f"INCLUDE_ASM({F50});" in reduced and f"int {F50}(" not in reduced
    assert f"int {F30}(int a)" in reduced and f"INCLUDE_ASM({FA0});" in reduced


def test_regate_names_every_function_the_landing_newly_matches(tmp_path):
    """Review 2026-11-20 (F-0035): gate matches every function the unit defines, so a passing
    re-gate refreshes `functions` to each defined function status.csv has not matched (the hit
    ones first), `keeps` to the unit's matched ones and `siblings` to the rest; a function
    matched since it hit drops out of `functions`, and one defined but never hit joins it."""
    repo = regate_repo(tmp_path, matched=(OTHER, KEEP),
                       candidate=c_text(KEEP, F30, F50, marked=(FA0,), tag="hit"))
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(
        p, functions=(F50, KEEP), keeps=(), siblings=(f"{F30} partial 20.00",))])
    flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck())
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("regated", 0)
    assert (p.functions, p.keeps) == ((F50, F30), (KEEP,))
    assert p.siblings == (f"{KEEP} matched 100.00", f"{FA0} unattempted")


def _commit_src(repo: Path, text: str) -> None:
    (repo / "src" / "ufo2p" / f"{UNIT}.c").write_text(text, encoding="utf-8", newline="\n")


def test_regate_splices_the_committed_c_of_matched_functions(tmp_path):
    """Owner ruling R2 (2026-11-21): the committed text of the unit's matched functions
    replaces the candidate's own definitions of them, the whole unit is re-proven on that
    spliced candidate, and the queue pins it, so approve lands it and its refusal to change
    matched C (_refuse_matched_rewrite) passes."""
    committed = c_text(KEEP, marked=(F30, F50, FA0), tag="committed")
    repo = regate_repo(tmp_path, matched=(OTHER, KEEP),
                       candidate=c_text(KEEP, F30, marked=(F50, FA0), tag="hit"))
    _commit_src(repo, committed)
    fake = FakeCheck()
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("regated", 0)
    (call,) = fake.calls
    keep = contextpack.definitions(committed)[KEEP].source
    assert keep in call["text"] and f"int {F30}(int a)" in call["text"]
    candidate = repo / p.candidate
    assert candidate.read_text(encoding="utf-8") == call["text"]
    assert p.candidate_sha256 == lf_sha256(call["text"])
    log = json.loads((repo / p.regate_log).read_text(encoding="utf-8"))
    assert log["spliced"] == [KEEP]
    flags._refuse_matched_rewrite(repo, p, candidate, call["text"])  # approve's backstop passes


SPLICE_FAILS = {
    # F-0035's shape: the committed C reads an extern the candidate declares another way
    "conflict": ("/* committed */\n#include \"apoc.h\"\n\nextern char D_000F3DC8[];\n\n"
                 f"void {KEEP}(void)\n{{\n    *(signed char *)((D_000F3DC8)) = 1;\n}}\n",
                 "/* hit */\n#include \"apoc.h\"\n\nextern unsigned char D_000F3DC8;\n\n"
                 f"void {KEEP}(void)\n{{\n    D_000F3DC8 = 1;\n}}\n\nint {F30}(int a)\n{{\n"
                 "    return a;\n}\n", "D_000F3DC8"),
    "dropped": (c_text(KEEP, tag="committed"), c_text(F30, tag="hit"), "neither defines"),
}  # fmt: skip


@pytest.mark.parametrize("case", SPLICE_FAILS)
def test_regate_fails_when_the_matched_c_cannot_be_spliced(tmp_path, case):
    """R2: a candidate the committed C cannot go into fails the regate with the reason, runs
    no check and leaves the candidate as it was."""
    committed, candidate, match = SPLICE_FAILS[case]
    repo = regate_repo(tmp_path, matched=(OTHER, KEEP), candidate=candidate)
    _commit_src(repo, committed)
    fake = FakeCheck()
    report = flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("failed", 1) and report.exit_code == 1
    assert fake.calls == []
    assert KEEP in p.reason and match in p.reason and "splice" in p.reason
    assert (repo / p.candidate).read_text(encoding="utf-8") == candidate
    assert p.candidate_sha256 == lf_sha256(candidate)


def test_regate_records_cflags_sha(tmp_path):
    repo = regate_repo(tmp_path)
    flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck())
    (p,) = flags.read_queue(queue_of(repo))
    committed = (repo / "config" / "cflags.txt").read_text(encoding="utf-8")
    assert p.regate_cflags_sha256 == lf_sha256(committed)
    assert flags.cflags_sha256(repo / "config" / "cflags.txt") == lf_sha256(committed)


def test_regate_check_error_is_exit_2(tmp_path):
    repo = regate_repo(tmp_path)

    def broken(exe, unit, **kw):
        raise CheckError("compile failed: made-up")

    flags.regate(["F-0001"], repo=repo, check_fn=broken)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("failed", 2) and "compile failed" in p.reason


def test_regate_refusals(tmp_path):
    repo = regate_repo(tmp_path)
    with pytest.raises(flags.FlagsError, match="F-0009"):
        flags.regate(["F-0009"], repo=repo, check_fn=FakeCheck())
    candidate = repo / "build" / "flags" / "F-0001" / f"{UNIT}.c"
    text = candidate.read_bytes()
    candidate.write_text("changed\n", encoding="utf-8")
    with pytest.raises(flags.FlagsError, match="candidate"):
        flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck())
    candidate.write_bytes(text)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, status="landed")])
    with pytest.raises(flags.FlagsError, match="landed"):
        flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck())


RULE, ALT1, ALT2 = ("wcc386@10.6 -4r -ot -s -fpi", "wcc386@10.6 -4r -oneatx -s -fpi",
                    "wcc386@10.5 -4r -oneatx -s -fpi")  # fmt: skip


class RuleCheck(FakeCheck):
    """F30 scores 100 only under the rules in `passing` (read from the temporary cflags)."""

    def __init__(self, passing: tuple[str, ...]):
        super().__init__()
        self.passing = passing

    def __call__(self, exe, unit, **kw):
        line = Path(kw["cflags"]).read_text(encoding="utf-8").splitlines()[-1]
        self.scores = {} if any(f"  {rule}  #" in line for rule in self.passing) else {F30: 87.5}
        return super().__call__(exe, unit, **kw)


def _alternatives_repo(tmp_path: Path) -> Path:
    repo = regate_repo(tmp_path)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, alternatives=(ALT1, ALT2))])
    return repo


def test_regate_tries_the_alternatives_in_order(tmp_path):
    """Spike 014 E3 (F-0085, owner ruling 2026-12-08): when the rule fails, the alternatives are
    tried in order; the first that passes becomes the rule and the others stay alternatives,
    and the report and the log name every rule tried with its result."""
    repo = _alternatives_repo(tmp_path)
    fake = RuleCheck((ALT1, ALT2))
    report = flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit, p.rule, p.alternatives) == ("regated", 0, ALT1,
                                                                 (RULE, ALT2))  # fmt: skip
    assert len(fake.calls) == 2 and p.reason == "" and report.exit_code == 0
    work = repo / "build" / "flags" / "F-0001"
    assert f"  {ALT1}  #" in (work / "cflags.txt").read_text(encoding="utf-8")
    assert [(v.rule, v.exit) for v in report.variants[0]] == [(RULE, 1), (ALT1, 0)]
    out = report.format()
    assert f"as-written under {RULE}: exit 1" in out and f"as-written under {ALT1}: exit 0" in out
    log = json.loads((repo / p.regate_log).read_text(encoding="utf-8"))
    assert log["rule"] == ALT1
    assert [(v["rule"], v["exit"]) for v in log["variants"]] == [(RULE, 1), (ALT1, 0)]


def test_regate_fails_with_the_first_rules_reason_when_no_alternative_passes(tmp_path):
    repo = _alternatives_repo(tmp_path)
    fake = RuleCheck(())
    report = flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit, p.rule, p.alternatives) == ("failed", 1, RULE, (ALT1, ALT2))
    assert len(fake.calls) == 3 and F30 in p.reason
    work = repo / "build" / "flags" / "F-0001"
    assert f"  {RULE}  #" in (work / "cflags.txt").read_text(encoding="utf-8")
    assert [v.rule for v in report.variants[0]] == [RULE, ALT1, ALT2]
    log = json.loads((repo / p.regate_log).read_text(encoding="utf-8"))
    assert log["rule"] == RULE and len(log["variants"]) == 3


def test_regate_tries_no_alternative_when_the_rule_passes(tmp_path):
    repo = _alternatives_repo(tmp_path)
    fake = RuleCheck((RULE, ALT1))
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.rule, p.alternatives) == ("regated", RULE, (ALT1, ALT2))
    assert len(fake.calls) == 1


# Spike 014 E2 (F-0021, owner ruling 2026-12-08): a session that appends its function after a
# later row makes the unit compile out of the original's order, so a candidate keeps every
# function at its address position (its INCLUDE_ASM marker's place).
APPENDED = c_text(FA0, F30, marked=(F50,), tag="appended")  # F30 after F50's marker and FA0


def _in_order(text: str, *needles: str) -> bool:
    places = [text.index(needle) for needle in needles]
    return places == sorted(places)


ORDER = (f"int {F30}(int a)", f"INCLUDE_ASM({F50});", f"int {FA0}(int a)")


def test_propose_puts_the_hit_at_its_address(tmp_path):
    repo = make_repo(tmp_path)
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits={5}), APPENDED)])
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    text = (repo / p.candidate).read_text(encoding="utf-8")
    assert _in_order(text, *ORDER) and p.candidate_sha256 == lf_sha256(text)
    assert contextpack.definitions(text)[F30].source == (
        contextpack.definitions(APPENDED)[F30].source)


def test_regate_checks_and_pins_the_candidate_in_address_order(tmp_path):
    """A candidate queued out of order (F-0021's) is checked in address order, and the queue
    pins that text for approve."""
    repo = regate_repo(tmp_path, candidate=APPENDED)
    fake = FakeCheck()
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    (call,) = fake.calls
    assert _in_order(call["text"], *ORDER) and p.status == "regated"
    assert (repo / p.candidate).read_text(encoding="utf-8") == call["text"]
    assert p.candidate_sha256 == lf_sha256(call["text"])


def test_adopt_pins_the_candidate_in_address_order(tmp_path):
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    by_hand = BY_HAND.replace(f"\nint {F30}(int a)\n{{\n    return a + (int)sizeof(T_0008);\n}}\n",
                              "") + f"\nint {F30}(int a)\n{{\n    return a + 1;\n}}\n"
    assert not _in_order(by_hand, f"int {F30}(", f"int {F50}(")
    (repo / p.candidate).write_text(by_hand, encoding="utf-8", newline="\n")
    (q,) = flags.adopt(["F-0001"], repo=repo)
    text = (repo / p.candidate).read_text(encoding="utf-8")
    assert _in_order(text, f"int {F30}(", f"int {F50}(") and q.candidate_sha256 == lf_sha256(text)


# One bad hit never aborts a whole propose (owner, 2026-12-30): C that declares a name two ways
# and has a function to move fails its own proposal, with the file and the names in the reason.
CLASH = (f'/* clash */\n#include "apoc.h"\n\nextern int D_00300000;\n\nint D_00300000;\n\n'
         f"INCLUDE_ASM({F50});\n\nint {F30}(int a)\n{{\n    return a + D_00300000;\n}}\n")
CLASH_HIT = f"build/driver/{RUN}/ufo2p/{F30}/attempt-1/checks/0001.c"


BAD_HITS = {  # the hit's bytes, and what the reason names beside its file
    "declared-two-ways": (CLASH.encode(), "D_00300000"),
    # a conditional the D-12 parser refuses: no definition is found to move
    "cannot-be-moved": (f"#ifdef A\n#endif\n{c_text(F30, marked=(F50,))}".encode(), F30),
    "not-utf-8": (CLASH.replace("clash", "caf\u00e9").encode("latin-1"), "not UTF-8"),
}


def _attempt_with(repo: Path, function: str, data: bytes, attempt: int = 1) -> None:
    root = make_attempt(repo, function, attempt=attempt,
                        checks=[(1, True, sweep_doc(function, hits={5}), "")])
    (root / "checks" / "0001.c").write_bytes(data)


@pytest.mark.parametrize("case", BAD_HITS)
def test_propose_fails_only_the_hit_that_cannot_be_put_in_address_order(tmp_path, case):
    repo = make_repo(tmp_path)
    fine, unit = "func_00070000", "u_00070000"
    data, named = BAD_HITS[case]
    _attempt_with(repo, F30, data)
    make_attempt(repo, fine, unit=unit,
                 checks=[(1, True, sweep_doc(fine, unit=unit, hits={5}), c_text(fine))])
    report = flags.propose([RUN], repo=repo)
    assert report.added == ("F-0001", "F-0002")
    bad, good = flags.read_queue(queue_of(repo))
    assert (bad.functions, bad.status, bad.rule) == ((F30,), "failed", "")
    assert CLASH_HIT in bad.reason and named in bad.reason
    assert (repo / bad.candidate).read_bytes() == data  # as it hit, to mend by hand
    assert bad.candidate_sha256 == hashlib.sha256(data).hexdigest()
    assert (good.functions, good.status, good.rule) == ((fine,), "proposed", spec(5))
    assert flags.rebuild(["F-0001"], repo=repo) == (bad,)  # nor does it abort a rebuild


def test_a_later_hit_of_the_unit_keeps_why_the_proposal_failed(tmp_path):
    repo = make_repo(tmp_path)
    _decl_unit(repo, CLASH, c_text(F50, marked=(F30,)))
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.functions, p.status, p.rule, len(p.evidence)) == ((F30, F50), "failed", "", 2)
    assert CLASH_HIT in p.reason and "D_00300000" in p.reason


def test_a_later_hit_that_is_not_utf_8_fails_the_proposal_it_joins(tmp_path):
    """Merged into the unit's open proposal, or read again when that one is built from all its
    hits (F30's first hit disagrees with the committed unit)."""
    data, named = BAD_HITS["not-utf-8"]
    repo = make_repo(tmp_path / "merged")
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits={5}), c_text(F30))])
    _attempt_with(repo, F50, data)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.functions, p.status, p.rule) == ((F30, F50), "failed", "")
    assert CLASH_HIT.replace(F30, F50) in p.reason and named in p.reason

    repo = make_repo(tmp_path / "built")
    (repo / "src" / "ufo2p").mkdir(parents=True)
    _commit_src(repo, CONFLICT_B)  # T_0008 is a short there, an int in F30's first hit
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits={5}), CONFLICT_A)])
    _attempt_with(repo, F30, data, attempt=2)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.functions, p.status, len(p.evidence)) == ((F30,), "failed", 2)
    assert CLASH_HIT.replace("attempt-1", "attempt-2") in p.reason and named in p.reason


def test_a_later_hit_that_cannot_be_read_as_c_fails_the_proposal_it_joins(tmp_path, monkeypatch):
    def broken(*args):
        raise contextpack.ContextPackError("made up")

    repo = make_repo(tmp_path)
    hitting = _decl_unit(repo)
    monkeypatch.setattr(flags, "_spliced", broken)
    flags.propose([RUN], repo=repo)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.functions, p.status, p.rule) == ((F30, F50), "failed", "")
    assert hitting in p.reason and "made up" in p.reason


def test_regate_fails_only_the_candidate_that_cannot_be_put_in_address_order(tmp_path):
    """The bad candidate is recorded FAILED, unchecked and unchanged; the next id still runs."""
    repo = regate_repo(tmp_path, candidate=CLASH)
    (bad,) = flags.read_queue(queue_of(repo))
    text, name = c_text(OTHER, tag="hit"), "u_00089980"
    good = dataclasses.replace(
        bad, id="F-0002", unit=name, glob=f"src/ufo2p/{name}.c", functions=(OTHER,),
        candidate=f"build/flags/F-0002/{name}.c", candidate_sha256=lf_sha256(text))
    (repo / good.candidate).parent.mkdir(parents=True)
    (repo / good.candidate).write_text(text, encoding="utf-8", newline="\n")
    flags.write_queue(queue_of(repo), [bad, good])
    fake = FakeCheck()
    report = flags.regate(["F-0001", "F-0002"], repo=repo, check_fn=fake)
    first, second = flags.read_queue(queue_of(repo))
    assert (first.status, first.regate_exit, first.rule) == ("failed", 1, bad.rule)
    assert f"the candidate {bad.candidate} declares D_00300000 differently" in first.reason
    assert first.candidate_sha256 == bad.candidate_sha256
    assert (repo / bad.candidate).read_text(encoding="utf-8") == CLASH
    assert second.status == "regated" and report.exit_code == 1
    assert [call["unit"] for call in fake.calls] == [name]


def test_adopt_names_the_candidate_that_cannot_be_put_in_address_order(tmp_path):
    repo = regate_repo(tmp_path, candidate=CLASH)
    make_attempt(repo, F30, checks=[(1, True, sweep_doc(F30, hits={5}), CLASH)])
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(
        p, evidence=(CLASH_HIT.replace(".c", ".json"),))])
    before = queue_of(repo).read_bytes()
    why = f"F-0001: the candidate {re.escape(p.candidate)} declares D_00300000 differently"
    with pytest.raises(flags.FlagsError, match=why):
        flags.adopt(["F-0001"], repo=repo)
    assert queue_of(repo).read_bytes() == before
    assert (repo / p.candidate).read_text(encoding="utf-8") == CLASH


def test_cli_regate(tmp_path, monkeypatch, capsys):
    repo = regate_repo(tmp_path)
    monkeypatch.setattr(check, "check_unit", FakeCheck())
    assert cli_main(["flags", "regate", "F-0001", "--repo", str(repo)]) == 0
    assert "F-0001" in capsys.readouterr().out
    monkeypatch.setattr(check, "check_unit", FakeCheck({F30: 50.0}))
    assert cli_main(["flags", "regate", "F-0001", "--repo", str(repo)]) == 1


# ---- 07-24 Task 1: flags approve lands rule, C, docs row and status in one commit ----

OWNER = "Owner Name"
DAY = "2026-10-28"
MODEL = "claude-opus-5-5"  # ruling F33: the only model with a known co-author line
U2, F26 = "u_00026dd0", "func_00026FD0"
SCAFFOLD = '#include "apoc.h"\n\nINCLUDE_ASM(func_00061F30);\nINCLUDE_ASM(func_00061F50);\n'
MATCHING_DOC = (
    "# Matching notes\n\n## Compiler and flags per module\n\n"
    "| Module / file glob | EXE | Compiler@version | Flags | Evidence | Date |\n"
    "|---|---|---|---|---|---|\n"
    "| * | UFO2P.EXE | wcc386@10.6 | -4r -s -fpi | made up | 2026-10-21 |\n"
    "| * | TACP.EXE | wcc386@10.6 | -4r -s -fpi | made up | 2026-10-21 |\n"
    "\nProse after the table.\n\n## Known idioms\n\n| a | b |\n|---|---|\n| x | y |\n"
)
APPROVE_FILES = ("config/cflags.txt", f"src/ufo2p/{UNIT}.c", f"src/ufo2p/{U2}.c",
                 "config/ufo2p/status.csv", "decomphub.progress.json", "docs/matching.md",
                 "config/cflags-proposals.toml")  # fmt: skip


class GitEnv(dict):
    """The environment without CLAUDECODE and git overrides, an empty global config and a
    made-up identity, so the user's git settings and hooks cannot leak into a tmp repo."""

    def __init__(self, tmp_path: Path) -> None:
        super().__init__((k, v) for k, v in os.environ.items()
                         if k != "CLAUDECODE" and not (k.startswith("GIT_")
                                                       and k != "GIT_EXEC_PATH"))  # fmt: skip
        config = tmp_path / "global.gitconfig"
        config.touch()
        self["GIT_CONFIG_GLOBAL"] = str(config)
        self["GIT_CONFIG_NOSYSTEM"] = "1"
        identity = {"user.name": "Flags Test", "user.email": "flags@example.invalid",
                    "init.defaultBranch": "main", "core.autocrlf": "false"}  # fmt: skip
        for i, (key, value) in enumerate(identity.items()):
            self[f"GIT_CONFIG_KEY_{i}"] = key
            self[f"GIT_CONFIG_VALUE_{i}"] = value
        self["GIT_CONFIG_COUNT"] = str(len(identity))

    def __repr__(self) -> str:
        return "<env>"


def _git(repo: Path, env: dict, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=repo, env=env, capture_output=True, check=True)
    return done.stdout.decode("utf-8")


def _attempt_record(function: str, unit: str, attempt: int, *,
                    model: str | None = MODEL) -> dict:  # fmt: skip
    record = _record(function, "PARTIAL", spec(4), attempt=attempt)
    record.update(unit=unit, model=model, cli_version="2.1.308")
    return record


OPUS, FABLE = "claude-opus-5-5", "claude-fable-5-1"
OPUS_LINE = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
FABLE_LINE = "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"


def _v2_attempt(function: str, attempt: int, *, requested: str, pass_n: int = 3,
                run: str = RUN, name: str | None = None) -> dict:  # fmt: skip
    """A v2 attempt record (07-23) of `function`'s start; `name` is its C name (the record's
    `function`, while the attempt directory keeps the func_ placeholder)."""
    record = _attempt_record(function, UNIT, attempt, model=requested)
    record.update(run=run, function=name or function, schema=2, session="matching",
                  worker=0, model_requested=requested,
                  budget_usd=12.5 if requested == FABLE else 5, hook_blocks=0, gate=None,
                  sweep_source=None, sweep_cells_100=[], **{"pass": pass_n})  # fmt: skip
    return record


def test_attempt_models_reads_schema_3(tmp_path):
    """Phase 07.2 (RESEARCH Pitfall 4): a schema-3 record is read as v2 is, its pass and
    requested model, never as v1 (pass 1 and the init `model`)."""
    record = _v2_attempt(F30, 2, requested=FABLE, pass_n=3)
    record.update(schema=3, model=OPUS, effort=None, harness="claude", backend="anthropic",
                  duration_ms=1000, cost_source="cli", giveup=None, hold_run=False)  # fmt: skip
    log = tmp_path / "attempts.jsonl"
    log.write_text(json.dumps(record) + "\n", encoding="utf-8")
    models = flags._attempt_models(log)
    assert models[(RUN, "ufo2p", int(F30.removeprefix("func_"), 16), 2)] == (3, FABLE)


def _evidence(run: str, function: str, attempt: int) -> str:
    return f"build/driver/{run}/ufo2p/{function}/attempt-{attempt}/checks/0005.json"


class FakeGate:
    """The container `gate EXE/UNIT` stand-in: on a pass it writes the unit's functions as
    matched rows to status.csv and rewrites the feed; on a failure it scribbles over both
    (what a half-run tool might leave) and exits 1. It also stands in for the container `lint
    src/<exe>/<unit>.c` (recorded in `lints` with the unit's bytes): exit 0, or the (exit,
    stderr) that `lint_fail` gives the unit."""

    def __init__(self, repo: Path, functions: dict[str, tuple[str, ...]], *,
                 fail: tuple[str, ...] = (),
                 lint_fail: dict[str, tuple[int, str]] | None = None) -> None:  # fmt: skip
        self.repo, self.functions, self.fail = repo, functions, set(fail)
        self.lint_fail = dict(lint_fail or {})
        self.calls: list[list[str]] = []
        self.cflags_seen: list[str] = []
        self.lints: list[tuple[list[str], bytes]] = []

    def __call__(self, argv):
        argv = list(argv)
        if "lint" in argv:
            return self._lint(argv)
        self.calls.append(argv)
        self.cflags_seen.append((self.repo / "config" / "cflags.txt").read_text(encoding="utf-8"))
        exe, unit = argv[argv.index("gate") + 1].split("/")
        status = self.repo / "config" / exe / "status.csv"
        feed = self.repo / "decomphub.progress.json"
        if unit in self.fail:
            status.write_text("scribbled\n", encoding="utf-8")
            feed.write_text('{"scribbled": true}\n', encoding="utf-8")
            return subprocess.CompletedProcess(argv, 1, json.dumps({"ok": False}), "made-up miss")
        names = self.functions[unit]
        rows = [line for line in status.read_text(encoding="utf-8").splitlines()[2:]
                if line and line.split(",")[1] not in names]  # fmt: skip
        rows += [f"0x{int(n[5:], 16):08X},{n},{unit},matched,100.00,3,{SHA},{DAY}" for n in names]
        status.write_text(STATUS_HEAD + "".join(r + "\n" for r in sorted(rows)),
                          encoding="utf-8", newline="\n")  # fmt: skip
        feed.write_text(json.dumps({"matched": len(rows)}) + "\n", encoding="utf-8", newline="\n")
        return subprocess.CompletedProcess(argv, 0, json.dumps({"ok": True}), "")

    def _lint(self, argv: list[str]):
        src = argv[argv.index("lint") + 1]
        self.lints.append((argv, (self.repo / src).read_bytes()))
        code, stderr = self.lint_fail.get(Path(src).stem, (0, ""))
        return subprocess.CompletedProcess(argv, code, "lint: 1 files", stderr)


@dataclasses.dataclass
class Approval:
    """A tmp checkout with regated proposals, its git env and the fake container gate."""

    repo: Path
    env: dict
    gate: FakeGate

    def git(self):
        return driver.git_runner(self.repo, env=self.env)

    def head(self) -> str:
        return _git(self.repo, self.env, "rev-parse", "HEAD").strip()

    def files(self) -> dict[str, bytes | None]:
        return {rel: ((self.repo / rel).read_bytes() if (self.repo / rel).is_file() else None)
                for rel in APPROVE_FILES}  # fmt: skip

    def approve(self, ids, **kw):
        kw.setdefault("env", {})
        return flags.approve(ids, OWNER, repo=self.repo, today=DAY, runner=self.gate,
                             git=self.git(), **kw)  # fmt: skip


def _queued(repo: Path, pid: str, unit: str, function: str, text: str, *, attempt: int = 3,
            **changes) -> flags.Proposal:  # fmt: skip
    path = repo / "build" / "flags" / pid / f"{unit}.c"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    fields = dict(id=pid, unit=unit, glob=f"src/ufo2p/{unit}.c", functions=(function,),
                  candidate=f"build/flags/{pid}/{unit}.c", candidate_sha256=lf_sha256(text),
                  evidence=(f"build/driver/{RUN}/ufo2p/{function}/attempt-{attempt}/checks/"
                            "0005.json",),
                  status="regated", regate_exit=0, regate_variant="as-written",
                  regate_cflags_sha256=lf_sha256(CFLAGS_TEXT),
                  regate_log=f"build/flags/{pid}/regate.json")  # fmt: skip
    fields.update(changes)
    for evidence in fields["evidence"]:  # each hit's checks/NNNN.c: here the C that landed
        snapshot = repo / (evidence.removesuffix(".json") + ".c")
        if "/checks/" in evidence and not snapshot.is_file():
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_text(text, encoding="utf-8", newline="\n")
    return _proposal(**fields)


def approve_repo(tmp_path: Path, *, fail: tuple[str, ...] = (), second: bool = False,
                 records: tuple[dict, ...] | None = None,
                 lint_fail: dict[str, tuple[int, str]] | None = None,
                 **changes) -> Approval:  # fmt: skip
    """A committed checkout: cflags.txt (the `*` rule), docs/matching.md, the ufo2p status.csv,
    the feed, attempts.jsonl, scaffolded units, and F-0001 (u_00060c50, func_00061F30)
    regated; with `second`, also F-0002 (u_00026dd0, func_00026FD0)."""
    repo = make_repo(tmp_path)
    env = GitEnv(tmp_path)
    if records is None:
        records = (_attempt_record(F30, UNIT, 3), _attempt_record(F26, U2, 2))
    files = {
        ".gitignore": "build/\n",
        "docs/matching.md": MATCHING_DOC,
        "decomphub.progress.json": "{}\n",
        f"src/ufo2p/{UNIT}.c": SCAFFOLD,
        f"src/ufo2p/{U2}.c": f'#include "apoc.h"\n\nINCLUDE_ASM({F26});\n',
        "progress/attempts.jsonl": "".join(json.dumps(r) + "\n" for r in records),
    }
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding="utf-8", newline="\n")
    write_status(repo, "ufo2p", [(0x61F30, F30, UNIT, "partial", "77.14"),
                                 (0x61F50, F50, UNIT, "partial", "46.45"),
                                 (0x26FD0, F26, U2, "partial", "50.00")])  # fmt: skip
    proposals = [_queued(repo, "F-0001", UNIT, F30, c_text(F30, marked=(F50,), tag="hit"),
                         **changes)]  # fmt: skip
    if second:
        proposals.append(_queued(repo, "F-0002", U2, F26, c_text(F26, tag="hit two"),
                                 attempt=2, siblings=(), alternatives=()))  # fmt: skip
    flags.write_queue(queue_of(repo), proposals)
    _git(repo, env, "init", "-q")
    _git(repo, env, "add", "-A")
    _git(repo, env, "commit", "-q", "-m", "base")
    return Approval(repo, env, FakeGate(repo, {UNIT: (F30,), U2: (F26,)}, fail=fail,
                                        lint_fail=lint_fail))  # fmt: skip


def test_approve_lands_one_commit(tmp_path):
    """D-12/D-13/D-32: one commit holds the rule, the C, status.csv, the feed, the queue and the
    docs row; the message has the co-author, Matched-By and Flags-Approved-By lines."""
    a = approve_repo(tmp_path)
    base = a.head()
    candidate = (a.repo / "build" / "flags" / "F-0001" / f"{UNIT}.c").read_bytes()
    report = a.approve(["F-0001"])
    assert report.landed == ("F-0001",) and report.exit_code == 0
    assert _git(a.repo, a.env, "rev-list", "--count", f"{base}..HEAD").strip() == "1"
    changed = set(_git(a.repo, a.env, "show", "--name-only", "--format=", "HEAD").split())
    assert changed == {"config/cflags.txt", f"src/ufo2p/{UNIT}.c", "config/ufo2p/status.csv",
                       "decomphub.progress.json", "config/cflags-proposals.toml",
                       "docs/matching.md"}  # fmt: skip
    assert _git(a.repo, a.env, "status", "--porcelain") == ""
    cflags_text = (a.repo / "config" / "cflags.txt").read_text(encoding="utf-8")
    assert cflags_text == CFLAGS_TEXT + (f"src/ufo2p/{UNIT}.c  wcc386@10.6 -4r -ot -s -fpi  "
                                         f"# F-0001 approved {OWNER} {DAY}\n")  # fmt: skip
    assert (a.repo / "src" / "ufo2p" / f"{UNIT}.c").read_bytes() == candidate
    (p,) = flags.read_queue(queue_of(a.repo))
    assert (p.status, p.approved_by, p.approved_date) == ("landed", OWNER, DAY)
    row = (f"| src/ufo2p/{UNIT}.c | UFO2P.EXE | wcc386@10.6 | -4r -ot -s -fpi | F-0001 approved "
           f"by {OWNER} (re-gate log under build/flags/) | {DAY} |\n")  # fmt: skip
    doc = (a.repo / "docs" / "matching.md").read_text(encoding="utf-8")
    assert "| * | TACP.EXE | wcc386@10.6 | -4r -s -fpi | made up | 2026-10-21 |\n" + row in doc
    assert doc.count(row) == 1
    message = _git(a.repo, a.env, "log", "-1", "--format=%B")
    lines = message.splitlines()
    assert lines[0] == f"feat(ufo2p): match {F30} in {UNIT} under approved flags F-0001 (C89)"
    assert driver.COAUTHOR in lines and driver.MATCHED_BY in lines
    assert f"Flags-Approved-By: {OWNER} (F-0001, {DAY})" in lines
    assert f"{F50} partial 46.45" in message  # D-32: the siblings the approval covers
    assert a.gate.calls == [[*driver.CONTAINER_CLI, "gate", f"ufo2p/{UNIT}", "--attempts", "0",
                             "--attempts", "0x00061F30=3", "--json"]]  # fmt: skip
    assert "F-0001 approved" in a.gate.cflags_seen[0]  # the gate ran under the new rule
    shown = report.format()
    assert f"sibling {F50} partial 46.45" in shown and "F-0001" in shown


def test_approve_lands_the_reduced_variant(tmp_path):
    """07-17 note: a proposal that re-gated on D-28's reduced variant lands that C."""
    a = approve_repo(tmp_path)
    candidate = c_text(F30, F50, tag="hit")
    reduced = flags._reduced(candidate, F50)  # the hit's C as it hit, the neighbour reverted
    _requeue(a, candidate, regate_variant="reduced", variant_sha256=lf_sha256(reduced),
             reverted=(F50,))  # fmt: skip
    path = a.repo / "build" / "flags" / "F-0001" / f"{UNIT}.reduced.c"
    path.write_text(reduced, encoding="utf-8", newline="\n")
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert (a.repo / "src" / "ufo2p" / f"{UNIT}.c").read_bytes() == path.read_bytes()


def test_approve_restores_on_gate_failure(tmp_path):
    """A failing gate: every file back byte for byte, the queue row failed with the reason,
    no commit."""
    a = approve_repo(tmp_path, fail=(UNIT,))
    base, before = a.head(), a.files()
    report = a.approve(["F-0001"])
    assert report.exit_code == 1 and report.landed == () and report.failed == ("F-0001",)
    assert a.head() == base
    after = a.files()
    for rel in APPROVE_FILES:
        if rel != "config/cflags-proposals.toml":
            assert after[rel] == before[rel], rel
    (p,) = flags.read_queue(queue_of(a.repo))
    assert p.status == "failed" and "gate" in p.reason and "made-up miss" in p.reason
    assert (p.approved_by, p.approved_date) == ("", "")
    assert _git(a.repo, a.env, "diff", "--cached", "--name-only") == ""


def test_approve_lints_the_landed_unit_before_the_gate(tmp_path):
    """The landed C passes the container C89 lint (`lint src/<exe>/<unit>.c`) before the gate
    runs, the same way the driver lints a unit before its gate."""
    a = approve_repo(tmp_path)
    candidate = (a.repo / "build" / "flags" / "F-0001" / f"{UNIT}.c").read_bytes()
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert a.gate.lints == [([*driver.CONTAINER_CLI, "lint", f"src/ufo2p/{UNIT}.c"], candidate)]
    assert len(a.gate.calls) == 1  # then the gate, once


LINT_MISS = f"src/ufo2p/{UNIT}.c:12:10: fatal error: 'stdio.h' file not found"
NO_CLANG = ("reverseapoc lint: error: clang-18 / clang not found on PATH; the lint gate runs in "
            "the container")  # fmt: skip


@pytest.mark.parametrize(("code", "stderr"), [(1, LINT_MISS), (1, NO_CLANG), (127, "no docker")],
                         ids=["lint-error", "no-clang", "no-container"])  # fmt: skip
def test_approve_refuses_a_unit_that_fails_the_lint(tmp_path, code, stderr):
    """A landed unit that fails the C89 lint, or a lint that cannot run, is refused like a
    failed gate: every file restored, the proposal failed naming the lint, no commit, and the
    gate never runs. A lint that cannot run is never skipped."""
    a = approve_repo(tmp_path, lint_fail={UNIT: (code, stderr)})
    base, before = a.head(), a.files()
    report = a.approve(["F-0001"])
    assert report.exit_code == 1 and report.landed == () and report.failed == ("F-0001",)
    assert a.head() == base
    after = a.files()
    for rel in APPROVE_FILES:
        if rel != "config/cflags-proposals.toml":
            assert after[rel] == before[rel], rel
    (p,) = flags.read_queue(queue_of(a.repo))
    assert p.status == "failed" and p.reason.startswith(f"lint exit {code}")
    assert stderr.split(":")[-1].strip() in p.reason
    assert (p.approved_by, p.approved_date) == ("", "")
    assert a.gate.calls == []  # the gate never ran
    assert _git(a.repo, a.env, "diff", "--cached", "--name-only") == ""
    assert "F-0001 failed: lint exit" in report.format()


def test_approve_order(tmp_path):
    """DEC-03 ordering: a batch lands in the given ID order, one commit each; the second
    proposal's re-gate on the pre-batch cflags.txt stays valid inside the batch."""
    a = approve_repo(tmp_path, second=True)
    base = a.head()
    report = a.approve(["F-0002", "F-0001"])
    assert report.landed == ("F-0002", "F-0001")
    subjects = _git(a.repo, a.env, "log", "--format=%s", f"{base}..HEAD").splitlines()
    assert subjects == [
        f"feat(ufo2p): match {F30} in {UNIT} under approved flags F-0001 (C89)",
        f"feat(ufo2p): match {F26} in {U2} under approved flags F-0002 (C89)",
    ]
    gated = [call[call.index("gate") + 1] for call in a.gate.calls]
    assert gated == [f"ufo2p/{U2}", f"ufo2p/{UNIT}"]
    text = (a.repo / "config" / "cflags.txt").read_text(encoding="utf-8")
    rules = [line.split()[0] for line in text.splitlines() if "approved" in line]
    assert rules == [f"src/ufo2p/{U2}.c", f"src/ufo2p/{UNIT}.c"]
    assert {p.status for p in flags.read_queue(queue_of(a.repo))} == {"landed"}


def refusing_commit(git):
    """`git` with every `commit` refused, as a failing hook would refuse it."""

    def run(args, **kw):
        if "commit" in args:
            return subprocess.CompletedProcess(["git", *args], 1, b"", b"made-up hook refusal")
        return git(args, **kw)

    return run


def _assert_restored(a: Approval, base: str, before: dict[str, bytes | None]) -> None:
    """No commit, every landed file back byte for byte (the queue aside) and nothing staged."""
    assert a.head() == base
    after = a.files()
    for rel in APPROVE_FILES:
        if rel != "config/cflags-proposals.toml":
            assert after[rel] == before[rel], rel
    assert _git(a.repo, a.env, "diff", "--cached", "--name-only") == ""


def test_approve_writes_the_commit_message_under_build_flags(tmp_path):
    """The message file is build/flags/<id>/commit-msg.txt and is the commit's message."""
    a = approve_repo(tmp_path)
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    message = (a.repo / "build" / "flags" / "F-0001" / "commit-msg.txt").read_text("utf-8")
    assert _git(a.repo, a.env, "log", "-1", "--format=%B") == message + "\n"


def test_approve_fails_a_gate_that_leaves_no_matched_row(tmp_path):
    """A gate that exits 0 without a matched status.csv row for the function fails the
    proposal like a failed gate: every file restored, nothing committed."""
    a = approve_repo(tmp_path)
    a.gate.functions[UNIT] = ()
    base, before = a.head(), a.files()
    report = a.approve(["F-0001"])
    assert report.failed == ("F-0001",) and report.landed == ()
    _assert_restored(a, base, before)
    (p,) = flags.read_queue(queue_of(a.repo))
    assert (p.status, p.reason) == ("failed", f"the gate passed without a matched row for {F30}")


def test_approve_restores_then_raises_when_the_commit_fails(tmp_path):
    """Any other error (here the commit, after git add staged the files) restores every file
    and the index, fails the proposal naming the error, then raises."""
    a = approve_repo(tmp_path)
    base, before = a.head(), a.files()
    with pytest.raises(flags.FlagsError, match="git commit -q failed: made-up hook refusal"):
        flags.approve(["F-0001"], OWNER, repo=a.repo, today=DAY, runner=a.gate,
                      git=refusing_commit(a.git()), env={})  # fmt: skip
    _assert_restored(a, base, before)
    (p,) = flags.read_queue(queue_of(a.repo))
    assert p.status == "failed"
    assert p.reason == "approve stopped: FlagsError: git commit -q failed: made-up hook refusal"
    assert (p.approved_by, p.approved_date) == ("", "")


def test_cli_approve(tmp_path, monkeypatch, capsys):
    a = approve_repo(tmp_path)
    git = a.git()
    monkeypatch.setattr(driver, "command_runner", lambda repo, **kw: a.gate)
    monkeypatch.setattr(driver, "git_runner", lambda repo, **kw: git)
    monkeypatch.delenv("REVERSEAPOC_CLAIM", raising=False)
    assert cli_main(["flags", "approve", "F-0001", "--by", OWNER, "--repo", str(a.repo)]) == 0
    out = capsys.readouterr().out
    assert "F-0001" in out and "landed" in out
    (p,) = flags.read_queue(queue_of(a.repo))
    assert p.status == "landed" and p.approved_by == OWNER


# ---- 07-24 Task 2: approve refusals ----


def _stale_candidate(a: Approval) -> dict:
    (a.repo / "build" / "flags" / "F-0001" / f"{UNIT}.c").write_text("changed\n", encoding="utf-8")
    return {}


def _claim(a: Approval) -> dict:
    return {"env": {"REVERSEAPOC_CLAIM": f"ufo2p/{UNIT}"}}


def _dirty_unit(a: Approval) -> dict:
    (a.repo / "src" / "ufo2p" / f"{UNIT}.c").write_text("someone's edit\n", encoding="utf-8")
    return {}


def _dirty(rel: str):
    """A refusal preparer: an uncommitted edit (or a new untracked file) at `rel`."""

    def prepare(a: Approval) -> dict:
        path = a.repo / rel
        old = path.read_text(encoding="utf-8") if path.is_file() else STATUS_HEAD
        path.write_text(old + f"0x00099990,func_00099990,u_00099990,matched,100.00,1,{SHA},{DAY}\n",
                        encoding="utf-8", newline="\n")  # fmt: skip
        return {}

    return prepare


def _bad_variant(a: Approval) -> dict:
    path = a.repo / "build" / "flags" / "F-0001" / f"{UNIT}.reduced.c"
    path.write_text("not the C that passed\n", encoding="utf-8")
    return {}


HELD = "held-made-up.txt"  # a reserved set's picks file under config/benchmarks/


def _reserve(*starts: int):
    """A refusal preparer: config/benchmarks/reserved.txt naming HELD, which holds the ufo2p
    rows at `starts` (owner ruling 2026-12-09)."""

    def prepare(a: Approval) -> dict:
        bench = a.repo / "config" / "benchmarks"
        bench.mkdir(parents=True, exist_ok=True)
        picks = "".join(f"ufo2p 0x{start:08X}\n" for start in starts)
        (bench / HELD).write_text(picks, encoding="utf-8", newline="\n")
        (bench / "reserved.txt").write_text(f"# made up\n{HELD}\n", encoding="utf-8",
                                            newline="\n")  # fmt: skip
        return {}

    return prepare


def _reserve_defined_sibling(a: Approval) -> dict:
    """F-0001's candidate also defines F50, a partial sibling HELD holds: its gate would
    match F50 too."""
    _requeue(a, c_text(F30, F50, tag="hit"))
    return _reserve(0x61F50)(a)


NOT_REGATED = dict(status="proposed", regate_exit=-1, regate_variant="empty",
                   regate_cflags_sha256="", regate_log="")  # fmt: skip


def _transcript(a: Approval, lines: list[str]) -> None:
    """The saved stream of attempt 3 of F30, the attempt F-0001's evidence names."""
    path = a.repo / "build" / "driver" / RUN / "ufo2p" / F30 / "attempt-3" / "transcript.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(line + "\n" for line in lines), encoding="utf-8", newline="\n")


def _init_line(model: str) -> str:
    return json.dumps({"type": "system", "subtype": "init", "model": model})


REFUSALS = {
    # owner ruling 2026-12-09 (todo reserved-rows-in-landings): a reserved row, the target or a
    # sibling the landed C defines, is never matched by a landing; the refusal names the set
    "reserved target": ({}, None, _reserve(0x61F30),
                        rf"ufo2p 0x00061F30 is a row of the reserved set {HELD}"),
    "reserved sibling": ({}, None, _reserve_defined_sibling,
                         rf"ufo2p 0x00061F50 is a row of the reserved set {HELD}"),
    "proposed": (NOT_REGATED, None, None, "proposed"),
    "regate exit 1": (dict(regate_exit=1), None, None, "re-gate exit 1"),
    "changed candidate": ({}, None, _stale_candidate, "candidate"),
    "stale cflags sha": (dict(regate_cflags_sha256="b" * 64), None, None, "older"),
    "claim set": ({}, None, _claim, "REVERSEAPOC_CLAIM"),
    "unit twice": ({}, None, lambda a: {"ids": ["F-0001", "F-0001"]}, "once"),
    "dirty unit": ({}, None, _dirty_unit, "uncommitted"),
    # fix round 1: the gate reads both status.csv files and the feed (D-24 cross-check)
    "dirty own status": ({}, None, _dirty("config/ufo2p/status.csv"), "uncommitted"),
    "dirty other status": ({}, None, _dirty("config/tacp/status.csv"), "uncommitted"),
    "dirty feed": ({}, None, _dirty("decomphub.progress.json"), "uncommitted"),
    "variant sha": (dict(regate_variant="reduced", variant_sha256="c" * 64, reverted=(F50,)),
                    None, _bad_variant, "reduced variant"),
    "unknown model": ({}, (_attempt_record(F30, UNIT, 3, model=None),), None, "model unknown"),
    "other model": ({}, (_attempt_record(F30, UNIT, 3, model="claude-other-1"),), None,
                    "claude-other-1"),
    "no attempt record": ({}, (_attempt_record(F30, UNIT, 2),), None, "model unknown"),
    # a cut-off attempt: the transcript speaks only for an attempt with no record, only through
    # its init event, and the model it names must still be one the co-author table names
    "record without a model": ({}, (_attempt_record(F30, UNIT, 3, model=None),),
                               lambda a: _transcript(a, [_init_line(OPUS)]), "model unknown"),
    "transcript without init": ({}, (), lambda a: _transcript(a, ['{"type":"assistant"}']),
                                "model unknown"),
    "transcript unknown model": ({}, (), lambda a: _transcript(a, [_init_line("claude-other-1")]),
                                 "claude-other-1"),
    # 07-30 fix round 1 (ruling F33): a v2 record's requested model the table does not name
    "v2 unknown model": ({}, (_v2_attempt(F30, 3, requested="claude-made-up-1"),), None,
                         "claude-made-up-1"),
}  # fmt: skip


@pytest.mark.parametrize("case", REFUSALS)
def test_approve_refusals(tmp_path, case):
    """D-12 refusals: each is a FlagsError (exit 2) before any write."""
    changes, records, prepare, match = REFUSALS[case]
    a = approve_repo(tmp_path, records=records, **changes)
    extra = (prepare(a) if prepare else None) or {}
    ids = extra.pop("ids", ["F-0001"])
    base, before = a.head(), a.files()
    with pytest.raises(flags.FlagsError, match=match):
        a.approve(ids, **extra)
    assert a.head() == base and a.files() == before and a.gate.calls == []


def test_approve_lands_beside_a_reserved_sibling_it_cannot_match(tmp_path):
    """A reserved sibling the landed C leaves as INCLUDE_ASM (F50 here) is no match of the
    landing's gate, so it does not refuse the landing."""
    a = approve_repo(tmp_path)
    _reserve(0x61F50)(a)
    assert a.approve(["F-0001"]).landed == ("F-0001",)


def _trailers(a: Approval) -> list[str]:
    lines = _git(a.repo, a.env, "log", "-1", "--format=%B").splitlines()
    return [line for line in lines if line.startswith("Co-Authored-By:")]


def test_approve_a_fable_candidate_names_fable(tmp_path):
    """Orchestrator ruling F33 (07-30 fix round 1): a candidate a Fable attempt wrote (v2,
    keyed on model_requested) approves with the Fable co-author, not the Opus one."""
    a = approve_repo(tmp_path, records=(_v2_attempt(F30, 3, requested=FABLE),))
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [FABLE_LINE]


def test_approve_a_non_claude_arm_candidate_names_its_arm(tmp_path):
    """2026-11-13 (F-0069, F-0070): a candidate an OpenRouter arm wrote (its record's requested
    model is the provider id, `z-ai/glm-5.3`) approves with that arm's backends.toml co-author,
    as the driver's own landing credits it; a model no arm and no Claude name holds still
    refuses (REFUSALS "v2 unknown model")."""
    a = approve_repo(tmp_path, records=(_v2_attempt(F30, 3, requested="z-ai/glm-5.3"),))
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == ["Co-Authored-By: GLM-5.3 <noreply@z.ai>"]


def test_approve_finds_a_v2_record_named_by_its_c_name(tmp_path):
    """07-23: a v2 record's `function` is the C name, its attempt directory keeps the func_
    placeholder; the record is still found (by its start)."""
    record = _v2_attempt(F30, 3, requested=FABLE, name="MadeUpVolume")
    a = approve_repo(tmp_path, records=(record,))
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [FABLE_LINE]


def test_approve_a_mixed_candidate_gets_one_trailer_per_model_in_pass_order(tmp_path):
    """Ruling F33: hitting attempts on two models give one Co-Authored-By line per distinct
    model, in pass order (Opus pass 1 before Fable pass 3), whatever the evidence order."""
    later = "20261030-010101"
    records = (_v2_attempt(F30, 2, requested=OPUS, pass_n=1),
               _v2_attempt(F30, 3, requested=OPUS, pass_n=1),
               _v2_attempt(F30, 1, requested=FABLE, pass_n=3, run=later))  # fmt: skip
    evidence = (_evidence(later, F30, 1), _evidence(RUN, F30, 2), _evidence(RUN, F30, 3))
    a = approve_repo(tmp_path, records=records, evidence=evidence)
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE, FABLE_LINE]


def test_approve_a_cut_off_attempt_names_the_model_of_its_transcript(tmp_path):
    """A session cut off when the night stopped has no record, only its saved stream, whose
    last line may be torn; its init event names the model, here not the default one."""
    a = approve_repo(tmp_path, records=())
    _transcript(a, [_init_line(FABLE), '{"type":"assistant","mess'])
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [FABLE_LINE]


def test_approve_prefers_the_record_to_the_transcript(tmp_path):
    a = approve_repo(tmp_path, records=(_v2_attempt(F30, 3, requested=OPUS),))
    _transcript(a, [_init_line(FABLE)])
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE]


def test_approve_refuses_while_a_drive_holds_the_lock(tmp_path):
    from reverseapoc.locks import DRIVE_LOCK, ProcessLock

    a = approve_repo(tmp_path)
    base, before = a.head(), a.files()
    other = ProcessLock(a.repo / DRIVE_LOCK)
    assert other.try_acquire()
    try:
        with pytest.raises(flags.FlagsError, match="drive"):
            a.approve(["F-0001"])
    finally:
        other.release()
    assert a.head() == base and a.files() == before and a.gate.calls == []
    assert a.approve(["F-0001"]).landed == ("F-0001",)  # the lock is free again


def test_approve_refuses_two_proposals_on_one_unit(tmp_path):
    """A batch never touches a unit twice (the queue itself keeps one open proposal a unit)."""
    a = approve_repo(tmp_path)
    (p,) = flags.read_queue(queue_of(a.repo))
    twin = dataclasses.replace(p, id="F-0002", candidate=f"build/flags/F-0002/{UNIT}.c")
    with pytest.raises(flags.FlagsError, match="both for"):
        flags._approvable(a.repo, [p, twin], ["F-0001", "F-0002"], lf_sha256(CFLAGS_TEXT))


# ---- review 2026-11-20 (F-0035, F-0077): what a landing names, keeps and credits ----


def _requeue(a: Approval, text: str, **changes) -> None:
    """F-0001 queued again with candidate `text` (the queue is not committed truth: approve
    rewrites it)."""
    flags.write_queue(queue_of(a.repo), [_queued(a.repo, "F-0001", UNIT, F30, text, **changes)])


def _commit_unit(a: Approval, text: str, status: list[tuple[int, str, str, str, str]]) -> None:
    """A committed src unit and ufo2p status.csv, as an earlier landing leaves them."""
    (a.repo / "src" / "ufo2p" / f"{UNIT}.c").write_text(text, encoding="utf-8", newline="\n")
    write_status(a.repo, "ufo2p", status)
    _git(a.repo, a.env, "commit", "-q", "-am", "an earlier landing")


def test_approve_fails_a_gate_that_matches_a_function_the_proposal_does_not_name(tmp_path):
    """F-0035: gate matches every function the unit defines. A landing whose gate matched one
    outside `functions` (a queue entry re-gated before the refresh) is failed and restored,
    so neither the message nor the queue can call a matched sibling partial."""
    a = approve_repo(tmp_path)
    _requeue(a, c_text(F30, F50, tag="hit"))
    a.gate.functions[UNIT] = (F30, F50)
    base, before = a.head(), a.files()
    report = a.approve(["F-0001"])
    assert report.failed == ("F-0001",) and report.landed == ()
    _assert_restored(a, base, before)
    (p,) = flags.read_queue(queue_of(a.repo))
    assert p.status == "failed"
    assert f"also matched {F50}" in p.reason and "flags regate F-0001" in p.reason


def test_approve_names_every_function_a_refreshed_proposal_matches(tmp_path):
    """After the refresh, the subject and the report name both functions, and the matched
    sibling is no longer listed partial."""
    a = approve_repo(tmp_path)
    _requeue(a, c_text(F30, F50, tag="hit"), functions=(F30, F50),
             siblings=("func_00061FA0 partial 67.50",))  # fmt: skip
    a.gate.functions[UNIT] = (F30, F50)
    report = a.approve(["F-0001"])
    assert report.landed == ("F-0001",)
    message = _message(a)
    assert message[0] == (f"feat(ufo2p): match {F30}, {F50} in {UNIT} under approved flags "
                          "F-0001 (C89)")  # fmt: skip
    assert not [line for line in message if line.startswith(f"sibling {F50}")]
    assert f"{F30}, {F50} under" in report.format()


COMMITTED_KEEP = c_text(KEEP, marked=(F30, F50), tag="committed")
RENAMED_KEEP = ('/* committed */\n#include "apoc.h"\n\nINCLUDE_ASM(func_00061F30);\n'
                "INCLUDE_ASM(func_00061F50);\n\n/* MadeUpReset: a readability pass named it */\n"
                "int MadeUpReset(int a)\n{\n    return a + 9;\n}\n")  # fmt: skip


@pytest.mark.parametrize(("committed", "candidate", "name"), [
    (COMMITTED_KEEP, c_text(KEEP, F30, marked=(F50,), tag="hit"), KEEP),
    (RENAMED_KEEP, c_text(KEEP, F30, marked=(F50,), tag="hit"), "MadeUpReset"),
], ids=["changed-body", "renamed"])  # fmt: skip
def test_approve_refuses_to_change_the_c_of_a_matched_function(tmp_path, committed, candidate,
                                                               name):  # fmt: skip
    """F-0035 (.claude/rules/src.md: never restructure a function that already matches): a
    candidate whose text of a function the committed unit defines differs, or lacks it, is
    refused before any write, naming that function."""
    a = approve_repo(tmp_path)
    _commit_unit(a, committed, [(0x60C50, KEEP, UNIT, "matched", "100.00"),
                                (0x61F30, F30, UNIT, "partial", "77.14")])  # fmt: skip
    _requeue(a, candidate)
    base, before = a.head(), a.files()
    with pytest.raises(flags.FlagsError, match=f"F-0001: .*{name}.*already matches"):
        a.approve(["F-0001"])
    assert a.head() == base and a.files() == before and a.gate.calls == []


def test_approve_lands_a_candidate_that_keeps_the_matched_c(tmp_path):
    """The committed definition of the matched function, byte for byte, with the hit beside
    it: lands, and the unit still holds the committed text."""
    a = approve_repo(tmp_path)
    _commit_unit(a, COMMITTED_KEEP, [(0x60C50, KEEP, UNIT, "matched", "100.00"),
                                     (0x61F30, F30, UNIT, "partial", "77.14")])  # fmt: skip
    candidate = contextpack.splice_definition(COMMITTED_KEEP, F30, c_text(F30, tag="hit"))
    _requeue(a, candidate)
    a.gate.functions[UNIT] = (KEEP, F30)
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    landed = (a.repo / "src" / "ufo2p" / f"{UNIT}.c").read_text(encoding="utf-8")
    assert contextpack.definitions(COMMITTED_KEEP)[KEEP].source in landed


def test_approve_credits_only_attempts_whose_c_landed(tmp_path):
    """F-0077 (ruling F33): a later hit of a function the candidate already held adds evidence
    only; its model is no co-author and its attempt number is not the gate's --attempts."""
    later = "20261030-010101"
    records = (_v2_attempt(F30, 3, requested=OPUS, pass_n=1),
               _v2_attempt(F30, 5, requested=FABLE, pass_n=3, run=later))  # fmt: skip
    a = approve_repo(tmp_path, records=records)
    discarded = a.repo / (_evidence(later, F30, 5).removesuffix(".json") + ".c")
    discarded.parent.mkdir(parents=True)
    discarded.write_text(c_text(F30, marked=(F50,), tag="another text"), encoding="utf-8")
    _requeue(a, c_text(F30, marked=(F50,), tag="hit"),
             evidence=(_evidence(RUN, F30, 3), _evidence(later, F30, 5)))  # fmt: skip
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE]
    assert a.gate.calls[0][-3:] == ["--attempts", "0x00061F30=3", "--json"]


def test_approve_gives_each_function_its_own_attempts(tmp_path):
    """Owner ruling R1 (2026-11-21): a function newly matched by the landing gets the attempt
    number of its own hitting attempt (`--attempts START=N`); one whose C rode along with a
    sibling's attempt has none of its own and gets 0, like a hand-matched row."""
    a = approve_repo(tmp_path)
    _requeue(a, c_text(F30, F50, tag="hit"), functions=(F30, F50))
    a.gate.functions[UNIT] = (F30, F50)
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert a.gate.calls[0][-5:] == ["--attempts", "0", "--attempts", "0x00061F30=3", "--json"]


def test_approve_gives_two_hit_functions_their_own_attempts(tmp_path):
    """R1: two functions, each with its own hitting attempt, get each its own number."""
    a = approve_repo(tmp_path, records=(_attempt_record(F30, UNIT, 3),
                                        _attempt_record(F50, UNIT, 2)))  # fmt: skip
    _requeue(a, c_text(F30, F50, tag="hit"), functions=(F30, F50),
             evidence=(_evidence(RUN, F30, 3), _evidence(RUN, F50, 2)))  # fmt: skip
    a.gate.functions[UNIT] = (F30, F50)
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert a.gate.calls[0][-7:] == ["--attempts", "0", "--attempts", "0x00061F30=3",
                                    "--attempts", "0x00061F50=2", "--json"]  # fmt: skip


def test_approve_credits_every_model_of_a_byte_identical_hit(tmp_path):
    """Owner ruling R3 (2026-11-21): byte-identical C written by two models credits both, and
    the function's own attempts is the larger of the two hitting attempt numbers."""
    later = "20261030-010101"
    records = (_v2_attempt(F30, 3, requested=OPUS, pass_n=1),
               _v2_attempt(F30, 5, requested=FABLE, pass_n=3, run=later))  # fmt: skip
    a = approve_repo(tmp_path, records=records)
    _requeue(a, c_text(F30, marked=(F50,), tag="hit"),
             evidence=(_evidence(RUN, F30, 3), _evidence(later, F30, 5)))  # fmt: skip
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE, FABLE_LINE]
    assert a.gate.calls[0][-3:] == ["--attempts", "0x00061F30=5", "--json"]


def test_approve_refuses_evidence_whose_c_is_missing(tmp_path):
    """The hit's checks/NNNN.c says whose C landed; without it the co-author is unknown."""
    a = approve_repo(tmp_path)
    (a.repo / (_evidence(RUN, F30, 3).removesuffix(".json") + ".c")).unlink()
    with pytest.raises(flags.FlagsError, match="checks/0005.c"):
        a.approve(["F-0001"])
    assert a.gate.calls == []


# ---- a hand merge edits a hit's C (F-0075): no attempt's C is the landed one, so approve asks
# the owner whose it was (`--credit PATH`) instead of dropping the co-author without a word ----

LATER = "20261030-010101"
HAND_EDITED = (_evidence(RUN, F50, 2), _evidence(LATER, F50, 1))  # F50's hits, Fable then GLM
GLM = "z-ai/glm-5.3"
GLM_LINE = "Co-Authored-By: GLM-5.3 <noreply@z.ai>"


def _hit_c(a: Approval, evidence: str, data: bytes) -> None:
    """The C that hit of one evidence path, in place of the landed text `_queued` puts there."""
    path = a.repo / (evidence.removesuffix(".json") + ".c")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _hand_merged(tmp_path: Path, **changes) -> Approval:
    """F-0001 lands F30 as Opus's attempt 3 wrote it and F50 as neither of its two hits did."""
    a = approve_repo(tmp_path, records=(
        _v2_attempt(F30, 3, requested=OPUS, pass_n=1),
        _v2_attempt(F50, 2, requested=FABLE, pass_n=3),
        _v2_attempt(F50, 1, requested=GLM, pass_n=2, run=LATER)))  # fmt: skip
    for path in HAND_EDITED:
        _hit_c(a, path, c_text(F50, marked=(F30,), tag="before the edit").encode())
    fields = dict(functions=(F30, F50), evidence=(_evidence(RUN, F30, 3), *HAND_EDITED))
    _requeue(a, c_text(F30, F50, tag="hit"), **{**fields, **changes})
    a.gate.functions[UNIT] = (F30, F50)
    return a


def _refused(a: Approval, **kw) -> str:
    """approve's refusal of F-0001: nothing written, no gate run."""
    base, before = a.head(), a.files()
    with pytest.raises(flags.FlagsError) as caught:
        a.approve(["F-0001"], **kw)
    assert a.head() == base and a.files() == before and a.gate.calls == []
    return str(caught.value)


def test_approve_refuses_a_function_no_attempts_c_landed_for(tmp_path):
    """The refusal names the function, and the option and paths that give its credit."""
    said = _refused(_hand_merged(tmp_path))
    assert said.startswith("F-0001: ") and F30 not in said
    assert "`flags approve`" in said
    assert f"{F50}: --credit {HAND_EDITED[0]} or --credit {HAND_EDITED[1]}" in said


def test_approve_names_every_function_that_lacks_a_credit(tmp_path):
    a = _hand_merged(tmp_path)
    _hit_c(a, _evidence(RUN, F30, 3), c_text(F30, tag="another text").encode())
    said = _refused(a, credits=(HAND_EDITED[0],))
    assert f"{F30}: --credit {_evidence(RUN, F30, 3)}" in said and f"{F50}: " not in said
    said = _refused(a)
    assert f"{F30}: --credit" in said and f"{F50}: --credit" in said


@pytest.mark.parametrize(("credits", "trailers"), [
    ((HAND_EDITED[0],), [OPUS_LINE, FABLE_LINE]),
    (HAND_EDITED, [OPUS_LINE, GLM_LINE, FABLE_LINE]),  # in pass order, as byte-identical hits
], ids=["one", "both"])  # fmt: skip
def test_approve_lands_under_the_credit_the_owner_gives(tmp_path, credits, trailers):
    """The named attempts' models co-author the commit, which says the owner named them. The
    landed C is still no attempt's, so the function records attempts 0, a hand-matched row."""
    a = _hand_merged(tmp_path)
    assert a.approve(["F-0001"], credits=credits).landed == ("F-0001",)
    assert _trailers(a) == trailers
    assert [line for line in _message(a) if line.startswith("credit ")] == [
        f"credit {F50}: {path} given by {OWNER} (its landed C is not proven this hit's)"
        for path in credits]
    assert a.gate.calls[0][-5:] == ["--attempts", "0", "--attempts", "0x00061F30=3", "--json"]


@pytest.mark.parametrize("credit", [
    _evidence(RUN, F30, 3),  # its C landed byte for byte: credited without being asked
    _evidence(RUN, F50, 9),  # no evidence of the proposal
], ids=["already-credited", "not-evidence"])  # fmt: skip
def test_approve_refuses_a_credit_nothing_asks_for(tmp_path, credit):
    said = _refused(_hand_merged(tmp_path), credits=(HAND_EDITED[0], credit))
    assert f"--credit {credit}" in said and HAND_EDITED[0] not in said


def test_approve_asks_nothing_for_c_a_credited_attempt_wrote(tmp_path):
    """F50 rode along in the file of F30's attempt, and its own later hits only added evidence:
    the landed C is that attempt's, which is credited."""
    a = _hand_merged(tmp_path)
    _hit_c(a, _evidence(RUN, F30, 3), c_text(F30, F50, tag="hit").encode())
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE]


def test_approve_offers_the_attempt_whose_file_held_the_landed_c(tmp_path):
    """The same, with F30 edited by hand: F30's attempt is the credit of both functions."""
    a = _hand_merged(tmp_path)
    path = _evidence(RUN, F30, 3)
    _hit_c(a, path, c_text(F30, F50, tag="hit").replace("return a + ", "return a - ", 1).encode())
    said = _refused(a)
    assert f"{F30}: --credit {path};" in said
    assert f"{F50}: " + " or ".join(f"--credit {hit}" for hit in (*HAND_EDITED, path)) in said
    assert a.approve(["F-0001"], credits=(path,)).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE]
    assert [line for line in _message(a) if line.startswith("credit ")] == [
        f"credit {F30}: {path} given by {OWNER} (its landed C is not proven this hit's)",
        f"credit {F50}: {path} given by {OWNER} (this file held its landed C byte for byte)"]


def _renamed(tmp_path: Path) -> Approval:
    """_hand_merged with F50 named in symbols.csv: the re-gate names it so, as gate does, and its
    attempt directory keeps the func_ placeholder."""
    a = _hand_merged(tmp_path, functions=(F30, "MadeUpTotal_"))
    _functions_csv(a.repo, "ufo2p", [(0x61F30, F30, "game", UNIT), (0x61F50, F50, "game", UNIT)])
    write_symbols_csv(a.repo / "config" / "ufo2p" / "symbols.csv",
                      [SymbolRow(0x61F50, "MadeUpTotal_", "func")], "UFO2P.EXE")  # fmt: skip
    return a


def test_approve_asks_the_credit_of_a_renamed_function(tmp_path):
    assert f"MadeUpTotal_: --credit {HAND_EDITED[0]}" in _refused(_renamed(tmp_path))


def test_approve_offers_the_file_that_held_a_renamed_functions_landed_c(tmp_path):
    """The C still has the placeholder the queue no longer uses: both are one start."""
    a = _renamed(tmp_path)
    path = _evidence(RUN, F30, 3)
    _hit_c(a, path, c_text(F30, F50, tag="hit").replace("return a + ", "return a - ", 1).encode())
    offered = " or ".join(f"--credit {hit}" for hit in (*HAND_EDITED, path))
    assert f"MadeUpTotal_: {offered}" in _refused(a)


REWRITE_HIT = _evidence(RUN, KEEP, 2)


def _rewrite_with_evidence(tmp_path: Path) -> Approval:
    """F-0001 lands F30 as Opus wrote it and rewrites the matched KEEP, for which Fable's
    attempt 2 hit with other C."""
    a = approve_repo(tmp_path, records=(_v2_attempt(F30, 3, requested=OPUS, pass_n=1),
                                        _v2_attempt(KEEP, 2, requested=FABLE)))  # fmt: skip
    _commit_unit(a, COMMITTED_KEEP, [(0x60C50, KEEP, UNIT, "matched", "100.00"),
                                     (0x61F30, F30, UNIT, "partial", "77.14")])  # fmt: skip
    _hit_c(a, REWRITE_HIT, c_text(KEEP, tag="before the edit").encode())
    _requeue(a, c_text(F30, marked=(F50,), tag="hit") + REWRITTEN_KEEP, rewrites=(KEEP,),
             evidence=(_evidence(RUN, F30, 3), REWRITE_HIT))  # fmt: skip
    a.gate.functions[UNIT] = (KEEP, F30)
    return a


def test_approve_says_that_a_rewrite_lands_without_its_hits_credit(tmp_path):
    """A rewrite may come from the committed C, so no credit is required; the owner reads which
    option gives it before anything is linted, gated or committed."""
    a = _rewrite_with_evidence(tmp_path)
    said = []
    report = a.approve(["F-0001"], say=lambda line: said.append((line, len(a.gate.lints))))
    assert report.landed == ("F-0001",) and _trailers(a) == [OPUS_LINE]
    ((line, lints),) = said
    assert line.startswith("F-0001: ") and "\n" not in line and lints == 0
    assert f"{KEEP}: --credit {REWRITE_HIT}" in line


def test_approve_takes_the_credit_of_a_rewrite(tmp_path):
    a = _rewrite_with_evidence(tmp_path)
    said = []
    assert a.approve(["F-0001"], credits=(REWRITE_HIT,), say=said.append).landed == ("F-0001",)
    assert said == [] and _trailers(a) == [OPUS_LINE, FABLE_LINE]
    assert f"credit {KEEP}: {REWRITE_HIT} given by {OWNER} " in "\n".join(_message(a))


def test_cli_approve_prints_the_credit_a_rewrite_lacks(tmp_path, monkeypatch, capsys):
    a = _rewrite_with_evidence(tmp_path)
    git = a.git()
    monkeypatch.setattr(driver, "command_runner", lambda repo, **kw: a.gate)
    monkeypatch.setattr(driver, "git_runner", lambda repo, **kw: git)
    monkeypatch.delenv("REVERSEAPOC_CLAIM", raising=False)
    assert cli_main(["flags", "approve", "F-0001", "--by", OWNER, "--repo", str(a.repo)]) == 0
    assert f"--credit {REWRITE_HIT}" in capsys.readouterr().out.splitlines()[0]


NOT_UTF_8 = c_text(F50, marked=(F30,), tag="caf\u00e9").encode("latin-1")


def test_approve_passes_over_a_hit_that_is_not_utf_8(tmp_path):
    """As propose does (_taken): C that is not UTF-8 is never the landed C, and another hit of
    the function still is."""
    a = _hand_merged(tmp_path)
    _hit_c(a, HAND_EDITED[0], NOT_UTF_8)
    _hit_c(a, HAND_EDITED[1], c_text(F30, F50, tag="hit").encode())
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE, GLM_LINE]


def test_approve_names_the_hit_that_is_not_utf_8(tmp_path):
    """The only hit of a function: refused with its file and why, and the owner can credit it."""
    a = _hand_merged(tmp_path, evidence=(_evidence(RUN, F30, 3), HAND_EDITED[0]))
    _hit_c(a, HAND_EDITED[0], NOT_UTF_8)
    said = _refused(a)
    assert f"{HAND_EDITED[0].removesuffix('.json')}.c: not UTF-8" in said
    assert f"{F50}: --credit {HAND_EDITED[0]}" in said
    assert a.approve(["F-0001"], credits=(HAND_EDITED[0],)).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE, FABLE_LINE]


def test_cli_approve_credit(tmp_path, monkeypatch, capsys):
    a = _hand_merged(tmp_path)
    git = a.git()
    monkeypatch.setattr(driver, "command_runner", lambda repo, **kw: a.gate)
    monkeypatch.setattr(driver, "git_runner", lambda repo, **kw: git)
    monkeypatch.delenv("REVERSEAPOC_CLAIM", raising=False)
    argv = ["flags", "approve", "F-0001", "--by", OWNER, "--repo", str(a.repo)]
    assert cli_main(argv) == 2
    assert f"--credit {HAND_EDITED[0]}" in capsys.readouterr().err
    given = [part for path in HAND_EDITED for part in ("--credit", path)]
    assert cli_main([*argv, *given]) == 0
    assert _trailers(a) == [OPUS_LINE, GLM_LINE, FABLE_LINE]


def test_cli_approve_refusal_exits_2(tmp_path, monkeypatch, capsys):
    a = approve_repo(tmp_path)
    monkeypatch.setattr(driver, "command_runner", lambda repo, **kw: a.gate)
    monkeypatch.setenv("REVERSEAPOC_CLAIM", f"ufo2p/{UNIT}")
    assert cli_main(["flags", "approve", "F-0001", "--by", OWNER, "--repo", str(a.repo)]) == 2
    assert "REVERSEAPOC_CLAIM" in capsys.readouterr().err


# ---- 07-24 Task 3: flags default, D-33's evidence bar, pins and the docs update ----

NEW = "wcc386@10.6 -4r -oneatx -s -fpi"  # the made-up candidate default
OLD_STAR = "*  wcc386@10.6  -4r -s -fpi"
NEW_STAR = "*  wcc386@10.6  -4r -oneatx -s -fpi"
BRANCHY = b"\x85\xc0\x74\x02\x31\xc0\xc3"  # test eax,eax; je +2; xor eax,eax; ret
TINY = b"\x31\xc0\xc3"  # xor eax,eax; ret
TOOLCHAIN_DOC = (
    "# Toolchain\n\n"
    f"An old note: the `*` default stays `{OLD_STAR}` until three functions agree.\n\n"
    f"The default rule in `config/cflags.txt` is `{OLD_STAR}`, written explicitly. More prose.\n"
)
DEFAULT_FILES = ("config/cflags.txt", "docs/matching.md", "docs/toolchain.md")


@dataclasses.dataclass(frozen=True)
class Fn:
    """A made-up matched function: EXE, unit, start, and its body bytes (synthetic)."""

    exe: str
    unit: str
    start: int
    body: bytes = BRANCHY
    ruled: bool = True  # its unit has a per-unit rule equal to NEW

    @property
    def name(self) -> str:
        return f"func_{self.start:08X}"


AGREEING = (Fn("ufo2p", "u_00026dd0", 0x26FD0), Fn("ufo2p", "u_0009c1a0", 0x9C3A0),
            Fn("tacp", "u_0006fbd0", 0x6FBD0))  # fmt: skip
UNRULED = (Fn("ufo2p", "u_00089980", 0x8A0E0, ruled=False),
           Fn("tacp", "u_0006ee30", 0x6EE30, ruled=False))  # fmt: skip


class FakeExe:
    """What has_branch_or_loop and the bar read of an EXE: its functions.csv rows and flat
    image (zeros with the made-up bodies placed at their starts)."""

    def __init__(self, fns: list[Fn]) -> None:
        self.rows = tuple(FunctionRow(f.start, f.start + len(f.body), f.name, "game", f.unit,
                                      "call") for f in sorted(fns, key=lambda f: f.start))
        size = max((f.start + len(f.body) for f in fns), default=0)
        flat = bytearray(size)
        for f in fns:
            flat[f.start : f.start + len(f.body)] = f.body
        self.flat = bytes(flat)


class DefaultGate:
    """The container gate stand-in for `gate --all`: records each argv with the text of the
    cflags file it names (the committed one without --cflags); fails the kinds in `fail`
    (`pinned`, `unpinned`, `final`)."""

    def __init__(self, repo: Path, fail: tuple[str, ...] = ()) -> None:
        self.repo, self.fail = repo, set(fail)
        self.calls: list[list[str]] = []
        self.seen: list[str] = []

    def __call__(self, argv):
        argv = list(argv)
        self.calls.append(argv)
        cflags = argv[argv.index("--cflags") + 1] if "--cflags" in argv else "config/cflags.txt"
        self.seen.append((self.repo / cflags).read_text(encoding="utf-8"))
        kind = ("final" if "--cflags" not in argv else
                "unpinned" if "unpinned" in cflags else "pinned")  # fmt: skip
        code = 1 if kind in self.fail else 0
        return subprocess.CompletedProcess(argv, code, json.dumps({"ok": code == 0}),
                                           "made-up gate output")  # fmt: skip


@dataclasses.dataclass
class Default:
    repo: Path
    env: dict
    gate: DefaultGate
    exes: dict[str, FakeExe]

    def head(self) -> str:
        return _git(self.repo, self.env, "rev-parse", "HEAD").strip()

    def files(self) -> dict[str, bytes]:
        return {rel: (self.repo / rel).read_bytes() for rel in DEFAULT_FILES}

    def run(self, **kw):
        kw.setdefault("env", {})
        return flags.default(NEW, OWNER, repo=self.repo, today=DAY, runner=self.gate,
                             git=driver.git_runner(self.repo, env=self.env),
                             exe_loader=self.exes.__getitem__, **kw)  # fmt: skip


def default_repo(tmp_path: Path, fns: tuple[Fn, ...] = AGREEING + UNRULED, *,
                 toolchain: str = TOOLCHAIN_DOC,
                 fail: tuple[str, ...] = ()) -> Default:  # fmt: skip
    """A committed checkout: the `*` rule plus one approved rule equal to NEW per ruled unit,
    their matching.md rows, every function matched in status.csv, and docs/toolchain.md."""
    repo = make_repo(tmp_path)
    env = GitEnv(tmp_path)
    ruled = sorted({(f.exe, f.unit) for f in fns if f.ruled})
    rules = "".join(f"src/{exe}/{unit}.c  {NEW}  # F-0001 approved {OWNER} 2026-10-27\n"
                    for exe, unit in ruled)  # fmt: skip
    rows = "".join(flags.doc_row(f"src/{exe}/{unit}.c", exe, NEW, "F-0001", "2026-10-27") + "\n"
                   for exe, unit in ruled)  # fmt: skip
    table_end = "| * | TACP.EXE | wcc386@10.6 | -4r -s -fpi | made up | 2026-10-21 |\n"
    files = {
        ".gitignore": "build/\n",
        "config/cflags.txt": CFLAGS_TEXT + rules,
        "docs/matching.md": MATCHING_DOC.replace(table_end, table_end + rows),
        "docs/toolchain.md": toolchain,
    }
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding="utf-8", newline="\n")
    for exe in flags.EXES:
        write_status(repo, exe, [(f.start, f.name, f.unit, "matched", "100.00")
                                 for f in fns if f.exe == exe])  # fmt: skip
    _git(repo, env, "init", "-q")
    _git(repo, env, "add", "-A")
    _git(repo, env, "commit", "-q", "-m", "base")
    exes = {exe: FakeExe([f for f in fns if f.exe == exe]) for exe in flags.EXES}
    return Default(repo, env, DefaultGate(repo, fail), exes)


@pytest.mark.parametrize(("body", "expected"), [
    (BRANCHY, True),  # a conditional jump
    (b"\x49\x75\xfd\xc3", True),  # dec ecx; jne back: a loop
    (b"\x90\xeb\xfd", True),  # nop; jmp back to the nop: a backward jump
    (b"\xe2\xfe\xc3", True),  # loop to itself
    (TINY, False),
    (b"\xeb\x00\xc3", False),  # a forward unconditional jump
    (b"\xe8\x00\x00\x00\x00\xc3", False),  # a call is no branch
])  # fmt: skip
def test_has_branch_or_loop(body, expected):
    fn = Fn("ufo2p", UNIT, 0x40, body)
    exe = FakeExe([fn])
    assert flags.has_branch_or_loop(exe.rows[0], exe) is expected


BAR_REFUSALS = {
    "two agreeing": (AGREEING[:2], "3"),
    "three tiny": (tuple(dataclasses.replace(f, body=TINY) for f in AGREEING),
                   "branch or loop"),
    "one EXE": ((AGREEING[0], AGREEING[1], Fn("ufo2p", "u_000a34f0", 0xA3980)), "both EXEs"),
    "one region": ((AGREEING[0], Fn("ufo2p", "u_00027100", 0x27100), AGREEING[2]),
                   "0x10000 region"),
}  # fmt: skip


@pytest.mark.parametrize("case", BAR_REFUSALS)
def test_default_bar_refusals(tmp_path, case):
    """D-33: three re-gated agreeing functions, each with a branch or loop or at least 64
    bytes, from both EXEs and pairwise different 0x10000 regions; the error names what fails."""
    fns, match = BAR_REFUSALS[case]
    d = default_repo(tmp_path, fns + UNRULED)
    base, before = d.head(), d.files()
    with pytest.raises(flags.FlagsError, match=match):
        d.run()
    assert d.head() == base and d.files() == before and d.gate.calls == []


def test_default_bar_counts_size_without_a_branch(tmp_path):
    """D-33 (planner's value): 64 bytes or more counts without a branch or loop."""
    big = b"\x90" * 63 + b"\xc3"
    fns = tuple(dataclasses.replace(f, body=big) for f in AGREEING)
    d = default_repo(tmp_path, fns + UNRULED)
    evidence = flags.default_evidence(NEW, repo=d.repo, exe_loader=d.exes.__getitem__)
    assert evidence.met and [f.size for f in evidence.functions] == [64, 64, 64]
    short = tuple(dataclasses.replace(f, body=big[1:]) for f in AGREEING)
    d2 = default_repo(tmp_path / "short", short + UNRULED)
    assert not flags.default_evidence(NEW, repo=d2.repo, exe_loader=d2.exes.__getitem__).met


def test_default_evidence_mode(tmp_path):
    """--evidence prints the bar's inputs (function, size, branch/loop, EXE, region) and
    writes nothing, met or not."""
    d = default_repo(tmp_path)
    base, before = d.head(), d.files()
    report = d.run(evidence_only=True)
    text = report.format()
    for f in AGREEING:
        named = [line for line in text.splitlines() if f.name in line]
        assert named, f.name
        line = named[0]
        assert f.exe in line and f"{len(f.body)} bytes" in line and "branch/loop yes" in line
        assert f"region 0x{f.start & 0xFFFF0000:08X}" in line
    assert "met" in text
    assert d.head() == base and d.files() == before and d.gate.calls == []
    assert not (d.repo / "build" / "flags").exists()
    d2 = default_repo(tmp_path / "unmet", AGREEING[:2] + UNRULED)
    assert "not met" in d2.run(evidence_only=True).format()


def test_default_pins_and_gates(tmp_path):
    """D-14: the candidate has the new `*`, the per-unit rules, then one pin per matched unit
    without a rule; gate --all on it, the unpinned dry run, then gate --all on the committed
    file; the docs follow; one commit with the default trailer."""
    d = default_repo(tmp_path)
    base = d.head()
    report = d.run()
    assert report.exit_code == 0
    cli = list(driver.CONTAINER_CLI)
    pinned_rel = f"build/flags/default-{DAY}/cflags.txt"
    unpinned_rel = f"build/flags/default-{DAY}/cflags-unpinned.txt"
    assert d.gate.calls == [[*cli, "gate", "--all", "--cflags", pinned_rel, "--json"],
                            [*cli, "gate", "--all", "--cflags", unpinned_rel, "--json"],
                            [*cli, "gate", "--all", "--json"]]  # fmt: skip
    pinned, unpinned, final = d.gate.seen
    assert final == pinned and "pinned by D-14" not in unpinned
    rules = parse_cflags(pinned, versions=("10.6", "10.5", "11.0"))
    assert rules[0].glob == "*" and " ".join([rules[0].spec, *rules[0].flags]) == NEW
    globs = [r.glob for r in rules[1:]]
    ruled = sorted(f"src/{f.exe}/{f.unit}.c" for f in AGREEING)
    pins = [f"src/{f.exe}/{f.unit}.c" for f in sorted(UNRULED, key=lambda f: (f.exe != "ufo2p",
                                                                              f.unit))]
    assert sorted(globs[: len(ruled)]) == ruled and globs[len(ruled) :] == pins
    for pin in pins:
        rule = select_rule(rules, pin)
        assert " ".join([rule.spec, *rule.flags]) == BASE  # the old default, pinned
    assert (d.repo / "config" / "cflags.txt").read_text(encoding="utf-8") == pinned
    matching = (d.repo / "docs" / "matching.md").read_text(encoding="utf-8")
    for exe in ("UFO2P.EXE", "TACP.EXE"):
        assert f"| * | {exe} | wcc386@10.6 | -4r -oneatx -s -fpi |" in matching
        assert f"| * | {exe} | wcc386@10.6 | -4r -s -fpi |" not in matching
    for pin in pins:
        assert f"| {pin} | " in matching and "pinned by D-14" in matching
    toolchain = (d.repo / "docs" / "toolchain.md").read_text(encoding="utf-8")
    assert f"The default rule in `config/cflags.txt` is `{NEW_STAR}`" in toolchain
    assert f"the `*` default stays `{OLD_STAR}`" in toolchain  # the historical quote stays
    assert _git(d.repo, d.env, "rev-list", "--count", f"{base}..HEAD").strip() == "1"
    changed = set(_git(d.repo, d.env, "show", "--name-only", "--format=", "HEAD").split())
    assert changed == set(DEFAULT_FILES)
    lines = _git(d.repo, d.env, "log", "-1", "--format=%B").splitlines()
    assert f"Flags-Approved-By: {OWNER} (default, {DAY})" in lines
    assert any(f.name in line for f in AGREEING for line in lines)  # the evidence is quoted


def test_default_refuses_unfound_doc_text(tmp_path):
    """Ruling F16: only the canonical sentence of docs/toolchain.md is rewritten; when it is not
    there exactly once, nothing is written and no gate runs."""
    sentence = f"The default rule in `config/cflags.txt` is `{OLD_STAR}`, written explicitly."
    for doc in (TOOLCHAIN_DOC.replace(sentence, "No sentence."),
                TOOLCHAIN_DOC + "\n" + sentence + "\n"):
        root = tmp_path / str(len(doc))
        d = default_repo(root, toolchain=doc)
        base, before = d.head(), d.files()
        with pytest.raises(flags.FlagsError, match="toolchain.md"):
            d.run()
        assert d.head() == base and d.files() == before and d.gate.calls == []
        assert not (d.repo / "build" / "flags").exists()


@pytest.mark.parametrize("kind", ["pinned", "final"])
def test_default_failed_gate_writes_nothing(tmp_path, kind):
    """A failing gate --all on the pinned candidate, or on the committed file after the write,
    leaves cflags.txt and both docs byte for byte as they were and commits nothing."""
    d = default_repo(tmp_path, fail=(kind,))
    base, before = d.head(), d.files()
    with pytest.raises(flags.FlagsError, match="gate --all"):
        d.run()
    assert d.head() == base and d.files() == before


def test_default_unpinned_dry_run_is_evidence_only(tmp_path):
    d = default_repo(tmp_path, fail=("unpinned",))
    report = d.run()
    assert report.exit_code == 0 and "exit 1" in report.format()
    assert "gate --all with the new default and no pins: exit 1" in _git(
        d.repo, d.env, "log", "-1", "--format=%B")  # fmt: skip


def test_default_refusals(tmp_path):
    from reverseapoc.locks import DRIVE_LOCK, ProcessLock

    d = default_repo(tmp_path)
    before = d.files()
    with pytest.raises(flags.FlagsError, match="REVERSEAPOC_CLAIM"):
        d.run(env={"REVERSEAPOC_CLAIM": f"ufo2p/{UNIT}"})
    other = ProcessLock(d.repo / DRIVE_LOCK)
    assert other.try_acquire()
    try:
        with pytest.raises(flags.FlagsError, match="drive"):
            d.run()
    finally:
        other.release()
    with pytest.raises(flags.FlagsError, match="already"):
        flags.default(BASE, OWNER, repo=d.repo, today=DAY, runner=d.gate, env={},
                      git=driver.git_runner(d.repo, env=d.env), exe_loader=d.exes.__getitem__)
    # fix round 1: the bar, the pins and both gate --all runs read status.csv from disk, so an
    # uncommitted edit of either EXE's table (a dropped pin, an uncommitted match) is refused
    edits = {"ufo2p": lambda text: text.replace(f"{UNRULED[0].name},", "func_0008A0E1,"),
             "tacp": lambda text: text + f"0x000A0000,func_000A0000,u_000a0000,matched,100.00,"
                                         f"1,{SHA},{DAY}\n"}  # fmt: skip
    for exe, edit in edits.items():
        status = d.repo / "config" / exe / "status.csv"
        committed = status.read_bytes()
        status.write_bytes(edit(committed.decode("utf-8")).encode("utf-8"))
        with pytest.raises(flags.FlagsError, match=f"uncommitted changes in config/{exe}/status"):
            d.run()
        status.write_bytes(committed)
    assert d.files() == before and d.gate.calls == []
    assert not (d.repo / "build" / "flags").exists()


def test_cli_default_evidence(tmp_path, monkeypatch, capsys):
    d = default_repo(tmp_path)
    monkeypatch.setattr(flags, "_load_exe", lambda repo, exe: d.exes[exe])
    argv = ["flags", "default", "--rule", NEW, "--by", OWNER, "--evidence", "--repo", str(d.repo)]
    assert cli_main(argv) == 0
    out = capsys.readouterr().out
    assert all(f.name in out for f in AGREEING) and "met" in out


# ---- 07-48c: batch-sourced proposals (`flags propose --from-batch`) ----
#
# A `reverseapoc batch` results file (JSON lines, one record per function and cell) names the C
# file each record judged (`source`, `source_sha256`). propose_batch turns the exact records of
# one cell into one proposal per (exe, unit), with the row's C at its INCLUDE_ASM marker. The
# results, records and C below are made up.

CELL = "-4r -oneatx -s -fpi"
CELL_RULE = "wcc386@10.6 -4r -oneatx -s -fpi"
LIFT, SPIKE = "reverseapoc lift", "claude subagent (spike 011)"  # the design's two authors
UA, UB = "u_00010000", "u_00020000"
A1, A2, A3 = "func_00010000", "func_00010040", "func_00010080"
B1, B2 = "func_00020000", "func_00020040"
UNIT_A = c_text(marked=(A1, A2, A3), tag="unit a")  # the committed src/ufo2p/u_00010000.c
RESULTS = "build/batch/48c.jsonl"


def row_c(name: str, tag: str = "row", *also: str) -> str:
    """A converter-style file defining `name` (and `also`), made-up bodies."""
    lines = [f"/* {tag} */", '#include "common.h"']
    for fn in (name, *also):
        lines += ["", f"int {fn}(int a)", "{", f"    return a + {len(tag)};", "}"]
    return "\n".join(lines) + "\n"


def batch_repo(tmp_path: Path) -> Path:
    """make_repo plus a functions.csv and units.csv of two units: u_00010000 (A1-A3, committed
    src, every row a marker) and u_00020000 (B1-B2, no src file)."""
    from reverseapoc.functions import UnitRow, write_units_csv

    repo = make_repo(tmp_path)
    _functions_csv(repo, "ufo2p", [(0x10000, A1, "game", UA), (0x10040, A2, "game", UA),
                                   (0x10080, A3, "game", UA), (0x20000, B1, "game", UB),
                                   (0x20040, B2, "game", UB)])  # fmt: skip
    write_units_csv(repo / "config" / "ufo2p" / "units.csv",
                    [UnitRow(UA, 0x10000, 0x20000, "first"),
                     UnitRow(UB, 0x20000, 0x30000, "hand")], "UFO2P.EXE")  # fmt: skip
    write_status(repo, "ufo2p", [(0x10080, A3, UA, "partial", "40.00")])
    src = repo / "src" / "ufo2p" / f"{UA}.c"
    src.parent.mkdir(parents=True)
    src.write_text(UNIT_A, encoding="utf-8", newline="\n")
    return repo


def row_file(repo: Path, start: int, text: str, exe: str = "ufo2p") -> str:
    """Write the row's C to build/batch/in/<exe>/f_<addr>.c; its repo-relative path."""
    rel = f"build/batch/in/{exe}/f_{start:08x}.c"
    (repo / rel).parent.mkdir(parents=True, exist_ok=True)
    (repo / rel).write_text(text, encoding="ascii", newline="\n")
    return rel


def batch_record(repo: Path, start: int, *, exact: bool = True, cell: str = CELL,
                 cell_flags: str | None = None, source: str | None = None,
                 sha: str | None = None, exe: str = "ufo2p") -> dict:  # fmt: skip
    """One record of `reverseapoc batch` for the row at `start` under `cell`, naming its source
    (the row's file under build/batch/in/ unless given) and that file's LF sha256."""
    if source is None:
        source = f"build/batch/in/{exe}/f_{start:08x}.c"
    if sha is None:
        path = repo / source
        sha = lf_sha256(path.read_text(encoding="ascii")) if path.is_file() else SHA
    return {"exe": exe, "address": f"0x{start:08X}", "cell": cell,
            "flags": cell if cell_flags is None else cell_flags, "compiled": True,
            "exact": exact, "exact_trim": False, "score": 100.0 if exact else 80.0,
            "len": [16, 16], "key": "" if exact else "mov", "source": source,
            "source_sha256": sha}  # fmt: skip


def results_file(repo: Path, records: list[dict], rel: str = RESULTS) -> Path:
    """The JSONL, each record preceded by its committed-cell twin (never exact here)."""
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for record in records:
        committed = dict(record, cell="committed", flags="-4r -s -fpi", exact=False)
        lines += [json.dumps(committed), json.dumps(record)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def _three_rows(repo: Path) -> Path:
    """A1 and A2 of u_00010000 and B1 of u_00020000, each exact under CELL."""
    for start, name in ((0x10000, A1), (0x10040, A2), (0x20000, B1)):
        row_file(repo, start, row_c(name, f"row {name}"))
    return results_file(repo, [batch_record(repo, s) for s in (0x10000, 0x10040, 0x20000)])


def _queue_bytes(repo: Path) -> bytes | None:
    path = queue_of(repo)
    return path.read_bytes() if path.is_file() else None


# negatives first


def test_propose_batch_skips_a_record_that_is_not_exact(tmp_path):
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c(A1))
    results = results_file(repo, [batch_record(repo, 0x10000, exact=False)])
    report = flags.propose_batch(results, CELL, LIFT, repo=repo)
    assert report.added == ()
    assert any("ufo2p 0x00010000" in text and "not exact" in text for text in report.skipped)
    assert _queue_bytes(repo) is None and not (repo / "build" / "flags").exists()


def test_propose_batch_refuses_a_cell_whose_flags_differ(tmp_path):
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c(A1))
    results = results_file(repo, [batch_record(repo, 0x10000, cell_flags="-4r -ot -s -fpi")])
    with pytest.raises(flags.FlagsError, match="0x00010000"):
        flags.propose_batch(results, CELL, LIFT, repo=repo)
    with pytest.raises(flags.FlagsError, match="no record"):
        flags.propose_batch(results, "-4r -ot -s -fpi", LIFT, repo=repo)
    assert _queue_bytes(repo) is None and not (repo / "build" / "flags").exists()


def test_propose_batch_refuses_paths_outside_build(tmp_path):
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c(A1))
    record = batch_record(repo, 0x10000)
    for rel in ("results.jsonl", "config/results.jsonl"):
        with pytest.raises(flags.FlagsError, match="build/"):
            flags.propose_batch(results_file(repo, [record], rel), CELL, LIFT, repo=repo)
    outside = tmp_path / "outside.jsonl"
    outside.write_text(json.dumps(record) + "\n", encoding="utf-8")
    with pytest.raises(flags.FlagsError, match="build/"):
        flags.propose_batch(outside, CELL, LIFT, repo=repo)
    (repo / "src" / "f_00010000.c").write_text(row_c(A1), encoding="ascii", newline="\n")
    for source in ("src/f_00010000.c", "build/../src/f_00010000.c"):
        stray = batch_record(repo, 0x10000, source=source, sha=lf_sha256(row_c(A1)))
        with pytest.raises(flags.FlagsError, match="build/"):
            flags.propose_batch(results_file(repo, [stray]), CELL, LIFT, repo=repo)
    assert _queue_bytes(repo) is None and not (repo / "build" / "flags").exists()


def test_propose_batch_refuses_an_unknown_author(tmp_path):
    repo = batch_repo(tmp_path)
    results = _three_rows(repo)
    with pytest.raises(flags.FlagsError) as caught:
        flags.propose_batch(results, CELL, "someone", repo=repo)
    assert LIFT in str(caught.value) and SPIKE in str(caught.value)
    assert _queue_bytes(repo) is None


def _held(status: str, rule: str, pid: str = "F-0001") -> flags.Proposal:
    return _proposal(id=pid, unit=UA, glob=f"src/ufo2p/{UA}.c", rule=rule, functions=(A1,),
                     siblings=(), alternatives=(), candidate=f"build/flags/{pid}/{UA}.c",
                     status=status)  # fmt: skip


def test_propose_batch_skips_a_duplicate_exe_unit_rule(tmp_path):
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c(A1))
    results = results_file(repo, [batch_record(repo, 0x10000)])
    flags.write_queue(queue_of(repo), [_held("landed", CELL_RULE)])
    before = _queue_bytes(repo)
    report = flags.propose_batch(results, CELL, LIFT, repo=repo)
    assert report.added == () and _queue_bytes(repo) == before
    assert any("duplicate of F-0001" in text for text in report.skipped)
    flags.write_queue(queue_of(repo), [_held("proposed", "wcc386@10.6 -4r -ot -s -fpi")])
    before = _queue_bytes(repo)
    report = flags.propose_batch(results, CELL, LIFT, repo=repo)
    assert report.added == () and _queue_bytes(repo) == before
    assert any("F-0001" in text and "is open" in text for text in report.skipped)


def test_propose_batch_refuses_a_changed_source(tmp_path):
    repo = batch_repo(tmp_path)
    rel = row_file(repo, 0x10000, row_c(A1))
    results = results_file(repo, [batch_record(repo, 0x10000)])
    (repo / rel).write_text(row_c(A1, "edited after the batch"), encoding="ascii", newline="\n")
    with pytest.raises(flags.FlagsError, match="changed since the batch judged it"):
        flags.propose_batch(results, CELL, LIFT, repo=repo)
    old = {k: v for k, v in batch_record(repo, 0x10000).items()
           if k not in ("source", "source_sha256")}  # fmt: skip
    with pytest.raises(flags.FlagsError, match="re-run reverseapoc batch"):
        flags.propose_batch(results_file(repo, [old]), CELL, LIFT, repo=repo)
    assert _queue_bytes(repo) is None and not (repo / "build" / "flags").exists()


def test_propose_batch_skips_matched_and_committed_rule(tmp_path):
    repo = batch_repo(tmp_path)
    write_status(repo, "ufo2p", [(0x10000, A1, UA, "matched", "100.00")])
    row_file(repo, 0x10000, row_c(A1))
    report = flags.propose_batch(results_file(repo, [batch_record(repo, 0x10000)]), CELL, LIFT,
                                 repo=repo)  # fmt: skip
    assert report.added == ()
    assert any(A1 in text and "matched" in text for text in report.skipped)
    committed = "-4r -s -fpi"
    row_file(repo, 0x20040, row_c(B2))
    results = results_file(repo, [batch_record(repo, 0x20040, cell=committed)])
    report = flags.propose_batch(results, committed, LIFT, repo=repo)
    assert report.added == ()
    assert any(B2 in text and "committed rule" in text for text in report.skipped)
    assert _queue_bytes(repo) is None


def test_propose_batch_skips_a_file_defining_another_row(tmp_path):
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c(A1, "row", A2))
    report = flags.propose_batch(results_file(repo, [batch_record(repo, 0x10000)]), CELL, LIFT,
                                 repo=repo)  # fmt: skip
    assert report.added == ()
    assert any(A2 in text and "also defines" in text for text in report.skipped)
    assert _queue_bytes(repo) is None


def test_propose_batch_skips_a_file_that_does_not_define_the_row(tmp_path):
    """07-48c review: a row renamed in symbols.csv keeps its name in the unit's marker, so a
    file that defines only another name (a func_ placeholder) is skipped, never proposed."""
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c("func_99999999"))
    report = flags.propose_batch(results_file(repo, [batch_record(repo, 0x10000)]), CELL, LIFT,
                                 repo=repo)  # fmt: skip
    assert report.added == ()
    assert any(A1 in text and "does not define" in text for text in report.skipped)
    assert _queue_bytes(repo) is None


def _reject_the_only_proposal(repo: Path) -> None:
    (proposal,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(proposal, status="rejected")])


def test_propose_batch_does_not_repropose_rejected_evidence(tmp_path):
    """07-48c review: a proposal the owner rejected comes back only with new evidence."""
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c(A1))
    results = results_file(repo, [batch_record(repo, 0x10000)])
    assert flags.propose_batch(results, CELL, LIFT, repo=repo).added == ("F-0001",)
    _reject_the_only_proposal(repo)
    before = _queue_bytes(repo)
    report = flags.propose_batch(results, CELL, LIFT, repo=repo)
    assert report.added == () and _queue_bytes(repo) == before
    assert any("F-0001" in text and "rejected" in text for text in report.skipped)
    other = results_file(repo, [batch_record(repo, 0x10000)], "build/batch/48c-again.jsonl")
    assert flags.propose_batch(other, CELL, LIFT, repo=repo).added == ("F-0002",)


def test_propose_batch_takes_a_new_candidate_on_a_rejected_path(tmp_path):
    """search writes one fixed results path per row, so the path alone is no evidence: a
    different winner on it is new, and reaches the owner."""
    repo = batch_repo(tmp_path)
    row_file(repo, 0x10000, row_c(A1))
    results = results_file(repo, [batch_record(repo, 0x10000)])
    assert flags.propose_batch(results, CELL, LIFT, repo=repo).added == ("F-0001",)
    _reject_the_only_proposal(repo)
    row_file(repo, 0x10000, row_c(A1, "a different winner"))
    results = results_file(repo, [batch_record(repo, 0x10000)])
    report = flags.propose_batch(results, CELL, LIFT, repo=repo)
    assert report.added == ("F-0002",)
    assert report.skipped == ()


def test_queue_refuses_author_rules(tmp_path):
    path = tmp_path / "q.toml"
    bad = [dict(source="batch"),  # a batch proposal without its author
           dict(author=LIFT),  # a sweep proposal with an author
           dict(source="batch", author="someone")]  # an author outside AUTHORS
    for changes in bad:
        with pytest.raises(flags.FlagsError, match="source|author"):
            flags.write_queue(path, [_proposal(**changes)])
    assert not path.exists()


def _exit(argv: list[str]) -> int:
    try:
        return cli_main(argv)
    except SystemExit as exc:  # argparse's own usage errors
        return int(exc.code)


def test_cli_propose_needs_exactly_one_source(tmp_path, capsys):
    repo = batch_repo(tmp_path)
    results = str(_three_rows(repo))
    base = ["flags", "propose", "--repo", str(repo)]
    assert _exit(base) == 2
    err = capsys.readouterr().err
    assert "one of the arguments --from-attempts --from-batch --owner is required" in err
    both = [*base, "--from-attempts", RUN, "--from-batch", results, "--cell", CELL,
            "--author", LIFT]  # fmt: skip
    assert _exit(both) == 2
    assert "not allowed with argument" in capsys.readouterr().err
    for extra in ([], ["--cell", CELL], ["--author", LIFT]):
        assert _exit([*base, "--from-batch", results, *extra]) == 2
        assert "reverseapoc flags: error: --from-batch needs" in capsys.readouterr().err
    for extra in (["--cell", CELL], ["--author", LIFT]):
        assert _exit([*base, "--from-attempts", *extra]) == 2
        assert "reverseapoc flags: error: --cell and --author" in capsys.readouterr().err
    assert _queue_bytes(repo) is None


# positives


def test_propose_batch_adds_one_proposal_per_unit(tmp_path):
    """The tracer: two exact rows of u_00010000 (committed src) and one of u_00020000 (no src,
    scaffolded) become F-0001 and F-0002, each with the unit's C and the rows' C at their
    markers."""
    from reverseapoc import units
    from reverseapoc.functions import UnitRow

    repo = batch_repo(tmp_path)
    cflags_before = (repo / "config" / "cflags.txt").read_bytes()
    results = _three_rows(repo)
    report = flags.propose_batch(results, CELL, SPIKE, repo=repo)
    assert report.added == ("F-0001", "F-0002")
    pa, pb = flags.read_queue(queue_of(repo))
    common = dict(rule=CELL_RULE, base=BASE, alternatives=(), source="batch", author=SPIKE,
                  evidence=(RESULTS,), status="proposed", regate_exit=-1, regate_variant="empty",
                  regate_cflags_sha256="", regate_log="", reason="", reverted=())  # fmt: skip
    for p in (pa, pb):
        assert {key: getattr(p, key) for key in common} == common
    assert (pa.id, pa.exe, pa.unit, pa.glob) == ("F-0001", "ufo2p", UA, f"src/ufo2p/{UA}.c")
    assert pa.functions == (A1, A2) and pa.keeps == ()
    assert pa.siblings == (f"{A3} partial 40.00",)
    want_a = UNIT_A
    for name in (A1, A2):
        want_a = want_a.replace(f"INCLUDE_ASM({name});", row_c(name, f"row {name}"))
    assert pa.candidate == f"build/flags/F-0001/{UA}.c"
    assert (repo / pa.candidate).read_text(encoding="utf-8") == want_a
    assert pa.candidate_sha256 == lf_sha256(want_a)
    assert (pb.id, pb.unit, pb.functions) == ("F-0002", UB, (B1,))
    assert pb.siblings == (f"{B2} unattempted",)
    rows = [FunctionRow(0x20000, 0x20010, B1, "game", UB, "call"),
            FunctionRow(0x20040, 0x20050, B2, "game", UB, "call")]  # fmt: skip
    scaffold = units.scaffold_unit("UFO2P.EXE", UnitRow(UB, 0x20000, 0x30000, "hand"), rows)
    want_b = scaffold.replace(f"INCLUDE_ASM({B1});", row_c(B1, f"row {B1}"))
    assert (repo / pb.candidate).read_text(encoding="utf-8") == want_b
    assert pb.candidate_sha256 == lf_sha256(want_b)
    assert (repo / "config" / "cflags.txt").read_bytes() == cflags_before
    assert not (repo / "src" / "ufo2p" / f"{UB}.c").exists()


def test_propose_batch_is_idempotent(tmp_path):
    repo = batch_repo(tmp_path)
    results = _three_rows(repo)
    flags.propose_batch(results, CELL, LIFT, repo=repo)
    before = _queue_bytes(repo)
    report = flags.propose_batch(results, CELL, LIFT, repo=repo)
    assert report.added == () and _queue_bytes(repo) == before


def test_queue_round_trips_a_batch_proposal(tmp_path):
    path = tmp_path / "q.toml"
    batch_p = _proposal(id="F-0002", unit=UA, glob=f"src/ufo2p/{UA}.c", functions=(A1,),
                        siblings=(), source="batch", author=LIFT, alternatives=(),
                        candidate=f"build/flags/F-0002/{UA}.c", evidence=(RESULTS,))
    flags.write_queue(path, [_proposal(), batch_p])
    assert flags.read_queue(path) == [_proposal(), batch_p]
    text = path.read_text(encoding="ascii")
    first, second = text.split("[[proposal]]")[1:]
    assert "author" not in first
    assert second.rstrip("\n").splitlines()[-1] == 'author = "reverseapoc lift"'


def test_committed_queue_round_trips_byte_identical():
    """A guard (green before 07-48c too): the committed queue parses, no entry has an author,
    and format_queue reproduces the file byte for byte."""
    path = REPO_ROOT / "config" / "cflags-proposals.toml"
    proposals = flags.read_queue(path)
    assert len(proposals) >= 44  # grows with every committed proposal
    assert all((p.author != "") == (p.source == "batch") for p in proposals)  # 07-48c review
    assert flags.format_queue(proposals) == path.read_bytes().decode("ascii")


def test_cli_propose_from_batch(tmp_path, capsys):
    repo = batch_repo(tmp_path)
    results = str(_three_rows(repo))
    argv = ["flags", "propose", "--from-batch", results, "--cell", CELL, "--author", LIFT,
            "--repo", str(repo)]  # fmt: skip
    assert cli_main(argv) == 0
    out = capsys.readouterr().out
    assert "added F-0001" in out and "added F-0002" in out
    assert cli_main([*argv, "--json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert doc["added"] == [] and any("duplicate of F-0001" in s for s in doc["skipped"])


# ---- owner proposals (owner ruling 2026-12-09, F-0007): a rule the evidence never hit under,
# found by hand, filed by the owner (`flags propose --owner`, propose_owner); its evidence is the
# driver attempts whose C it holds, so approve credits them as it credits a sweep landing ----

OX_RULE = "wcc386@10.6 -4r -ox -s -fpi"


def _owner_inputs(repo: Path, tmp_path: Path) -> tuple[Path, str]:
    """A whole-unit candidate defining A1 (outside the checkout, as a spike's file is) and a
    driver attempt's checks/0001.json that holds A1's C."""
    candidate = tmp_path / "owner.c"
    text = UNIT_A.replace(f"INCLUDE_ASM({A1});", row_c(A1, "by hand"))
    candidate.write_text(text, encoding="utf-8", newline="\n")
    evidence = f"build/driver/{RUN}/ufo2p/{A1}/attempt-2/checks/0001.json"
    (repo / evidence).parent.mkdir(parents=True)
    (repo / evidence).write_text("{}\n", encoding="utf-8")
    return candidate, evidence


def test_propose_owner_adds_an_owner_proposal(tmp_path):
    repo = batch_repo(tmp_path)
    candidate, evidence = _owner_inputs(repo, tmp_path)
    report = flags.propose_owner("ufo2p", UA, (A1,), OX_RULE, candidate, (evidence,), repo=repo,
                                 env={})  # fmt: skip
    assert report.added == ("F-0001",)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.source, p.author, p.rule, p.base, p.functions) == ("owner", "", OX_RULE, BASE, (A1,))
    assert (p.evidence, p.status, p.alternatives) == ((evidence,), "proposed", ())
    assert p.siblings == (f"{A2} unattempted", f"{A3} partial 40.00")
    text = candidate.read_text(encoding="utf-8")
    assert (repo / p.candidate).read_text(encoding="utf-8") == text
    assert p.candidate_sha256 == lf_sha256(text)
    again = flags.propose_owner("ufo2p", UA, (A1,), OX_RULE, candidate, (evidence,), repo=repo,
                                env={})  # fmt: skip
    assert again.added == () and any("duplicate of F-0001" in s for s in again.skipped)


@pytest.mark.parametrize(("change", "message"), [
    (dict(env={"REVERSEAPOC_CLAIM": "x"}), "REVERSEAPOC_CLAIM is set"),
    (dict(evidence=(RESULTS,)), "not a driver attempt's checks/NNNN.json"),
    (dict(evidence=(f"build/driver/{RUN}/ufo2p/{A2}/attempt-1/checks/0001.json",)), "missing"),
    (dict(evidence=()), "evidence"),
    (dict(names=(B1,)), f"{B1} is not a function of ufo2p/{UA}"),
    (dict(names=(A2,)), f"does not define {A2}"),
    (dict(names=()), "name the functions"),
], ids=["claim", "not-an-attempt", "missing", "no-evidence", "other-unit", "undefined",
        "no-functions"])  # fmt: skip
def test_propose_owner_refusals(tmp_path, change, message):
    repo = batch_repo(tmp_path)
    candidate, evidence = _owner_inputs(repo, tmp_path)
    args = dict(names=(A1,), evidence=(evidence,), env={})
    args.update(change)
    with pytest.raises(flags.FlagsError, match=re.escape(message)):
        flags.propose_owner("ufo2p", UA, args["names"], OX_RULE, candidate, args["evidence"],
                            repo=repo, env=args["env"])  # fmt: skip
    assert _queue_bytes(repo) is None and not (repo / "build" / "flags").exists()


def test_propose_candidate_takes_a_batch_or_owner_source(tmp_path):
    repo = batch_repo(tmp_path)
    with pytest.raises(flags.FlagsError, match="source"):
        flags.propose_candidate("ufo2p", UA, [(0x10000, A1)], OX_RULE, UNIT_A, (RESULTS,), "",
                                repo=repo, source="sweep")  # fmt: skip
    with pytest.raises(flags.FlagsError, match="author"):
        flags.propose_candidate("ufo2p", UA, [(0x10000, A1)], OX_RULE, UNIT_A, (RESULTS,), LIFT,
                                repo=repo, source="owner")  # fmt: skip
    assert _queue_bytes(repo) is None


def test_cli_propose_owner(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("REVERSEAPOC_CLAIM", raising=False)
    repo = batch_repo(tmp_path)
    candidate, evidence = _owner_inputs(repo, tmp_path)
    argv = ["flags", "propose", "--owner", "--exe", "ufo2p", "--unit", UA, "--function", A1,
            "--rule", OX_RULE, "--candidate", str(candidate), "--evidence", evidence,
            "--repo", str(repo)]  # fmt: skip
    assert cli_main(argv) == 0
    assert "added F-0001" in capsys.readouterr().out
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.source, p.rule, p.functions, p.evidence) == ("owner", OX_RULE, (A1,), (evidence,))


def test_cli_propose_owner_options_go_together(tmp_path, capsys):
    repo = batch_repo(tmp_path)
    candidate, evidence = _owner_inputs(repo, tmp_path)
    base = ["flags", "propose", "--repo", str(repo)]
    owner = ["--exe", "ufo2p", "--unit", UA, "--function", A1, "--rule", OX_RULE,
             "--candidate", str(candidate), "--evidence", evidence]  # fmt: skip
    assert _exit([*base, "--owner", *owner[:-2]]) == 2
    assert "reverseapoc flags: error: --owner needs" in capsys.readouterr().err
    assert _exit([*base, "--owner", *owner, "--author", LIFT]) == 2
    assert "--cell and --author go with --from-batch only" in capsys.readouterr().err
    assert _exit([*base, "--from-attempts", *owner]) == 2
    assert "go with --owner only" in capsys.readouterr().err
    assert _queue_bytes(repo) is None


def test_approve_credits_an_owner_proposal_to_its_evidence_attempts(tmp_path):
    """An owner proposal lands as a sweep one does: the co-author of the attempt that wrote the
    C it holds and `Matched-By: reverseapoc drive`, then the owner's approval."""
    a = approve_repo(tmp_path, source="owner")
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    lines = _message(a)
    assert driver.MATCHED_BY in lines
    assert [line for line in lines if line.startswith("Co-Authored-By:")]
    assert f"Flags-Approved-By: {OWNER} (F-0001, {DAY})" in lines


# ---- 07-48c: a batch landing names who wrote the C, never a driver attempt ----


def batch_approval(tmp_path: Path) -> Approval:
    """approve_repo with F-0001 a regated batch proposal (made-up results file as evidence)
    written by the spike subagent; the attempts log holds only another function's record, so
    nothing in it names F-0001's C."""
    return approve_repo(tmp_path, records=(_attempt_record(F26, U2, 2),), source="batch",
                        author=SPIKE, evidence=(RESULTS,), alternatives=())  # fmt: skip


def _message(a: Approval) -> list[str]:
    return _git(a.repo, a.env, "log", "-1", "--format=%B").rstrip("\n").splitlines()


def test_approve_a_batch_proposal_has_no_driver_trailer(tmp_path):
    a = batch_approval(tmp_path)
    report = a.approve(["F-0001"])
    assert report.landed == ("F-0001",)
    lines = _message(a)
    assert driver.MATCHED_BY not in lines
    assert not [line for line in lines if line.startswith("Co-Authored-By:")]


def test_approve_a_batch_proposal_gates_with_attempts_0(tmp_path):
    a = batch_approval(tmp_path)
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert a.gate.calls == [[*driver.CONTAINER_CLI, "gate", f"ufo2p/{UNIT}", "--attempts", "0",
                             "--json"]]  # fmt: skip


def test_approve_a_batch_proposal_writes_matched_by_author(tmp_path):
    """The trailer block of a batch landing is exactly `Matched-By: <author>` and the owner's
    Flags-Approved-By line; stats then classes it human-written, never unattended (AGT-11)."""
    a = batch_approval(tmp_path)
    base = a.head()
    report = a.approve(["F-0001"])
    assert report.landed == ("F-0001",)
    assert _git(a.repo, a.env, "rev-list", "--count", f"{base}..HEAD").strip() == "1"
    lines = _message(a)
    blank = len(lines) - 1 - lines[::-1].index("")
    assert lines[blank + 1 :] == [f"Matched-By: {SPIKE}",
                                  f"Flags-Approved-By: {OWNER} (F-0001, {DAY})"]  # fmt: skip
    (p,) = flags.read_queue(queue_of(a.repo))
    assert (p.status, p.author, p.approved_by) == ("landed", SPIKE, OWNER)


def test_search_is_an_author_and_gets_its_trailer(tmp_path):
    """D-12: a search result lands with its own author, and the trailer follows from it."""
    search = "reverseapoc search"
    assert search in flags.AUTHORS
    a = approve_repo(tmp_path, records=(_attempt_record(F26, U2, 2),), source="batch",
                     author=search, evidence=(RESULTS,), alternatives=())  # fmt: skip
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert f"Matched-By: {search}" in _message(a)


def test_list_shows_the_author(tmp_path):
    p = _proposal(source="batch", author=SPIKE, evidence=(RESULTS,))
    assert f"  author {SPIKE}" in p.line().splitlines()
    assert any(SPIKE in line for line in flags._confirmation(p))
    assert not any("author" in line for line in _proposal().line().splitlines())


# ---- sibling rewrites (owner ruling 2026-12-08, docs/matching.md "Sibling C in a flags
# landing"): `flags adopt --rewrites` names the matched functions whose committed C the candidate
# deliberately replaces; the regate keeps that C and proves it under the unit's old rule too, and
# approve permits exactly those names and says so in the commit. ----

COMMITTED_SIBLING = c_text(KEEP, marked=(F30, F50), tag="committed")
REWRITTEN_KEEP = f"\nint {KEEP}(int a)\n{{\n    int b;\n\n    b = a;\n    return b + 22;\n}}\n"


def _adoptable(tmp_path: Path, candidate: str) -> Path:
    """F-0001 failed on a declaration conflict, then merged by hand into `candidate`; the
    committed unit defines KEEP, which status.csv has matched."""
    repo = make_repo(tmp_path)
    p = _failed_by_conflict(repo)
    _commit_src_unit(repo, COMMITTED_SIBLING)
    write_status(repo, "ufo2p", [(0x60C50, KEEP, UNIT, "matched", "100.00")])
    (repo / p.candidate).write_text(candidate, encoding="utf-8", newline="\n")
    return repo


def _commit_src_unit(repo: Path, text: str) -> None:
    path = repo / "src" / "ufo2p" / f"{UNIT}.c"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def test_queue_round_trips_rewrites(tmp_path):
    """`rewrites` is optional: written after the required keys only when set, read back equal."""
    path = tmp_path / "q.toml"
    flags.write_queue(path, [_proposal(rewrites=(KEEP,)), _proposal(id="F-0002", unit="u_1",
                             glob="src/ufo2p/u_1.c", candidate="build/flags/F-0002/u_1.c")])
    first, second = flags.read_queue(path)
    assert first.rewrites == (KEEP,) and second.rewrites == ()
    text = path.read_text(encoding="ascii")
    assert text.count("rewrites = ") == 1 and f'rewrites = ["{KEEP}"]' in text
    assert f"  rewrites {KEEP}" in first.line().splitlines()


def test_queue_refuses_a_bad_rewrite_name(tmp_path):
    with pytest.raises(flags.FlagsError, match="rewrites"):
        flags.write_queue(tmp_path / "q.toml", [_proposal(rewrites=("not a name",))])


def test_adopt_rewrites_records_a_changed_matched_function(tmp_path):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    (q,) = flags.adopt(["F-0001"], repo=repo, rewrites=(KEEP,))
    assert q.rewrites == (KEEP,) and q.status == "proposed"
    assert flags.read_queue(queue_of(repo)) == [q]


def test_adopt_without_rewrites_records_none(tmp_path):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, rewrites=(KEEP,))])
    (q,) = flags.adopt(["F-0001"], repo=repo)
    assert q.rewrites == ()


@pytest.mark.parametrize(("candidate", "names", "message"), [
    (BY_HAND + REWRITTEN_KEEP, (F30,), f"{F30} is not a matched function"),
    (BY_HAND + "\n" + contextpack.definitions(COMMITTED_SIBLING)[KEEP].source + "\n", (KEEP,),
     f"{KEEP} is defined in the candidate as committed"),
    (BY_HAND, (KEEP,), f"does not define {KEEP}"),
    (BY_HAND + REWRITTEN_KEEP, (KEEP, KEEP), "once"),
], ids=["unmatched", "unchanged", "undefined", "twice"])  # fmt: skip
def test_adopt_rewrites_refusals(tmp_path, candidate, names, message):
    """Each name must be a matched function of the unit whose candidate definition differs from
    the committed one; a refusal writes nothing."""
    repo = _adoptable(tmp_path, candidate)
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match=message):
        flags.adopt(["F-0001"], repo=repo, rewrites=names)
    assert queue_of(repo).read_bytes() == before


def test_adopt_rewrites_names_one_proposal(tmp_path):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    with pytest.raises(flags.FlagsError, match="one proposal"):
        flags.adopt(["F-0001", "F-0002"], repo=repo, rewrites=(KEEP,))


def test_cli_adopt_rewrites(tmp_path, capsys):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    assert cli_main(["flags", "adopt", "F-0001", "--rewrites", KEEP, "--repo", str(repo)]) == 0
    assert f"  rewrites {KEEP}" in capsys.readouterr().out.splitlines()


def _rewrite_regate_repo(tmp_path: Path) -> tuple[Path, str]:
    """regate_repo with KEEP matched and committed, and F-0001's candidate rewriting KEEP."""
    candidate = c_text(F30, marked=(F50, FA0), tag="hit") + REWRITTEN_KEEP
    repo = regate_repo(tmp_path, matched=(OTHER, KEEP), candidate=candidate)
    _commit_src(repo, c_text(KEEP, marked=(F30, F50, FA0), tag="committed"))
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, rewrites=(KEEP,))])
    return repo, candidate


class OldRuleCheck(FakeCheck):
    """FakeCheck whose scores under the committed cflags.txt (the unit's old rule) are
    `old_scores`."""

    def __init__(self, old_scores: dict[str, float], drop_old: tuple[str, ...] = ()):
        super().__init__()
        self.old_scores = old_scores
        self.drop_old = {STARTS[name] for name in drop_old}

    def __call__(self, exe, unit, **kw):
        old = Path(kw["cflags"]).name == "cflags.txt" and Path(kw["cflags"]).parent.name == "config"
        self.scores = self.old_scores if old else {}
        self.drop = self.drop_old if old else set()
        return super().__call__(exe, unit, **kw)


def test_regate_keeps_the_rewritten_c_and_proves_it_under_the_old_rule(tmp_path):
    repo, candidate = _rewrite_regate_repo(tmp_path)
    fake = OldRuleCheck({F30: 50.0})  # the hit needs the new rule; the rewrite holds under both
    report = flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit, p.regate_variant) == ("regated", 0, "as-written"), p.reason
    assert report.exit_code == 0 and p.rewrites == (KEEP,)
    new, old = fake.calls
    assert Path(new["cflags"]) == repo / "build" / "flags" / "F-0001" / "cflags.txt"
    assert Path(old["cflags"]) == repo / "config" / "cflags.txt"
    assert new["text"] == (repo / p.candidate).read_text(encoding="utf-8")
    rewritten = contextpack.definitions(candidate)[KEEP].source  # not spliced back (R2)
    assert contextpack.definitions(new["text"])[KEEP].source == rewritten
    # the old rule builds the committed unit with only the rewrite put in: the hit stays a stub
    assert contextpack.definitions(old["text"])[KEEP].source == rewritten
    assert f"INCLUDE_ASM({F30});" in old["text"] and f"int {F30}(" not in old["text"]
    assert "/* committed */" in old["text"]
    log = json.loads((repo / p.regate_log).read_text(encoding="utf-8"))
    assert log["spliced"] == [] and log["rewrites"] == [KEEP]
    assert [v["variant"] for v in log["variants"]] == ["as-written", "old-rule"]


class CrossJumpCheck(OldRuleCheck):
    """F-0119's shape: under the old rule, the hit's C beside the rewrite makes the compiler
    cross-jump into the hit's code, so KEEP misses whenever the unit also defines F30."""

    def __call__(self, exe, unit, **kw):
        text = (Path(kw["src_root"]) / exe / f"{unit}.c").read_text(encoding="utf-8")
        self.old_scores = {F30: 50.0, KEEP: 75.65} if f"int {F30}(" in text else {}
        return super().__call__(exe, unit, **kw)


def test_regate_old_rule_builds_the_committed_unit_with_only_the_rewrite(tmp_path):
    """The whole candidate would miss under the old rule (the hit's C changes KEEP's code
    there), the committed unit with only the rewrite put in is exact and lands SHA-1 identical:
    the regate passes."""
    repo, _ = _rewrite_regate_repo(tmp_path)
    fake = CrossJumpCheck({})
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("regated", 0), p.reason


def test_regate_old_rule_fails_when_the_committed_unit_with_the_rewrite_does_not_land(tmp_path):
    """The rewrite exact but the landed EXE not SHA-1 identical under the old rule: fails."""
    repo, _ = _rewrite_regate_repo(tmp_path)
    flags.regate(["F-0001"], repo=repo, check_fn=OldRuleCheck({KEEP: 100.0, OTHER: 100.0},
                                                              drop_old=(OTHER,)))
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("failed", 1)
    assert "old rule" in p.reason and "SHA-1" in p.reason


def test_regate_fails_when_a_rewrite_is_not_exact_under_the_old_rule(tmp_path):
    repo, _ = _rewrite_regate_repo(tmp_path)
    report = flags.regate(["F-0001"], repo=repo, check_fn=OldRuleCheck({KEEP: 93.5}))
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("failed", 1) and report.exit_code == 1
    assert f"{KEEP} is not exact under the unit's old rule {BASE}" in p.reason


def test_regate_still_splices_a_matched_function_not_listed(tmp_path):
    """Only the listed names keep the candidate's C: another matched function is spliced (R2)."""
    committed = c_text(KEEP, F50, marked=(F30, FA0), tag="committed")
    candidate = c_text(F30, F50, marked=(FA0,), tag="hit") + REWRITTEN_KEEP
    repo = regate_repo(tmp_path, matched=(OTHER, KEEP, F50), candidate=candidate)
    _commit_src(repo, committed)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, rewrites=(KEEP,))])
    fake = OldRuleCheck({})
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    text = fake.calls[0]["text"]
    assert contextpack.definitions(committed)[F50].source in text
    assert contextpack.definitions(text)[KEEP].source == contextpack.definitions(
        candidate)[KEEP].source


def _rewrite_approval(tmp_path: Path, committed: str, candidate: str,
                      status: list[tuple[int, str, str, str, str]]) -> Approval:  # fmt: skip
    a = approve_repo(tmp_path)
    _commit_unit(a, committed, status)
    _requeue(a, candidate, rewrites=(KEEP,))
    return a


def test_approve_lands_a_listed_rewrite_and_names_it(tmp_path):
    candidate = c_text(F30, marked=(F50,), tag="hit") + REWRITTEN_KEEP
    a = _rewrite_approval(tmp_path, COMMITTED_SIBLING, candidate,
                          [(0x60C50, KEEP, UNIT, "matched", "100.00"),
                           (0x61F30, F30, UNIT, "partial", "77.14")])  # fmt: skip
    a.gate.functions[UNIT] = (KEEP, F30)
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert (a.repo / "src" / "ufo2p" / f"{UNIT}.c").read_text(encoding="utf-8") == candidate
    message = _message(a)
    line = next(line for line in message if line.startswith(f"rewrites {KEEP}"))
    assert "old rule" in line and "2026-12-08" in line


def test_approve_still_refuses_an_unlisted_matched_rewrite(tmp_path):
    committed = c_text(KEEP, F50, marked=(F30,), tag="committed")
    candidate = c_text(F30, F50, tag="hit") + REWRITTEN_KEEP
    a = _rewrite_approval(tmp_path, committed, candidate,
                          [(0x60C50, KEEP, UNIT, "matched", "100.00"),
                           (0x61F50, F50, UNIT, "matched", "100.00"),
                           (0x61F30, F30, UNIT, "partial", "77.14")])  # fmt: skip
    base, before = a.head(), a.files()
    with pytest.raises(flags.FlagsError, match=f"F-0001: .*changes or drops the committed C of "
                                               f"{F50} in"):  # fmt: skip
        a.approve(["F-0001"])
    assert a.head() == base and a.files() == before and a.gate.calls == []


# ---- owner approval 2026-12-30 (F-0075): `flags adopt --leave-asm NAME` lands the proposal's
# other functions and leaves NAME the INCLUDE_ASM stub it is in the hand-edited candidate. ----

LEFT = c_text(F30, marked=(F50, FA0), tag="by hand")  # F50 hit too, but stays a stub


def _leavable(tmp_path: Path, candidate: str = LEFT,
              matched: tuple[str, ...] = (OTHER,)) -> Path:  # fmt: skip
    """F-0001 holds F30, which hit under cells 4 and 5, and F50, which hit under cell 5 alone;
    `candidate` is its hand-edited C."""
    repo = regate_repo(tmp_path, matched=matched, candidate=candidate)
    for function, other, hits in ((F30, F50, {4, 5}), (F50, F30, {5})):
        make_attempt(repo, function, checks=[(5, True, sweep_doc(function, hits=hits),
                                              c_text(function, marked=(other, FA0)))])  # fmt: skip
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(
        p, functions=(F30, F50), rule=spec(5), alternatives=(),
        evidence=(_evidence(RUN, F30, 1), _evidence(RUN, F50, 1)))])
    return repo


def test_adopt_leaves_a_named_function_as_assembly(tmp_path):
    """The rule is the remaining functions' own, F50 is a sibling again, and its evidence stays,
    so a re-run of propose does not merge it back; the re-gate asks nothing of it."""
    repo = _leavable(tmp_path)
    (p,) = flags.read_queue(queue_of(repo))
    (q,) = flags.adopt(["F-0001"], repo=repo, leave_asm=(F50,))
    assert flags.read_queue(queue_of(repo)) == [q]
    assert (q.functions, q.status) == ((F30,), "proposed")
    assert (q.rule, q.alternatives) == (spec(4), (spec(5),))
    assert f"{F50} unattempted" in q.siblings and q.evidence == p.evidence
    assert (repo / q.candidate).read_text(encoding="utf-8") == (
        contextpack.in_address_order(LEFT, STARTS.get))
    assert flags.propose([RUN], repo=repo).merged == ()
    flags.regate(["F-0001"], repo=repo, check_fn=FakeCheck())
    (q,) = flags.read_queue(queue_of(repo))
    assert (q.status, q.functions, q.rule) == ("regated", (F30,), spec(4))
    assert f"{F50} unattempted" in q.siblings


def test_adopt_leaves_one_function_and_rewrites_another(tmp_path):
    repo = _leavable(tmp_path, LEFT + REWRITTEN_KEEP, matched=(OTHER, KEEP))
    _commit_src_unit(repo, COMMITTED_SIBLING)
    (q,) = flags.adopt(["F-0001"], repo=repo, leave_asm=(F50,), rewrites=(KEEP,))
    assert (q.functions, q.rewrites) == ((F30,), (KEEP,))


@pytest.mark.parametrize(("candidate", "matched", "names", "message"), [
    (LEFT, (OTHER,), (FA0,), f"{FA0} is not a function of its evidence"),
    (LEFT, (OTHER, F50), (F50,), f"{F50} is matched"),
    (c_text(F30, F50, tag="by hand"), (OTHER,), (F50,), rf"INCLUDE_ASM\({F50}\)"),
    (c_text(F30, F50, marked=(F50,)), (OTHER,), (F50,), rf"INCLUDE_ASM\({F50}\)"),
    (c_text(F30, tag=f"INCLUDE_ASM({F50});"), (OTHER,), (F50,), rf"INCLUDE_ASM\({F50}\)"),
    (LEFT, (OTHER,), (F30, F50), f"{F30} {F50} leaves no function"),
    (LEFT, (OTHER,), (F50, F50), "once"),
], ids=["not-held", "matched", "defined", "marked-and-defined", "marked-in-a-comment",
        "none-left", "twice"])  # fmt: skip
def test_adopt_leave_asm_refusals(tmp_path, candidate, matched, names, message):
    repo = _leavable(tmp_path, candidate, matched)
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match=f"F-0001: .*{message}"):
        flags.adopt(["F-0001"], repo=repo, leave_asm=names)
    assert queue_of(repo).read_bytes() == before


def test_adopt_leave_asm_refuses_an_owner_proposal_and_two_proposals(tmp_path):
    """An owner proposal's functions are the owner's (ruling 2026-12-09), not its evidence's."""
    repo = _leavable(tmp_path)
    with pytest.raises(flags.FlagsError, match="one proposal"):
        flags.adopt(["F-0001", "F-0002"], repo=repo, leave_asm=(F50,))
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, source="owner")])
    with pytest.raises(flags.FlagsError, match=f"{F50} is not a function of its evidence"):
        flags.adopt(["F-0001"], repo=repo, leave_asm=(F50,))


def test_rebuild_and_a_new_hit_bring_a_left_function_back(tmp_path):
    repo = _leavable(tmp_path)
    flags.adopt(["F-0001"], repo=repo, leave_asm=(F50,))
    later = "20261027-000000"
    make_attempt(repo, F50, run=later, checks=[(5, True, sweep_doc(F50, hits={5}),
                                                c_text(F50, tag="later"))])  # fmt: skip
    assert flags.propose([later], repo=repo).merged == ("F-0001",)
    (merged,) = flags.read_queue(queue_of(repo))
    assert (merged.functions, merged.rule, merged.status) == ((F30, F50), spec(5), "proposed")
    flags.adopt(["F-0001"], repo=_leavable(tmp_path / "again"), leave_asm=(F50,))
    (rebuilt,) = flags.rebuild(["F-0001"], repo=tmp_path / "again" / "repo")
    assert (rebuilt.functions, rebuilt.rule) == ((F30, F50), spec(5))


def test_cli_adopt_leave_asm(tmp_path, capsys):
    repo = _leavable(tmp_path)
    assert cli_main(["flags", "adopt", "F-0001", "--leave-asm", F50, "--repo", str(repo)]) == 0
    assert f"sibling {F50} unattempted" in capsys.readouterr().out
    (q,) = flags.read_queue(queue_of(repo))
    assert q.functions == (F30,)


def test_approve_credits_no_model_for_a_function_left_as_assembly(tmp_path):
    """The evidence of a left function stays in the queue, but its attempt's C is not in the
    landed text, so the model that wrote it is no co-author."""
    a = approve_repo(tmp_path, evidence=(_evidence(RUN, F30, 3), _evidence(RUN, F50, 1)),
                     records=(_v2_attempt(F30, 3, requested=OPUS),
                              _v2_attempt(F50, 1, requested=FABLE)))  # fmt: skip
    hit = a.repo / _evidence(RUN, F50, 1).replace(".json", ".c")
    hit.write_text(c_text(F50, marked=(F30,), tag="left"), encoding="utf-8", newline="\n")
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    assert _trailers(a) == [OPUS_LINE]


# ---- a named one-off (owner ruling 2026-12-09, F-0124): `flags adopt --waive-old-rule NAME
# --ruling TEXT` accepts a listed rewrite without its old-rule proof; the regate skips that
# proof for the waived names only, and approve says so in the commit, quoting the ruling. ----

RULING = "owner ruling 2026-12-09: allow as a named one-off"
REWRITTEN_F50 = f"\nint {F50}(int a)\n{{\n    int c;\n\n    c = a;\n    return c + 55;\n}}\n"


def test_queue_round_trips_an_old_rule_waiver(tmp_path):
    path = tmp_path / "q.toml"
    flags.write_queue(path, [_proposal(rewrites=(KEEP,), old_rule_waived=(KEEP,),
                                       old_rule_ruling=RULING),
                             _proposal(id="F-0002", unit="u_1", glob="src/ufo2p/u_1.c",
                                       candidate="build/flags/F-0002/u_1.c")])  # fmt: skip
    first, second = flags.read_queue(path)
    assert (first.old_rule_waived, first.old_rule_ruling) == ((KEEP,), RULING)
    assert (second.old_rule_waived, second.old_rule_ruling) == ((), "")
    text = path.read_text(encoding="ascii")
    assert text.count("old_rule_waived = ") == 1 and text.count("old_rule_ruling = ") == 1
    assert f"  waives the old-rule proof of {KEEP}: {RULING}" in first.line().splitlines()


@pytest.mark.parametrize("changes", [
    dict(rewrites=(), old_rule_waived=(KEEP,), old_rule_ruling=RULING),
    dict(rewrites=(KEEP,), old_rule_waived=(KEEP,), old_rule_ruling=""),
    dict(rewrites=(KEEP,), old_rule_waived=(), old_rule_ruling=RULING),
    dict(rewrites=(KEEP,), old_rule_waived=(KEEP, KEEP), old_rule_ruling=RULING),
], ids=["not-a-rewrite", "no-ruling", "ruling-alone", "twice"])  # fmt: skip
def test_queue_refuses_a_bad_waiver(tmp_path, changes):
    with pytest.raises(flags.FlagsError, match="old_rule"):
        flags.write_queue(tmp_path / "q.toml", [_proposal(**changes)])


def test_adopt_waives_the_old_rule_for_a_named_rewrite(tmp_path):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    (q,) = flags.adopt(["F-0001"], repo=repo, rewrites=(KEEP,), waive_old_rule=(KEEP,),
                       ruling=f"  {RULING} ")  # fmt: skip
    assert (q.rewrites, q.old_rule_waived, q.old_rule_ruling) == ((KEEP,), (KEEP,), RULING)
    assert flags.read_queue(queue_of(repo)) == [q]


def test_adopt_without_a_waiver_clears_it(tmp_path):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    flags.adopt(["F-0001"], repo=repo, rewrites=(KEEP,), waive_old_rule=(KEEP,), ruling=RULING)
    (q,) = flags.adopt(["F-0001"], repo=repo, rewrites=(KEEP,))
    assert (q.old_rule_waived, q.old_rule_ruling) == ((), "")


@pytest.mark.parametrize(("rewrites", "waived", "ruling", "message"), [
    ((), (KEEP,), RULING, "--waive-old-rule names only functions of --rewrites"),
    ((KEEP,), (F30,), RULING, "--waive-old-rule names only functions of --rewrites"),
    ((KEEP,), (KEEP,), "  ", "--waive-old-rule needs --ruling"),
    ((KEEP,), (), RULING, "--ruling goes with --waive-old-rule"),
], ids=["no-rewrites", "not-listed", "blank-ruling", "ruling-alone"])  # fmt: skip
def test_adopt_waiver_refusals(tmp_path, rewrites, waived, ruling, message):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    before = queue_of(repo).read_bytes()
    with pytest.raises(flags.FlagsError, match=message):
        flags.adopt(["F-0001"], repo=repo, rewrites=rewrites, waive_old_rule=waived,
                    ruling=ruling)  # fmt: skip
    assert queue_of(repo).read_bytes() == before


def test_cli_adopt_waives_the_old_rule(tmp_path, capsys):
    repo = _adoptable(tmp_path, BY_HAND + REWRITTEN_KEEP)
    assert cli_main(["flags", "adopt", "F-0001", "--rewrites", KEEP, "--waive-old-rule", KEEP,
                     "--ruling", RULING, "--repo", str(repo)]) == 0  # fmt: skip
    assert f"  waives the old-rule proof of {KEEP}: {RULING}" in capsys.readouterr().out
    (q,) = flags.read_queue(queue_of(repo))
    assert (q.old_rule_waived, q.old_rule_ruling) == ((KEEP,), RULING)


def test_regate_skips_the_old_rule_proof_of_a_waived_rewrite(tmp_path):
    """KEEP's new C misses under the old rule, but the owner waived that proof: the regate
    passes on the new rule alone, and the log names the waiver."""
    repo, _ = _rewrite_regate_repo(tmp_path)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(p, old_rule_waived=(KEEP,),
                                                           old_rule_ruling=RULING)])
    fake = OldRuleCheck({KEEP: 93.5})
    report = flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("regated", 0), p.reason
    assert report.exit_code == 0 and len(fake.calls) == 1
    log = json.loads((repo / p.regate_log).read_text(encoding="utf-8"))
    assert log["old_rule_waived"] == [KEEP]
    assert [v["variant"] for v in log["variants"]] == ["as-written"]


def test_regate_still_proves_an_unwaived_rewrite_under_the_old_rule(tmp_path):
    """Two rewrites, KEEP waived: F50 is still proven under the old rule (alone in the committed
    unit), and its miss fails the regate."""
    committed = c_text(KEEP, F50, marked=(F30, FA0), tag="committed")
    candidate = c_text(F30, marked=(FA0,), tag="hit") + REWRITTEN_KEEP + REWRITTEN_F50
    repo = regate_repo(tmp_path, matched=(OTHER, KEEP, F50), candidate=candidate)
    _commit_src(repo, committed)
    (p,) = flags.read_queue(queue_of(repo))
    flags.write_queue(queue_of(repo), [dataclasses.replace(
        p, rewrites=(KEEP, F50), old_rule_waived=(KEEP,), old_rule_ruling=RULING)])
    fake = OldRuleCheck({KEEP: 93.5, F50: 90.0})
    flags.regate(["F-0001"], repo=repo, check_fn=fake)
    (p,) = flags.read_queue(queue_of(repo))
    assert (p.status, p.regate_exit) == ("failed", 1)
    assert f"{F50} is not exact under the unit's old rule" in p.reason
    assert f"{KEEP} is not exact" not in p.reason
    old = fake.calls[-1]["text"]
    assert contextpack.definitions(old)[KEEP].source == contextpack.definitions(
        committed)[KEEP].source  # the waived rewrite is not put into the old-rule unit
    assert contextpack.definitions(old)[F50].source == contextpack.definitions(
        candidate)[F50].source


def test_approve_names_a_waived_rewrite_and_quotes_the_ruling(tmp_path):
    candidate = c_text(F30, marked=(F50,), tag="hit") + REWRITTEN_KEEP
    a = approve_repo(tmp_path)
    _commit_unit(a, COMMITTED_SIBLING, [(0x60C50, KEEP, UNIT, "matched", "100.00"),
                                        (0x61F30, F30, UNIT, "partial", "77.14")])  # fmt: skip
    _requeue(a, candidate, rewrites=(KEEP,), old_rule_waived=(KEEP,), old_rule_ruling=RULING)
    a.gate.functions[UNIT] = (KEEP, F30)
    (p,) = flags.read_queue(queue_of(a.repo))
    confirmation = "\n".join(flags._confirmation(p))
    assert "without the old-rule proof" in confirmation and RULING in confirmation
    assert a.approve(["F-0001"]).landed == ("F-0001",)
    line = next(line for line in _message(a) if line.startswith(f"rewrites {KEEP}"))
    assert "without the old-rule proof" in line and f'"{RULING}"' in line
    assert "re-proven" not in line
