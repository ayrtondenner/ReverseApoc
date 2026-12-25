"""check: compile, convert, cut, objdiff per function, relocation check, land and the SHA-1 of every
EXE (SPL-11, D-16). Only the compiler and objdiff-cli are faked; omf2elf, target, relocs and land
run for real on synthetic inputs. Every byte, name and address is made up (tests/relocpair.py)."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from types import SimpleNamespace

import pytest

from conftest import write_manifest
from omfimage import (
    extdef,
    fixupp32,
    grpdef,
    ledata32,
    lnames,
    lpubdef32,
    module,
    pubdef32,
    segdef32,
)
from relocpair import (
    CALL_FIELD,
    CODE_BASE,
    FILLER_BODY,
    FILLER_TAIL,
    FLAT_LNAME,
    GOOD_FILLER_TAIL,
    GOOD_ORIGINAL,
    GOOD_OURS,
    LOAD_FIELD,
    TEXT_INDEX,
    absolute,
    call,
    filler_pair,
    game_row,
    le_off32,
    original,
    our_module,
    to_segment,
)
from relocpair import table as symbol_table
from reverseapoc import check
from reverseapoc.asm import data_ranges
from reverseapoc.cflags import Rule
from reverseapoc.cli import main as cli_main
from reverseapoc.compiler import provenance, provenance_path, source_rule
from reverseapoc.functions import (
    FunctionRow,
    SymbolRow,
    UnitRow,
    game_name,
    write_functions_csv,
    write_symbols_csv,
    write_units_csv,
)
from reverseapoc.land import build_patch
from reverseapoc.le import LE
from reverseapoc.symbols import SymbolTable
from reverseapoc.target import RawField, TargetResult, build_target
from reverseapoc.watcom import DEFAULT_WATCOM_MANIFEST

EXE = "SYN.EXE"
STEM = "syn"
UNIT = "u_00010000"
FAR_UNIT = "u_00010020"
ROW = FunctionRow(CODE_BASE, CODE_BASE + len(GOOD_ORIGINAL), "func_00010000", "game", UNIT, "call")
OTHER = FunctionRow(0x10010, 0x10018, "func_00010010", "game", UNIT, "call")
FAR = FunctionRow(0x10020, 0x10028, "func_00010020", "game", FAR_UNIT, "call")
UNITS = [UnitRow(UNIT, 0x10000, 0x10018, "first"), UnitRow(FAR_UNIT, 0x10020, 0x10028, "hand")]
SOURCE = "/* synthetic */\nint func_00010000(void) { return 0; }\nINCLUDE_ASM(func_00010010);\n"
RULE = Rule("*", "wcc386", "10.6", ("-4r", "-s", "-fpi"), 1)
SYMBOL = "func_00010000_"


def omf_object(
    code: bytes = GOOD_OURS,
    callee: str = "func_00010010_",
    *,
    public: str = SYMBOL,
    extra: tuple[tuple[str, int], ...] = (),
) -> bytes:
    """Our compiled unit: `_TEXT` holding `code` with `public` (func_00010000_) at 0, a
    self-relative call to `callee` at 1, an absolute load of _D_00020004 at 6, and `extra`
    publics (name, offset) besides."""
    return module(
        "u_00010000",
        lnames("", "_TEXT", "CODE", FLAT_LNAME),
        segdef32(2, 3, len(code)),
        grpdef(4),  # FLAT, the frame of the relocpair fixups
        pubdef32(1, [(public, 0), *extra]),
        extdef(callee, "_D_00020004"),
        ledata32(1, 0, code),
        fixupp32(call(1, 1), absolute(6, 2)),
    )


class FakeCompiler:
    """Stands in for compile_source: writes `data` to the object path and records each call."""

    def __init__(self, data: bytes | None = None, *, ok: bool = True) -> None:
        self.data = omf_object() if data is None else data
        self.ok = ok
        self.calls: list[tuple[Path, Path, dict]] = []

    def __call__(self, src, obj, **kwargs):
        self.calls.append((Path(src), Path(obj), kwargs))
        obj = Path(obj)
        if self.ok:
            obj.parent.mkdir(parents=True, exist_ok=True)
            obj.write_bytes(self.data)
        return SimpleNamespace(
            ok=self.ok, rule=RULE, output="", returncode=0 if self.ok else 1,
            format=lambda: f"{'OK' if self.ok else 'FAILED'}  {src}",
        )  # fmt: skip


def objdiff_json(percent: float | None = 100.0, symbol: str = SYMBOL) -> str:
    entry = {"name": symbol, "size": "11"}
    if percent is not None:
        entry["match_percent"] = percent
    return json.dumps({"left": {"symbols": [entry]}, "right": {"symbols": []}})


class FakeObjdiff:
    def __init__(self, percent: float | None = 100.0) -> None:
        self.percent = percent
        self.argvs: list[list[str]] = []

    def __call__(self, argv):
        self.argvs.append(list(argv))
        return objdiff_json(self.percent, argv[-1])


@dataclass
class Env:
    root: Path
    data: bytes

    @property
    def orig(self) -> Path:
        return self.root / "orig"

    @property
    def manifest(self) -> Path:
        return self.root / "targets.toml"

    @property
    def config(self) -> Path:
        return self.root / "config"

    @property
    def src(self) -> Path:
        return self.root / "src"

    @property
    def build(self) -> Path:
        return self.root / "build"

    def kwargs(self) -> dict:
        return {"orig_dir": self.orig, "manifest": self.manifest, "config_root": self.config,
                "src_root": self.src, "build_dir": self.build}  # fmt: skip

    def argv(self) -> list[str]:
        paths = {"--orig": self.orig, "--manifest": self.manifest, "--config": self.config,
                 "--src": self.src, "--build": self.build}  # fmt: skip
        return [part for option, path in paths.items() for part in (option, str(path))]


def make_env(
    tmp_path: Path, *, exes: tuple[str, ...] = (EXE,), with_units: tuple[str, ...] = (EXE,)
) -> Env:
    """A synthetic EXE per name (all the same image), a manifest, and config/src for the names in
    `with_units`."""
    data = original({CODE_BASE: GOOD_ORIGINAL}, page1=le_off32(LOAD_FIELD, 0x4)).data
    env = Env(tmp_path, data)
    env.orig.mkdir()
    for name in exes:
        (env.orig / name).write_bytes(data)
    write_manifest(env.manifest, {name: data for name in exes})
    for name in with_units:
        stem = Path(name).stem.lower()
        (env.config / stem).mkdir(parents=True)
        write_functions_csv(env.config / stem / "functions.csv", [ROW, OTHER, FAR], name)
        write_units_csv(env.config / stem / "units.csv", UNITS, name)
        (env.src / stem).mkdir(parents=True)
        (env.src / stem / f"{UNIT}.c").write_text(SOURCE, encoding="utf-8")
    return env


@pytest.fixture
def env(tmp_path, monkeypatch):
    """The synthetic tree, standing in for the committed src/ and config/ (DI-06 part b): check
    compiles into ninja's build/<exe>/obj only for the default roots. The patch raises if the
    constants are renamed, so a dead attribute cannot hide the change."""
    env = make_env(tmp_path)
    monkeypatch.setattr(check, "DEFAULT_SRC", env.src)
    monkeypatch.setattr(check, "DEFAULT_CONFIG", env.config)
    # The env root stands in for the repository too (07-03 fix round 1): every tree that is not a
    # D-24 view compiles from REPO_ROOT. configure.py is loaded first, from the real checkout.
    check._configure()
    monkeypatch.setattr(check, "REPO_ROOT", env.root)
    return env


def run_check(env: Env, compiler=None, objdiff=None, **kwargs):
    return check.check_unit(
        STEM, UNIT, **env.kwargs(), compile_fn=compiler or FakeCompiler(),
        objdiff_runner=objdiff or FakeObjdiff(), **kwargs,
    )  # fmt: skip


def patch_tools(monkeypatch, compiler=None, objdiff=None):
    monkeypatch.setattr(check, "compile_source", compiler or FakeCompiler())
    runner = objdiff or FakeObjdiff()
    monkeypatch.setattr(check, "default_objdiff_runner", lambda *args: runner)
    return runner


# ---- Task 1: the tracer -------------------------------------------------------------------------


def test_check_passes_a_matching_unit(env, monkeypatch, capsys):
    objdiff = FakeObjdiff()
    result = run_check(env, objdiff=objdiff)

    assert result.ok, result.format()
    assert result.exit_code == check.EXIT_OK
    (fn,) = result.functions
    assert (fn.name, fn.va, fn.size, fn.objdiff_percent) == ("func_00010000", CODE_BASE, 11, 100.0)
    assert fn.reloc.ok and fn.bytes_ok and fn.differing == 0 and fn.first_va is None
    target = env.build / STEM / "target" / f"{UNIT}.o"
    base = env.build / STEM / "base" / f"{UNIT}.o"
    assert objdiff.argvs == [["objdiff-cli", "diff", "-1", str(target), "-2", str(base),
                              "-o", "-", SYMBOL]]  # fmt: skip
    assert target.is_file() and base.is_file()
    assert (env.build / STEM / "obj" / f"{UNIT}.obj").is_file()

    patch_tools(monkeypatch)
    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv(), "--json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert set(doc) >= {"exe", "unit", "compiler", "flags", "functions", "splice", "ok"}
    assert (doc["exe"], doc["unit"], doc["compiler"]) == (STEM, UNIT, "wcc386@10.6")
    assert doc["flags"] == ["-4r", "-s", "-fpi"]
    (fn_doc,) = doc["functions"]
    assert set(fn_doc) >= {"name", "va", "size", "objdiff_percent", "reloc", "bytes"}
    assert fn_doc["objdiff_percent"] == 100.0
    assert fn_doc["reloc"] == {"ok": True, "problems": []}
    assert fn_doc["bytes"] == {"ok": True, "differing": 0, "first_va": None, "filler": 0,
                               "regions": [0]}  # fmt: skip
    (splice,) = doc["splice"]
    assert set(splice) >= {"exe", "sha1", "expected", "ok", "landed"}
    assert splice["exe"] == EXE and splice["ok"] is True and splice["landed"] == 1
    assert splice["sha1"] == splice["expected"]
    assert doc["ok"] is True


# ---- Task 2: exit codes, objdiff edge cases, the target and land verbs ---------------------------


def test_reloc_failure_beats_objdiff(env, monkeypatch, capsys):
    """objdiff says 100.0, but the call lands on func_00010020: the relocation check decides."""
    wrong = FakeCompiler(omf_object(callee="func_00010020_"))
    result = run_check(env, compiler=wrong, objdiff=FakeObjdiff(100.0))

    (fn,) = result.functions
    assert fn.objdiff_percent == 100.0
    assert not fn.reloc.ok and fn.reloc.problems
    assert fn.bytes_ok  # only the call target is wrong: the function verdict must still fail
    assert not fn.ok and fn.format()[0].startswith("MISMATCH")
    assert not result.ok and result.exit_code == check.EXIT_MISMATCH
    (splice,) = result.splices
    assert not splice.ok and [r.name for r in splice.refused] == ["func_00010000"]

    patch_tools(monkeypatch, compiler=wrong)
    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv(), "--json"]) == 1
    doc = json.loads(capsys.readouterr().out)
    assert doc["functions"][0]["reloc"]["ok"] is False
    assert doc["ok"] is False


def test_absent_percent_is_zero(env):
    result = run_check(env, objdiff=FakeObjdiff(None))
    (fn,) = result.functions
    assert fn.objdiff_percent == 0.0
    assert fn.reloc.ok
    assert result.exit_code == check.EXIT_MISMATCH


@pytest.mark.parametrize("value", [True, "100.0", 150.0, float("nan"), -1.0])
def test_absent_percent_or_nonsense_is_zero_not_a_match(value):
    doc = {"left": {"symbols": [{"name": SYMBOL, "match_percent": value}]}}
    assert check.match_percent(doc, SYMBOL) == 0.0
    assert check.match_percent({"left": {"symbols": []}}, SYMBOL) == 0.0
    assert check.match_percent([], SYMBOL) == 0.0


def test_objdiff_missing(env, monkeypatch, capsys):
    compiler = FakeCompiler()
    monkeypatch.setattr(check, "compile_source", compiler)
    monkeypatch.setattr(check.shutil, "which", lambda name: None)

    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv()]) == check.EXIT_TOOL
    err = capsys.readouterr().err
    assert f"docker compose run --rm build uv run reverseapoc check {STEM}/{UNIT}" in err
    assert compiler.calls == []  # it fails before compiling anything


@pytest.mark.parametrize(
    ("target", "message"),
    [(f"{STEM}/u_99999999", "no unit 'u_99999999'"), ("nope/u_00010000", "no target named"),
     (f"{STEM}/Bad-Unit", "must match"), (STEM, "expected EXE/UNIT")],
)  # fmt: skip
def test_unknown_unit(env, monkeypatch, capsys, target, message):
    patch_tools(monkeypatch)
    assert cli_main(["check", target, *env.argv()]) == check.EXIT_TOOL
    assert message in capsys.readouterr().err


def test_compile_failure(env, monkeypatch, capsys):
    patch_tools(monkeypatch, compiler=FakeCompiler(ok=False))
    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv()]) == check.EXIT_TOOL
    assert "compile failed" in capsys.readouterr().err


def test_missing_source_is_a_tool_error(env, monkeypatch, capsys):
    (env.src / STEM / f"{UNIT}.c").unlink()
    patch_tools(monkeypatch)
    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv()]) == check.EXIT_TOOL
    assert "--write-src" in capsys.readouterr().err


def expected_target(env: Env) -> bytes:
    le = LE(env.data)
    table = SymbolTable.build([ROW, OTHER, FAR], data_ranges=data_ranges(le))
    return build_target(le, [ROW, OTHER], table).data


@pytest.mark.parametrize("exe", [EXE, STEM])
def test_target_verb(env, capsys, exe):
    out = env.build / STEM / "target" / f"{UNIT}.o"
    argv = ["target", exe, UNIT, "--orig", str(env.orig), "--manifest", str(env.manifest),
            "--config", str(env.config), "-o", str(out)]  # fmt: skip
    assert cli_main(argv) == 0
    assert out.read_bytes() == expected_target(env)
    assert out.name in capsys.readouterr().out


def test_target_verb_unknown_unit(env, capsys):
    out = env.build / "x.o"
    argv = ["target", STEM, "u_99999999", "--orig", str(env.orig), "--manifest",
            str(env.manifest), "--config", str(env.config), "-o", str(out)]  # fmt: skip
    assert cli_main(argv) == 1
    assert "no unit 'u_99999999'" in capsys.readouterr().err


def land_argv(env: Env, *extra: str) -> list[str]:
    return ["land", *env.argv(), *extra]


def test_land_verb_without_units(tmp_path, capsys):
    """Orchestrator ruling F4: an EXE without units.csv is not landed and not listed."""
    env = make_env(tmp_path, with_units=())
    assert cli_main(land_argv(env, "--json")) == 0
    assert json.loads(capsys.readouterr().out) == []
    assert not (env.build / "land").exists()


def unit_source(env: Env) -> Path:
    return env.src / STEM / f"{UNIT}.c"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _text_sha256(data: bytes) -> str:
    return _sha256(data.replace(b"\r\n", b"\n"))


def headers_sha256(include: Path) -> str:
    """include_sha256, computed here from its definition: per top-level include/*.h (the
    headers build.ninja's cc edge declares), sorted by name, `<name>\\0<SHA-256 of the content,
    CRLF as LF>\\n`, hashed."""
    files = sorted((p.name, p) for p in include.glob("*.h") if p.is_file())
    lines = "".join(f"{rel}\0{_text_sha256(path.read_bytes())}\n" for rel, path in files)
    return _sha256(lines.encode("utf-8"))


def put_stamp(env: Env, *, cflags: Path | None = None, manifest: Path | None = None) -> Path:
    """The provenance stamp `reverseapoc cc` writes for the unit's object (format 2), computed
    here from today's files: the unit file, `cflags` (default config/cflags.txt), `manifest`
    (default config/watcom.toml), the env's include/ and the object on disk. The env tree's
    root is the compile root, as REPO_ROOT is for src/."""
    obj, src = ninja_object(env), unit_source(env)
    rule = source_rule(src, cflags=cflags, root=env.root, manifest=manifest)
    doc = {
        "compiler": rule.spec,
        "flags": list(rule.flags),
        "source_sha256": _text_sha256(src.read_bytes()),
        "cflags_sha256": _sha256(Path(cflags or check.DEFAULT_CFLAGS).read_bytes()),
        "watcom_sha256": _sha256(Path(manifest or DEFAULT_WATCOM_MANIFEST).read_bytes()),
        "include_sha256": headers_sha256(env.root / "include"),
        "object_sha256": _sha256(obj.read_bytes()),
        "version": 2,
    }
    stamp = provenance_path(obj)
    stamp.write_text(json.dumps(doc), encoding="utf-8")
    return stamp


def put_object(env: Env, data: bytes, *, stamp: bool = True) -> None:
    """The object ninja's cc edge built, with its fresh provenance stamp unless `stamp` is
    False."""
    obj = env.build / STEM / "obj" / f"{UNIT}.obj"
    obj.parent.mkdir(parents=True, exist_ok=True)
    obj.write_bytes(data)
    if stamp:
        put_stamp(env)


def test_land_verb_with_a_matched_unit(env, capsys):
    put_object(env, omf_object())
    assert cli_main(land_argv(env)) == 0
    out = capsys.readouterr().out
    assert re.search(rf"^OK {EXE} sha1 [0-9a-f]{{40}} landed 1$", out, re.M), out
    assert (env.build / "land" / EXE).read_bytes() == env.data


def test_land_verb_refuses_a_failing_function(env, capsys):
    put_object(env, omf_object(callee="func_00010020_"))
    assert cli_main(land_argv(env, "--out", str(env.root / "landed"))) == 1
    out = capsys.readouterr().out
    assert f"MISMATCH {EXE}" in out and "REFUSED func_00010000" in out
    assert (env.root / "landed" / EXE).is_file()


def test_land_verb_missing_object_says_run_ninja(env, capsys):
    assert cli_main(land_argv(env)) == 1
    assert "run ninja first" in capsys.readouterr().err


def test_land_all_lists_only_exes_with_units(tmp_path, monkeypatch, capsys):
    """Orchestrator ruling F4: three manifest targets, units.csv for two: exactly two splices."""
    names = ("ONE.EXE", "TWO.EXE", "SMK.EXE")
    env = make_env(tmp_path, exes=names, with_units=names[:2])
    patch_tools(monkeypatch)
    assert cli_main(["check", f"one/{UNIT}", *env.argv(), "--json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert [s["exe"] for s in doc["splice"]] == ["ONE.EXE", "TWO.EXE"]
    assert all(s["ok"] and s["landed"] == 1 for s in doc["splice"])


# ---- Task 3: the logged D-17 sweep -------------------------------------------------------------


def test_sweep_matrix():
    assert check.SWEEP_VERSIONS == ("10.6", "10.5", "11.0")
    assert check.SWEEP_CPU == ("-4r", "-5r")
    assert check.SWEEP_OPT == ((), ("-ox",), ("-os",), ("-ot",), ("-oneatx",))
    cells = check.sweep_cells(chk=False)
    assert len(cells) == 30 and len(set(cells)) == 30
    assert all("-s" in flags and "-fpi" in flags for _, flags in cells)
    assert cells[0] == ("10.6", ("-4r", "-s", "-fpi"))
    chk = check.sweep_cells(chk=True)
    assert len(chk) == 60 and len(set(chk)) == 60
    assert sum("-s" in flags for _, flags in chk) == 30
    assert all("-fpi" in flags for _, flags in chk)
    assert {version for version, _ in chk} == set(check.SWEEP_VERSIONS)


class FlagCompiler(FakeCompiler):
    """Writes the matching object only when the cell's temporary cflags rule holds `-ox`."""

    def __call__(self, src, obj, **kwargs):
        good = "-ox" in Path(kwargs["cflags"]).read_text(encoding="utf-8").split()
        self.data = omf_object() if good else omf_object(callee="func_00010020_")
        return super().__call__(src, obj, **kwargs)


def watcom_tree(env: Env, versions=None) -> Path:
    root = env.root / "watcom"
    for version in check.SWEEP_VERSIONS if versions is None else versions:
        (root / version).mkdir(parents=True)
    return root


def run_sweep(env: Env, compiler, *, versions=None):
    return check.sweep(
        STEM, UNIT, "func_00010000", **env.kwargs(), watcom_dir=watcom_tree(env, versions),
        compile_fn=compiler, objdiff_runner=FakeObjdiff(100.0),
    )  # fmt: skip


def cell_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("cell ")]


def test_sweep_logs_one_line_per_cell(env, monkeypatch):
    def no_land(*args, **kwargs):
        raise AssertionError("the sweep landed something")

    monkeypatch.setattr(check, "land", no_land)
    monkeypatch.setattr(check, "land_all", no_land)
    report = run_sweep(env, FlagCompiler())

    log = env.build / "logs" / f"sweep-{STEM}-{UNIT}-func_00010000.log"
    assert report.log_path == log
    text = log.read_text(encoding="utf-8")
    lines = cell_lines(text)
    assert len(lines) == 30
    assert lines[0].split()[:3] == ["cell", "01", "wcc386@10.6"]
    assert "-4r -s -fpi" in lines[0] and "reloc FAILED" in lines[0]
    ox = [line for line in lines if " -ox " in line]
    assert len(ox) == 6 and all("objdiff 100%" in line and "reloc ok" in line and
                                "differing 0" in line for line in ox)  # fmt: skip
    (best,) = [line for line in text.splitlines() if line.startswith("best:")]
    assert [n for n in re.findall(r"cell (\d+)", best)] == [line.split()[1] for line in ox]
    assert [cell.number for cell in report.best] == [int(line.split()[1]) for line in ox]
    assert report.lines == text.splitlines()


def test_sweep_log_carries_no_bytes(env):
    run_sweep(env, FlagCompiler())
    text = (env.build / "logs" / f"sweep-{STEM}-{UNIT}-func_00010000.log").read_text("utf-8")
    for line in cell_lines(text):
        words = line.split()
        assert words[0] == "cell" and words[2].startswith("wcc386@")
        assert not re.search(r"\b[0-9a-f]{8,}\b", line)  # no hex dumps, no SHA-1s


SWEEP_FLAGS = ("-4r", "-s", "-fpi")


def test_sweep_cell_line_shows_first_va_and_size():
    cell = check.SweepCell(1, "10.6", SWEEP_FLAGS, "", 87.5, True, 3, 0x0001000A, 11)
    assert cell.line().endswith("differing 3  first_va 0x0001000A  size 11")
    exact = check.SweepCell(1, "10.6", SWEEP_FLAGS, "", 100.0, True, 0, None, 11)
    assert exact.line().endswith("differing 0  first_va none  size 11")
    for status in (check.NOT_INSTALLED, check.COMPILE_FAILED, check.NOT_DEFINED):
        line = check.SweepCell(1, "10.6", SWEEP_FLAGS, status).line()
        assert line == f"cell 01  wcc386@10.6  -4r -s -fpi  {status}"


def test_sweep_cell_json_carries_first_va_and_size():
    cell = check.SweepCell(1, "10.6", SWEEP_FLAGS, "", 87.5, True, 3, 0x0001000A, 11).to_json()
    assert (cell["first_va"], cell["size"]) == ("0x0001000A", 11)
    assert list(cell)[:7] == ["cell", "compiler", "flags", "status", "objdiff_percent",
                              "reloc_ok", "differing"]  # fmt: skip
    assert cell["differing"] == 3 and cell["reloc_ok"] is True
    exact = check.SweepCell(1, "10.6", SWEEP_FLAGS, "", 100.0, True, 0, None, 11).to_json()
    assert (exact["first_va"], exact["size"]) == (None, 11)
    failed = check.SweepCell(1, "10.6", SWEEP_FLAGS, check.COMPILE_FAILED).to_json()
    assert (failed["first_va"], failed["size"]) == (None, None)


def test_sweep_cell_first_va_defaults_for_seven_arguments():
    cell = check.SweepCell(1, "10.6", SWEEP_FLAGS, "", 87.5, True, 3)
    assert (cell.first_va, cell.size) == (None, None)


class DifferingCompiler(FakeCompiler):
    """Writes the matching object under `-ox`, else the object whose final ret is `inc eax`."""

    def __call__(self, src, obj, **kwargs):
        good = "-ox" in Path(kwargs["cflags"]).read_text(encoding="utf-8").split()
        self.data = omf_object() if good else omf_object(code=DIFFERING_OURS)
        return super().__call__(src, obj, **kwargs)


def test_sweep_cells_report_first_va_and_size(env):
    report = run_sweep(env, DifferingCompiler())
    cells = report.to_json()["cells"]
    assert len(cells) == 30 and all(cell["size"] == 11 for cell in cells)
    ox = [cell for cell in cells if "-ox" in cell["flags"]]
    assert len(ox) == 6 and all(cell["first_va"] is None for cell in ox)
    others = [cell for cell in cells if "-ox" not in cell["flags"]]
    assert all(cell["first_va"] == "0x0001000A" for cell in others)
    text = report.log_path.read_text(encoding="utf-8")
    lines = cell_lines(text)
    assert all(line.endswith("  size 11") for line in lines)
    assert sum(line.endswith("first_va 0x0001000A  size 11") for line in lines) == 24
    assert sum(line.endswith("first_va none  size 11") for line in lines) == 6
    for line in lines:
        assert not re.search(r"\b[0-9a-f]{8,}\b", line)


def test_sweep_leaves_cflags_alone(env):
    cflags = env.config / "cflags.txt"
    original_text = Path(check.DEFAULT_CFLAGS).read_bytes()
    cflags.write_bytes(original_text)
    compiler = FlagCompiler()
    run_sweep(env, compiler)

    assert cflags.read_bytes() == original_text
    assert Path(check.DEFAULT_CFLAGS).read_bytes() == original_text
    sweep_dir = env.build / "sweep" / STEM / UNIT
    assert len(compiler.calls) == 30
    for _, obj, kwargs in compiler.calls:
        assert Path(kwargs["cflags"]).is_relative_to(sweep_dir)
        assert obj.is_relative_to(sweep_dir)
    rule = Path(compiler.calls[1][2]["cflags"]).read_text(encoding="utf-8")
    assert rule.split() == ["*", "wcc386@10.6", "-4r", "-ox", "-s", "-fpi"]


def test_sweep_not_installed(env):
    compiler = FlagCompiler()
    report = run_sweep(env, compiler, versions=("10.6",))
    lines = cell_lines("\n".join(report.lines))
    assert len(lines) == 30
    missing = [line for line in lines if line.endswith("not installed")]
    assert len(missing) == 20
    assert all("wcc386@10.6" not in line for line in missing)
    assert len(compiler.calls) == 10


def test_sweep_doubles_the_matrix_for_a_chk_caller(tmp_path):
    """The function calls the runtime public __CHK: the sweep toggles -s (60 cells)."""
    env = make_env(tmp_path)
    chk = FunctionRow(OTHER.start, OTHER.end, "__CHK", "runtime", UNIT, "runtime")
    write_functions_csv(env.config / STEM / "functions.csv", [ROW, chk, FAR], EXE)
    report = run_sweep(env, FakeCompiler(omf_object(callee="__CHK")))
    assert report.chk
    assert len(cell_lines("\n".join(report.lines))) == 60


def test_sweep_cli(env, monkeypatch, capsys):
    patch_tools(monkeypatch, compiler=FlagCompiler())
    watcom = watcom_tree(env)
    argv = ["check", f"{STEM}/{UNIT}", *env.argv(), "--watcom-dir", str(watcom),
            "--sweep", "func_00010000"]  # fmt: skip
    assert cli_main(argv) == 0
    out = capsys.readouterr().out
    assert len(cell_lines(out)) == 30 and "best:" in out
    assert not (env.build / "land").exists()


def test_sweep_unknown_function(env, monkeypatch, capsys):
    patch_tools(monkeypatch)
    argv = ["check", f"{STEM}/{UNIT}", *env.argv(), "--sweep", "func_00010020"]
    assert cli_main(argv) == check.EXIT_TOOL
    assert "func_00010020" in capsys.readouterr().err


# ---- review round 1: every game/thunk row of the unit is exported or marked, never skipped ----


def check_json(env: Env, monkeypatch, capsys, compiler) -> tuple[int, dict]:
    patch_tools(monkeypatch, compiler=compiler)
    code = cli_main(["check", f"{STEM}/{UNIT}", *env.argv(), "--json"])
    return code, json.loads(capsys.readouterr().out)


def problems_by_name(doc: dict) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for problem in doc["problems"]:
        found.setdefault(problem["name"], []).append(problem["reason"])
    return found


def test_defined_but_misnamed_is_a_mismatch(env, monkeypatch, capsys):
    """The C defines func_00010000, but the object exports it under another name (cdecl): the
    row was never checked, so the unit must not pass on the original bytes."""
    misnamed = FakeCompiler(omf_object(public="func_00010000"))
    code, doc = check_json(env, monkeypatch, capsys, misnamed)
    assert code == check.EXIT_MISMATCH
    assert doc["ok"] is False
    row = "defined in C but not exported as func_00010000_"
    stray = "public func_00010000 is not a function of the unit"
    assert {"name": "func_00010000", "va": "0x00010000", "reason": row} in doc["problems"]
    # the stray public itself is named too, without an address (it is no row)
    assert {"name": "func_00010000", "va": None, "reason": stray} in doc["problems"]
    assert doc["functions"] == []


def test_neither_exported_nor_marked_is_a_mismatch(env, monkeypatch, capsys):
    (env.src / STEM / f"{UNIT}.c").write_text(
        "int func_00010000(void) { return 0; }\n", encoding="utf-8"
    )
    code, doc = check_json(env, monkeypatch, capsys, FakeCompiler())
    assert code == check.EXIT_MISMATCH
    assert problems_by_name(doc)["func_00010010"] == [
        "neither exported nor marked INCLUDE_ASM (expected public func_00010010_)"
    ]
    assert doc["functions"][0]["objdiff_percent"] == 100.0  # the exported one is still checked


def test_marked_stub_is_reported_not_landed(env, monkeypatch, capsys):
    code, doc = check_json(env, monkeypatch, capsys, FakeCompiler())
    assert code == check.EXIT_OK and doc["ok"] is True
    assert doc["stubs"] == [{"name": "func_00010010", "va": "0x00010010",
                             "status": "stub, not checked"}]  # fmt: skip
    assert doc["problems"] == []
    assert [s["landed"] for s in doc["splice"]] == [1]  # only func_00010000 landed


def test_exported_and_marked_is_a_mismatch(env, monkeypatch, capsys):
    (env.src / STEM / f"{UNIT}.c").write_text(SOURCE + "INCLUDE_ASM(func_00010000);\n",
                                              encoding="utf-8")  # fmt: skip
    code, doc = check_json(env, monkeypatch, capsys, FakeCompiler())
    assert code == check.EXIT_MISMATCH
    assert "func_00010000" in problems_by_name(doc)


def test_extra_public_not_in_the_unit_is_a_mismatch(env, monkeypatch, capsys):
    helper = omf_object(GOOD_OURS + b"\xc3", extra=(("helper_", len(GOOD_OURS)),))
    code, doc = check_json(env, monkeypatch, capsys, FakeCompiler(helper))
    assert code == check.EXIT_MISMATCH
    assert problems_by_name(doc)["helper_"] == ["public helper_ is not a function of the unit"]
    assert doc["functions"][0]["reloc"]["ok"] is True  # func_00010000 itself still matches


def test_land_refuses_a_misnamed_function(env, capsys):
    put_object(env, omf_object(public="func_00010000"))
    assert cli_main(land_argv(env)) == 1
    out = capsys.readouterr().out
    assert f"MISMATCH {EXE}" in out
    reason = "defined in C but not exported as func_00010000_"
    assert f"REFUSED func_00010000 at 0x00010000: {reason}" in out


def test_land_refuses_an_extra_public(env, capsys):
    put_object(env, omf_object(GOOD_OURS + b"\xc3", extra=(("helper_", len(GOOD_OURS)),)))
    assert cli_main(land_argv(env)) == 1
    out = capsys.readouterr().out
    assert "REFUSED helper_: public helper_ is not a function of the unit" in out


def test_a_problem_alone_fails_the_result(env):
    """The result-level gate does not lean on the splice: a problem with every function and
    every splice ok is still a mismatch."""
    result = run_check(env)
    assert result.ok
    problem = check.Unaccounted("func_00010010", OTHER.start, "neither exported nor marked")
    broken = check.CheckResult(result.exe, result.unit, result.compiler, result.flags,
                               result.functions, result.splices, problems=(problem,))  # fmt: skip
    assert all(s.ok for s in broken.splices) and all(fn.ok for fn in broken.functions)
    assert not broken.ok and broken.exit_code == check.EXIT_MISMATCH


# ---- code review IN-01: a static function's mismatch says why ---------------------------------

STATIC_REASON = ("public helper_ is a static (LPUBDEF) function, which check cannot pair with a "
                 "row: give it its row's func_ name or keep the row INCLUDE_ASM")  # fmt: skip


def static_helper_object() -> bytes:
    """omf_object with a `static` helper after func_00010000, as wcc386 emits it: LPUBDEF."""
    code = GOOD_OURS + b"\xc3"
    return module(
        "u_00010000", lnames("", "_TEXT", "CODE", FLAT_LNAME), segdef32(2, 3, len(code)),
        grpdef(4), pubdef32(1, [(SYMBOL, 0)]), lpubdef32(1, [("helper_", len(GOOD_OURS))]),
        extdef("func_00010010_", "_D_00020004"), ledata32(1, 0, code),
        fixupp32(call(1, 1), absolute(6, 2)),
    )  # fmt: skip


def test_static_function_mismatch_names_the_reason(env, monkeypatch, capsys):
    code, doc = check_json(env, monkeypatch, capsys, FakeCompiler(static_helper_object()))
    assert code == check.EXIT_MISMATCH
    assert problems_by_name(doc)["helper_"] == [STATIC_REASON]


def test_land_refuses_a_static_function_naming_the_reason(env, capsys):
    put_object(env, static_helper_object())
    assert cli_main(land_argv(env)) == 1
    assert f"REFUSED helper_: {STATIC_REASON}" in capsys.readouterr().out


def test_static_data_mismatch_names_the_reason():
    data = module(
        "u_00010000", lnames("", "_TEXT", "CODE", "_DATA", "DATA"),
        segdef32(2, 3, len(GOOD_OURS)), segdef32(4, 5, 4),
        pubdef32(1, [(SYMBOL, 0)]), lpubdef32(2, [("counter", 0)]),
        ledata32(1, 0, GOOD_OURS), ledata32(2, 0, b"\0\0\0\0"),
    )  # fmt: skip
    table = SymbolTable.build([ROW, OTHER, FAR])
    account = check.account_unit(check.read_object(data), [ROW, OTHER], table, SOURCE)
    (stray,) = [p for p in account.problems if p.name == "counter"]
    assert stray.reason == ("public counter is static (LPUBDEF) data, which check cannot pair "
                            "with a row: make it non-static")  # fmt: skip


# ---- code review IN-03: the D-12 source checks run for a unit of runtime rows only too ---------

RT_MAIN = FunctionRow(ROW.start, ROW.end, "main_", "runtime", UNIT, "runtime")
RT_CHK = FunctionRow(OTHER.start, OTHER.end, "__CHK", "runtime", UNIT, "runtime")
RUNTIME_SOURCES = {
    "clean": ("int main(void) { return 0; }\n", None),
    "ifdef": ("#ifdef X\nint main(void) { return 0; }\n#endif\n", "line 1: #ifdef"),
    "foreign-marker": ("INCLUDE_ASM(func_00010020);\nint main(void) { return 0; }\n",
                       "func_00010020 is marked INCLUDE_ASM but is not a function of the unit"),
}  # fmt: skip


def runtime_unit(env: Env, source: str) -> FakeCompiler:
    """UNIT holds only runtime rows (main_, __CHK): no game or thunk row is required."""
    write_functions_csv(env.config / STEM / "functions.csv", [RT_MAIN, RT_CHK, FAR], EXE)
    (env.src / STEM / f"{UNIT}.c").write_text(source, encoding="utf-8")
    return FakeCompiler(omf_object(public="main_", callee="__CHK"))


@pytest.mark.parametrize("case", sorted(RUNTIME_SOURCES))
def test_runtime_only_unit_gets_the_source_checks(env, monkeypatch, capsys, case):
    source, problem = RUNTIME_SOURCES[case]
    compiler = runtime_unit(env, source)
    code, doc = check_json(env, monkeypatch, capsys, compiler)
    if problem is None:  # the control: the same unit with a clean file passes
        assert code == check.EXIT_OK and doc["problems"] == [], doc["problems"]
        return
    assert code == check.EXIT_MISMATCH
    reasons = problems_by_name(doc)[check.SOURCE_PROBLEM]
    assert any(problem in reason for reason in reasons), reasons

    put_object(env, compiler.data)
    assert cli_main(land_argv(env)) == 1  # the land step refuses the unit file too
    assert problem in capsys.readouterr().out


def test_source_checks_skip_a_file_that_is_no_unit_file():
    """check_source on a file that is no units.csv unit (the 05-18 runtime pair, Watcom's own
    CMAIN386.C) keeps the exemption: configure never reads that file either."""
    module = check.read_object(omf_object(public="main_", callee="__CHK"))
    table = SymbolTable.build([RT_MAIN, RT_CHK, FAR])
    text = RUNTIME_SOURCES["ifdef"][0]
    assert check.account_unit(module, [RT_MAIN, RT_CHK], table, text).problems
    assert not check.account_unit(module, [RT_MAIN, RT_CHK], table, text,
                                  unit_file=False).problems  # fmt: skip


# ---- code review WR-01: check never writes ninja's objects with options ninja does not use ------


class OptionCompiler(FakeCompiler):
    """The object a non-default option set compiles differs from the committed flags' one."""

    def __call__(self, src, obj, **kwargs):
        default = kwargs["cflags"] is None or Path(kwargs["cflags"]) == check.DEFAULT_CFLAGS
        self.data = omf_object() if default else omf_object(callee="func_00010020_")
        return super().__call__(src, obj, **kwargs)


def ninja_object(env: Env) -> Path:
    return env.build / STEM / "obj" / f"{UNIT}.obj"


def test_check_with_custom_cflags_leaves_ninja_objects_alone(env, monkeypatch, capsys):
    """WR-01: ninja built build/<exe>/obj/<unit>.obj with config/cflags.txt; `check --cflags`
    compiles elsewhere, so the object ninja's land step (`ninja verify`) reads is still the one
    the committed flags produced, with its mtime, and lands with the manifest SHA-1."""
    put_object(env, omf_object())
    obj = ninja_object(env)
    before = (obj.read_bytes(), obj.stat().st_mtime_ns)
    custom = env.root / "experiment.txt"
    custom.write_text("*  wcc386@10.6  -4r -fpi\n", encoding="utf-8")
    compiler = OptionCompiler()
    patch_tools(monkeypatch, compiler=compiler)

    argv = ["check", f"{STEM}/{UNIT}", *env.argv(), "--cflags", str(custom), "--json"]
    assert cli_main(argv) == check.EXIT_MISMATCH  # the experiment's object does not match
    capsys.readouterr()
    assert compiler.calls
    custom_root = env.build / check.CUSTOM_ROOT
    for _, written, kwargs in compiler.calls:
        assert written.is_relative_to(custom_root), written
        assert Path(kwargs["cflags"]) == custom
    assert (obj.read_bytes(), obj.stat().st_mtime_ns) == before
    for kind in ("base", "target"):
        assert not (env.build / STEM / kind).exists(), kind

    assert cli_main(land_argv(env)) == 0  # ninja verify's land step: the committed flags' object
    assert re.search(rf"^OK {EXE} sha1 [0-9a-f]{{40}} landed 1$", capsys.readouterr().out, re.M)


@pytest.mark.parametrize(
    "option", ["--cflags", "--watcom-manifest", "--watcom-dir"]
)  # fmt: skip
def test_any_custom_option_compiles_outside_ninja_paths(env, monkeypatch, capsys, option):
    other = env.root / "other"
    other.mkdir()
    compiler = FakeCompiler()
    patch_tools(monkeypatch, compiler=compiler)
    cli_main(["check", f"{STEM}/{UNIT}", *env.argv(), option, str(other / "x"), "--json"])
    capsys.readouterr()
    assert compiler.calls
    assert all(obj.is_relative_to(env.build / check.CUSTOM_ROOT) for _, obj, _ in compiler.calls)
    assert not ninja_object(env).exists()


def test_check_with_default_options_keeps_ninja_paths(env, monkeypatch, capsys):
    """The CLI passes the committed defaults explicitly; those objects are what ninja's cc edge
    would write, so check keeps writing build/<exe>/obj|base|target (behaviour unchanged)."""
    compiler = FakeCompiler()
    patch_tools(monkeypatch, compiler=compiler)
    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv(), "--json"]) == 0
    capsys.readouterr()
    assert [obj for _, obj, _ in compiler.calls] == [ninja_object(env)]
    assert not (env.build / check.CUSTOM_ROOT).exists()


# ---- DI-06 part b: check --src/--config OTHER never writes ninja's objects either -------------


def with_option(env: Env, option: str, value: Path) -> list[str]:
    """env.argv() with `option` set to `value` instead of the env tree."""
    argv = env.argv()
    argv[argv.index(option) + 1] = str(value)
    return argv


def other_tree(env: Env, option: str) -> Path:
    """A copy of the env's src or config tree elsewhere: the same files under another root."""
    source = {"--src": env.src, "--config": env.config}[option]
    other = env.root / f"other-{option.lstrip('-')}"
    shutil.copytree(source, other)
    return other


def keeps_ninja_objects(env: Env, monkeypatch, capsys, option: str) -> None:
    put_object(env, omf_object())
    obj = ninja_object(env)
    before = (obj.read_bytes(), obj.stat().st_mtime_ns)
    compiler = FakeCompiler(omf_object(callee="func_00010020_"))  # another object than ninja's
    patch_tools(monkeypatch, compiler=compiler)
    argv = ["check", f"{STEM}/{UNIT}", *with_option(env, option, other_tree(env, option)),
            "--json"]  # fmt: skip
    assert cli_main(argv) == check.EXIT_MISMATCH
    capsys.readouterr()
    assert compiler.calls
    for _, written, _ in compiler.calls:
        assert written.is_relative_to(env.build / check.CUSTOM_ROOT), written
    assert (obj.read_bytes(), obj.stat().st_mtime_ns) == before
    for kind in ("base", "target"):
        assert not (env.build / STEM / kind).exists(), kind


def test_check_with_other_src_keeps_ninja_objects(env, monkeypatch, capsys):
    """DI-06 part b: ninja's cc edge compiles the committed src/; `check --src OTHER` compiles
    other files, so its objects go to build/check-custom/ and ninja's keep bytes and mtime."""
    keeps_ninja_objects(env, monkeypatch, capsys, "--src")


def test_check_with_other_config_keeps_ninja_objects(env, monkeypatch, capsys):
    """DI-06 part b: likewise for `check --config OTHER`."""
    keeps_ninja_objects(env, monkeypatch, capsys, "--config")


def test_default_roots_keep_ninja_paths(env):
    """The committed src/ and config/ (here the env tree, see the fixture) keep build/<exe>/obj,
    for check_unit and for its land step."""
    compiler = FakeCompiler()
    result = run_check(env, compiler)
    assert result.ok, result.format()
    assert [obj for _, obj, _ in compiler.calls] == [ninja_object(env)]
    assert not (env.build / check.CUSTOM_ROOT).exists()


def test_object_root_keys_on_the_src_and_config_roots(env, tmp_path):
    """Orchestrator ruling F7: CompileOptions carries src_root and config_root; None or the
    committed default keeps the build dir, anything else is check-custom."""
    build, custom = env.build, env.build / check.CUSTOM_ROOT
    assert check.object_root(build, check.CompileOptions()) == build
    defaults = check.CompileOptions(src_root=env.src, config_root=env.config)
    assert check.object_root(build, defaults) == build
    assert check.object_root(build, check.CompileOptions(src_root=tmp_path / "x")) == custom
    assert check.object_root(build, check.CompileOptions(config_root=tmp_path / "x")) == custom


def test_land_all_with_other_src_compiles_outside_ninja_paths(env):
    """land_all compiling from another src root (check's land step) never writes ninja's
    objects, even when its options carry no src_root."""
    other = other_tree(env, "--src")
    compiler = FakeCompiler()
    kwargs = {**env.kwargs(), "src_root": other}
    (landed,) = check.land_all(**kwargs, compile_fn=compiler)
    assert landed.ok
    assert compiler.calls
    assert all(obj.is_relative_to(env.build / check.CUSTOM_ROOT) for _, obj, _ in compiler.calls)
    assert not ninja_object(env).exists()


def test_cli_takes_its_default_roots_from_check():
    """Fix round 1, M8: one definition of the committed src/ and config/ trees, so the CLI's
    defaults and object_root's can never drift apart."""
    from reverseapoc import cli

    assert cli.DEFAULT_SRC is check.DEFAULT_SRC
    assert cli.DEFAULT_CONFIG is check.DEFAULT_CONFIG


def test_custom_root_is_no_exe_stem():
    """build/<stem>/ belongs to ninja; the custom root can never be an EXE config stem."""
    assert not check._UNIT_NAME.fullmatch(check.CUSTOM_ROOT)


def test_configure_parser_loads_by_path(monkeypatch):
    """Outside pytest nothing has imported configure.py; check loads it from the checkout."""
    monkeypatch.delitem(sys.modules, "configure", raising=False)
    check._configure.cache_clear()
    try:
        marks = check.source_marks(SOURCE, [ROW, OTHER])
        assert marks.marked == {"func_00010010"} and marks.defined == {"func_00010000"}
        assert Path(check._configure().__file__).name == "configure.py"
    finally:
        check._configure.cache_clear()


# ---- DI-06 part a: ninja's land step lands only objects ninja built from today's files ---------


def ninja_land(env: Env, **kwargs) -> list[check.ExeLand]:
    """`ninja verify`'s land step: land_all without compile_fn."""
    return check.land_all(**{**env.kwargs(), **kwargs})


def assert_stale(env: Env, *words: str, **kwargs) -> None:
    with pytest.raises(check.CheckError) as info:
        ninja_land(env, **kwargs)
    message = str(info.value)
    assert str(ninja_object(env)) in message and "run ninja" in message, message
    for word in words:
        assert word in message, message


def test_land_refuses_an_object_without_a_stamp(env):
    put_object(env, omf_object(), stamp=False)
    assert_stale(env, "stale object", "no provenance stamp")


def test_land_refuses_an_object_with_a_stale_source(env):
    put_object(env, omf_object())
    unit_source(env).write_text(SOURCE + "/* edited after the build */\n", encoding="utf-8")
    assert_stale(env, "stale object", "the source")


def custom_cflags(env: Env, text: str) -> Path:
    path = env.root / "cflags.txt"
    path.write_text(text, encoding="utf-8")
    return path


def test_land_refuses_an_object_with_stale_cflags(env):
    """The table changed since the build, even where the unit's rule did not."""
    cflags = custom_cflags(env, "*  wcc386@10.6  -4r -s -fpi\n")
    put_object(env, omf_object(), stamp=False)
    put_stamp(env, cflags=cflags)
    options = check.CompileOptions(cflags=cflags)
    (landed,) = ninja_land(env, options=options)  # the control: the stamp is fresh
    assert landed.ok
    custom_cflags(env, "# a comment\n*  wcc386@10.6  -4r -s -fpi\n")
    assert_stale(env, "stale object", str(cflags), options=options)


def test_land_refuses_an_object_built_with_other_flags(env):
    cflags = custom_cflags(env, "*  wcc386@10.6  -4r -s -fpi\n")
    put_object(env, omf_object(), stamp=False)
    put_stamp(env, cflags=cflags)
    custom_cflags(env, "*  wcc386@10.6  -4r -fpi\n")
    assert_stale(env, "stale object", "the flags", options=check.CompileOptions(cflags=cflags))


@pytest.mark.parametrize("text", ["", "{torn", "[]", '{"compiler": "wcc386@10.6"}'])
def test_land_refuses_an_unreadable_or_wrong_shaped_stamp(env, text):
    put_object(env, omf_object())
    provenance_path(ninja_object(env)).write_text(text, encoding="utf-8")
    assert_stale(env, "stale object", "unreadable")


def test_land_refuses_a_stamp_of_another_format(env):
    put_object(env, omf_object())
    stamp = provenance_path(ninja_object(env))
    doc = json.loads(stamp.read_text(encoding="utf-8"))
    stamp.write_text(json.dumps({**doc, "version": doc["version"] + 1}), encoding="utf-8")
    assert_stale(env, "stale object", "the stamp format")


def test_land_refuses_an_old_format_stamp(env):
    """A format-1 stamp (06-09's first round: six keys, no header or object hash) is stale."""
    put_object(env, omf_object())
    stamp = provenance_path(ninja_object(env))
    doc = json.loads(stamp.read_text(encoding="utf-8"))
    old = {key: doc[key] for key in ("compiler", "flags", "source_sha256", "cflags_sha256",
                                     "watcom_sha256")} | {"version": 1}  # fmt: skip
    stamp.write_text(json.dumps(old), encoding="utf-8")
    assert_stale(env, "stale object", "format")


def test_land_refuses_an_object_after_a_header_edit(env):
    """I1: the compile reads include/; a header edit since the build makes the object stale."""
    header = env.root / "include" / "common.h"
    header.parent.mkdir()
    header.write_text("#define INCLUDE_ASM(name) extern int INCLUDE_ASM_##name\n",
                      encoding="utf-8")  # fmt: skip
    put_object(env, omf_object())
    (landed,) = ninja_land(env)  # the control: the stamp names today's headers
    assert landed.ok
    header.write_text(header.read_text(encoding="utf-8") + "#define MORE 1\n", encoding="utf-8")
    assert_stale(env, "stale object", "the headers")


def test_land_ignores_files_in_include_that_are_no_project_header(env):
    """Fix round 2, N1: a README, an editor backup or a header in a subdirectory of include/ is
    nothing build.ninja's cc edge declares, so `ninja objects` could never clear a refusal for
    it; the stamp covers exactly the top-level include/*.h."""
    include = env.root / "include"
    include.mkdir()
    (include / "common.h").write_text("#define A 1\n", encoding="utf-8")
    put_object(env, omf_object())
    (include / "README.md").write_text("notes\n", encoding="utf-8")
    (include / "common.h~").write_text("backup\n", encoding="utf-8")
    (include / "sub").mkdir()
    (include / "sub" / "x.h").write_text("int x;\n", encoding="utf-8")
    (landed,) = ninja_land(env)
    assert landed.ok, landed.format()


def test_land_reads_the_object_once(env, monkeypatch):
    """Fix round 2, N3: the bytes land hashes are the bytes it parses and lands."""
    put_object(env, omf_object())
    obj = ninja_object(env)
    reads = []
    real = Path.read_bytes

    def counting(self):
        if self == obj:
            reads.append(self)
        return real(self)

    monkeypatch.setattr(Path, "read_bytes", counting)
    (landed,) = ninja_land(env)
    assert landed.ok
    assert len(reads) == 1


def test_land_refuses_an_object_overwritten_after_its_stamp(env):
    """I2 (T-06-17): another object copied over ninja's keeps the old, fresh-looking stamp; the
    stamp binds the object's bytes, so it is refused."""
    put_object(env, omf_object())
    ninja_object(env).write_bytes(omf_object(callee="func_00010020_"))
    assert_stale(env, "stale object", "the object")


def test_land_refuses_an_object_after_a_watcom_manifest_change(env):
    """M7: the Watcom manifest the compile used changed since the build."""
    manifest = env.root / "watcom.toml"
    manifest.write_bytes(DEFAULT_WATCOM_MANIFEST.read_bytes())
    options = check.CompileOptions(watcom_manifest=manifest)
    put_object(env, omf_object(), stamp=False)
    put_stamp(env, manifest=manifest)
    (landed,) = ninja_land(env, options=options)  # the control
    assert landed.ok
    manifest.write_bytes(manifest.read_bytes() + b"# edited\n")
    assert_stale(env, "stale object", str(manifest), options=options)


def test_land_refuses_an_object_built_by_another_compiler(env):
    """M7: the rule now names another compiler version, with the same flags."""
    cflags = custom_cflags(env, "*  wcc386@10.6  -4r -s -fpi\n")
    put_object(env, omf_object(), stamp=False)
    put_stamp(env, cflags=cflags)
    custom_cflags(env, "*  wcc386@10.5  -4r -s -fpi\n")
    assert_stale(env, "stale object", "the compiler", options=check.CompileOptions(cflags=cflags))


def test_land_accepts_a_fresh_stamp(env):
    put_object(env, omf_object())
    (landed,) = ninja_land(env)
    assert landed.ok, landed.format()
    assert landed.result.landed == (ROW.start,)


def test_land_reads_a_crlf_checkout_as_the_same_source(env):
    """A Windows checkout of the same commit (CRLF) is the same source to the stamp."""
    put_object(env, omf_object())
    unit_source(env).write_bytes(SOURCE.replace("\n", "\r\n").encode("utf-8"))
    (landed,) = ninja_land(env)
    assert landed.ok, landed.format()


def test_land_verb_refuses_a_stale_object(env, capsys):
    put_object(env, omf_object(), stamp=False)
    assert cli_main(land_argv(env)) != 0
    assert "run ninja" in capsys.readouterr().err


def test_check_compiles_past_a_stale_ninja_object(env):
    """The compiling land step (check's) never reads ninja's stamps: it compiles the unit."""
    put_object(env, omf_object(), stamp=False)
    result = run_check(env)
    assert result.ok, result.format()


# ---- 05-REVIEW rows 17a, 17b, 17c and 18b -----------------------------------------------------


def data_public_object(name: str) -> bytes:
    """omf_object's code with `name` exported from a data segment as well."""
    return module(
        "u_00010000", lnames("", "_TEXT", "CODE", "_DATA", "DATA", FLAT_LNAME),
        segdef32(2, 3, len(GOOD_OURS)), segdef32(4, 5, 4), grpdef(6),
        pubdef32(1, [(SYMBOL, 0)]), pubdef32(2, [(name, 0)]),
        extdef("func_00010010_", "_D_00020004"), ledata32(2, 0, b"\0\0\0\0"),
        ledata32(1, 0, GOOD_OURS), fixupp32(call(1, 1), absolute(6, 2)),  # fixups follow code
    )  # fmt: skip


def test_marked_row_with_a_data_public_is_refused():
    """17a: func_00010010 is marked INCLUDE_ASM, but the object exports its linker name as
    data: that is a mismatch naming the row, not a stub."""
    table = SymbolTable.build([ROW, OTHER, FAR])
    module_ = check.read_object(data_public_object("func_00010010_"))
    account = check.account_unit(module_, [ROW, OTHER], table, SOURCE)
    assert OTHER not in account.stubs
    (problem,) = [p for p in account.problems if p.name == OTHER.name]
    assert problem.va == OTHER.start
    assert problem.reason == ("marked INCLUDE_ASM but exported as func_00010010_ outside a code "
                              "segment (data)")  # fmt: skip


def test_land_refuses_a_marked_row_with_a_data_public(env, capsys):
    put_object(env, data_public_object("func_00010010_"))
    assert cli_main(land_argv(env)) == 1
    assert "REFUSED func_00010010 at 0x00010010: marked INCLUDE_ASM" in capsys.readouterr().out


def test_non_utf8_unit_file_is_refused(env):
    """17b: a unit file that is not UTF-8 is refused as configure refuses it, never read with
    replacement characters."""
    unit_source(env).write_bytes(SOURCE.encode("utf-8") + b"/* \xff */\n")
    with pytest.raises(check.CheckError, match="not UTF-8"):
        run_check(env)
    put_object(env, omf_object())
    with pytest.raises(check.CheckError, match="not UTF-8"):
        ninja_land(env)


def test_unit_file_with_a_lone_cr_is_a_source_problem(env):
    """read_source keeps the file's line breaks as they are (no newline translation), so the
    D-12 parser refuses a lone CR as configure does (06-03 fix round 3), and the account names
    it as a source problem of the unit; check refuses such a file before compiling it."""
    text = SOURCE + "int y;\rint z;\n"
    marks = check.source_marks(text, [ROW, OTHER])
    assert any("carriage return" in p for p in marks.problems), marks.problems
    unit_source(env).write_bytes(text.encode("utf-8"))
    compiler = FakeCompiler()
    with pytest.raises(check.CheckError, match="carriage return"):
        run_check(env, compiler=compiler)
    assert compiler.calls == []


# ---- 06-REVIEW CR-02 (fix round 2): a path include is refused before anything compiles ---------

NOTES_INCLUDE = '#include "../../build/driver/r/syn/func_00010000/attempt-1/notes.md"\n'


def test_source_marks_names_a_path_include():
    """source_marks keeps configure's include problems (not only the out-of-unit ones), so the
    account of check, the land step and gate --partial refuse a path include too."""
    marks = check.source_marks(NOTES_INCLUDE + SOURCE, [ROW, OTHER])
    assert any("#include" in p and "notes.md" in p for p in marks.problems), marks.problems
    assert check.source_marks(SOURCE, [ROW, OTHER]).problems == ()


# ---- 07-09 (D-29): the unit's account by start, through the shared unitdefs finder ------------

RENAMED_SOURCE = "/* synthetic */\nint Foo(void) { return 0; }\nINCLUDE_ASM(Bar);\n"
RENAMES = [SymbolRow(ROW.start, "Foo_", "func"), SymbolRow(OTHER.start, "Bar_", "func")]


def test_source_marks_reports_starts():
    """source_marks keeps its name sets and adds the starts; by default names are the rows'
    placeholders, as before D-29."""
    marks = check.source_marks(SOURCE, [ROW, OTHER])
    assert marks.marked == {"func_00010010"} and marks.defined == {"func_00010000"}
    assert marks.marked_starts == {OTHER.start} and marks.defined_starts == {ROW.start}


def test_source_marks_with_c_names_finds_a_renamed_function():
    names = {"Foo": ROW.start, "Bar": OTHER.start}
    marks = check.source_marks(RENAMED_SOURCE, [ROW, OTHER], names=names)
    assert marks.defined_starts == {ROW.start} and marks.marked_starts == {OTHER.start}
    assert marks.problems == ()
    stale = RENAMED_SOURCE.replace("int Foo(", "int func_00010000(")
    (problem,) = check.source_marks(stale, [ROW, OTHER], names=names).problems
    assert "func_00010000" in problem and "Foo" in problem


def test_source_marks_with_all_names_reads_a_renamed_row_by_its_current_name():
    """Fix round 1: all_names alone is authoritative for the unit's own rows."""
    names = {"Foo": ROW.start, "Bar": OTHER.start}
    marks = check.source_marks(RENAMED_SOURCE, [ROW, OTHER], all_names=names)
    assert marks.defined_starts == {ROW.start} and marks.problems == ()
    stale = RENAMED_SOURCE.replace("int Foo(", "int func_00010000(")
    marks = check.source_marks(stale, [ROW, OTHER], all_names=names)
    assert ROW.start not in marks.defined_starts
    (problem,) = marks.problems
    assert "func_00010000" in problem and "Foo" in problem


def test_check_accounts_a_renamed_unit_by_start(env):
    """Orchestrator ruling F27 (b): account_unit reads the unit file with the EXE's C names, so a
    unit whose rows symbols.csv renames (Foo defined, Bar marked under its new name) checks and
    lands like the placeholder unit."""
    write_symbols_csv(env.config / STEM / "symbols.csv", RENAMES, EXE)
    unit_source(env).write_text(RENAMED_SOURCE, encoding="utf-8")
    compiler = FakeCompiler(omf_object(callee="Bar_", public="Foo_"))
    result = run_check(env, compiler=compiler, objdiff=FakeObjdiff())
    assert result.ok, result.format()
    (fn,) = result.functions
    assert fn.va == ROW.start and fn.objdiff_percent == 100.0


@pytest.mark.parametrize("verb", ["check", "gate"])
def test_a_path_include_is_refused_before_compiling(env, monkeypatch, capsys, verb):
    """The attempt check (`check`) and the per-unit gate refuse a unit that includes a path,
    naming the include, before the compiler ever reads the included file."""
    unit_source(env).write_text(NOTES_INCLUDE + SOURCE, encoding="utf-8")
    compiler = FakeCompiler()
    patch_tools(monkeypatch, compiler=compiler)
    assert cli_main([verb, f"{STEM}/{UNIT}", *env.argv()]) == check.EXIT_TOOL
    err = capsys.readouterr().err
    assert "#include" in err and "notes.md" in err, err
    assert compiler.calls == []
    assert not (env.config / STEM / "status.csv").exists()


def test_land_all_refuses_a_path_include_before_compiling(env):
    """land_all with compile_fn (check's land of the other units) refuses the unit too."""
    unit_source(env).write_text(NOTES_INCLUDE + SOURCE, encoding="utf-8")
    compiler = FakeCompiler()
    with pytest.raises(check.CheckError, match="notes.md"):
        check.land_all(**env.kwargs(), compile_fn=compiler)
    assert compiler.calls == []


def test_a_lone_cr_unit_with_a_path_include_is_refused_before_compiling(env):
    """Text configure cannot read (a lone CR) hides its includes from include_problems, so
    refuse_includes refuses it outright, naming why, before the compiler reads any include."""
    unit_source(env).write_bytes(NOTES_INCLUDE.encode("utf-8") + b"int y;\rint z;\n"
                                 + SOURCE.encode("utf-8"))  # fmt: skip
    compiler = FakeCompiler()
    with pytest.raises(check.CheckError, match="refused before compiling.*carriage return"):
        run_check(env, compiler=compiler)
    assert compiler.calls == []
    with pytest.raises(check.CheckError, match="carriage return"):
        check.land_all(**env.kwargs(), compile_fn=compiler)
    assert compiler.calls == []


def test_stray_data_public_message_says_data():
    """17c: a public data symbol that names no row is reported as data."""
    table = SymbolTable.build([ROW, OTHER, FAR])
    module_ = check.read_object(data_public_object("counter"))
    account = check.account_unit(module_, [ROW, OTHER], table, SOURCE)
    (stray,) = [p for p in account.problems if p.name == "counter"]
    assert stray.reason == "public counter is data, not a function of the unit"


def test_a_code_public_check_does_not_take_is_not_called_data(monkeypatch):
    """Fix round 1, M3: `elsewhere` is any public of the row's linker name that
    defined_functions did not take, which can be a code public too (here simulated by a
    defined_functions that takes none). The reason says data only for a public outside a code
    segment, as 17c's does; the row is still a mismatch, never a stub."""
    monkeypatch.setattr(check, "defined_functions", lambda *args: [])
    table = SymbolTable.build([ROW, OTHER, FAR])
    data = omf_object(GOOD_OURS + b"\xc3", extra=(("func_00010010_", len(GOOD_OURS)),))
    account = check.account_unit(check.read_object(data), [ROW, OTHER], table, SOURCE)
    assert account.stubs == ()
    reasons = {p.name: p.reason for p in account.problems}
    in_code = "in a code segment, but not as a function check can pair with its row"
    assert reasons[OTHER.name] == f"marked INCLUDE_ASM but exported as func_00010010_ {in_code}"
    assert reasons[ROW.name] == f"exported as {SYMBOL} {in_code}"


def test_check_json_lists_raw_fields_per_function(env, monkeypatch, capsys):
    """18b: each function's JSON lists the unit's raw fields inside its row; the unit-level
    target.raw_fields keeps all of them."""
    real = check.build_target
    fields = (RawField(ROW.start + 1, "branch"), RawField(OTHER.start + 2, "off32"))

    def with_raw_fields(*args, **kwargs) -> TargetResult:
        return TargetResult(real(*args, **kwargs).data, fields)

    monkeypatch.setattr(check, "build_target", with_raw_fields)
    _, doc = check_json(env, monkeypatch, capsys, FakeCompiler())
    (fn,) = doc["functions"]
    assert fn["raw_fields"] == [{"va": "0x00010001", "kind": "branch"}]
    assert doc["target"]["raw_fields"] == [{"va": "0x00010001", "kind": "branch"},
                                           {"va": "0x00010012", "kind": "off32"}]  # fmt: skip


# ---- DI-02 (05-REVIEW IN-02): a jump table that leads its function ------------------------------
#
# wcc386 puts a switch's table at _TEXT+0, before the function's public, and the function jumps
# through `jmp cs:[eax*4+_TEXT+0]`. The table's entries are fixups to case labels inside the
# function. Made-up layout: a 3-entry table row D_00010100, 4 filler bytes, then func_00010110.

TABLE_VA = CODE_BASE + 0x100
TABLE_ENTRIES = 3
TABLE_SIZE = TABLE_ENTRIES * 4
TABLE_FILLER = bytes.fromhex("8bc08bc0")  # mov eax,eax twice: made-up filler, the same both sides
SWITCH_OFF = TABLE_SIZE + len(TABLE_FILLER)  # our public's offset in _TEXT
SWITCH_VA = TABLE_VA + SWITCH_OFF
# cmp eax,2; ja default; jmp cs:[eax*4+table]; three `mov eax,imm; ret` cases; default: xor; ret
SWITCH_BODY = bytes.fromhex(
    "83f802" "771a" "2eff2485" "00000000" "b80a000000c3" "b815000000c3" "b820000000c3" "31c0c3"
)
JUMP_FIELD = 9  # the table address in the jmp, from the function start
CASES = (13, 19, 25)  # the case labels, from the function start
TABLE_ROW = FunctionRow(TABLE_VA, TABLE_VA + TABLE_SIZE, "D_00010100", "data-in-code", UNIT,
                        "fixup")  # fmt: skip
SWITCH_ROW = FunctionRow(SWITCH_VA, SWITCH_VA + len(SWITCH_BODY), "func_00010110", "game", UNIT,
                         "call")  # fmt: skip
SWITCH_SYMBOL = "func_00010110_"


def _entries(base: int, cases: tuple[int, ...]) -> bytes:
    return b"".join((base + case).to_bytes(4, "little") for case in cases)


def table_module(prefix: bytes = b"", publics: tuple[tuple[str, int], ...] = (), *,
                 filler: bytes = TABLE_FILLER, symbol: str = SWITCH_SYMBOL):  # fmt: skip
    """Our compiled unit: `prefix` (with `publics` in it), the table, `filler` and the function
    `symbol` (an empty `filler` lays the function right after the table, 07-48b). Table entries
    and the jmp's table address are fixups to our own _TEXT."""
    table_off = len(prefix)
    switch_off = table_off + TABLE_SIZE + len(filler)
    data = prefix + _entries(switch_off, CASES) + filler + SWITCH_BODY
    fixups = [to_segment(table_off + 4 * i, TEXT_INDEX) for i in range(TABLE_ENTRIES)]
    jump = switch_off + JUMP_FIELD
    data = data[:jump] + table_off.to_bytes(4, "little") + data[jump + 4 :]
    fixups.append(to_segment(jump, TEXT_INDEX))
    return our_module(data, fixups, publics=(*publics, (symbol, switch_off)))


def table_original(cases: tuple[int, ...] = CASES, prefix: bytes = b""):
    """The LE: `prefix` right before the table, the table row, the filler and the function, with
    an off32 LE fixup per table entry (to `cases`) and one for the jmp's table address."""
    start = TABLE_VA - len(prefix)
    patch = prefix + bytes(TABLE_SIZE) + TABLE_FILLER + SWITCH_BODY
    records = [le_off32(TABLE_VA + 4 * i, SWITCH_VA - CODE_BASE + case, obj=1)
               for i, case in enumerate(cases)]  # fmt: skip
    records.append(le_off32(SWITCH_VA + JUMP_FIELD, TABLE_VA - CODE_BASE, obj=1))
    return original({start: patch}, page1=b"".join(records))


def table_check(module_, orig, rows):
    exe = SimpleNamespace(rows=tuple(rows), flat=orig.flat, fixups=tuple(orig.fixups),
                          symbols=symbol_table(*rows))  # fmt: skip
    return {d.row.name: reloc for d, reloc in check.checked_functions(module_, rows, exe)}


def test_leading_table_pairs_with_its_data_row():
    """The table [0, first public) pairs with the data-in-code row that ends (filler after it)
    right before the function's row: the jmp's table address resolves to the row, and each
    entry is checked against its LE fixup."""
    rows = [TABLE_ROW, SWITCH_ROW]
    module_ = table_module()
    segment = next(seg for seg in module_.segments if seg.name == "_TEXT")
    table = check.leading_table(module_, segment, rows, symbol_table(*rows))
    assert table is not None and table.head == SWITCH_ROW
    assert table.public == check.OwnPublic("_D_00010100", 0, SWITCH_OFF, TABLE_VA)
    verdicts = table_check(module_, table_original(), rows)
    assert list(verdicts) == [SWITCH_ROW.name]
    assert verdicts[SWITCH_ROW.name].ok, verdicts[SWITCH_ROW.name].problems


def test_leading_table_with_a_wrong_entry_fails():
    """One table entry of ours points one case off the original's: the function fails, naming
    the entry's VA."""
    rows = [TABLE_ROW, SWITCH_ROW]
    wrong = (CASES[0], CASES[2], CASES[2])  # the original's entry 1 is case 2, ours case 1
    reloc = table_check(table_module(), table_original(wrong), rows)[SWITCH_ROW.name]
    assert not reloc.ok
    field = f"0x{TABLE_VA + 4:08X}: "
    assert any(p.startswith(field) for p in reloc.problems), reloc.problems


def test_mid_unit_table_still_fails_closed():
    """A table between two publics (func_000100FC, then the table, then the switch) stays
    refused, even when our layout coincides with the original's: the first public's span ends
    at its row's length, so the jmp's table address lies in no own public."""
    first = FunctionRow(TABLE_VA - 4, TABLE_VA - 1, game_name(TABLE_VA - 4), "game", UNIT, "call")
    prefix = bytes.fromhex("31c0c3" "90")  # xor eax,eax; ret; one filler byte
    rows = [first, TABLE_ROW, SWITCH_ROW]
    module_ = table_module(prefix, publics=((f"{first.name}_", 0),))
    verdicts = table_check(module_, table_original(prefix=prefix), rows)
    switch = verdicts[SWITCH_ROW.name]
    assert not switch.ok
    field = f"0x{SWITCH_VA + JUMP_FIELD:08X}: "
    (problem,) = [p for p in switch.problems if p.startswith(field)]
    assert "needs the unit's public-to-row map" in problem


# 06-10 fix round 1, C1: the leading table belongs to the head (the function whose row follows the
# table row). Made-up layout: [D_00010100][filler][func_00010110: mov eax,1; ret][func_00010116:
# the switch through _TEXT+0, its entries to its own cases].
LEAF_BODY = bytes.fromhex("b801000000c3")
LEAF_VA = SWITCH_VA
JUMPER_OFF = SWITCH_OFF + len(LEAF_BODY)
JUMPER_VA = TABLE_VA + JUMPER_OFF
LEAF_ROW = FunctionRow(LEAF_VA, LEAF_VA + len(LEAF_BODY), game_name(LEAF_VA), "game", UNIT, "call")
JUMPER_ROW = FunctionRow(JUMPER_VA, JUMPER_VA + len(SWITCH_BODY), game_name(JUMPER_VA), "game",
                         UNIT, "call")  # fmt: skip
NOT_HEAD_ROWS = [TABLE_ROW, LEAF_ROW, JUMPER_ROW]


def not_head_module():
    """Our unit with the table owned by its second function: entries and jmp into it."""
    data = _entries(JUMPER_OFF, CASES) + TABLE_FILLER + LEAF_BODY + SWITCH_BODY
    fixups = [to_segment(4 * i, TEXT_INDEX) for i in range(TABLE_ENTRIES)]
    fixups.append(to_segment(JUMPER_OFF + JUMP_FIELD, TEXT_INDEX))
    publics = ((f"{LEAF_ROW.name}_", SWITCH_OFF), (f"{JUMPER_ROW.name}_", JUMPER_OFF))
    return our_module(data, fixups, publics=publics)


def not_head_original(cases: tuple[int, ...] = CASES):
    patch = bytes(TABLE_SIZE) + TABLE_FILLER + LEAF_BODY + SWITCH_BODY
    records = [le_off32(TABLE_VA + 4 * i, JUMPER_VA - CODE_BASE + case, obj=1)
               for i, case in enumerate(cases)]  # fmt: skip
    records.append(le_off32(JUMPER_VA + JUMP_FIELD, TABLE_VA - CODE_BASE, obj=1))
    return original({TABLE_VA: patch}, page1=b"".join(records))


@pytest.mark.parametrize("cases", [CASES, (CASES[0], CASES[2], CASES[2])],
                         ids=["same-table", "planted-entry"])  # fmt: skip
def test_leading_table_used_by_another_function_is_refused(cases):
    """Only the head may resolve a reference into the leading table: a later function that
    jumps through `_TEXT+0` is refused, whatever the table holds (it was passed with the table
    checked only in the head's verdict: a planted wrong entry got that function landed)."""
    verdicts = table_check(not_head_module(), not_head_original(cases), NOT_HEAD_ROWS)
    jumper = verdicts[JUMPER_ROW.name]
    assert not jumper.ok
    field = f"0x{JUMPER_VA + JUMP_FIELD:08X}: "
    (problem,) = [p for p in jumper.problems if p.startswith(field)]
    assert "needs the unit's public-to-row map" in problem


def test_leading_table_entry_outside_the_head_fails():
    """Each table entry must land inside the head: an entry to another function of the unit is
    refused even when the original targets the same address (fix round 1, M1)."""
    head = table_check(not_head_module(), not_head_original(), NOT_HEAD_ROWS)[LEAF_ROW.name]
    assert not head.ok
    for i in range(TABLE_ENTRIES):
        field = f"0x{TABLE_VA + 4 * i:08X}: "
        (problem,) = [p for p in head.problems if p.startswith(field)]
        assert "needs the unit's public-to-row map" in problem


def _table_original_with(filler: bytes = TABLE_FILLER, *, extra_entry: bool = False):
    """table_original with other filler, or with a 4th LE table entry where ours has filler."""
    patch = bytes(TABLE_SIZE) + filler + SWITCH_BODY
    records = [le_off32(TABLE_VA + 4 * i, SWITCH_VA - CODE_BASE + case, obj=1)
               for i, case in enumerate(CASES)]  # fmt: skip
    if extra_entry:
        records.append(le_off32(TABLE_VA + TABLE_SIZE, SWITCH_VA - CODE_BASE + CASES[0], obj=1))
    records.append(le_off32(SWITCH_VA + JUMP_FIELD, TABLE_VA - CODE_BASE, obj=1))
    return original({TABLE_VA: patch}, page1=b"".join(records))


@pytest.mark.parametrize(
    ("original_", "expected"),
    [(lambda: _table_original_with(bytes.fromhex("90909090")),
      f"0x{TABLE_VA + TABLE_SIZE:08X}: first of 4 differing bytes outside the relocated fields"),
     (lambda: _table_original_with(bytes(4), extra_entry=True),
      f"0x{TABLE_VA + TABLE_SIZE:08X}: the original has an off32 LE fixup here and ours has "
      "none")],
    ids=["filler-differs", "original-table-longer"],
)  # fmt: skip
def test_leading_table_span_compares_filler_and_length(original_, expected):
    """The span [table row start, head start) is compared like a function, the filler after
    the table included: other filler, or an original table that runs into our filler, fails."""
    reloc = table_check(table_module(), original_(), [TABLE_ROW, SWITCH_ROW])[SWITCH_ROW.name]
    assert not reloc.ok
    assert any(p.startswith(expected) for p in reloc.problems), reloc.problems


@pytest.mark.parametrize(
    "rows",
    [[replace(TABLE_ROW, kind="game", name=game_name(TABLE_VA)), SWITCH_ROW],
     [replace(TABLE_ROW, end=SWITCH_VA + 1), SWITCH_ROW],
     [SWITCH_ROW]],
    ids=["game-row-before-head", "data-row-past-head-start", "no-data-row"],
)  # fmt: skip
def test_no_leading_table_without_its_data_row(rows):
    """leading_table pairs nothing unless the row right before the head is a data-in-code row
    ending at or before the head's start; the jmp through _TEXT+0 then stays refused."""
    module_ = table_module()
    segment = next(seg for seg in module_.segments if seg.name == "_TEXT")
    assert check.leading_table(module_, segment, rows, symbol_table(*rows)) is None
    switch = table_check(module_, table_original(), rows)[SWITCH_ROW.name]
    field = f"0x{SWITCH_VA + JUMP_FIELD:08X}: "
    (problem,) = [p for p in switch.problems if p.startswith(field)]
    assert "needs the unit's public-to-row map" in problem


# ---- 07-48b: ours lacks the original's alignment filler between a leading table and its head ----
#
# The span [table row start, head start) passes its length rule when ours is short only by the
# original's alignment filler before a 16-aligned head: 07-48's conditions 1, 2, 3 and 5, never 4
# (a table is data, with no terminal instruction). Ours here is table_module(filler=b""): the
# switch right after the table. The negatives assert their reason: on 07-48's HEAD the span also
# needed a terminal instruction (condition 4).

GAP_LESS = b""
INT3_GAP = bytes.fromhex("cccccccc")  # int3 four times: code, not alignment filler
MOV_GAP = bytes.fromhex("8bc0" "8bc0")  # mov eax, eax twice: 4 bytes of alignment filler
SIXTEEN_GAP = bytes.fromhex("8bc0" * 8)  # mov eax, eax eight times: 16 bytes of filler
SHIFTED_TABLE_VA = TABLE_VA + 4  # the table 4 bytes past a 16-byte boundary


def _gap_layout(table_va: int, gap: bytes):
    """A made-up original: the 3-entry table row at `table_va`, `gap`, then the switch, with
    their rows and the switch's linker symbol, for ours = table_module(filler=b"", symbol=...)."""
    head = table_va + TABLE_SIZE + len(gap)
    patch = bytes(TABLE_SIZE) + gap + SWITCH_BODY
    records = [le_off32(table_va + 4 * i, head - CODE_BASE + case, obj=1)
               for i, case in enumerate(CASES)]  # fmt: skip
    records.append(le_off32(head + JUMP_FIELD, table_va - CODE_BASE, obj=1))
    rows = [FunctionRow(table_va, table_va + TABLE_SIZE, f"D_{table_va:08X}", "data-in-code", UNIT,
                        "fixup"),
            FunctionRow(head, head + len(SWITCH_BODY), game_name(head), "game", UNIT, "call")]
    return original({table_va: patch}, page1=b"".join(records)), rows, f"{game_name(head)}_"


def _gap_refusal(verdicts, rows, reason: str) -> None:
    """The head fails with the span's length problem at the table's end, holding `reason`."""
    head = verdicts[rows[-1].name]
    assert not head.ok
    at = f"0x{rows[0].start + TABLE_SIZE:08X}: length differs: "
    found = [p for p in head.problems if p.startswith(at)]
    assert len(found) == 1, head.problems
    assert reason in found[0], found[0]


def test_table_gap_refuses_a_gap_that_is_not_filler():
    rows = [TABLE_ROW, SWITCH_ROW]
    verdicts = table_check(table_module(filler=GAP_LESS), _table_original_with(INT3_GAP), rows)
    _gap_refusal(verdicts, rows, "is not alignment filler")


def test_table_gap_refuses_an_unaligned_head():
    orig, rows, symbol = _gap_layout(SHIFTED_TABLE_VA, MOV_GAP)  # the head 4 bytes off 16
    assert rows[-1].start % 16 == 4
    verdicts = table_check(table_module(filler=GAP_LESS, symbol=symbol), orig, rows)
    _gap_refusal(verdicts, rows, "16-byte boundary")


def test_table_gap_refuses_a_gap_of_16():
    orig, rows, symbol = _gap_layout(SHIFTED_TABLE_VA, SIXTEEN_GAP)  # the head 16-aligned
    assert rows[-1].start % 16 == 0
    verdicts = table_check(table_module(filler=GAP_LESS, symbol=symbol), orig, rows)
    _gap_refusal(verdicts, rows, "more than 15 bytes")


def test_table_gap_refuses_an_le_fixup_in_the_gap():
    rows = [TABLE_ROW, SWITCH_ROW]
    orig = _table_original_with(bytes(4), extra_entry=True)  # a 4th LE entry where ours has none
    verdicts = table_check(table_module(filler=GAP_LESS), orig, rows)
    _gap_refusal(verdicts, rows, "LE fixup field lies in the original's tail")


def test_table_gap_accepts_original_filler_before_the_head():
    """The tracer: ours lays the switch right after the table; the original keeps its 4 bytes
    of filler before SWITCH_VA, which is 16-aligned. The head passes, itself full length."""
    assert SWITCH_VA % 16 == 0
    verdicts = table_check(table_module(filler=GAP_LESS), table_original(), [TABLE_ROW, SWITCH_ROW])
    head = verdicts[SWITCH_ROW.name]
    assert head.ok, head.problems
    assert head.filler == 0


def test_table_gap_refuses_a_tail_inside_the_table_row():
    """07-48b review: the tail may start only at or after the data-in-code row's end. When the
    original's D_ row itself holds the filler-shaped bytes (data, not alignment), ours lacking
    them is a short table, never kept filler."""
    rows = [replace(TABLE_ROW, end=SWITCH_VA), SWITCH_ROW]  # the D_ row runs up to the head
    verdicts = table_check(table_module(filler=GAP_LESS), table_original(), rows)
    head = verdicts[SWITCH_ROW.name]
    assert not head.ok
    assert any("shorter than its data-in-code row" in p for p in head.problems), head.problems


# ---- flag-blocked-rows Q2-B: ours is longer by our alignment filler before a 16-aligned head ----
#
# The mirror of 07-48b: the original table runs right up to its 16-aligned head (no filler in
# its span), while ours sits at `_TEXT+0` and is padded to the next 16-byte boundary. Made-up
# original: _gap_layout(SHIFTED_TABLE_VA, GAP_LESS), the 12-byte table ending at a 16-aligned
# head. Ours: table_module(filler=..., symbol=...), so our span is 12 + len(filler) bytes.

PAD_4 = MOV_GAP  # 12 + 4 = 16: our head 16-aligned


def _padded(filler: bytes, table_va: int = SHIFTED_TABLE_VA, gap: bytes = GAP_LESS):
    orig, rows, symbol = _gap_layout(table_va, gap)
    return table_check(table_module(filler=filler, symbol=symbol), orig, rows), rows


def test_padded_table_accepts_our_filler_before_a_16_aligned_head():
    """The tracer (ufo2p func_000B4B80's shape): our span is 16 bytes, the original's 12; the 4
    extra bytes are our alignment filler up to our 16-aligned head. The head passes."""
    verdicts, rows = _padded(PAD_4)
    assert rows[-1].start % 16 == 0 and rows[0].end == rows[-1].start
    head = verdicts[rows[-1].name]
    assert head.ok, head.problems
    assert head.filler == 0


def _padded_refusal(verdicts, rows, reason: str) -> None:
    """The head fails with the span's length problem at the original table's end."""
    head = verdicts[rows[-1].name]
    assert not head.ok
    found = [p for p in head.problems if "length differs: ours" in p]
    assert len(found) == 1, head.problems
    assert reason in found[0], found[0]


def test_padded_table_refuses_our_extra_bytes_that_are_not_filler():
    verdicts, rows = _padded(INT3_GAP)
    _padded_refusal(verdicts, rows, "our bytes after the table are not alignment filler")


def test_padded_table_refuses_our_unaligned_head():
    verdicts, rows = _padded(bytes.fromhex("8bc0" "8bc0" "8bc0"))  # 12 + 6: our head at 18
    _padded_refusal(verdicts, rows, "our head is not on a 16-byte boundary")


def test_padded_table_refuses_filler_past_the_16_aligned_head():
    """20 extra bytes reach the next-but-one boundary (32): more than alignment filler."""
    verdicts, rows = _padded(bytes.fromhex("8bc0" * 10))
    _padded_refusal(verdicts, rows, "more than 15 bytes long")


def test_padded_table_refuses_an_unaligned_original_head():
    verdicts, rows = _padded(PAD_4, table_va=TABLE_VA + 8)  # original head at +0x14
    assert rows[-1].start % 16 == 4
    _padded_refusal(verdicts, rows, "the row does not end on a 16-byte boundary")


def test_padded_table_refuses_an_original_span_with_filler():
    """The original keeps 12 bytes of filler after its table (head 16-aligned at +0x20); ours
    has 20 (head at 32). The rule is for an original span that is the table alone."""
    verdicts, rows = _padded(bytes.fromhex("8bc0" * 10), table_va=TABLE_VA + 8,
                             gap=bytes.fromhex("8bc0" * 6))  # fmt: skip
    assert rows[-1].start % 16 == 0 and rows[0].end < rows[-1].start
    _padded_refusal(verdicts, rows, "the original's span holds filler after its table")


def test_padded_table_refuses_our_fixup_in_the_filler():
    """lea esi, [esi+0] is filler-shaped, but ours carries a fixup on it: an address, refused."""
    orig, rows, symbol = _gap_layout(SHIFTED_TABLE_VA, GAP_LESS)
    module_ = table_module(filler=bytes.fromhex("8d742600"), symbol=symbol)
    text = next(seg for seg in module_.segments if seg.name == "_TEXT")
    data = bytes(text.data)
    fixups = [to_segment(fx.offset, TEXT_INDEX) for fx in text.fixups]
    fixups.append(to_segment(TABLE_SIZE, TEXT_INDEX))
    publics = tuple((p.name, p.offset) for p in module_.publics)
    padded = our_module(data, fixups, publics=publics)
    _padded_refusal(table_check(padded, orig, rows), rows, "fixup")


def test_only_the_table_span_is_checked_as_a_table(monkeypatch):
    """Only `_head_reloc`'s check of the table span passes `table=True`: every function's check
    keeps condition 4 (07-48b, T-07-145)."""
    calls = []
    real = check.check_function

    def spy(*args, **kwargs):
        calls.append((kwargs["row"], kwargs.get("table", False)))
        return real(*args, **kwargs)

    monkeypatch.setattr(check, "check_function", spy)
    table_check(table_module(filler=GAP_LESS), table_original(), [TABLE_ROW, SWITCH_ROW])
    table_check(not_head_module(), not_head_original(), NOT_HEAD_ROWS)
    spans = [row for row, as_table in calls if as_table]
    assert [(row.start, row.kind) for row in spans] == [(TABLE_VA, "data-in-code")] * 2
    functions = [row for row, as_table in calls if not as_table]
    assert [row.name for row in functions] == [SWITCH_ROW.name, LEAF_ROW.name, JUMPER_ROW.name]


# ---- 07-03 (D-27 P1): the cflags rule by the unit's logical path src/<exe>/<unit>.c ------------

UNIT_RULE = f"src/{STEM}/{UNIT}.c"


def repo_stand_in(env: Env, monkeypatch) -> Path:
    """The env tree stands in for the repository, so a tree under it is "inside the repo" for
    the compile root. configure.py is loaded first: check finds it under REPO_ROOT."""
    check._configure()
    monkeypatch.setattr(check, "REPO_ROOT", env.root)
    return env.root


def view_tree(env: Env, *parts: str, include: bool = True) -> Path:
    """A copy of the env's src/ under env.root/<parts>/src, with an include/ beside it unless
    `include` is False (a D-24 view holds one, a flag re-gate copy does not)."""
    top = env.root.joinpath(*parts)
    shutil.copytree(env.src, top / "src")
    if include:
        (top / "include").mkdir()
    return top / "src"


def test_check_compiles_a_view_unit_under_its_rule(env, monkeypatch):
    """A D-24 view (build/driver/.../view/src with include/ beside it) compiles each unit with
    its logical path src/<exe>/<unit>.c and the view as compile root, the claimed unit and every
    unit the land step compiles alike."""
    repo_stand_in(env, monkeypatch)
    src = view_tree(env, "build", "driver", "run1", "view")
    (src / STEM / f"{FAR_UNIT}.c").write_text("int func_00010020(void) { return 0; }\n",
                                              encoding="utf-8")  # fmt: skip
    compiler = FakeCompiler()
    check.check_unit(STEM, UNIT, **{**env.kwargs(), "src_root": src}, compile_fn=compiler,
                     objdiff_runner=FakeObjdiff())  # fmt: skip
    seen = [(path.name, kwargs.get("rule_path"), kwargs.get("root"))
            for path, _, kwargs in compiler.calls]  # fmt: skip
    assert seen == [(f"{UNIT}.c", UNIT_RULE, src.parent),
                    (f"{FAR_UNIT}.c", f"src/{STEM}/{FAR_UNIT}.c", src.parent)]  # fmt: skip


def test_default_tree_compile_passes_repo_root(env, monkeypatch):
    """The committed src tree compiles from the repository root, with its logical path."""
    root = repo_stand_in(env, monkeypatch)
    compiler = FakeCompiler()
    assert run_check(env, compiler).ok
    calls = [(kwargs.get("rule_path"), kwargs.get("root")) for _, _, kwargs in compiler.calls]
    assert calls == [(UNIT_RULE, root)]


def test_compile_root_for_each_kind_of_tree(env, monkeypatch, tmp_path):
    """Only a D-24 view (build/driver/.../view/src with include/ beside it) compiles from its
    view root; any other tree (a copy without include/, a saved attempt's best/, the committed
    src/) from the repository root."""
    root = repo_stand_in(env, monkeypatch)
    view = view_tree(env, "build", "driver", "run1", "view")
    copy = view_tree(env, "build", "flags", "p1", include=False)
    best = env.root / "build" / "driver" / "run1" / "best"
    best.mkdir(parents=True)
    assert check._compile_root_for(view) == view.parent
    assert check._compile_root_for(copy) == root
    assert check._compile_root_for(best) == root
    assert check._compile_root_for(env.src) == root


def test_a_tree_outside_the_repository_compiles_from_the_repository(env, monkeypatch, tmp_path):
    """Fix round 1: a tree outside the repository is no view, so it compiles from REPO_ROOT (and
    compile_rule refuses its sources, as it did before 07-03), never from its parent's
    include/."""
    root = repo_stand_in(env, monkeypatch)
    outside = tmp_path.parent / f"{tmp_path.name}-outside"
    (outside / "include").mkdir(parents=True)
    assert check._compile_root_for(outside / "src") == root
    assert check._compile_root_for(outside / "view" / "src") == root


@pytest.mark.parametrize(
    "parts",
    [("build", "flags", "p1"), ("elsewhere",), ("build", "driver", "run1", "notview"),
     ("build", "test-view", "x", "view")],
    ids=["flags-copy", "elsewhere", "driver-not-view", "view-outside-driver"],
)  # fmt: skip
def test_an_in_repo_src_with_include_that_is_no_view_compiles_from_the_repository(
    env, monkeypatch, parts
):
    """Fix round 1: <x>/src with <x>/include beside it compiles from <x> only when it is a D-24
    view, build/driver/.../view/src; otherwise from REPO_ROOT, with the committed headers."""
    root = repo_stand_in(env, monkeypatch)
    src = view_tree(env, *parts)  # include/ beside it
    assert check._compile_root_for(src) == root


def test_committed_src_compiles_from_the_repository():
    """Unpatched: the committed src/ (and None, its stand-in) compile from REPO_ROOT."""
    assert check._compile_root_for(None) == check.REPO_ROOT
    assert check._compile_root_for(check.REPO_ROOT / "src") == check.REPO_ROOT


def test_provenance_agrees_with_the_compile_rule(env, monkeypatch):
    """An object ninja built under a per-unit rule lands from a copy of src/ (a flag re-gate's
    tree, no include/): check_provenance selects the rule by the logical path, as the compile
    did. The same stamp checked as if under `*` is stale."""
    repo_stand_in(env, monkeypatch)
    copy = view_tree(env, "build", "flags", "p1", include=False)
    cflags = custom_cflags(env, f"*  wcc386@10.6  -4r -s -fpi\n"
                                f"{UNIT_RULE}  wcc386@10.6  -4r -s -fpi -ot\n")  # fmt: skip
    put_object(env, omf_object(), stamp=False)
    stamp = put_stamp(env, cflags=cflags)  # env.src/syn/<unit>.c is UNIT_RULE: the unit's rule
    assert json.loads(stamp.read_text(encoding="utf-8"))["flags"] == ["-4r", "-s", "-fpi", "-ot"]
    options = check.CompileOptions(cflags=cflags)
    (landed,) = ninja_land(env, src_root=copy, options=options)
    assert landed.ok, landed.format()
    doc = json.loads(stamp.read_text(encoding="utf-8"))
    stamp.write_text(json.dumps({**doc, "flags": ["-4r", "-s", "-fpi"]}), encoding="utf-8")
    assert_stale(env, "stale object", "the flags", src_root=copy, options=options)


def test_sweep_compiles_a_view_against_the_views_include(env, monkeypatch):
    """07-11 (orchestrator note on 07-03 as built): a sweep of a D-24 view compiles every cell
    from the view root (its include/), with its objects in the view's build/; a sweep of any
    other tree still compiles from the repository root."""
    root = repo_stand_in(env, monkeypatch)
    committed = FlagCompiler()
    run_sweep(env, committed, versions=("10.6",))  # writes the env's watcom/10.6
    assert {call_kwargs["root"] for _, _, call_kwargs in committed.calls} == {root}
    src = view_tree(env, "build", "driver", "run1", "view")
    compiler = FlagCompiler()
    kwargs = {**env.kwargs(), "src_root": src, "build_dir": src.parent / "build"}
    check.sweep(STEM, UNIT, "func_00010000", **kwargs, watcom_dir=env.root / "watcom",
                compile_fn=compiler, objdiff_runner=FakeObjdiff(100.0))  # fmt: skip
    assert compiler.calls
    assert {call_kwargs["root"] for _, _, call_kwargs in compiler.calls} == {src.parent}
    assert all(obj.is_relative_to(src.parent / "build") for _, obj, _ in compiler.calls)


# ---- 07-14: the D-15 second-stage sweep ---------------------------------------------------------


def cell_rule(base_elf: str) -> list[str]:
    """The flags of the cell whose ELF objdiff is diffing: its temporary rule `cell-NN.cflags`
    sits beside `cell-NN.elf` in the sweep's work directory."""
    words = Path(base_elf).with_suffix(".cflags").read_text(encoding="utf-8").split()
    return words[2:]  # drop the glob and the compiler spec


class RuleObjdiff(FakeObjdiff):
    """objdiff's percent per cell: `hits` (flag tuples) score 100.0, every other cell `near`."""

    def __init__(self, near: float, *hits: tuple[str, ...]) -> None:
        super().__init__(near)
        self.near = near
        self.hits = set(hits)

    def __call__(self, argv):
        self.argvs.append(list(argv))
        percent = 100.0 if tuple(cell_rule(argv[5])) in self.hits else self.near
        return objdiff_json(percent, argv[-1])


def run_near_miss(env: Env, objdiff: FakeObjdiff, compiler=None):
    """A sweep where every cell compiles the matching object; `objdiff` alone sets the score."""
    return check.sweep(
        STEM, UNIT, "func_00010000", **env.kwargs(), watcom_dir=watcom_tree(env),
        compile_fn=compiler or FakeCompiler(), objdiff_runner=objdiff,
    )  # fmt: skip


OF_PLUS = ("-4r", "-of+", "-s", "-fpi")


def test_stage2_runs_on_a_near_miss(env):
    """D-15: stage 1's best is 92.0 with relocations passing, so stage 2 runs; its O1 cell
    `-4r -of+ -s -fpi` (the -o set of the best cell, cell 01, replaced) measures 100.0."""
    report = run_near_miss(env, RuleObjdiff(92.0, OF_PLUS))
    doc = report.to_json()
    assert doc.get("stage2") is not None
    stage2 = report.stage2
    assert 0 < len(stage2) <= 24
    assert all(cell.version == "10.6" for cell in stage2)
    assert [cell.number for cell in stage2] == list(range(31, 31 + len(stage2)))
    (hit,) = [cell for cell in stage2 if cell.flags == OF_PLUS]
    assert (hit.percent, hit.reloc_ok, hit.differing) == (100.0, True, 0)
    assert report.stage2_best == (hit,)
    assert doc["stage2"]["from"] == 1
    assert doc["stage2"]["best"] == [hit.number]
    assert hit.to_json() in doc["stage2"]["cells"]
    log = report.log_path.read_text(encoding="utf-8")
    assert f"stage 2 best: cell {hit.number}" in log
    assert hit.line() in log.splitlines()


def test_stage2_skipped_when_stage1_hits(env):
    """A perfect stage-1 cell (objdiff 100.0, relocations passing, 0 differing) leaves stage 2
    unrun: the report's stage2 is null and nothing past stage 1 compiles."""
    compiler = FlagCompiler()
    report = run_sweep(env, compiler)
    doc = report.to_json()
    assert "stage2" in doc and doc["stage2"] is None
    assert report.stage2 is None and report.stage2_best is None
    assert len(compiler.calls) == 30


def best_cell(*flags: str) -> check.SweepCell:
    return check.SweepCell(1, "10.6", flags, "", 95.0, True, 2)


def test_sweep2_cells_from_ot():
    """D-15 composition for best `-4r -ot -s -fpi`: O1 replaces -ot (8 letters, KKND's set), O2
    adds each letter to -ot, Z adds a packing, M -zm (test_zm_object_accounting: included), F an
    FP scheduling; 24 cells, all under 10.6, all keeping -4r, -s and -fpi."""
    cells = check.sweep2_cells(best_cell("-4r", "-ot", "-s", "-fpi"))
    letters = ("-od", "-of+", "-or", "-oi", "-om", "-ol", "-on", "-op")
    o1 = [("-4r", letter, "-s", "-fpi") for letter in letters]
    o1.append(("-4r", "-of+", "-omiler", "-s", "-fpi"))
    o2 = [("-4r", "-ot", letter, "-s", "-fpi") for letter in letters]
    z = [("-4r", "-ot", "-s", "-fpi", pack) for pack in ("-zp1", "-zp2", "-zp4", "-zp8")]
    m = [("-4r", "-ot", "-s", "-fpi", "-zm")]
    f = [("-4r", "-ot", "-s", "-fpi", fp) for fp in ("-fp3", "-fp5")]
    flags = [cell_flags for _, cell_flags in cells]
    assert flags == [*o1, *o2, *z, *m, *f]
    assert len(cells) <= 24
    assert len(cells) == 24
    assert {version for version, _ in cells} == {"10.6"}
    assert len(set(flags)) == len(flags)
    assert all({"-4r", "-s", "-fpi"} <= set(cell_flags) for cell_flags in flags)
    assert check.SWEEP2_LETTERS == letters and check.SWEEP2_KKND == ("-of+", "-omiler")
    assert check.SWEEP2_PACK == ("-zp1", "-zp2", "-zp4", "-zp8")
    assert check.SWEEP2_FP == ("-fp3", "-fp5")


def test_sweep2_cells_from_no_o():
    """A best cell without an -o set (`-5r -s -fpi`) has no O2 cell; a __CHK caller's best cell
    without -s still has none in any stage-2 cell."""
    cells = check.sweep2_cells(best_cell("-5r", "-s", "-fpi"))
    flags = [cell_flags for _, cell_flags in cells]
    o1 = [("-5r", letter, "-s", "-fpi") for letter in check.SWEEP2_LETTERS]
    o1.append(("-5r", "-of+", "-omiler", "-s", "-fpi"))
    assert flags[:9] == o1
    assert flags[9:13] == [("-5r", "-s", "-fpi", pack) for pack in ("-zp1", "-zp2", "-zp4", "-zp8")]
    assert flags[13:] == [("-5r", "-s", "-fpi", extra) for extra in ("-zm", "-fp3", "-fp5")]
    assert not [f for f in flags if set(f) & {"-ox", "-os", "-ot", "-oneatx"}]
    no_stack = [cell_flags for _, cell_flags in check.sweep2_cells(best_cell("-4r", "-ox", "-fpi"))]
    assert all("-s" not in cell_flags for cell_flags in no_stack)
    assert ("-4r", "-ox", "-od", "-fpi") in no_stack


def reloc_fails() -> FakeCompiler:
    return FakeCompiler(omf_object(callee="func_00010020_"))


@pytest.mark.parametrize(
    ("percent", "compiler", "reloc_ok", "runs"),
    [(90.0, FakeCompiler, True, True), (89.99, FakeCompiler, True, False),
     (95.0, reloc_fails, False, False)],
    ids=["90.0-runs", "89.99-not", "reloc-failed-not"],
)  # fmt: skip
def test_trigger_edges(env, percent, compiler, reloc_ok, runs):
    """D-15/DEC-03 adjacency, end to end: stage 2 runs when no stage-1 cell is perfect and the
    best one reaches 90.0 with its relocations passing."""
    report = run_near_miss(env, FakeObjdiff(percent), compiler())
    best = report.best[0]
    assert (best.percent, best.reloc_ok) == (percent, reloc_ok)
    assert (report.stage2 is not None) is runs
    assert (report.to_json()["stage2"] is not None) is runs


def sweep_cell(number: int, percent: float, *, reloc_ok: bool = True, differing: int = 0):
    return check.SweepCell(number, "10.6", ("-4r", "-s", "-fpi"), "", percent, reloc_ok, differing)


def test_trigger_edges_perfect_needs_zero_differing():
    """A stage-1 cell at 100.0 with one differing byte is not perfect: stage 2 still runs from it.
    (check's relocation check compares bytes too, so a compiled object cannot show this; the
    trigger is judged on the cells.) A perfect cell anywhere stops stage 2; so does a best cell
    whose relocations fail, and an empty or unmeasured stage 1."""
    near = sweep_cell(1, 100.0, differing=1)
    assert check.sweep2_trigger([near, sweep_cell(2, 91.0)]) == near
    assert check.sweep2_trigger([sweep_cell(1, 92.0), sweep_cell(2, 100.0)]) is None
    assert check.sweep2_trigger([sweep_cell(1, 90.0)]) == sweep_cell(1, 90.0)
    assert check.sweep2_trigger([sweep_cell(1, 89.99)]) is None
    assert check.sweep2_trigger([sweep_cell(1, 95.0, reloc_ok=False)]) is None
    assert check.sweep2_trigger([]) is None
    assert check.sweep2_trigger([check.SweepCell(1, "10.6", ("-4r",), check.NOT_INSTALLED)]) is None


def test_every_cell_rule_parses():
    """Every second-stage cell's one-rule text, for the best of any stage-1 cell, passes
    parse_cflags: each flag is _SAFE_FLAG-legal, one option and not wrapper-owned."""
    from reverseapoc.cflags import WRAPPER_OWNED, parse_cflags

    for version, flags in check.sweep_cells(chk=True):
        best = check.SweepCell(1, version, flags, "", 95.0, True, 1)
        for cell_version, cell_flags in check.sweep2_cells(best):
            spec = f"{check.SWEEP_COMPILER}@{cell_version}"
            text = check.SWEEP_RULE.format(spec=spec, flags=" ".join(cell_flags))
            (rule,) = parse_cflags(text, versions=check.SWEEP_VERSIONS)
            assert rule.flags == cell_flags
            assert not any(f.lower().startswith(WRAPPER_OWNED) for f in cell_flags)


# ---- 07-14 Task 3: the -zm spike (research A14) -------------------------------------------------

OTHER_CODE = bytes.fromhex("b801000000" "4040" "c3")  # mov eax, 1; inc eax twice; ret: 8 bytes
ZM_SOURCE = ("/* synthetic */\nint func_00010000(void) { return 0; }\n"
             "int func_00010010(void) { return 1; }\n")  # fmt: skip


def zm_object() -> bytes:
    """The -zm layout of our unit: each function in its own code segment (`<name>_TEXT`, class
    CODE), func_00010000_ in SEGDEF 1 calling func_00010010_ in SEGDEF 2 through a fixup to
    that segment, and the absolute load of _D_00020004 as before."""
    return module(
        "u_00010000",
        lnames("", f"{SYMBOL}_TEXT", "CODE", FLAT_LNAME, "func_00010010__TEXT"),
        segdef32(2, 3, len(GOOD_OURS)),
        segdef32(5, 3, len(OTHER_CODE)),
        grpdef(4),
        pubdef32(1, [(SYMBOL, 0)]),
        pubdef32(2, [("func_00010010_", 0)]),
        extdef("_D_00020004"),
        ledata32(1, 0, GOOD_OURS),
        fixupp32(to_segment(1, 2, relative=True), absolute(6, 1)),
        ledata32(2, 0, OTHER_CODE),
    )


def test_zm_object_accounting(env):
    """Research A14, settled on a synthetic object (no real -zm compile): check's unit accounting
    takes a -zm object, one code segment per function. defined_functions finds both functions,
    each in its own segment and sized to it, and account_unit accounts every row with no problem,
    so stage 2 includes -zm (SWEEP2_ZM, the M cell).

    The limit, pinned here too: a call into another function's own segment is a fixup to a
    module-local segment, which the relocation check refuses ("local segment reference"). A -zm
    cell of a function that calls a function of its own unit therefore fails its relocation
    check and is never a hit (relocs is out of this plan's scope, like account_unit)."""
    from reverseapoc.omf import read_object

    best = best_cell("-4r", "-ot", "-s", "-fpi")
    assert ("10.6", ("-4r", "-ot", "-s", "-fpi", "-zm")) in check.sweep2_cells(best)
    assert check.SWEEP2_ZM is True

    obj = read_object(zm_object())
    table = SymbolTable.build([ROW, OTHER, FAR], data_ranges=data_ranges(LE(env.data)))
    rows = [ROW, OTHER]
    defined = check.defined_functions(obj, rows, table)
    assert [(d.row, d.symbol, d.off, d.size) for d in defined] == [
        (ROW, SYMBOL, 0, len(GOOD_OURS)), (OTHER, "func_00010010_", 0, len(OTHER_CODE))]
    assert defined[0].segment.index != defined[1].segment.index
    account = check.account_unit(obj, rows, table, ZM_SOURCE)
    assert account.problems == () and account.stubs == ()
    assert [d.row for d in account.defined] == rows

    manifest = check.load_manifest(env.manifest)
    exe = check.load_exe(check.select_exe(manifest, STEM, env.manifest), orig_dir=env.orig,
                         manifest=env.manifest, config_root=env.config)  # fmt: skip
    ((d, reloc), _) = check.checked_functions(obj, rows, exe)
    assert d.row == ROW and not reloc.ok
    (problem,) = reloc.problems
    assert problem.startswith(f"0x{CODE_BASE + 1:08X}: ") and "local segment reference" in problem


# ---- original trailing filler kept (07-48) ------------------------------------------------------


def _filler_verdict(pair):
    from reverseapoc.relocs import check_function

    return check_function(
        pair.segment, off=0, size=len(pair.ours), row=pair.row, flat=pair.orig.flat,
        fixups=pair.orig.fixups, symbols=symbol_table(pair.row),
    )  # fmt: skip


def _function_check(pair, verdict):
    cmp = check.compare_bytes(pair.ours, pair.row, pair.orig.flat, verdict)
    return check.FunctionCheck(pair.row.name, pair.row.start, len(pair.ours), 100.0, verdict,
                               cmp.ok, cmp.differing, cmp.first_va)  # fmt: skip


def test_compare_bytes_ignores_every_relocated_field():
    """The placeholders of GOOD_OURS differ from GOOD_ORIGINAL only inside the call and load
    fields; masking ours' and theirs' fields (either side's set) hides them all, and an
    unmasked field counts each differing byte."""
    from reverseapoc.relocs import RelocResult

    flat = bytes(CODE_BASE) + GOOD_ORIGINAL
    both = RelocResult(True, (), frozenset({CALL_FIELD}), frozenset({LOAD_FIELD}))
    cmp = check.compare_bytes(GOOD_OURS, ROW, flat, both)
    assert (cmp.ok, cmp.differing, cmp.first_va) == (True, 0, None)
    call_only = RelocResult(True, (), frozenset({CALL_FIELD}), frozenset())
    cmp = check.compare_bytes(GOOD_OURS, ROW, flat, call_only)
    assert (cmp.ok, cmp.differing, cmp.first_va) == (False, 1, LOAD_FIELD)


def test_compare_bytes_without_kept_filler_counts_the_shortfall():
    pair = filler_pair()
    verdict = replace(_filler_verdict(pair), filler=0)
    cmp = check.compare_bytes(pair.ours, pair.row, pair.orig.flat, verdict)
    assert not cmp.ok
    assert cmp.differing == len(FILLER_TAIL)
    assert cmp.first_va == pair.row.start + len(pair.ours)


def test_compare_bytes_counts_kept_filler():
    pair = filler_pair()
    verdict = _filler_verdict(pair)
    assert verdict.ok and verdict.filler == len(FILLER_TAIL)
    cmp = check.compare_bytes(pair.ours, pair.row, pair.orig.flat, verdict)
    assert (cmp.ok, cmp.differing, cmp.first_va) == (True, 0, None)


def test_function_check_reports_kept_filler():
    pair = filler_pair()
    fn = _function_check(pair, _filler_verdict(pair))
    assert fn.filler == 9
    assert "bytes ok, 9 bytes of trailing filler kept" in fn.format()[0]
    assert fn.to_json()["bytes"]["filler"] == 9
    assert fn.ok


def test_function_check_without_filler_reports_bytes_ok():
    pair = filler_pair(b"", body=bytes.fromhex("b801000000" "40" "c3"))  # no tail at all
    fn = _function_check(pair, _filler_verdict(pair))
    line = fn.format()[0]
    assert "bytes ok" in line and "trailing filler" not in line
    assert fn.to_json()["bytes"]["filler"] == 0
    assert fn.filler == 0


# ---- the objdiff target of a filler-accepted row (07-48, branch B) ------------------------------


def _filler_env(env: Env) -> FunctionRow:
    """`env` with ROW grown to CODE_BASE + 0x10: the original holds GOOD_ORIGINAL then
    GOOD_FILLER_TAIL; our object stays GOOD_OURS (11 bytes). Returns the grown row."""
    row = replace(ROW, end=CODE_BASE + len(GOOD_ORIGINAL) + len(GOOD_FILLER_TAIL))
    data = original({CODE_BASE: GOOD_ORIGINAL + GOOD_FILLER_TAIL},
                    page1=le_off32(LOAD_FIELD, 0x4)).data  # fmt: skip
    (env.orig / EXE).write_bytes(data)
    write_manifest(env.manifest, {EXE: data})
    write_functions_csv(env.config / STEM / "functions.csv", [row, OTHER, FAR], EXE)
    return row


def _target_rows(monkeypatch) -> list[list[FunctionRow]]:
    """Each rows argument check passes to build_target, recorded around the real one."""
    calls: list[list[FunctionRow]] = []
    real = check.build_target

    def recording(le, rows, *args, **kwargs):
        calls.append(list(rows))
        return real(le, rows, *args, **kwargs)

    monkeypatch.setattr(check, "build_target", recording)
    return calls


def test_check_source_keeps_full_rows_without_kept_filler(env, monkeypatch):
    calls = _target_rows(monkeypatch)
    exact = run_check(env)  # ROW is exactly our length
    assert exact.ok, exact.format()
    assert ROW in calls[0]
    row = _filler_env(env)
    calls.clear()
    failed = run_check(env, compiler=FakeCompiler(omf_object(callee="func_00010020_")))
    (fn,) = failed.functions
    assert not fn.reloc.ok  # a failed check keeps nothing: its target row stays whole
    assert row in calls[0]


def test_check_source_cuts_the_target_at_kept_filler(env, monkeypatch):
    calls = _target_rows(monkeypatch)
    row = _filler_env(env)
    result = run_check(env)
    (fn,) = result.functions
    assert fn.reloc.ok and fn.filler == len(GOOD_FILLER_TAIL), fn.reloc.problems
    cut = replace(row, end=row.start + len(GOOD_OURS))
    assert cut in calls[0] and row not in calls[0]
    assert result.ok, result.format()


def test_function_check_keeps_no_filler_on_a_failed_verdict():
    """07-48 review: a verdict that failed lands nothing, so the report never says filler is
    kept; it still names the filler the length rule accepted."""
    pair = filler_pair()
    good = _filler_verdict(pair)
    failed = replace(good, ok=False, problems=("0x00010000: planted",))
    line = _function_check(pair, failed).format()[0]
    assert "9 bytes of trailing filler" in line
    assert "kept" not in line
    assert "kept" in _function_check(pair, good).format()[0]


def test_sweep_cuts_the_target_at_kept_filler(env, monkeypatch):
    """07-48 review: sweep scores a filler-accepted cell against the row cut at our length,
    as check does, so a cell check would pass reaches objdiff 100 (flags `_perfect`)."""
    calls = _target_rows(monkeypatch)
    row = _filler_env(env)
    report = run_sweep(env, FakeCompiler())
    cut = replace(row, end=row.start + len(GOOD_OURS))
    assert any(cut in rows for rows in calls), calls
    assert all(cell.reloc_ok for cell in report.cells if cell.measured)


def test_check_source_drops_a_stale_target(env, monkeypatch):
    """07-48 review: the target is written after the relocation check, so a run that raises
    before it must not leave an earlier run's (cut) target beside its fresh base."""
    _filler_env(env)
    assert run_check(env).ok
    target = check.UnitPaths.of(check.object_root(env.build, check.CompileOptions()),
                                STEM, UNIT).target  # fmt: skip
    assert target.is_file()

    def boom(*args, **kwargs):
        raise check.CheckError("planted")

    monkeypatch.setattr(check, "with_relocs", boom)
    with pytest.raises(check.CheckError, match="planted"):
        run_check(env)
    assert not target.exists()


# ---- 261107-qzx: a view check reuses a sibling's object while its stamp is fresh ----

TWO_EXE = "TWO.EXE"
TWO_STEM = "two"
VIEW_CFLAGS = "*  wcc386@10.6  -4r -s -fpi\n"
VIEW_PARTS = ("build", "driver", "run1", STEM, "func_00010000", "attempt-1", "view")
BOTH = [(STEM, f"{UNIT}.c"), (TWO_STEM, f"{UNIT}.c")]


class StampingCompiler(FakeCompiler):
    """FakeCompiler plus the provenance stamp compile_source writes after a successful compile,
    computed with compiler's public functions from the call's own cflags, manifest, root and
    rule path."""

    def __call__(self, src, obj, **kwargs):
        result = super().__call__(src, obj, **kwargs)
        if not self.ok:
            return result
        files = {"cflags": kwargs["cflags"], "manifest": kwargs["manifest"],
                 "root": kwargs["root"]}  # fmt: skip
        rule = source_rule(src, **files, rule_path=kwargs["rule_path"])
        doc = provenance(rule, src, Path(obj).read_bytes(), **files)
        provenance_path(obj).write_text(json.dumps(doc), encoding="utf-8")
        return result


@pytest.fixture
def two_exes(tmp_path, monkeypatch):
    """SYN.EXE and TWO.EXE, each with unit u_00010000 and the same source, standing in for the
    committed tree as the env fixture does."""
    env = make_env(tmp_path, exes=(EXE, TWO_EXE), with_units=(EXE, TWO_EXE))
    check._configure()
    monkeypatch.setattr(check, "DEFAULT_SRC", env.src)
    monkeypatch.setattr(check, "DEFAULT_CONFIG", env.config)
    monkeypatch.setattr(check, "REPO_ROOT", env.root)
    return env


def make_view(env: Env) -> Path:
    """A D-24 view of the env: src/ and config/ copied, include/common.h, and a one-rule
    config/cflags.txt."""
    view = env.root.joinpath(*VIEW_PARTS)
    shutil.copytree(env.src, view / "src")
    shutil.copytree(env.config, view / "config")
    (view / "include").mkdir()
    (view / "include" / "common.h").write_text("#define COMMON 1\n", encoding="utf-8")
    (view / "config" / "cflags.txt").write_text(VIEW_CFLAGS, encoding="utf-8")
    return view


def view_roots(view: Path) -> dict[str, Path]:
    """The five roots attempt._view_argv passes, as check_unit keywords."""
    return {"src_root": view / "src", "config_root": view / "config",
            "build_dir": view / "build", "cflags": view / "config" / "cflags.txt",
            "log": view / "build" / "logs" / "cc.log"}  # fmt: skip


def view_argv(env: Env, view: Path) -> list[str]:
    roots = view_roots(view)
    options = {"--orig": env.orig, "--manifest": env.manifest, "--config": roots["config_root"],
               "--src": roots["src_root"], "--build": roots["build_dir"],
               "--cflags": roots["cflags"], "--log": roots["log"]}  # fmt: skip
    return [part for option, path in options.items() for part in (option, str(path))]


def compiled(compiler: FakeCompiler) -> list[tuple[str, str]]:
    """(exe stem, file name) per compile."""
    return [(src.parent.name, src.name) for src, _, _ in compiler.calls]


def assert_both_land(out: str) -> None:
    doc = json.loads(out)
    assert [(s["exe"], s["ok"], s["landed"]) for s in doc["splice"]] == [
        (EXE, True, 1), (TWO_EXE, True, 1)]  # fmt: skip


def test_view_check_reuses_an_unchanged_sibling(two_exes, monkeypatch, capsys):
    """A second check of the same view (attempt's five roots, through the CLI) compiles only
    the claimed unit: the sibling's object is fresh by its stamp, so it lands as stored."""
    view = make_view(two_exes)
    argv = ["check", f"{STEM}/{UNIT}", *view_argv(two_exes, view), "--json"]
    first = StampingCompiler()
    patch_tools(monkeypatch, compiler=first)
    assert cli_main(argv) == 0
    assert_both_land(capsys.readouterr().out)
    sources = [view / "src" / stem / name for stem, name in BOTH]
    assert [src for src, _, _ in first.calls] == sources

    second = StampingCompiler()
    patch_tools(monkeypatch, compiler=second)
    assert cli_main(argv) == 0
    assert_both_land(capsys.readouterr().out)
    assert compiled(second) == [(STEM, f"{UNIT}.c")]


def view_check(env: Env, compiler: FakeCompiler, **roots):
    """check_unit of the claimed unit with `roots` (check_unit keywords) over the env's."""
    return check.check_unit(STEM, UNIT, **{**env.kwargs(), **roots}, compile_fn=compiler,
                            objdiff_runner=FakeObjdiff())  # fmt: skip


def assert_all_ok(result) -> None:
    assert result.ok, result.format()
    assert [(s.exe, s.ok, len(s.result.landed)) for s in result.splices] == [
        (EXE, True, 1), (TWO_EXE, True, 1)]  # fmt: skip


def sibling_object(view: Path) -> Path:
    return view / "build" / check.CUSTOM_ROOT / TWO_STEM / "obj" / f"{UNIT}.obj"


def _append(path: Path, text: str) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(text)


def manifest_copy(env: Env) -> Path:
    return env.root / "watcom.toml"


def no_setup(env: Env) -> dict:
    return {}


def with_manifest_copy(env: Env) -> dict:
    shutil.copyfile(DEFAULT_WATCOM_MANIFEST, manifest_copy(env))
    return {"watcom_manifest": manifest_copy(env)}


SIBLING_RULE = f"src/{TWO_STEM}/{UNIT}.c"


def edit_source(env: Env, view: Path) -> None:
    _append(view / "src" / TWO_STEM / f"{UNIT}.c", "/* edited */\n")


def edit_rule(env: Env, view: Path) -> None:
    _append(view / "config" / "cflags.txt", f"{SIBLING_RULE}  wcc386@10.6  -4r -s -fpi -ot\n")


def edit_compiler(env: Env, view: Path) -> None:
    _append(view / "config" / "cflags.txt", f"{SIBLING_RULE}  wcc386@10.5  -4r -s -fpi\n")


def edit_table(env: Env, view: Path) -> None:
    _append(view / "config" / "cflags.txt", "# comment\n")  # the rule is unchanged


def edit_header(env: Env, view: Path) -> None:
    _append(view / "include" / "common.h", "#define EDITED 1\n")


def edit_manifest(env: Env, view: Path) -> None:
    _append(manifest_copy(env), "# edited\n")


def edit_object(env: Env, view: Path) -> None:
    # Reusing this object would be refused by the relocation check, so `ok` proves a recompile.
    sibling_object(view).write_bytes(omf_object(callee="func_00010020_"))


def delete_stamp(env: Env, view: Path) -> None:
    provenance_path(sibling_object(view)).unlink()


def tear_stamp(env: Env, view: Path) -> None:
    provenance_path(sibling_object(view)).write_text("{torn", encoding="utf-8")


CHANGES = {"source": (no_setup, edit_source), "rule": (no_setup, edit_rule),
           "compiler": (no_setup, edit_compiler), "table": (no_setup, edit_table),
           "header": (no_setup, edit_header), "manifest": (with_manifest_copy, edit_manifest),
           "object": (no_setup, edit_object), "stamp-missing": (no_setup, delete_stamp),
           "stamp-torn": (no_setup, tear_stamp)}  # fmt: skip


@pytest.mark.parametrize("case", list(CHANGES))
def test_view_check_recompiles_a_changed_sibling(two_exes, case):
    """Anything the sibling's stamp records that changed since run 1 (its source, its rule's
    flags or compiler, the cflags table, a view header, the Watcom manifest, its object, its
    stamp) makes run 2 compile it again; the stored object never lands."""
    setup, change = CHANGES[case]
    view = make_view(two_exes)
    roots = {**view_roots(view), **setup(two_exes)}
    assert_all_ok(view_check(two_exes, StampingCompiler(), **roots))
    change(two_exes, view)
    second = StampingCompiler()
    assert_all_ok(view_check(two_exes, second, **roots))
    assert compiled(second) == BOTH


def committed_tree(env: Env) -> dict:
    return {}


def flags_copy(env: Env) -> dict:
    return {"src_root": view_tree(env, "build", "flags", "p1", include=False)}


def driver_not_view(env: Env) -> dict:
    return {"src_root": view_tree(env, "build", "driver", "run1", "notview")}


@pytest.mark.parametrize("tree", [committed_tree, flags_copy, driver_not_view],
                         ids=["committed", "flags-copy", "driver-not-view"])  # fmt: skip
def test_check_outside_a_view_compiles_every_sibling(two_exes, tree):
    """Only a D-24 view reuses: the committed src/ (plain check, `gate EXE/UNIT`, `gate --all`),
    a flag re-gate's copy and a driver tree that is no view compile every unit on every check,
    though every stamp is fresh."""
    roots = tree(two_exes)
    assert_all_ok(view_check(two_exes, StampingCompiler(), **roots))
    second = StampingCompiler()
    assert_all_ok(view_check(two_exes, second, **roots))
    assert compiled(second) == BOTH


def test_view_reuse_reads_the_object_once(two_exes, monkeypatch):
    """Fix round 2, N3, for a reused object: the bytes the stamp check hashes are the bytes
    parsed and landed."""
    view = make_view(two_exes)
    roots = view_roots(view)
    assert_all_ok(view_check(two_exes, StampingCompiler(), **roots))
    obj = sibling_object(view)
    reads = []
    real = Path.read_bytes

    def counting(self):
        if self == obj:
            reads.append(self)
        return real(self)

    monkeypatch.setattr(Path, "read_bytes", counting)
    second = StampingCompiler()
    assert_all_ok(view_check(two_exes, second, **roots))
    assert compiled(second) == [(STEM, f"{UNIT}.c")]
    assert len(reads) == 1


# ---- 2026-12-25: a view's first check takes a sibling's object from the main build ----


def main_object(env: Env) -> Path:
    """Where ninja and a committed-tree check build the sibling (build/<exe>/obj)."""
    return env.root / "build" / TWO_STEM / "obj" / f"{UNIT}.obj"


def seed_main_build(env: Env, view: Path, roots: dict) -> None:
    """The sibling's object and stamp, compiled from the view's bytes, in the main build only:
    a fresh view of an unchanged tree, before its first check."""
    assert_all_ok(view_check(env, StampingCompiler(), **roots))
    obj, seed = sibling_object(view), main_object(env)
    seed.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(obj, seed)
    shutil.move(provenance_path(obj), provenance_path(seed))


def test_first_view_check_takes_an_unchanged_sibling_from_the_main_build(two_exes):
    """Run 20261225-spend: 40 first checks compiling all 233 units each ran past the wrapper's
    time limit. The main build's object of an unchanged unit lands instead of a compile."""
    view = make_view(two_exes)
    roots = view_roots(view)
    seed_main_build(two_exes, view, roots)
    first = StampingCompiler()
    assert_all_ok(view_check(two_exes, first, **roots))
    assert compiled(first) == [(STEM, f"{UNIT}.c")]


def edit_main_object(env: Env, view: Path) -> None:
    # Reusing this object would be refused by the relocation check, so `ok` proves a compile.
    main_object(env).write_bytes(omf_object(callee="func_00010020_"))


def delete_main_stamp(env: Env, view: Path) -> None:
    provenance_path(main_object(env)).unlink()


def tear_main_stamp(env: Env, view: Path) -> None:
    provenance_path(main_object(env)).write_text("{torn", encoding="utf-8")


MAIN_CHANGES = {**CHANGES, "object": (no_setup, edit_main_object),
                "stamp-missing": (no_setup, delete_main_stamp),
                "stamp-torn": (no_setup, tear_main_stamp)}  # fmt: skip


@pytest.mark.parametrize("case", list(MAIN_CHANGES))
def test_first_view_check_compiles_a_sibling_the_main_build_does_not_match(two_exes, case):
    """Any stamped input that differs between the main build and the view (or a changed object,
    a missing or torn stamp) makes the view compile the unit, as before."""
    setup, change = MAIN_CHANGES[case]
    view = make_view(two_exes)
    roots = {**view_roots(view), **setup(two_exes)}
    seed_main_build(two_exes, view, roots)
    change(two_exes, view)
    first = StampingCompiler()
    assert_all_ok(view_check(two_exes, first, **roots))
    assert compiled(first) == BOTH


@pytest.mark.parametrize("tree", [flags_copy, driver_not_view], ids=["flags-copy", "not-view"])
def test_only_a_view_takes_objects_from_the_main_build(two_exes, tree):
    """A flag re-gate's copy and a driver tree that is no view still compile every unit when the
    main build holds a fresh object of each."""
    assert_all_ok(view_check(two_exes, StampingCompiler()))
    assert main_object(two_exes).is_file()
    first = StampingCompiler()
    assert_all_ok(view_check(two_exes, first, **tree(two_exes)))
    assert compiled(first) == BOTH


# ---- 261109-gzv: the window of ours beside the original's at the first difference -----------

DIFFERING_OURS = GOOD_OURS[:-1] + b"\x40"  # the final ret made `inc eax`: never filler (not 90)
WINDOW_BASE = 0x10000
NO_RELOC = check.RelocResult(False, (), frozenset(), frozenset())
INC = {0x40: "eax", 0x41: "ecx", 0x42: "edx"}  # one-byte `inc r32`, made-up code


def _window(ours: bytes, original: bytes, first_va: int, reloc=NO_RELOC):
    row = FunctionRow(WINDOW_BASE, WINDOW_BASE + len(original), "func_00010000", "game", UNIT,
                      "call")  # fmt: skip
    return check.difference_window(ours, row, bytes(WINDOW_BASE) + original, reloc, first_va)


def _cell(cell) -> tuple[int, str, str, bool] | None:
    return None if cell is None else (cell.va, cell.mnemonic, cell.operands, cell.relocated)


def _inc(va: int, code: int) -> tuple[int, str, str, bool]:
    return (va, "inc", INC[code], False)


def test_window_check_json_and_attempt_summary(env, monkeypatch, capsys):
    """The tracer: a synthetic differing object -> check's verdict as before -> functions[].window
    in check --json -> attempt's printed block."""
    from reverseapoc import attempt

    compiler = FakeCompiler(omf_object(code=DIFFERING_OURS))
    result = run_check(env, compiler)
    (fn,) = result.functions
    assert result.exit_code == check.EXIT_MISMATCH
    assert (fn.bytes_ok, fn.differing, fn.first_va) == (False, 1, CODE_BASE + 10)
    assert fn.objdiff_percent == 100.0  # FakeObjdiff's score: the window never feeds it
    assert fn.reloc.problems == ("0x0001000A: first of 1 differing bytes outside the relocated "
                                 "fields",)  # fmt: skip
    assert [row.first for row in fn.window] == [False, False, True]
    assert [row.ours.va for row in fn.window] == [CODE_BASE, CODE_BASE + 5, CODE_BASE + 10]
    assert [row.original.va for row in fn.window] == [CODE_BASE, CODE_BASE + 5, CODE_BASE + 10]
    assert [(r.ours.relocated, r.original.relocated) for r in fn.window] == [
        (True, True), (True, True), (False, False)]  # fmt: skip
    assert _cell(fn.window[2].ours) == (CODE_BASE + 10, "inc", "eax", False)
    assert _cell(fn.window[2].original) == (CODE_BASE + 10, "ret", "", False)

    patch_tools(monkeypatch, compiler)
    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv(), "--json"]) == 1
    doc = json.loads(capsys.readouterr().out)
    (fn_doc,) = doc["functions"]
    assert fn_doc["window"] == [row.to_json() for row in fn.window]
    for row in fn_doc["window"]:
        assert set(row) == {"first", "ours", "original"}
        assert set(row["ours"]) == set(row["original"]) == {"va", "mnemonic", "operands",
                                                            "relocated"}  # fmt: skip
    assert set(fn_doc["bytes"]) == {"ok", "differing", "first_va", "filler", "regions"}
    lines = attempt._check_summary(doc)
    assert "    first difference at 0x0001000A: ours | original" in lines
    (first,) = [line for line in lines if line.startswith("    > ")]
    assert first.startswith("    > 0x0001000A  inc eax")
    assert first.split(" | ")[1] == "0x0001000A  ret"


def test_window_is_empty_when_the_bytes_match(env):
    (fn,) = run_check(env).functions
    assert fn.window == ()
    fn_doc = fn.to_json()
    assert fn_doc["window"] == []
    assert set(fn_doc["bytes"]) == {"ok", "differing", "first_va", "filler", "regions"}


def test_window_holds_three_before_and_four_after():
    ours = bytes([0x40] * 6 + [0x41] + [0x40] * 5 + [0xC3])
    original = bytes([0x40] * 6 + [0x42] + [0x40] * 5 + [0xC3])
    window = _window(ours, original, WINDOW_BASE + 6)
    assert len(window) == check.WINDOW_BEFORE + 1 + check.WINDOW_AFTER == 8
    assert [row.first for row in window] == [False] * 3 + [True] + [False] * 4
    assert _cell(window[3].ours) == _inc(WINDOW_BASE + 6, 0x41)
    assert _cell(window[3].original) == _inc(WINDOW_BASE + 6, 0x42)
    for row in window[:3] + window[4:]:
        assert _cell(row.ours) == _cell(row.original)
    assert [row.ours.va for row in window] == list(range(WINDOW_BASE + 3, WINDOW_BASE + 11))


def test_window_clips_at_the_function_start():
    ours = bytes([0x40, 0x41, 0x40, 0x40, 0x40, 0x40, 0x40, 0xC3])
    original = bytes([0x40, 0x42, 0x40, 0x40, 0x40, 0x40, 0x40, 0xC3])
    window = _window(ours, original, WINDOW_BASE + 1)
    assert [row.first for row in window] == [False, True, False, False, False, False]
    assert window[0].ours.va == WINDOW_BASE


def test_window_when_ours_is_shorter():
    original = bytes([0x40] * 12 + [0xC3])
    ours = original[:-3]
    window = _window(ours, original, WINDOW_BASE + len(ours))
    first = [row.first for row in window].index(True)
    assert first == 3
    assert all(row.ours is not None for row in window[:first])
    assert all(_cell(row.ours) == _cell(row.original) for row in window[:first])
    assert all(row.ours is None for row in window[first:])
    assert window[first].original.va == WINDOW_BASE + len(ours)
    assert window[-1].original.mnemonic == "ret"


def test_window_when_ours_is_longer():
    original = bytes([0x40] * 4 + [0xC3])
    ours = original + bytes([0x40, 0x40])
    window = _window(ours, original, WINDOW_BASE + len(original))
    (first,) = [row for row in window if row.first]
    assert first.original is None
    assert _cell(first.ours) == _inc(WINDOW_BASE + len(original), 0x40)
    assert window[-1].original is None and window[-1].ours is not None


def test_window_marks_relocated_instructions_on_both_sides():
    """An instruction over a field of either side is relocated on both: the union mask
    compare_bytes ignores (batch.tokens' rule)."""
    ours = bytes.fromhex("b800000000" "40" "c3")  # mov eax, imm32 with a placeholder
    original = bytes.fromhex("b807000000" "41" "c3")
    reloc = check.RelocResult(True, (), frozenset({WINDOW_BASE + 1}), frozenset())
    window = _window(ours, original, WINDOW_BASE + 5, reloc)
    assert [row.first for row in window] == [False, True, False]
    assert (window[0].ours.mnemonic, window[0].original.mnemonic) == ("mov", "mov")
    assert window[0].ours.relocated and window[0].original.relocated
    assert not any(cell.relocated for row in window[1:] for cell in (row.ours, row.original))


def test_window_defaults_for_an_eight_argument_function_check():
    fn = check.FunctionCheck("func_00010000", CODE_BASE, 11, 100.0, NO_RELOC, True, 0, None)
    assert fn.window == ()
    assert fn.to_json()["window"] == []


# ---- 07.2-05: differing bytes per 0x100 region, the region board's input (999.7) ----

REGION_BASE = 0x10000
CLEAN = check.RelocResult(True, (), frozenset(), frozenset())
REGION_BODY = bytes([0x40] * 0x300)  # three regions of made-up `inc eax`


def _flipped(original: bytes, *offsets: int) -> bytes:
    """`original` with the byte at each offset changed."""
    ours = bytearray(original)
    for offset in offsets:
        ours[offset] ^= 0xFF
    return bytes(ours)


def _regions(ours: bytes, original: bytes = REGION_BODY, reloc=CLEAN) -> tuple[int, ...]:
    """compare_bytes' regions of `ours` against a row holding `original`; every call also
    checks that the regions sum to the differing count."""
    row = FunctionRow(REGION_BASE, REGION_BASE + len(original), "func_00010000", "game", UNIT,
                      "call")  # fmt: skip
    cmp = check.compare_bytes(ours, row, bytes(REGION_BASE) + original, reloc)
    assert sum(cmp.regions) == cmp.differing
    return cmp.regions


def test_board_region_is_0x100_bytes():
    assert check.BOARD_REGION_BYTES == 0x100


def test_regions_count_differences_per_0x100():
    assert _regions(_flipped(REGION_BODY, 0x10, 0x110, 0x111)) == (1, 2, 0)
    assert _regions(REGION_BODY) == (0, 0, 0)


def test_regions_ignore_relocated_fields():
    field = REGION_BASE + 0x104  # one made-up field of ours: 0x104..0x107 are not compared
    reloc = check.RelocResult(True, (), frozenset({field}), frozenset())
    assert _regions(_flipped(REGION_BODY, 0x10, 0x105), reloc=reloc) == (1, 0, 0)


def test_regions_count_a_short_body():
    """The 0x180 missing bytes count where ours ends (0x80 of region 1) and in region 2."""
    ours = _flipped(REGION_BODY[:0x180], 0x20, 0x120)
    assert _regions(ours) == (1, 1 + 0x80, 0x100)


def test_regions_count_a_long_body():
    assert _regions(REGION_BODY + bytes([0x40] * 0x10)) == (0, 0, 0, 0x10)
    assert _regions(REGION_BODY + bytes([0x40] * 0x110)) == (0, 0, 0, 0x100, 0x10)


def test_regions_count_kept_filler_as_ours():
    kept = replace(CLEAN, filler=0x10)
    assert _regions(REGION_BODY[:0x2F0], reloc=kept) == (0, 0, 0)
    assert _regions(REGION_BODY[:0x2F0]) == (0, 0, 0x10)


def test_regions_in_json(env):
    (fn,) = run_check(env).functions
    regions = fn.to_json()["bytes"]["regions"]
    assert regions == [0] and all(type(count) is int for count in regions)
    differing = check.FunctionCheck("func_00010000", CODE_BASE, 0x300, 100.0, NO_RELOC, False, 3,
                                    CODE_BASE + 0x10, regions=(1, 2, 0))  # fmt: skip
    assert differing.to_json()["bytes"]["regions"] == [1, 2, 0]
    assert sum(differing.regions) == differing.differing


def test_check_records_the_shape_of_ours_and_the_original(env, monkeypatch, capsys):
    """Todo structure-first-large-functions: code length, blocks and branches of each side,
    as structure.shape counts them over that side's relocated fields; counts only, no byte."""
    from reverseapoc import structure

    result = run_check(env)
    (fn,) = result.functions
    ours, theirs = fn.shape
    assert ours == structure.shape(GOOD_OURS, CODE_BASE, fn.reloc.ours)
    assert theirs.blocks == ours.blocks and theirs.branches == ours.branches
    patch_tools(monkeypatch)
    assert cli_main(["check", f"{STEM}/{UNIT}", *env.argv(), "--json"]) == 0
    (fn_doc,) = json.loads(capsys.readouterr().out)["functions"]
    assert fn_doc["shape"] == {"ours": ours.to_json(), "original": theirs.to_json()}


def test_check_json_reports_compile_land_diff(env):
    doc = run_check(env).to_json()
    assert set(doc["timings"]) == {"compile", "land", "diff"}
    assert all(isinstance(v, float) and v >= 0 for v in doc["timings"].values())


# ---- rule 1b (owner ruling 2026-12-08): our own alignment filler past the row ----------------
#
# Ours is FILLER_BODY + FILLER_TAIL; the original row is FILLER_BODY alone, followed by the same 9
# bytes up to the next row at the 16-aligned SURPLUS_NEXT. The next row may be another unit's, so
# check takes it from every row of the EXE (`exe.rows`), not the unit's.

SURPLUS_NEXT = CODE_BASE + 0x40
SURPLUS_ROW = game_row(SURPLUS_NEXT - len(FILLER_BODY) - len(FILLER_TAIL),
                       SURPLUS_NEXT - len(FILLER_TAIL))  # fmt: skip
OTHER_UNIT_ROW = replace(game_row(SURPLUS_NEXT, SURPLUS_NEXT + 8), unit="other")


def _surplus_check(all_rows):
    orig = original({SURPLUS_ROW.start: FILLER_BODY + FILLER_TAIL})
    module_ = our_module(FILLER_BODY + FILLER_TAIL,
                         publics=[(f"{SURPLUS_ROW.name}_", 0)])  # fmt: skip
    exe = SimpleNamespace(rows=tuple(all_rows), flat=orig.flat, fixups=tuple(orig.fixups),
                          symbols=symbol_table(*all_rows))  # fmt: skip
    ((d, reloc),) = check.checked_functions(module_, [SURPLUS_ROW], exe)
    return d, reloc, orig


def test_surplus_passes_check_against_the_next_row_of_another_unit():
    d, reloc, orig = _surplus_check([SURPLUS_ROW, OTHER_UNIT_ROW])
    assert reloc.ok, reloc.problems
    assert reloc.surplus == len(FILLER_TAIL) and reloc.filler == 0
    assert len(d.ours) == len(FILLER_BODY) + len(FILLER_TAIL)
    assert check.compare_bytes(d.ours, SURPLUS_ROW, orig.flat, reloc).ok


def test_surplus_is_refused_when_no_row_follows():
    _, reloc, _ = _surplus_check([SURPLUS_ROW])
    assert not reloc.ok
    assert any("ours is longer than the row" in p for p in reloc.problems), reloc.problems


def test_surplus_objdiff_target_runs_to_our_end():
    """objdiff compares our whole symbol, filler included, with the original's identical bytes:
    the target row runs to our end (never past the next row, rule 1b (c))."""
    d, reloc, _ = _surplus_check([SURPLUS_ROW, OTHER_UNIT_ROW])
    (target,) = check._target_rows([SURPLUS_ROW], [(d, reloc)])
    assert target.end == SURPLUS_ROW.end + len(FILLER_TAIL) == SURPLUS_NEXT


def test_surplus_lands_the_row_only():
    """land patches the row's bytes; the surplus keeps the original's, proven equal (rule 1b)."""
    d, reloc, orig = _surplus_check([SURPLUS_ROW, OTHER_UNIT_ROW])
    fn = check.landed_function(d, reloc)
    assert fn.ours == FILLER_BODY
    assert build_patch(fn, orig.flat) == FILLER_BODY
