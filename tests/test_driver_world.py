"""driver.load_world's up-front check of the pack inputs (todos hint-file-preflight and
stale-pack-inputs).

attempt.make_pack reads config/hints/<exe>.toml and build/signatures/<exe>.json at every
session's launch and raises on a malformed one; the night caught only PackOverCap there, so one
typo stopped a night partway. load_world reads both once per EXE, so the drive refuses before
any session. A missing or stale signature table or structs.json costs every pack its section
and raises nothing, so the world lists it and the drive refuses (tests/test_drive.py). Every
address, name and file below is made up.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from reverseapoc import attempt, contextpack, driver, signatures, structs
from reverseapoc.functions import KIND_GAME, FunctionRow
from reverseapoc.symbols import SymbolTable

EXE = "ufo2p"
START = 0x00010010
ROW = FunctionRow(START, START + 0x20, f"func_{START:08X}", KIND_GAME, "u_00010000", "made up")


def _data(row: FunctionRow = ROW) -> SimpleNamespace:
    """The EXE as load_world reads it: `row` alone, nops up to a ret."""
    return SimpleNamespace(stem=EXE, rows=(row,), flat=b"\x90" * (row.end - 1) + b"\xc3",
                           fixups=(), units=(), symbols=SymbolTable.build([row]),
                           le=SimpleNamespace(page_size=0x1000),
                           target=SimpleNamespace(name="UFO2P.EXE"))  # fmt: skip


DATA = _data()


def _roots(tmp_path: Path) -> attempt.Roots:
    return attempt.Roots(repo=tmp_path, config=tmp_path / "config")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _tables(tmp_path: Path) -> None:
    """DATA's signature table and structs.json, empty and under its current key."""
    signatures.write(signatures.table_path(tmp_path, EXE), DATA, {})
    shapes = structs.Shapes(EXE, (), rows=1, skipped=0, bases=0, links=0, refused=0)
    structs.write(shapes, frozenset(), exe=DATA, repo=tmp_path)


def _load(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
          data: SimpleNamespace = DATA) -> driver.ExeWorld:  # fmt: skip
    monkeypatch.setattr(attempt, "exe_inputs", lambda exe, **_: data)
    return driver._load_worlds(SimpleNamespace(world=lambda: {EXE: driver.load_world(
        EXE, roots=_roots(tmp_path))}))[EXE]  # fmt: skip


def test_the_world_pack_hands_the_variants_to_make_pack(tmp_path: Path, monkeypatch):
    """Runs 20261125b-abl-lookalike-off-r1 and -carry-off-r1 stopped at once: the driver called
    the world's pack with `variants=` (--pack-variant) but load_world's pack took none
    (TypeError). The world pack passes them to attempt.make_pack, and with none it passes ()."""
    seen = []

    def fake_make_pack(data, row, **kwargs):
        seen.append(kwargs.get("variants"))
        return SimpleNamespace(pack_bytes=1, truncated=())

    monkeypatch.setattr(attempt, "make_pack", fake_make_pack)
    monkeypatch.setattr(driver, "write_pack", lambda built, directory, root: None)
    roots = _roots(tmp_path)
    pick = SimpleNamespace(start=START)
    args = (DATA, {START: ROW}, roots, None, pick, tmp_path / "attempt")
    driver._world_pack(*args, variants=("no-carry",))
    driver._world_pack(*args)
    assert seen == [("no-carry",), ()]


def test_pack_inputs_pass_with_current_tables(tmp_path: Path):
    roots = _roots(tmp_path)
    _tables(tmp_path)
    assert driver.check_pack_inputs(DATA, roots) == ()  # no hint file: nothing to refuse
    _write(contextpack.hints_path(roots.config, EXE), f'0x{START:08X} = "a made-up hint"\n')
    assert driver.check_pack_inputs(DATA, roots) == ()


def _names_both(notes: tuple[str, ...]) -> bool:
    """One note a table, each with its file and the command that writes it."""
    table, shapes = notes
    return (f"build/signatures/{EXE}.json" in table
            and f"`uv run reverseapoc signatures {EXE}`" in table
            and f"build/structs/{EXE}/structs.json" in shapes
            and f"`uv run reverseapoc structs {EXE}`" in shapes)  # fmt: skip


def test_the_world_lists_tables_built_for_another_functions_csv(tmp_path: Path, monkeypatch):
    _tables(tmp_path)
    assert _load(tmp_path, monkeypatch).stale_tables == ()
    shorter = FunctionRow(START, START + 0x10, ROW.name, KIND_GAME, ROW.unit, "made up")
    notes = _load(tmp_path, monkeypatch, _data(shorter)).stale_tables
    assert _names_both(notes), notes
    assert all("is stale" in note for note in notes)


def test_the_world_lists_missing_tables(tmp_path: Path, monkeypatch):
    notes = _load(tmp_path, monkeypatch).stale_tables
    assert _names_both(notes), notes


def test_the_world_lists_a_malformed_structs_json(tmp_path: Path, monkeypatch):
    _tables(tmp_path)
    _write(structs.shapes_path(tmp_path, EXE), "{not json\n")
    (note,) = _load(tmp_path, monkeypatch).stale_tables
    assert "structs.json" in note and f"`uv run reverseapoc structs {EXE}`" in note


def test_a_bad_hint_file_refuses_the_drive_up_front(tmp_path: Path, monkeypatch):
    _write(contextpack.hints_path(tmp_path / "config", EXE), '0x0001001a = "lower-case key"\n')
    with pytest.raises(driver.Refused) as refused:
        _load(tmp_path, monkeypatch)
    assert refused.value.reason == "world"
    assert "ContextPackError" in refused.value.detail
    assert "ufo2p.toml" in refused.value.detail


@pytest.mark.parametrize("text", ["{not json\n", '{"format": 1, "signatures": {}}\n'],
                         ids=["not json", "no key"])  # fmt: skip
def test_a_malformed_signature_table_refuses_the_drive_up_front(tmp_path: Path, monkeypatch,
                                                                text):  # fmt: skip
    _write(signatures.table_path(tmp_path, EXE), text)
    with pytest.raises(driver.Refused) as refused:
        _load(tmp_path, monkeypatch)
    assert refused.value.reason == "world"
    assert "SignatureError" in refused.value.detail
    assert "ufo2p.json" in refused.value.detail
    assert f"`uv run reverseapoc signatures {EXE}`" in refused.value.detail
