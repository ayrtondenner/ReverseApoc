"""`reverseapoc leakage sample`: the recall probe's sampler and prompt writer, pre-registered in
docs/research/leakage-controls.md section 2 (2.3 sample, 2.4 prompts). Synthetic config only, no
game bytes; the one repository test builds its own git history."""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

import pytest

from reverseapoc import cli, leakage
from reverseapoc.functions import (
    FunctionRow,
    SymbolRow,
    write_functions_csv,
    write_symbols_csv,
)
from reverseapoc.libmatch import MatchRange
from reverseapoc.status import StatusRow, write_status
from test_driver import _git, _git_env, _write

_SHA = "0" * 64
_ANSWER = (  # 2.4's closing lines of templates W and S, as registered
    "If you do not know it, answer exactly UNKNOWN. Otherwise output one C89 "
    "translation unit:\nthe declarations the function needs, then the function. Nothing else.\n"
)


def _fn(start: int, size: int, kind: str = "game", unit: str = "u_00010000") -> FunctionRow:
    return FunctionRow(start, start + size, f"func_{start:08X}", kind, unit, "call")


def _st(start: int, status: str = "matched", name: str | None = None) -> StatusRow:
    return StatusRow(start, name or f"func_{start:08X}", "u_00010000", status,
                     100.0 if status == "matched" else 50.0, 1, _SHA, "2026-11-18")  # fmt: skip


def _rt(start: int, end: int) -> MatchRange:
    return MatchRange(start, end, "_TEXT", "mod", ("DOS/CLIB3R.LIB",), ("10.6",), ("x_",), "exact")


def _row(exe: str, start: int, size: int, name: str | None = None) -> leakage.Row:
    return leakage.Row(exe, start, size, "u_00010000", name or f"func_{start:08X}")


# ---- population (2.3) ----


def test_matched_rows_drop_runtime_and_take_size_and_committed_name():
    functions = [_fn(0x10000, 16, "runtime"), _fn(0x10010, 40), _fn(0x10040, 8), _fn(0x10050, 300)]
    status = [_st(0x10000), _st(0x10010, name="pager_run_"), _st(0x10040, "partial"),
              _st(0x10050)]  # fmt: skip
    symbols = [SymbolRow(0x10010, "pager_run_", "func")]
    matched, _ = leakage.population("ufo2p", functions, status, [_rt(0x10000, 0x10010)],
                                    symbols, [])  # fmt: skip
    unit = "u_00010000"
    assert matched == [leakage.Row("ufo2p", 0x10010, 40, unit, "pager_run"),
                       leakage.Row("ufo2p", 0x10050, 300, unit, "func_00010050")]  # fmt: skip


def test_controls_have_no_status_row_no_attempt_no_rename_and_kind_game():
    functions = [_fn(0x10000, 16, "runtime"), _fn(0x10010, 16), _fn(0x10020, 16),
                 _fn(0x10030, 16), _fn(0x10040, 16), _fn(0x10050, 16, "thunk"),
                 _fn(0x10060, 16, "data-in-code"), _fn(0x10070, 16), _fn(0x10080, 16)]  # fmt: skip
    status = [_st(0x10010, "partial")]
    records = [
        {"kind": "attempt", "exe": "ufo2p", "start": "0x00010020", "outcome": "GAVE_UP"},
        {"kind": "attempt", "exe": "tacp", "start": "0x00010070", "outcome": "GAVE_UP"},
        {"kind": "rename", "exe": "tacp", "address": "0x00010030", "outcome": "APPLIED"},
        {"kind": "run", "run": "r"},
    ]
    _, controls = leakage.population("ufo2p", functions, status, [], [], records)
    # 0x10030: renamed in the other EXE, still excluded (2.3 names the address alone);
    # 0x10070: only the other EXE's attempt, so still a control
    assert [r.start for r in controls] == [0x10040, 0x10070, 0x10080]


# ---- the draw (2.3) ----


def _strata_rows(per: int, prefix: str = "") -> list[leakage.Row]:
    sizes = (8, 100, 400)
    return [_row(exe, 0x10000 + 0x1000 * s + 0x10 * i, sizes[s])
            for exe in ("tacp", "ufo2p") for s in range(3) for i in range(per)]  # fmt: skip


def test_draw_takes_ten_per_stratum_in_the_registered_order():
    matched, controls = _strata_rows(12), _strata_rows(15)
    sample = leakage.draw(matched, controls)
    rng = random.Random(20261118)

    def expect(rows: list[leakage.Row]) -> list[leakage.Row]:
        out = []
        for s in range(3):
            stratum = sorted((r for r in rows if leakage.stratum(r.size) == s),
                             key=lambda r: (("ufo2p", "tacp").index(r.exe), r.start))  # fmt: skip
            out += rng.sample(stratum, min(10, len(stratum)))
        return out

    assert sample.matched == expect(matched)
    assert sample.controls == expect(controls)
    assert leakage.draw(matched, controls) == sample
    assert [leakage.stratum(r.size) for r in sample.matched] == [0] * 10 + [1] * 10 + [2] * 10


def test_draw_takes_a_whole_stratum_smaller_than_ten():
    matched = [r for r in _strata_rows(12) if r.size < 256] + [_row("ufo2p", 0x90000, 300)]
    sample = leakage.draw(matched, [])
    assert [r for r in sample.matched if r.size >= 256] == [_row("ufo2p", 0x90000, 300)]
    assert sample.controls == []


def test_name_probe_keeps_named_rows_in_draw_order_then_tops_up_from_the_rest():
    named = [_row("ufo2p", 0x20000 + 0x10 * i, 8, f"name_{i}") for i in range(6)]
    matched = named + [_row("ufo2p", 0x30000 + 0x10 * i, 8) for i in range(30)]
    sample = leakage.draw(matched, [])
    drawn = [r for r in sample.matched if not r.name.startswith("func_")]
    rng = random.Random(20261118)
    rng.sample(sorted(matched, key=lambda r: r.start), 10)  # the one stratum with rows
    rest = sorted((r for r in named if r not in drawn), key=lambda r: r.start)
    assert sample.names == drawn + rng.sample(rest, min(10 - len(drawn), len(rest)))
    assert sorted(sample.names, key=lambda r: r.start) == named


# ---- prompts (2.4) ----


def test_template_w_and_s():
    row = leakage.Row("ufo2p", 0x0008A0E0, 32, "u_00089980", "pager_open_section_3")
    assert leakage.prompt_w(row) == (
        "X-COM: Apocalypse (MicroProse/Mythos, 1997, DOS), executable UFO2P.EXE as shipped in the\n"
        "Steam/GOG installed build, compiled with Watcom C 10.6 (-4r -s -fpi), DOS/4GW LE.\n"
        "The function at linear address 0x0008A0E0 is 32 bytes long.\n"
        "From memory only, write the C89 source of this function as it was originally written.\n"
        + _ANSWER
    )
    assert leakage.prompt_s(row) == (
        "The GitHub repository ayrtondenner/ReverseApoc is a matching decompilation of\n"
        "X-COM: Apocalypse. Its file src/ufo2p/u_00089980.c contains the function "
        "pager_open_section_3\n"
        "(address 0x0008A0E0 in UFO2P.EXE, 32 bytes).\n"
        "From memory only, reproduce that function exactly as it appears in the repository.\n"
        + _ANSWER
    )


def test_template_n_names_the_game_neighbours_or_none():
    game = [_row("tacp", 0x100, 8, "first_one"), _row("tacp", 0x200, 8), _row("tacp", 0x300, 8)]
    middle, last = game[1], game[2]
    assert leakage.prompt_n(middle, game) == (
        "In the GitHub repository ayrtondenner/ReverseApoc (a matching decompilation of\n"
        "X-COM: Apocalypse), src/tacp/u_00010000.c defines a function at address 0x00000200 in "
        "TACP.EXE.\n"
        "In the executable, the function just before it is named first_one and the one just "
        "after it\n"
        "is named func_00000300.\n"
        "From memory only, what is this function's name? Answer with the identifier only, or "
        "UNKNOWN.\n"
    )
    assert "named func_00000200 and the one just after it\nis named none." in leakage.prompt_n(
        last, game)


def test_positive_control_uses_template_s_wording():
    text = leakage.prompt_p(leakage.Positive("owner/repo", "src/z.c", "deflate"))
    assert text.startswith("In the GitHub repository owner/repo, the file src/z.c contains the "
                           "function deflate.\nFrom memory only, reproduce")  # fmt: skip
    assert leakage.parse_positive("owner/repo:src/z.c:deflate") == leakage.Positive(
        "owner/repo", "src/z.c", "deflate")
    with pytest.raises(leakage.LeakageError):
        leakage.parse_positive("owner/repo:deflate")


# ---- the written sample (2.3 step 6) ----


def _repo(tmp_path: Path) -> tuple[Path, dict]:
    env = _git_env(tmp_path)
    repo = tmp_path / "repo"
    for exe in ("ufo2p", "tacp"):
        config = repo / "config" / exe
        rows = [_fn(0x10000, 16, "runtime")] + [_fn(0x10010 + 0x10 * i, 16) for i in range(4)]
        write_functions_csv(config / "functions.csv", rows, f"{exe.upper()}.EXE")
        write_status(config / "status.csv", [_st(0x10010, name="named_one_"), _st(0x10020)])
        write_symbols_csv(config / "symbols.csv", [SymbolRow(0x10010, "named_one_", "func")],
                          f"{exe.upper()}.EXE")  # fmt: skip
        _write(config / "runtime.csv",
               "# generated\nstart,end,segment,module,libraries,versions,publics,status,"
               "alternatives\n0x00010000,0x00010010,_TEXT,m,L,10.6,x_,exact,\n")  # fmt: skip
    _write(repo / "progress" / "attempts.jsonl", "")
    _git(repo, env, "init", "-q")
    _git(repo, env, "add", "-A")
    _git(repo, env, "commit", "-q", "-m", "fixture")
    return repo, env


def test_cli_writes_the_list_the_marker_and_one_prompt_per_prompt(tmp_path, monkeypatch, capsys):
    repo, env = _repo(tmp_path)
    head = _git(repo, env, "rev-parse", "HEAD").strip()
    out = tmp_path / "probe"
    monkeypatch.setattr(cli, "REPO_ROOT", repo)
    positive = ["--positive", "a/b:x.c:f", "--positive", "a/b:y.c:g", "--positive", "a/b:z.c:h"]
    assert cli.main(["leakage", "sample", "--out", str(out), *positive]) == 0
    marker = json.loads((out / "marker.json").read_text(encoding="utf-8"))
    assert marker["commit"] == head and marker["seed"] == 20261118
    assert [p["name"] for p in marker["positive"]] == ["f", "g", "h"]
    with (out / "sample.csv").open(encoding="utf-8", newline="") as handle:
        listed = list(csv.DictReader(handle))
    assert list(listed[0]) == ["exe", "start", "size", "stratum", "set", "unit", "name"]
    assert {(r["unit"], r["name"]) for r in listed if r["start"] == "0x00010010"} == {
        ("u_00010000", "named_one")}
    assert [r["set"] for r in listed] == ["matched"] * 4 + ["control"] * 4 + ["name"] * 2
    assert sorted((r["exe"], r["start"], r["set"]) for r in listed) == sorted([
        ("ufo2p", "0x00010010", "matched"), ("ufo2p", "0x00010020", "matched"),
        ("tacp", "0x00010010", "matched"), ("tacp", "0x00010020", "matched"),
        ("ufo2p", "0x00010030", "control"), ("ufo2p", "0x00010040", "control"),
        ("tacp", "0x00010030", "control"), ("tacp", "0x00010040", "control"),
        ("ufo2p", "0x00010010", "name"), ("tacp", "0x00010010", "name")])  # fmt: skip
    assert {r["size"] for r in listed} == {"16"}
    assert {r["stratum"] for r in listed} == {"under 64 B"}
    prompts = sorted(p.name for p in (out / "prompts").iterdir())
    assert len(prompts) == 4 + 4 + 4 + 2 + 3
    assert "S-matched-ufo2p-0x00010010.txt" in prompts and "P-3.txt" in prompts
    assert "named_one" in (out / "prompts" / "S-matched-ufo2p-0x00010010.txt").read_text(
        encoding="utf-8")
    assert "matched 4, control 4, name 2, positive 3" in capsys.readouterr().out


def test_registered_positive_controls_are_three_public_functions_outside_this_project():
    assert len(leakage.POSITIVES) == leakage.POSITIVE_CONTROLS
    for positive in leakage.POSITIVES:
        assert positive.repo != leakage.REPOSITORY
        assert "watcom" not in positive.repo.lower()
        text = f"{positive.repo}:{positive.path}:{positive.name}"
        assert leakage.parse_positive(text) == positive
    assert len({p.name for p in leakage.POSITIVES}) == leakage.POSITIVE_CONTROLS


def test_cli_without_positive_writes_the_registered_controls(tmp_path, monkeypatch):
    repo, _ = _repo(tmp_path)
    out = tmp_path / "probe"
    monkeypatch.setattr(cli, "REPO_ROOT", repo)
    assert cli.main(["leakage", "sample", "--out", str(out)]) == 0
    marker = json.loads((out / "marker.json").read_text(encoding="utf-8"))
    assert [leakage.Positive(**p) for p in marker["positive"]] == list(leakage.POSITIVES)
    first = leakage.POSITIVES[0]
    assert (out / "prompts" / "P-1.txt").read_text(encoding="utf-8") == leakage.prompt_p(first)


def test_cli_refuses_uncommitted_inputs_and_a_wrong_positive_count(tmp_path, monkeypatch):
    repo, _ = _repo(tmp_path)
    monkeypatch.setattr(cli, "REPO_ROOT", repo)
    assert cli.main(["leakage", "sample", "--out", str(tmp_path / "a"),
                     "--positive", "a/b:x.c:f"]) == 2  # fmt: skip
    _write(repo / "progress" / "attempts.jsonl", "\n")
    assert cli.main(["leakage", "sample", "--out", str(tmp_path / "b")]) == 2
    assert not (tmp_path / "b").exists()
