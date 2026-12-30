"""`reverseapoc gate`: the only writer of config/<exe>/status.csv (D-21) and the zero-regression
gate the driver runs before every commit (D-24, AGT-06).

`gate EXE/UNIT [EXE/UNIT ...]` runs `check` (check.check_unit) for each target. Only when every
check exits 0 and the cross-check passes does it write `matched` rows (status.py) for every
function the targets define: best_percent 100.00, the LF-normalised SHA-256 of the unit file
(taken before and after the check, so a file edited while it ran is refused), `--attempts N`
(0 = by hand) and today's UTC date. `--attempts START=N` (repeatable, START in hex; owner ruling
R1, 2026-11-21) gives the newly matched function at START its own count instead, so flags
approve records each function's own hitting attempt: a START no gated unit defines, or one two
gated EXEs define, is refused. A unit gated again keeps the attempts and date of its
matched rows; only their source_sha256, and their name when symbols.csv renames the start, are
rewritten (ruling F29, fix round 1): a matched row is keyed by (EXE, start). The targets are all
or nothing: one failure writes no row of any (ruling F1), and each unit file is hashed again
just before the write. gate (and gate --all) compiles only the committed src tree: it writes the
public status.csv, so a non-default --src is for --partial only. A gated unit with matched rows
whose C now defines none of its functions (every match reverted to INCLUDE_ASM) is a mismatch,
exit 1, without running check.

The cross-check (`cross_check`, D-24): for each EXE, the row starts check's land step landed
must equal status.csv's matched starts plus the functions the gated units now define. That
catches what the whole-EXE SHA-1 cannot: a match reverted to INCLUDE_ASM (its original bytes
land again, the SHA-1 still matches, but the start is missing from the landed set), a compiled
unit nobody gated, and a matched row whose function moved to another unit.

The #pragma / inline-asm scan (CLAUDE.md hard rule, owner ruling 2026-11-19): every harness
(Claude Code, Codex, agy, Copilot, twins, flags) lands through gate, but only Claude Code runs the
PreToolUse hook. So gate and gate --all run the hook's own scan (hooks.asm_problem, no second
copy): each gated unit file under the matching layer's strict rule (any #pragma, `_asm`,
`__asm`, `_Pragma`), every header in include/ under the always layer's lax rule (watcom_compat.h's
clang #pragma and common.h's `##` stay allowed). A refused file is a mismatch naming the file and
line; gate runs no check and writes nothing.

`gate --all` re-proves every matched function without writing: check_source for each unit
with matched rows, then ONE land_all (never check_unit per unit, which would recompile every
unit for each one), the cross-check, and both SHA-1s through ExeLand.ok. It also compares each
matched row's source_sha256 with the unit file, and reports a unit whose C defines none of its
functions any more without compiling it (so the land lands nothing of it).

`gate EXE/UNIT --partial --src FILE` scores a saved attempt (the driver's best C) with
check_source, never landing it: its compile goes to build/check-custom (the saved file's
directory is a non-default src root, DI-06 part b, ruling F7), so ninja's objects are never
touched. Every function of the unit that is not matched and scores above 0% gets a `partial`
row with that percent and the saved file's SHA-256; an existing partial row with a higher (or
equal) percent is kept, with the larger attempts count. A matched row is never touched, and a
saved file with D-12 account problems writes nothing.

After a passing `gate EXE/UNIT` has written status.csv, gate rewrites decomphub.progress.json
(D-21, D-29) next to the config root (config_root.parent, ruling F8: the repo root for the
default config/, a tmp root in tests) with tools/progress.py's derivation from the tables it just
wrote, through fileio.write_atomic, and its text and --json output name the feed to commit with
status.csv. progress.py is a stdlib script, loaded by path once (functools.cache, like
check._configure), so gate and the D-22 drift test share one derivation. Before any table is
written, progress.py derives the tables as they will be, in memory: a table it would refuse
stops the gate with nothing written. --partial and --all do not touch the feed: partial rows do
not enter its figures.

On any mismatch gate writes nothing and exits 1; on a tool error (CheckError, StatusError, the
CLI's tool errors) it exits 2 and writes nothing, except when an OS error strikes after a table
was written (the second EXE's status.csv, or the feed after the tables): its message then names
every table already written, so config/ is restored before anything is committed. No flag,
environment variable or helper writes a matched row without a passing check: the verdict is
check's own, in the container, never an agent's transcript (D-24, AGT-01).
"""

from __future__ import annotations

import dataclasses
import functools
import importlib.util
import sys
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from types import ModuleType
from typing import Any

# check_unit, check_source, land_all, load_exe and compile_source are looked up at call time
# (`check_fn or check_unit`), so a test can stand a fake in for each.
from . import check as _check  # DEFAULT_SRC, read at call time (tests stand a tree in)
from . import hooks, unitdefs
from .cflags import DEFAULT_CFLAGS
from .check import (
    EXIT_MISMATCH,
    EXIT_OK,
    SOURCE_SUFFIX,
    CheckError,
    CheckResult,
    CompileOptions,
    ExeLand,
    FunctionCheck,
    SourceCheck,
    check_source,
    check_unit,
    default_objdiff_runner,
    exe_stem,
    land_all,
    load_exe,
    object_root,
    read_source,
    select_exe,
    source_marks,
    unit_rule_path,
)
from .compiler import INCLUDE_DIR, compile_source
from .fileio import write_atomic
from .functions import (
    KIND_GAME,
    KIND_THUNK,
    FunctionRow,
    _address,
    read_functions_csv,
    read_symbols_csv,
)
from .status import (
    MATCHED,
    PARTIAL,
    PERCENT_MAX,
    StatusRow,
    check_name,
    format_percent,
    format_status,
    lf_sha256,
    read_status,
    round_percent,
    status_path,
    write_status,
)
from .targets import REPO_ROOT, Target, load_manifest
from .watcom import DEFAULT_INSTALL, DEFAULT_WATCOM_MANIFEST

MODE_UNIT, MODE_ALL, MODE_PARTIAL = "unit", "all", "partial"
# The compile options a written row may come from, as (GateRoots field, CLI flag, committed
# value): the owner-approved config/cflags.txt (D-12), config/watcom.toml and the default
# Watcom tree (D-27 P2).
COMMITTED_OPTIONS = (("cflags", "--cflags", DEFAULT_CFLAGS),
                     ("watcom_manifest", "--watcom-manifest", DEFAULT_WATCOM_MANIFEST),
                     ("watcom_dir", "--watcom-dir", DEFAULT_INSTALL))  # fmt: skip
UNITS_CSV = "units.csv"
FUNCTIONS_CSV = "functions.csv"
SYMBOLS_CSV = "symbols.csv"
FUNC_SYMBOL = "func"  # the symbols.csv kind of a function name
PROGRESS_SCRIPT = "tools/progress.py"  # derives the published figures; gate imports, never copies
DECOMPHUB_FEED = "decomphub.progress.json"


@dataclass(frozen=True)
class GateRoots:
    """The trees and tool options gate hands to check (the `check` verb's options)."""

    orig_dir: Path
    manifest: Path
    config_root: Path
    src_root: Path
    build_dir: Path
    watcom_dir: Path | None = None
    cflags: Path | None = None
    watcom_manifest: Path | None = None
    log: Path | None = None

    def check_kwargs(self) -> dict[str, Any]:
        return {"orig_dir": self.orig_dir, "manifest": self.manifest,
                "config_root": self.config_root, "src_root": self.src_root,
                "build_dir": self.build_dir, "watcom_dir": self.watcom_dir,
                "cflags": self.cflags, "watcom_manifest": self.watcom_manifest,
                "log": self.log}  # fmt: skip

    def options(self, *, src_root: Path | None = None) -> CompileOptions:
        """check_unit's CompileOptions for these roots; `src_root` stands in for the src tree."""
        return CompileOptions(self.cflags, self.watcom_manifest, self.watcom_dir, self.log,
                              src_root=Path(src_root or self.src_root),
                              config_root=Path(self.config_root))  # fmt: skip

    def unit_file(self, stem: str, unit: str) -> Path:
        return Path(self.src_root) / stem / f"{unit}{SOURCE_SUFFIX}"


@dataclass(frozen=True)
class Written:
    """One row gate wrote, and the table it went to."""

    path: Path
    row: StatusRow

    def line(self) -> str:
        r = self.row
        return (f"wrote {r.status} {r.name}  {_address(r.start)}  {r.unit}  "
                f"{format_percent(r.best_percent)}  -> {self.path}")  # fmt: skip

    def to_json(self) -> dict[str, Any]:
        r = self.row
        return {"path": str(self.path), "start": _address(r.start), "name": r.name,
                "unit": r.unit, "status": r.status,
                "best_percent": format_percent(r.best_percent), "attempts": r.attempts,
                "source_sha256": r.source_sha256, "date": r.date}  # fmt: skip


@dataclass(frozen=True)
class GateResult:
    """What one gate run checked, found and wrote. `ok` is exit 0."""

    mode: str
    targets: tuple[str, ...]
    exit_code: int
    reports: tuple[str, ...] = ()  # each check's text report
    checks: tuple[dict[str, Any], ...] = ()  # each check's JSON
    problems: tuple[str, ...] = ()  # why gate refused, beyond the checks' own verdicts
    written: tuple[Written, ...] = ()
    splices: tuple[dict[str, Any], ...] = ()  # gate --all's one land, per EXE
    feed: Path | None = None  # the decomphub.progress.json gate rewrote, to commit with the tables
    timings: dict[str, float] = dataclasses.field(default_factory=dict)  # JSON only

    @property
    def ok(self) -> bool:
        return self.exit_code == EXIT_OK

    def to_json(self) -> dict[str, Any]:
        return {"mode": self.mode, "targets": list(self.targets), "ok": self.ok,
                "exit_code": self.exit_code, "checks": list(self.checks),
                "problems": list(self.problems), "splice": list(self.splices),
                "written": [w.to_json() for w in self.written],
                "feed": None if self.feed is None else str(self.feed),
                "timings": dict(self.timings)}  # fmt: skip

    def format(self) -> str:
        lines = [*self.reports]
        lines += [f"GATE REFUSED  {problem}" for problem in self.problems]
        lines += [w.line() for w in self.written]
        if self.feed is not None:
            lines.append(f"wrote {DECOMPHUB_FEED} -> {self.feed} (commit it with status.csv)")
        if self.mode == MODE_ALL:  # --all never writes: its verdict alone
            lines.append("ok" if self.ok else "MISMATCH")
            return "\n".join(lines)
        if self.ok and not self.written:
            lines.append("wrote nothing")
        lines.append("ok" if self.ok else "MISMATCH: status.csv not written")
        return "\n".join(lines)


# ---- inputs ----


def _today(today: date | None) -> str:
    return (today or datetime.now(UTC).date()).isoformat()


def _check_attempts(attempts: int) -> None:
    if isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 0:
        raise CheckError(f"--attempts must be a count (0 = by hand), got {attempts!r}")


def _check_attempts_by_start(by_start: Mapping[int, int],
                             defined: Mapping[str, Mapping[int, str]]) -> None:  # fmt: skip
    """R1 (2026-11-21): each `--attempts START=N` is a count for a start exactly one gated EXE
    defines; a typo'd or ambiguous start writes nothing."""
    for start, attempts in by_start.items():
        _check_attempts(attempts)
        owners = [name for name, starts in defined.items() if start in starts]
        if len(owners) != 1:
            why = "no gated unit defines it" if not owners else f"{' and '.join(owners)} define it"
            raise CheckError(f"--attempts {_address(start)}={attempts}: {why}")


def source_sha256(path: Path) -> str:
    """lf_sha256 of a unit file read strictly as UTF-8 (check's read_source rule)."""
    try:
        return lf_sha256(Path(path).read_bytes().decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise CheckError(f"{path}: not UTF-8 ({exc})") from None


def _hash_or_none(path: Path) -> str | None:
    return source_sha256(path) if Path(path).is_file() else None


def _committed_src(roots: GateRoots) -> None:
    """gate writes (and gate --all proves) the public status.csv: only the committed src tree
    counts (fix round 1, M4). A non-default --src is for --partial's saved attempt."""
    if Path(roots.src_root).resolve() != Path(_check.DEFAULT_SRC).resolve():
        raise CheckError(f"gate checks only the committed src tree {_check.DEFAULT_SRC}; --src "
                         f"{roots.src_root} is for --partial --src FILE only")  # fmt: skip


def _committed_options(roots: GateRoots) -> None:
    """gate writes matched and partial rows only under the committed compile options
    (COMMITTED_OPTIONS; D-12, D-27 P2): another --cflags, --watcom-manifest or --watcom-dir is
    for `gate --all`, which checks under it and writes nothing (the D-14 dry run)."""
    for field, flag, default in COMMITTED_OPTIONS:
        given = getattr(roots, field)
        if given is not None and Path(given).resolve() != Path(default).resolve():
            raise CheckError(f"gate writes status.csv only under the committed compile options: "
                             f"{flag} {given} is not {default}; `gate --all {flag} ...` is the "
                             "dry run, which writes nothing")  # fmt: skip


def _tables(config_root: Path, known: Iterable[Target]) -> dict[str, list[StatusRow]]:
    """Every manifest target's status.csv rows by manifest name ([] for a missing table)."""
    return {t.name: read_status(status_path(config_root, exe_stem(t.name))) for t in known}


def _matched(tables: Mapping[str, Sequence[StatusRow]]) -> dict[str, dict[int, StatusRow]]:
    return {name: {r.start: r for r in rows if r.status == MATCHED}
            for name, rows in tables.items()}  # fmt: skip


def _functions(config_root: Path, known: Iterable[Target]) -> dict[str, dict[int, FunctionRow]]:
    """functions.csv rows by start, for every manifest target that has the file."""
    out = {}
    for t in known:
        path = Path(config_root) / exe_stem(t.name) / FUNCTIONS_CSV
        if path.is_file():
            out[t.name] = {row.start: row for row in read_functions_csv(path)}
    return out


def _owners(config_root: Path, known: Iterable[Target]) -> dict[str, dict[int, FunctionRow]]:
    """_functions with each row named as the start is named at gate time: its symbols.csv
    function name when there is one (Phase 7 renames, DEC-04), else its functions.csv name."""
    out = _functions(config_root, known)
    for t in known:
        rows = out.get(t.name)
        path = Path(config_root) / exe_stem(t.name) / SYMBOLS_CSV
        if rows is None or not path.is_file():
            continue
        for symbol in read_symbols_csv(path):
            if symbol.kind == FUNC_SYMBOL and symbol.address in rows:
                rows[symbol.address] = dataclasses.replace(rows[symbol.address], name=symbol.name)
    return out


def _exe_c_names(config_root: Path, name: str) -> dict[str, int]:
    """C name -> start for every game and thunk row of the EXE `name` (D-29): unitdefs.c_names
    of its functions.csv and symbols.csv (either may be missing). CheckError naming symbols.csv
    for a func name without Watcom's trailing `_`."""
    exe_config = Path(config_root) / exe_stem(name)
    functions, symbols = exe_config / FUNCTIONS_CSV, exe_config / SYMBOLS_CSV
    rows = read_functions_csv(functions) if functions.is_file() else []
    try:
        return unitdefs.c_names(rows, read_symbols_csv(symbols) if symbols.is_file() else [])
    except unitdefs.UnitDefsError as exc:
        raise CheckError(f"{symbols}: {exc}") from None


def _names_for(cache: dict[str, dict[str, int]], config_root: Path, name: str) -> dict[str, int]:
    """_exe_c_names of `name`, read once per gate run."""
    if name not in cache:
        cache[name] = _exe_c_names(config_root, name)
    return cache[name]


def _reverted(name: str, src: Path, unit_rows: Sequence[FunctionRow],
              matched: Iterable[StatusRow], unit: str, *, names: Mapping[str, int]
              ) -> list[str]:  # fmt: skip
    """When the unit file marks every game and thunk row of the unit INCLUDE_ASM, every matched
    row of the unit is a reverted match (Important 1); otherwise []. Decided by start through
    the shared finder (D-29): `names` are the EXE's C names (_exe_c_names), so a marker counts
    under the row's current C name or its old placeholder, whatever symbols.csv calls the row.
    A file with neither markers nor the expected definitions goes to check, which refuses it as
    before."""
    required = [row.start for row in unit_rows if row.kind in (KIND_GAME, KIND_THUNK)]
    if not required or not Path(src).is_file():
        return []
    marked_starts = source_marks(read_source(src), unit_rows, all_names=names).marked_starts
    if not all(start in marked_starts for start in required):
        return []
    return [_function_problem(name, row, None, unit) or "" for row in matched]


def _check_names(exe: str, unit: str, owners: Mapping[int, FunctionRow]) -> None:
    """Every row of `unit` can be written under the name it has now (status.check_name),
    checked before check runs (fix round 2): a CheckError naming the row, never a StatusError
    after a passing check."""
    for start, row in sorted(owners.items()):
        if row.unit != unit:
            continue
        try:
            check_name(row.name)
        except ValueError as exc:
            raise CheckError(f"{exe}: {row.name!r} at {_address(start)} (unit {unit}) cannot be "
                             f"written to status.csv: {exc}; rename it in symbols.csv to a C "
                             "identifier") from None  # fmt: skip


# ---- #pragma and inline asm (the CLAUDE.md hard rule, on every harness) ----


def unit_asm_problem(src: Path) -> str | None:
    """Why the unit file `src` may not land, or None: the Claude Code hook's matching-layer scan
    (hooks.asm_problem, strict: any #pragma but `#pragma intrinsic` of library functions,
    inline asm, `_Pragma`), which a Codex, agy or
    Copilot session never ran. A missing file is check's to report."""
    if not Path(src).is_file():
        return None
    problem = hooks.asm_problem(read_source(src), any_pragma_aux=True, any_pragma=True,
                                intrinsic=True)  # fmt: skip
    return None if problem is None else f"{src}: {hooks._MATCHING_ASM_RULE}: {problem}"


def header_asm_problems(src_root: Path) -> list[str]:
    """The hook's always-layer scan (lax) of every header in include/ beside `src_root`: a
    plain #pragma (watcom_compat.h's clang one) and INCLUDE_ASM's `##` (common.h) stay allowed;
    inline asm and a code-emitting `#pragma aux` do not."""
    out = []
    for header in sorted((Path(src_root).parent / INCLUDE_DIR).glob("*.h")):
        problem = hooks.asm_problem(read_source(header))
        if problem is not None:
            out.append(f"{header}: {hooks._ALWAYS_ASM_RULE}: {problem}")
    return out


# ---- the cross-check (D-24) ----


def _label(start: int, matched: Mapping[int, StatusRow],
           owners: Mapping[int, FunctionRow] | None) -> str:  # fmt: skip
    row = matched.get(start) or (owners or {}).get(start)
    return f"{row.name} at {_address(start)}" if row is not None else _address(start)


def _moved(exe: str, matched: Mapping[int, StatusRow], defined: Mapping[int, str],
           owners: Mapping[int, FunctionRow] | None) -> list[str]:  # fmt: skip
    """Matched rows whose function is now defined by, or in functions.csv belongs to, another
    unit than status.csv records, and rows not re-gated now whose start has another name
    (functions.csv/symbols.csv) than the row records. Rows are keyed by start: a re-gated start
    takes its new name (merge_matched)."""
    out = []
    for start, row in sorted(matched.items()):
        where = f"{exe}: {row.name} at {_address(start)} is matched in unit {row.unit}"
        if start in defined and defined[start] != row.unit:
            out.append(f"{where} but is now defined by unit {defined[start]}")
        owner = None if owners is None else owners.get(start)
        if owners is not None and owner is None:
            out.append(f"{where} but functions.csv has no row at {_address(start)}")
        elif owner is not None and owner.unit != row.unit:
            out.append(f"{where} but functions.csv puts {owner.name} in unit {owner.unit}")
        elif owner is not None and owner.name != row.name and start not in defined:
            out.append(f"{where} but its start is now named {owner.name} "
                       f"(functions.csv/symbols.csv); re-gate unit {row.unit}")  # fmt: skip
    return out


def _cross_check_exe(exe: str, landed: set[int] | None, matched: Mapping[int, StatusRow],
                     defined: Mapping[int, str], owners: Mapping[int, FunctionRow] | None
                     ) -> list[str]:  # fmt: skip
    if landed is None:
        return [f"{exe}: status.csv has matched rows or a gated unit defines functions, but "
                f"nothing landed for {exe} (no config/<exe>/{UNITS_CSV}?)"]  # fmt: skip
    expected = set(matched) | set(defined)
    out = []
    for start in sorted(expected - landed):
        what = (f"is matched in status.csv (unit {matched[start].unit})" if start in matched
                else f"is defined by gated unit {defined[start]}")  # fmt: skip
        out.append(f"{exe}: {_label(start, matched, owners)} {what} but was not landed "
                   "(reverted to INCLUDE_ASM, or its unit file is gone)")  # fmt: skip
    for start in sorted(landed - expected):
        out.append(f"{exe}: {_label(start, matched, owners)} landed but is neither matched in "
                   "status.csv nor defined by a gated unit; gate its unit too")  # fmt: skip
    return out + _moved(exe, matched, defined, owners)


def cross_check(
    splices: Iterable[ExeLand],
    matched_by_exe: Mapping[str, Mapping[int, StatusRow]],
    defined_now: Mapping[str, Mapping[int, str]],
    *,
    owners: Mapping[str, Mapping[int, FunctionRow]] | None = None,
) -> list[str]:
    """D-24: for each EXE (by manifest name, ExeLand.exe) the landed row starts equal the matched
    starts of status.csv plus `defined_now` (start -> the gated unit defining it); every matched
    row's function is still in its unit (the gated units and, given `owners`, functions.csv).
    Returns the problems, [] when it passes. Pure: reads and writes nothing."""
    landed = {s.exe: set(s.result.landed) for s in splices}
    names = (set(landed) | {exe for exe, rows in matched_by_exe.items() if rows}
             | {exe for exe, rows in defined_now.items() if rows})  # fmt: skip
    problems = []
    for exe in sorted(names):
        problems += _cross_check_exe(exe, landed.get(exe), matched_by_exe.get(exe, {}),
                                     defined_now.get(exe, {}),
                                     None if owners is None else owners.get(exe, {}))  # fmt: skip
    return problems


# ---- decomphub.progress.json (D-21, D-29) ----


@functools.cache
def _progress() -> ModuleType:
    """tools/progress.py of this checkout, loaded by path (it is a stdlib script the Pages job
    runs with `python -I`, not part of the package)."""
    path = REPO_ROOT / PROGRESS_SCRIPT
    spec = importlib.util.spec_from_file_location("_reverseapoc_progress", path)
    if not path.is_file() or spec is None or spec.loader is None:
        raise CheckError(f"{path} not found: gate derives {DECOMPHUB_FEED} with it")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # its dataclasses look their module up while it executes
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[spec.name]
        raise
    return module


def _derivable(config_root: Path, status_texts: Mapping[str, str]) -> None:
    """progress.py derives the feed from the tables as they will be after the write (stem ->
    status.csv text, in memory), so a table it would refuse stops gate before any is written."""
    progress = _progress()
    try:
        progress.derive(config_root, status_texts=status_texts)
    except progress.ProgressError as exc:
        raise CheckError(f"{DECOMPHUB_FEED} cannot be derived from the tables gate would write "
                         f"({exc}); nothing written") from None  # fmt: skip


def feed_path(config_root: Path) -> Path:
    """decomphub.progress.json next to the config root (ruling F8)."""
    return Path(config_root).parent / DECOMPHUB_FEED


def write_feed(config_root: Path, written: Sequence[Path] = ()) -> Path:
    """Rewrite the feed from the CSVs under `config_root`. Any failure is a CheckError that
    names the status.csv tables `written` before it (restore config/ before committing)."""
    path = feed_path(config_root)
    progress = _progress()
    try:
        write_atomic(path, progress.render(progress.build_decomphub(progress.derive(config_root))))
    except (OSError, progress.ProgressError) as exc:
        done = f"wrote {', '.join(map(str, written))} but " if written else ""
        raise CheckError(f"{done}not {path}: {exc}; restore config/ before committing") from exc
    return path


# ---- gate EXE/UNIT [EXE/UNIT ...] ----


@dataclass(frozen=True)
class _Target:
    """One EXE/UNIT to gate, resolved against the manifest."""

    exe: str  # as given
    unit: str
    name: str  # the manifest name, ExeLand.exe
    stem: str

    @property
    def label(self) -> str:
        return f"{self.exe}/{self.unit}"


def _resolve(targets: Iterable[tuple[str, str]], known: Sequence[Target],
             manifest: Path) -> list[_Target]:  # fmt: skip
    out: list[_Target] = []
    for exe, unit in targets:
        name = select_exe(known, exe, manifest).name
        target = _Target(exe, unit, name, exe_stem(name))
        if any((t.name, t.unit) == (target.name, unit) for t in out):
            raise CheckError(f"{target.label} is named twice")
        out.append(target)
    if not out:
        raise CheckError("gate needs at least one EXE/UNIT")
    return out


def _checked(target: _Target, roots: GateRoots, check_fn: Callable[..., CheckResult]
             ) -> tuple[CheckResult, str]:  # fmt: skip
    """check of one target, with the unit file's hash taken before and after it."""
    src = roots.unit_file(target.stem, target.unit)
    before = _hash_or_none(src)
    result = check_fn(target.exe, target.unit, **roots.check_kwargs())
    after = _hash_or_none(src)
    if before is None or after != before:
        raise CheckError(f"{src} changed while it was checked; gate it again")
    return result, after


def merge_matched(rows: Iterable[StatusRow], new: Iterable[StatusRow]) -> list[StatusRow]:
    """`rows` with `new` merged in, sorted by start: a start already matched keeps its row,
    its attempts and date, and takes the new source_sha256 and name (ruling F29; renames, fix
    round 1); any other start takes the new row."""
    by_start = {row.start: row for row in rows}
    for row in new:
        old = by_start.get(row.start)
        by_start[row.start] = (
            dataclasses.replace(old, source_sha256=row.source_sha256, name=row.name)
            if old is not None and old.status == MATCHED else row)  # fmt: skip
    return sorted(by_start.values(), key=lambda r: r.start)


def _defined(passed: Iterable[tuple[_Target, CheckResult, str]]
             ) -> tuple[dict[str, dict[int, str]], list[str]]:  # fmt: skip
    """start -> gated unit, by manifest name; a start two targets define is a problem."""
    defined: dict[str, dict[int, str]] = {}
    problems = []
    for target, result, _ in passed:
        mine = defined.setdefault(target.name, {})
        for fn in result.functions:
            if fn.va in mine:
                problems.append(f"{target.name}: {fn.name} at {_address(fn.va)} is defined by "
                                f"both {mine[fn.va]} and {target.unit}")  # fmt: skip
            mine[fn.va] = target.unit
    return defined, problems


def _name(owners: Mapping[str, Mapping[int, FunctionRow]], exe: str, fn: FunctionCheck) -> str:
    owner = owners.get(exe, {}).get(fn.va)
    return owner.name if owner is not None else fn.name


def _write_tables(config_root: Path, tables: Mapping[str, Sequence[StatusRow]],
                  passed: Sequence[tuple[_Target, CheckResult, str]], attempts: int,
                  by_start: Mapping[int, int], day: str,
                  owners: Mapping[str, Mapping[int, FunctionRow]]) -> tuple[Written, ...]:
    """Every touched table merged first, then written: a refused row writes no table. An OS
    error after a table was written names it (M2): restore config/ before committing."""
    new: dict[str, list[StatusRow]] = {}
    for target, result, sha in passed:
        new.setdefault(target.name, []).extend(
            StatusRow(fn.va, _name(owners, target.name, fn), target.unit, MATCHED, PERCENT_MAX,
                      by_start.get(fn.va, attempts), sha, day)
            for fn in result.functions)  # fmt: skip
    merged = {name: merge_matched(tables.get(name, []), rows) for name, rows in new.items()}
    paths = {name: status_path(config_root, exe_stem(name)) for name in merged}
    for rows in merged.values():
        format_status(rows)  # a row write_status would refuse fails before any table is written
    _derivable(config_root, {exe_stem(name): format_status(rows) for name, rows in merged.items()})
    written: list[Written] = []
    done: list[Path] = []
    for name in sorted(merged, key=exe_stem):
        try:
            write_status(paths[name], merged[name])
        except OSError as exc:
            if not done:
                raise
            raise CheckError(f"wrote {', '.join(map(str, done))} but not {paths[name]}: {exc}; "
                             "restore config/ before committing") from exc  # fmt: skip
        done.append(paths[name])
        starts = {row.start for row in new[name]}
        written += [Written(paths[name], row) for row in merged[name] if row.start in starts]
    return tuple(written)


def _phase_timings(began: float, spent: Mapping[str, float], docs: Sequence[dict[str, Any]]
                   ) -> dict[str, float]:  # fmt: skip
    """The gate's phase seconds for its JSON: `spent` (check, cross, write), the total since
    `began`, and the first check's compile/land/diff copied up (absent from a fake check's)."""
    first = (docs[0].get("timings") or {}) if docs else {}
    return {**spent, "total": time.perf_counter() - began,
            **{key: first[key] for key in ("compile", "land", "diff") if key in first}}


def gate_units(
    targets: Sequence[tuple[str, str]],
    *,
    roots: GateRoots,
    attempts: int = 0,
    attempts_by_start: Mapping[int, int] | None = None,
    today: date | None = None,
    check_fn: Callable[..., CheckResult] | None = None,
) -> GateResult:
    """Check each (EXE, UNIT) of `targets`; when every check exits 0 and the cross-check passes,
    write matched rows for every function they define, else write nothing (exit 1). A new row
    records `attempts_by_start[start]` when given, else `attempts` (R1). Only the committed src
    tree and compile options are accepted (_committed_src, _committed_options)."""
    began = time.perf_counter()
    spent = {"check": 0.0, "cross": 0.0, "write": 0.0}
    _committed_options(roots)
    _check_attempts(attempts)
    _committed_src(roots)
    check_fn = check_fn or check_unit
    known = load_manifest(roots.manifest)
    resolved = _resolve(targets, known, roots.manifest)
    labels = tuple(t.label for t in resolved)
    tables = _tables(roots.config_root, known)
    functions = _functions(roots.config_root, known)
    owners = _owners(roots.config_root, known)
    reports, docs, passed = [], [], []
    c_names: dict[str, dict[str, int]] = {}
    for target in resolved:
        _check_names(target.name, target.unit, owners.get(target.name, {}))
    banned = header_asm_problems(roots.src_root) + [
        p for t in resolved if (p := unit_asm_problem(roots.unit_file(t.stem, t.unit)))]
    if banned:
        return GateResult(MODE_UNIT, labels, EXIT_MISMATCH, problems=tuple(banned))
    for target in resolved:
        matched_here = [r for r in _matched(tables).get(target.name, {}).values()
                        if r.unit == target.unit]  # fmt: skip
        unit_rows = [r for r in functions.get(target.name, {}).values() if r.unit == target.unit]
        reverted = _reverted(
            target.name, roots.unit_file(target.stem, target.unit), unit_rows, matched_here,
            target.unit, names=_names_for(c_names, roots.config_root, target.name),
        ) if matched_here else []  # fmt: skip
        if reverted:
            return GateResult(MODE_UNIT, labels, EXIT_MISMATCH, tuple(reports), tuple(docs),
                              tuple(reverted))  # fmt: skip
        checking = time.perf_counter()
        result, sha = _checked(target, roots, check_fn)
        spent["check"] += time.perf_counter() - checking
        reports.append(result.format())
        docs.append(result.to_json())
        if result.exit_code != EXIT_OK:
            return GateResult(MODE_UNIT, labels, EXIT_MISMATCH, tuple(reports), tuple(docs),
                              timings=_phase_timings(began, spent, docs))  # fmt: skip
        passed.append((target, result, sha))
    crossing = time.perf_counter()
    defined, problems = _defined(passed)
    by_start = dict(attempts_by_start or {})
    _check_attempts_by_start(by_start, defined)
    for _, result, _ in passed:
        found = cross_check(result.splices, _matched(tables), defined, owners=owners)
        problems += [p for p in found if p not in problems]
    spent["cross"] = time.perf_counter() - crossing
    if problems:
        return GateResult(MODE_UNIT, labels, EXIT_MISMATCH, tuple(reports), tuple(docs),
                          tuple(problems), timings=_phase_timings(began, spent, docs))  # fmt: skip
    for target, _, sha in passed:  # M7: the file each row will name is still the one checked
        src = roots.unit_file(target.stem, target.unit)
        if _hash_or_none(src) != sha:
            raise CheckError(f"{src} changed after its check; gate it again")
    writing = time.perf_counter()
    _progress()  # a checkout that cannot derive the feed fails before any table is written
    written = _write_tables(roots.config_root, tables, passed, attempts, by_start, _today(today),
                            owners)  # fmt: skip
    feed = write_feed(roots.config_root, sorted({w.path for w in written}, key=str))
    spent["write"] = time.perf_counter() - writing
    return GateResult(MODE_UNIT, labels, EXIT_OK, tuple(reports), tuple(docs), (), written,
                      feed=feed, timings=_phase_timings(began, spent, docs))  # fmt: skip


def gate_unit(
    exe: str,
    unit: str,
    *,
    roots: GateRoots,
    attempts: int = 0,
    today: date | None = None,
    check_fn: Callable[..., CheckResult] | None = None,
) -> GateResult:
    """gate_units for one target."""
    return gate_units([(exe, unit)], roots=roots, attempts=attempts, today=today,
                      check_fn=check_fn)  # fmt: skip


# ---- gate --all ----


def _function_problem(exe: str, row: StatusRow, fn: FunctionCheck | None, unit: str) -> str | None:
    where = f"{exe}: {row.name} at {_address(row.start)} is matched"
    if fn is None:
        return f"{where} but unit {unit} no longer defines it in C (reverted to INCLUDE_ASM)"
    if fn.ok:
        return None
    reloc = "reloc ok" if fn.reloc.ok else f"reloc FAILED ({len(fn.reloc.problems)})"
    same = "bytes ok" if fn.bytes_ok else f"{fn.differing} bytes differ"
    return f"{where} but now scores objdiff {fn.objdiff_percent:g}%, {reloc}, {same}"


@dataclass
class _AllRun:
    """What gate --all collects across the EXEs before its one land."""

    roots: GateRoots
    check_source_fn: Callable[..., SourceCheck]
    compile_fn: Callable[..., Any]
    objdiff_runner: Callable[[Sequence[str]], str] | None
    problems: list[str] = dataclasses.field(default_factory=list)
    reports: list[str] = dataclasses.field(default_factory=list)
    checks: list[dict[str, Any]] = dataclasses.field(default_factory=list)
    fresh: set[tuple[str, str]] = dataclasses.field(default_factory=set)
    c_names: dict[str, dict[str, int]] = dataclasses.field(default_factory=dict)  # _names_for

    def recheck(self, exe: Any, name: str, unit: str, rows: Sequence[StatusRow]) -> None:
        """check_source of one matched unit: every matched row still defined and ok, and its
        source_sha256 still the unit file's (M9). A unit whose C defines none of its functions
        is reported reverted and not compiled (Important 1)."""
        src = self.roots.unit_file(exe.stem, unit)
        self.checks.append({"exe": exe.stem, "unit": unit, "functions": []})
        if not src.is_file():
            self.problems.append(f"{name}: unit {unit} has matched rows but {src} is missing")
            return
        banned = unit_asm_problem(src)
        if banned is not None:
            self.problems.append(banned)
        try:
            unit_rows = exe.unit_rows(unit)
        except CheckError as exc:
            self.problems.append(f"{name}: unit {unit} has matched rows: {exc}")
            return
        sha = source_sha256(src)
        if any(row.source_sha256 != sha for row in rows):
            self.problems.append(f"{name}: unit {unit}: status.csv's source_sha256 is not "
                                 f"the hash of {src} (changed since it was gated); re-gate "
                                 "it")  # fmt: skip
        names = _names_for(self.c_names, self.roots.config_root, name)
        reverted = _reverted(name, src, unit_rows, rows, unit, names=names)
        if reverted:
            self.problems += reverted
            return
        runner = self.objdiff_runner or default_objdiff_runner(f"{exe.stem}/{unit}")
        source = self.check_source_fn(
            exe, unit, src, unit_rows, build_dir=self.roots.build_dir,
            compile_fn=self.compile_fn, objdiff_runner=runner, options=self.roots.options(),
        )  # fmt: skip
        self.fresh.add((name, unit))
        by_va = {fn.va: fn for fn in source.functions}
        for row in rows:
            problem = _function_problem(name, row, by_va.get(row.start), unit)
            if problem is not None:
                self.problems.append(problem)
        self.problems += [f"{name}/{unit}: {p.format().strip()}" for p in source.problems]
        self.reports.append("\n".join([f"check {exe.stem}/{unit}"]
                                      + [line for fn in source.functions
                                         for line in fn.format()]))  # fmt: skip
        self.checks[-1]["functions"] = [fn.to_json() for fn in source.functions]


def gate_all(
    *,
    roots: GateRoots,
    check_source_fn: Callable[..., SourceCheck] | None = None,
    land_fn: Callable[..., list[ExeLand]] | None = None,
    load_fn: Callable[..., Any] | None = None,
    compile_fn: Callable[..., Any] | None = None,
    objdiff_runner: Callable[[Sequence[str]], str] | None = None,
) -> GateResult:
    """Re-prove every matched function and write nothing (D-24): exit 0 only when each is still
    objdiff 100.0 with a passing relocation check and identical bytes, the landed set equals the
    matched set, and both SHA-1s equal config/targets.toml."""
    _committed_src(roots)
    known = load_manifest(roots.manifest)
    run = _AllRun(roots, check_source_fn or check_source, compile_fn or compile_source,
                  objdiff_runner)  # fmt: skip
    run.problems += header_asm_problems(roots.src_root)
    matched = _matched(_tables(roots.config_root, known))
    loaded, owners = {}, _owners(roots.config_root, known)
    for target in known:
        stem = exe_stem(target.name)
        if not (Path(roots.config_root) / stem / UNITS_CSV).is_file():
            continue  # cross_check reports matched rows of an EXE that cannot land
        exe = (load_fn or load_exe)(target, orig_dir=roots.orig_dir, manifest=roots.manifest,
                                    config_root=roots.config_root)  # fmt: skip
        loaded[target.name] = exe
        rows = sorted(matched.get(target.name, {}).values(), key=lambda r: r.start)
        for unit in sorted({row.unit for row in rows}):
            run.recheck(exe, target.name, unit, [r for r in rows if r.unit == unit])
    splices = (land_fn or land_all)(
        roots.manifest, orig_dir=roots.orig_dir, config_root=roots.config_root,
        src_root=roots.src_root, build_dir=roots.build_dir, compile_fn=run.compile_fn,
        options=roots.options(), fresh=frozenset(run.fresh), loaded=loaded,
    )  # fmt: skip
    run.problems += cross_check(splices, matched, {}, owners=owners)
    run.problems += [f"{s.exe}: splice {' / '.join(s.format())}" for s in splices if not s.ok]
    run.reports += [line for s in splices for line in s.format()]
    code = EXIT_MISMATCH if run.problems else EXIT_OK
    return GateResult(MODE_ALL, (), code, tuple(run.reports), tuple(run.checks),
                      tuple(run.problems), (), tuple(s.to_json() for s in splices))  # fmt: skip


# ---- gate EXE/UNIT --partial --src FILE ----


def _merge_partial(table: Iterable[StatusRow], functions: Iterable[FunctionCheck], unit: str,
                   sha: str, attempts: int, day: str
                   ) -> tuple[list[StatusRow], list[StatusRow]]:  # fmt: skip
    """The table with a partial row for each unmatched function scoring above 0% (the best
    percent wins, ties keep the earlier row's percent and sha; attempts take the larger count),
    and those rows. Every such row takes `day`, so the picker skips it for the rest of the day
    (D-09, review WR-03)."""
    by_start = {row.start: row for row in table}
    touched = []
    for fn in functions:
        percent = round_percent(fn.objdiff_percent)
        old = by_start.get(fn.va)
        if percent <= 0.0 or (old is not None and old.status == MATCHED):
            continue
        row = StatusRow(fn.va, fn.name, unit, PARTIAL, percent, attempts, sha, day)
        if old is not None:
            best = old if old.best_percent >= percent else row
            row = dataclasses.replace(best, attempts=max(old.attempts, attempts), date=day)
        by_start[fn.va] = row
        touched.append(row)
    return sorted(by_start.values(), key=lambda r: r.start), touched


def _saved_file(path: Path) -> Path:
    """The saved attempt gate --partial scores. Its rows go to the public status.csv, so it must
    sit inside the repository and compile from REPO_ROOT, with the committed headers (07-03 fix
    round 1): never from a view's or another tree's include/."""
    saved = Path(path)
    if saved.suffix != SOURCE_SUFFIX or not saved.is_file():
        raise CheckError(f"--partial --src must name the saved attempt's existing "
                         f"{SOURCE_SUFFIX} file, got {saved}")  # fmt: skip
    repo = Path(_check.REPO_ROOT).resolve()
    if not saved.resolve().is_relative_to(repo):
        raise CheckError(f"--partial --src {saved} must be inside the repository {repo} (its "
                         "rows go to status.csv)")  # fmt: skip
    root = Path(_check._compile_root_for(saved.parent)).resolve()
    if root != repo:
        raise CheckError(f"--partial --src {saved} would compile from the compile root {root} "
                         f"with its headers, not from {repo}; save it outside a view's src/")
    return saved


def gate_partial(
    exe: str,
    unit: str,
    saved_file: Path,
    *,
    roots: GateRoots,
    attempts: int = 0,
    today: date | None = None,
    check_source_fn: Callable[..., SourceCheck] | None = None,
    load_fn: Callable[..., Any] | None = None,
    compile_fn: Callable[..., Any] | None = None,
    objdiff_runner: Callable[[Sequence[str]], str] | None = None,
) -> GateResult:
    """Score `saved_file` as unit `unit` and write partial rows (D-21): exit 0 when a function
    that is not matched scored above 0%, 1 when none did (nothing written), CheckError (exit 2)
    for a tool or usage problem, an uncommitted compile option included (_committed_options).
    The saved file is scored under its unit's cflags rule (unit_rule_path, D-27 P1)."""
    _committed_options(roots)
    _check_attempts(attempts)
    saved = _saved_file(saved_file)
    known = load_manifest(roots.manifest)
    target = select_exe(known, exe, roots.manifest)
    stem = exe_stem(target.name)
    inputs = (load_fn or load_exe)(target, orig_dir=roots.orig_dir, manifest=roots.manifest,
                                   config_root=roots.config_root)  # fmt: skip
    rows = inputs.unit_rows(unit)
    owners = _owners(roots.config_root, [target]).get(target.name, {})
    _check_names(target.name, unit, owners)
    options = roots.options(src_root=saved.parent)
    if object_root(roots.build_dir, options) == Path(roots.build_dir):
        raise CheckError(f"{saved} would compile into ninja's object paths; save it outside "
                         "the committed src tree")  # fmt: skip
    before = source_sha256(saved)
    source = (check_source_fn or check_source)(
        inputs, unit, saved, rows, build_dir=roots.build_dir,
        compile_fn=compile_fn or compile_source,
        objdiff_runner=objdiff_runner or default_objdiff_runner(f"{exe}/{unit}"), options=options,
        rule_path=unit_rule_path(stem, unit),
    )  # fmt: skip
    if source_sha256(saved) != before:
        raise CheckError(f"{saved} changed while it was checked; gate it again")
    path = status_path(roots.config_root, stem)
    named = [dataclasses.replace(fn, name=owners[fn.va].name) if fn.va in owners else fn
             for fn in source.functions]  # fmt: skip
    merged, touched = _merge_partial(read_status(path), named, unit, before, attempts,
                                     _today(today))  # fmt: skip
    label = (f"{exe}/{unit}",)
    report = "\n".join([f"check {exe}/{unit} --partial {saved}"]
                       + [line for fn in source.functions for line in fn.format()])  # fmt: skip
    doc = {"exe": exe, "unit": unit, "src": str(saved),
           "functions": [fn.to_json() for fn in source.functions]}  # fmt: skip
    if source.problems:  # M5: an account check would refuse this file; it scores no row
        refused = tuple(f"{exe}/{unit}: {p.format().strip()}" for p in source.problems)
        return GateResult(MODE_PARTIAL, label, EXIT_MISMATCH, (report,), (doc,), refused)
    if not touched:
        none = f"no function of {unit} that is not matched scored above 0%"
        return GateResult(MODE_PARTIAL, label, EXIT_MISMATCH, (report,), (doc,), (none,))
    write_status(path, merged)
    return GateResult(MODE_PARTIAL, label, EXIT_OK, (report,), (doc,), (),
                      tuple(Written(path, row) for row in touched))  # fmt: skip
