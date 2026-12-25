# Derived from Theme Hospital decomp tools/check.py (GPLv3), https://github.com/matteo-pacini/theme-hospital-decomp
"""`reverseapoc check EXE/UNIT`: the only tool allowed to call a function matched (SPL-11, D-16).

For one unit it compiles src/<exe>/<unit>.c (`reverseapoc cc`'s compile path), converts the
object with omf2elf, cuts the unit's target object from the LE (target.py) and, for every function
our object defines (a code public that names a row of the unit), reports three things:

- objdiff's match percent, from `objdiff-cli diff -1 <target.o> -2 <base.o> -o - <symbol>`
  (spike 005). A symbol without `match_percent` in `left.symbols` counts as 0.0. objdiff is a
  score, never the gate (P7): spike 005 showed it scores 100.0 for a wrong second relocation;
- the relocation check (relocs.check_function), with the unit's public-to-row map
  (`own_publics`) so a call to another function of our unit resolves to its original row;
- the byte comparison outside the relocated fields of either side.

Then it lands every defined function of every compiled unit of every EXE that has
config/<exe>/units.csv through land.py, the same land step `ninja verify` runs (`land_all`, SPL-10),
and compares each landed EXE's SHA-1 with config/targets.toml. A function whose relocation check
fails is refused, never landed, and makes its EXE's splice fail. `ninja verify`'s land step (no
compile) lands an object only while its provenance stamp `<obj>.prov.json` matches today's
source, cflags table, Watcom manifest and rule (`check_provenance`, DI-06 part a). A check of a
D-24 view (`attempt check`) lands each other unit's object without compiling it, from the view's
build/check-custom/ or else from the main build's build/<exe>/obj, while check_provenance's
comparison holds for its bytes (the unit's source and rule, the cflags table, the Watcom
manifest, the view's headers, the object itself), and compiles it otherwise (261107-qzx). The two
builds' objects differ only in THEADR, the source path, which nothing lands. Any other tree
compiles every unit on every check, so the gate and `ninja verify` are unchanged.

Exit codes (`CheckResult.exit_code`): 0 only when every defined function scores 100.0, passes the
relocation check and the byte comparison, and every splice SHA-1 matches with nothing refused;
1 on any mismatch; 2 (EXIT_TOOL) for a tool or usage problem (CheckError and the tool errors the
CLI lists: compile failure, objdiff-cli missing, unknown unit). A missing tool is never a pass.

`check EXE/UNIT --sweep FUNC` runs the fixed D-17 matrix instead (`sweep`): versions 10.6, 10.5,
11.0 x CPU -4r, -5r x optimisation none, -ox, -os, -ot, -oneatx, with -s toggled only when the
function calls the runtime public __CHK. Each cell compiles with a temporary one-rule cflags file
under build/sweep/<exe>/<unit>/ and is logged, one line per cell, to
build/logs/sweep-<exe>-<unit>-<func>.log, then the best cells. When no cell is perfect and the best
one reaches SWEEP2_FLOOR (90.0) with its relocation check passing, a bounded second stage (D-15,
`sweep2_cells`) tries docs/toolchain.md's candidate flags on that cell, under 10.6, through the
same temporary rule file. The sweep never lands, never edits config/cflags.txt (DEFAULT_CFLAGS)
and decides no match: a cell worth keeping becomes a per-glob rule (D-18) and is then proven by a
plain `check`.

Output carries names, addresses, percentages, counts and SHA-1s, never game bytes. The JSON's
functions[].window adds the addresses, mnemonics and operands of at most 8 instructions per side
around the first differing byte, ours beside the original's, for attempt check's summary
(`difference_window`); attempt keeps it in the gitignored checks/NNNN.json, and no record holds it.
Outputs go to build/<exe>/obj|base|target/<unit>.*, the paths of build.ninja's edges, when check
compiles the committed src/ and config/ with the committed config/cflags.txt, config/watcom.toml
and Watcom tree. With any other --cflags, --watcom-manifest, --watcom-dir, --src or --config they
go to build/check-custom/<exe>/... instead (`object_root`), so ninja never takes an object built
from sources or flags it does not use for its own up-to-date output (D-18, WR-01, DI-06 part b).
"""

from __future__ import annotations

import dataclasses
import functools
import json
import math
import re
import shutil
import subprocess
import time
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from types import ModuleType
from typing import Any

from . import structure, unitdefs
from .asm import data_ranges
from .cflags import DEFAULT_CFLAGS, CflagsError
from .compiler import (
    INCLUDE_DIR,
    PROV_KEYS,
    PROV_VERSION,
    CompilerError,
    compile_source,
    provenance,
    provenance_path,
    read_provenance,
    source_rule,
)
from .elf import STT_FUNC, write_elf
from .fileio import write_atomic
from .functions import (
    KIND_DATA_IN_CODE,
    KIND_GAME,
    KIND_THUNK,
    FunctionRow,
    UnitRow,
    read_functions_csv,
    read_symbols_csv,
    read_units_csv,
)
from .land import LandedFunction, LandResult, land
from .le import LE, Fixup
from .libmatch import LibMatchError, read_target, select_target
from .omf import REC_THEADR, Module, Public, Segment, read_object
from .omf2elf import convert
from .probe import CHK_PUBLIC
from .relocs import FIELD_SIZE, OwnPublic, RelocError, RelocResult, check_function
from .symbols import SymbolTable
from .target import RawField, TargetResult, branch_fields, build_target
from .targets import REPO_ROOT, Target, check_bare_name, load_manifest
from .watcom import DEFAULT_INSTALL, DEFAULT_WATCOM_MANIFEST
from .x86 import decode

EXIT_OK, EXIT_MISMATCH, EXIT_TOOL = 0, 1, 2
OBJDIFF = "objdiff-cli"
OBJDIFF_TIMEOUT = 300  # seconds for one per-symbol diff
PERFECT = 100.0  # objdiff's match_percent for an identical symbol
CONTAINER_HINT = "docker compose run --rm build uv run reverseapoc check {target}"
SOURCE_SUFFIX = ".c"
OBJECT_SUFFIX = ".obj"
ELF_SUFFIX = ".o"
_UNIT_NAME = re.compile(r"[a-z0-9_]+")  # the units.csv rule; the name becomes a path component

Runner = Callable[[Sequence[str]], str]  # argv -> stdout


class CheckError(ValueError):
    """A tool or usage problem: unknown EXE or unit, missing source, failed compile, missing
    objdiff-cli. The CLI turns it into exit 2."""


def _hex(va: int) -> str:
    return f"0x{va:08X}"


# ---- paths and inputs ----


def exe_stem(name: str) -> str:
    """config/<stem>, src/<stem>, build/<stem>: the lowercase stem of a bare manifest name."""
    check_bare_name(name)
    return PurePosixPath(name).stem.lower()


def check_unit_name(unit: str) -> None:
    if not _UNIT_NAME.fullmatch(unit):
        raise CheckError(f"unit {unit!r} must match [a-z0-9_]+")


@dataclass(frozen=True)
class UnitPaths:
    obj: Path  # the OMF object the compiler writes
    base: Path  # our side of objdiff (omf2elf)
    target: Path  # the original's side, cut from the LE

    @classmethod
    def of(cls, build_dir: Path, stem: str, unit: str) -> UnitPaths:
        root = Path(build_dir) / stem
        return cls(root / "obj" / f"{unit}{OBJECT_SUFFIX}", root / "base" / f"{unit}{ELF_SUFFIX}",
                   root / "target" / f"{unit}{ELF_SUFFIX}")  # fmt: skip


@dataclass(frozen=True)
class ExeInputs:
    """One EXE as check sees it: the manifest entry, the verified image and its config."""

    target: Target
    stem: str
    le: LE
    flat: bytes  # le.load_flat(relocate=False)
    fixups: tuple[Fixup, ...]
    rows: tuple[FunctionRow, ...]
    units: tuple[UnitRow, ...]
    symbols: SymbolTable
    units_path: Path

    def unit_rows(self, unit: str) -> list[FunctionRow]:
        """The functions.csv rows of `unit`; CheckError for a unit units.csv does not name."""
        check_unit_name(unit)
        if all(u.unit != unit for u in self.units):
            raise CheckError(f"{self.target.name}: no unit {unit!r} in {self.units_path}")
        rows = [row for row in self.rows if row.unit == unit]
        if not rows:
            raise CheckError(f"{self.target.name}: unit {unit} has no functions.csv rows")
        return rows


def load_exe(target: Target, *, orig_dir: Path, manifest: Path, config_root: Path) -> ExeInputs:
    """The EXE (read once and checked against the manifest) with its functions.csv, units.csv
    and, when present, symbols.csv. Runtime aliases are not loaded (that needs LIB386): a fixup
    to an alias a runtime row is not named after is refused by the relocation check, never
    passed."""
    stem = exe_stem(target.name)
    config = Path(config_root) / stem
    units_path = config / "units.csv"
    if not units_path.is_file():
        raise CheckError(f"{units_path} not found: {target.name} has no units yet")
    rows = read_functions_csv(config / "functions.csv")
    units = read_units_csv(units_path)
    symbols_path = config / "symbols.csv"
    named = read_symbols_csv(symbols_path) if symbols_path.is_file() else []
    le = LE(read_target(target, orig_dir, manifest))
    table = SymbolTable.build(rows, named, data_ranges=data_ranges(le))
    flat = bytes(le.load_flat(relocate=False))
    return ExeInputs(target, stem, le, flat, tuple(le.fixups()), tuple(rows), tuple(units),
                     table, units_path)  # fmt: skip


def select_exe(targets: Sequence[Target], exe: str, manifest: Path) -> Target:
    try:
        return select_target(targets, exe, manifest)
    except LibMatchError as exc:
        raise CheckError(str(exc)) from exc


# ---- compile ----


@dataclass(frozen=True)
class CompileOptions:
    """What compile_source takes besides the source and object; None keeps its defaults."""

    cflags: Path | None = None
    watcom_manifest: Path | None = None
    watcom_dir: Path | None = None
    log: Path | None = None
    # The trees the sources and the config are read from (DI-06 part b, ruling F7); None is the
    # committed one, as for the options above.
    src_root: Path | None = None
    config_root: Path | None = None


# Where check compiles with non-default options. Not [a-z0-9_]+, so it is never an EXE config stem
# and never a path build.ninja writes (its unit outputs are $builddir/<stem>/...).
CUSTOM_ROOT = "check-custom"
# The trees ninja's cc edge compiles from and its target edge reads (cli.py's --src/--config
# defaults). object_root reads them at call time.
DEFAULT_SRC = REPO_ROOT / "src"
DEFAULT_CONFIG = REPO_ROOT / "config"


def _is_default(path: Path | None, default: Path) -> bool:
    return path is None or Path(path).resolve() == Path(default).resolve()


def object_root(build_dir: Path, options: CompileOptions) -> Path:
    """The build dir check compiles into with `options`: `build_dir` itself, whose
    <exe>/obj|base|target paths build.ninja's edges own, only when every option is the committed
    one ninja's cc edge uses (config/cflags.txt, config/watcom.toml, the default Watcom tree,
    src/ and config/); otherwise `build_dir`/check-custom, so ninja never sees those objects
    (WR-01, DI-06 part b)."""
    default = (_is_default(options.cflags, DEFAULT_CFLAGS)
               and _is_default(options.watcom_manifest, DEFAULT_WATCOM_MANIFEST)
               and _is_default(options.watcom_dir, DEFAULT_INSTALL)
               and _is_default(options.src_root, DEFAULT_SRC)
               and _is_default(options.config_root, DEFAULT_CONFIG))  # fmt: skip
    return Path(build_dir) if default else Path(build_dir) / CUSTOM_ROOT


def with_roots(options: CompileOptions, *, src_root: Path, config_root: Path) -> CompileOptions:
    """`options` carrying the trees a land step compiles from: a non-default root always wins
    (so the objects go to check-custom), a default one fills an unset field only, so a caller's
    own non-default root (06-11's `gate --partial`) is kept."""
    def pick(given: Path | None, root: Path, default: Path) -> Path | None:
        return Path(root) if given is None or not _is_default(root, default) else given

    return dataclasses.replace(options, src_root=pick(options.src_root, src_root, DEFAULT_SRC),
                               config_root=pick(options.config_root, config_root,
                                                DEFAULT_CONFIG))  # fmt: skip


def unit_rule_path(stem: str, unit: str) -> str:
    """The logical path a unit's cflags rule is selected by, wherever its file is compiled
    from (D-27 P1): the committed one, src/<exe>/<unit>.c."""
    return f"src/{stem}/{unit}{SOURCE_SUFFIX}"


# Where D-24 views live (attempt.DRIVER_PARTS; check cannot import attempt) and the name of a
# view's directory: build/driver/.../view/src/<exe>/<unit>.c, as 07-04's hooks recognise them.
VIEW_PARTS = ("build", "driver")
VIEW_DIR = "view"


def _is_view(src: Path) -> bool:
    """`src` (resolved) is a D-24 view's src tree: <repo>/build/driver/.../view/src with the
    view's include/ beside it."""
    view = src.parent
    driver = Path(REPO_ROOT).resolve().joinpath(*VIEW_PARTS)
    return (src.name == "src" and view.name == VIEW_DIR and view.is_relative_to(driver)
            and (view / INCLUDE_DIR).is_dir())  # fmt: skip


def _compile_root_for(src_root: Path | None) -> Path:
    """The compile root of a src tree (None: the committed one): the guest paths, the -i= list
    and the stamp's headers are taken from it (D-27 P1, research K4). Only a D-24 view
    (_is_view) compiles from its view directory, with the view's own headers; every other tree
    (the committed src/, a flag re-gate's copy, a saved attempt's best/, any tree outside the
    repository) compiles from the repository root with the committed headers, as ninja's cc
    edge does. A source outside the repository is then refused by the compile itself."""
    resolved = Path(src_root if src_root is not None else DEFAULT_SRC).resolve()
    return resolved.parent if _is_view(resolved) else REPO_ROOT


def _compile(
    compile_fn: Callable[..., Any],
    src: Path,
    obj: Path,
    options: CompileOptions,
    *,
    rule_path: str | None = None,
    root: Path | None = None,
) -> Any:
    """Compile `src` into `obj` with `options`. `rule_path` (unit_rule_path) picks the cflags
    rule, None the source's own path; `root` is the compile root, None the one of
    `options.src_root` (_compile_root_for)."""
    root = root if root is not None else _compile_root_for(options.src_root)
    result = compile_fn(src, obj, cflags=options.cflags, manifest=options.watcom_manifest,
                        watcom_dir=options.watcom_dir, log=options.log, rule_path=rule_path,
                        root=root)  # fmt: skip
    if not result.ok:
        output = result.output.strip()
        raise CheckError(f"compile failed: {result.format()}" + (f"\n{output}" if output else ""))
    return result


def read_module(path: Path) -> Module:
    return parse_module(Path(path).read_bytes(), path)


def parse_module(data: bytes, path: Path) -> Module:
    """`data`, read from `path`, as an OMF module."""
    if not data or data[0] != REC_THEADR:
        raise CheckError(f"{path}: not an OMF object (no THEADR record first)")
    return read_object(data)


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(path, data)


# ---- the functions our object defines ----


@dataclass(frozen=True)
class Defined:
    """A code public of our object that names a row of the unit."""

    row: FunctionRow
    symbol: str  # its linker name, the name objdiff pairs on
    segment: Segment
    off: int
    size: int  # omf2elf's size: the next public or the segment end, trailing filler trimmed

    @property
    def ours(self) -> bytes:
        return bytes(self.segment.data[self.off : self.off + self.size])


def _linker_names(rows: Iterable[FunctionRow], symbols: SymbolTable) -> dict[str, FunctionRow]:
    return {symbols.linker_name(row.start): row for row in rows}


def defined_functions(
    module: Module, rows: Sequence[FunctionRow], symbols: SymbolTable
) -> list[Defined]:
    """Our code publics that name a row of `rows`, in row order."""
    by_name = _linker_names(rows, symbols)
    code = {seg.index: seg for seg in module.segments if seg.is_code}
    sizes = {s.name: s.size for s in convert(module).symbols
             if s.section is not None and s.type == STT_FUNC}  # fmt: skip
    found = []
    for public in module.publics:
        row, segment = by_name.get(public.name), code.get(public.segment_index)
        if row is None or segment is None or public.name not in sizes:
            continue
        found.append(Defined(row, public.name, segment, public.offset, sizes[public.name]))
    return sorted(found, key=lambda d: d.row.start)


@dataclass(frozen=True)
class LeadingTable:
    """A jump table wcc386 put at `_TEXT+0`, before the unit's first public (05-REVIEW IN-02,
    DI-02): our span [0, size) is the original's [span.start, span.end), the data-in-code row
    the table is plus the filler up to the row of the function the first public names (`head`).
    The span is checked like a function, except that ours may lack original alignment filler
    before a 16-aligned head, under 07-48's conditions 1, 2, 3 and 5 (07-48b); it is never
    landed.
    """

    span: FunctionRow  # the data-in-code row, its end moved to head.start
    head: FunctionRow
    size: int  # the first public's offset
    table_end: int  # the data-in-code row's own end: kept filler may only start there

    @property
    def public(self) -> OwnPublic:
        """The table's own-public entry, sized as own_publics sizes every entry; with_relocs
        offers it to the head's check only."""
        return OwnPublic(self.span.name, 0, min(self.size, self.span.end - self.span.start),
                         self.span.start)  # fmt: skip


def leading_table(
    module: Module, segment: Segment, rows: Sequence[FunctionRow], symbols: SymbolTable
) -> LeadingTable | None:
    """The table that leads `segment`, or None. All of these must hold, else nothing is paired
    and a reference to [0, first public) stays refused: the first public (local ones count) is
    past offset 0; every public there names one row, the head; the row of `rows` right before
    the head is a data-in-code row that ends at or before the head's start. The table is then
    checked against [row start, head start) like a function, filler included, and its length
    rule refuses a layout of ours that differs (D-39), except that ours may lack original
    alignment filler before a 16-aligned head, under 07-48's conditions 1, 2, 3 and 5
    (07-48b)."""
    publics = [p for p in module.publics if p.segment_index == segment.index]
    if not publics:
        return None
    first = min(p.offset for p in publics)
    by_name = _linker_names(rows, symbols)
    heads = {by_name.get(p.name) for p in publics if p.offset == first}
    if first == 0 or len(heads) != 1 or None in heads:
        return None
    (head,) = heads
    before = [row for row in rows if row.start < head.start]
    if not before:
        return None
    table = max(before, key=lambda row: row.start)
    if table.kind != KIND_DATA_IN_CODE or table.end > head.start:
        return None
    span = dataclasses.replace(table, name=symbols.linker_name(table.start), end=head.start)
    return LeadingTable(span, head, first, table.end)


def own_publics(
    module: Module, segment: Segment, rows: Sequence[FunctionRow], symbols: SymbolTable
) -> tuple[OwnPublic, ...]:
    """The unit's public-to-row map relocs.check_function needs (05-09): every public of
    `segment` that names a row of `rows`, sized to the next public or the segment end but never
    past its row's length (a table after a public is not that public's, 05-REVIEW IN-02). The
    leading table's entry (`LeadingTable.public`) is not in it: with_relocs offers it to the
    head alone."""
    by_name = _linker_names(rows, symbols)
    publics = [p for p in module.publics if p.segment_index == segment.index]
    offsets = sorted({p.offset for p in publics})
    ends = dict(zip(offsets, [*offsets[1:], len(segment.data)], strict=True))
    found = []
    for p in publics:
        row = by_name.get(p.name)
        if row is None or ends[p.offset] <= p.offset:
            continue
        size = min(ends[p.offset] - p.offset, row.end - row.start)
        found.append(OwnPublic(p.name, p.offset, size, row.start))
    return tuple(found)


def _next_start(exe: ExeInputs, row: FunctionRow) -> int | None:
    """The start of the functions.csv row after `row` in the whole EXE (any unit, any kind),
    the bound of our filler past the row under rule 1b; None for the last row."""
    return min((r.start for r in exe.rows if r.start > row.start), default=None)


def _reloc(
    d: Defined, exe: ExeInputs, publics: Sequence[OwnPublic], *, table: bool = False
) -> RelocResult:
    """The relocation check of `d`; a RelocError (a public or row it cannot compare) is a
    failed check naming the function, not a crash of the whole report. `table` is passed on to
    check_function: only `_head_reloc`'s check of a leading table's span sets it (07-48b). A
    function's check gets the next row's start, for rule 1b."""
    next_start = None if table else _next_start(exe, d.row)
    try:
        return check_function(
            d.segment, off=d.off, size=d.size, row=d.row, flat=exe.flat, fixups=exe.fixups,
            symbols=exe.symbols, own_publics=publics, table=table, next_start=next_start,
        )  # fmt: skip
    except RelocError as exc:
        return RelocResult(False, (f"{_hex(d.row.start)}: {exc}",), frozenset(), frozenset())


def _with_table(reloc: RelocResult, table: RelocResult) -> RelocResult:
    """`reloc` of the head function failed too by the problems of its leading table. The fields,
    the row and our bytes stay the function's: land patches and checks those alone."""
    if table.ok:
        return reloc
    problems = tuple(sorted((*reloc.problems, *table.problems)))
    return dataclasses.replace(reloc, ok=False, problems=problems)


@dataclass(frozen=True)
class _SegmentMap:
    """What with_relocs computes once per code segment of the unit (06-10 fix round 1, M3)."""

    publics: tuple[OwnPublic, ...]  # own_publics, without the leading table
    table: LeadingTable | None


def _segment_map(
    module: Module, segment: Segment, rows: Sequence[FunctionRow], symbols: SymbolTable
) -> _SegmentMap:
    return _SegmentMap(own_publics(module, segment, rows, symbols),
                       leading_table(module, segment, rows, symbols))  # fmt: skip


def _head_reloc(
    d: Defined, exe: ExeInputs, seg_map: _SegmentMap, table: LeadingTable
) -> RelocResult:
    """The head's verdict: its own check with the table's entry added to the map, failed too by
    the check of the table's span, whose only other own public is the head: an entry is accepted
    when it resolves inside the head or inside the span itself, at the VA the original LE fixup
    targets. The span is checked as a table (07-48b): ours may lack the original's alignment
    filler before a 16-aligned head, under 07-48's conditions 1, 2, 3 and 5."""
    reloc = _reloc(d, exe, (table.public, *seg_map.publics))
    head = tuple(p for p in seg_map.publics if p.name == d.symbol)
    span = Defined(table.span, table.span.name, d.segment, 0, table.size)
    checked = _short_table(table) or _padded_table(table) or _reloc(span, exe, head, table=True)
    return _with_table(reloc, checked)


def _short_table(table: LeadingTable) -> RelocResult | None:
    """A failed verdict when our table ends before its data-in-code row does: the kept tail may
    start only at the row's end, so bytes of the row itself (data that may read as filler) are
    never taken for alignment filler (07-48b review). None when ours covers the row."""
    end = table.span.start + table.size
    if end >= table.table_end:
        return None
    problem = (f"{_hex(end)}: our table is {table.size} bytes, shorter than its data-in-code row "
               f"{table.span.name} [{_hex(table.span.start)}, {_hex(table.table_end)})")
    return RelocResult(False, (problem,), frozenset(), frozenset())


def _padded_table(table: LeadingTable) -> RelocResult | None:
    """A failed verdict when our span is longer than the original's and the original's span
    holds filler after its data-in-code row: the longer span is accepted only as our own
    alignment filler where the original's table runs right up to its head (owner ruling
    2026-11-24, flag-blocked-rows Q2-B; relocs checks the rest). None otherwise."""
    length = table.span.end - table.span.start
    if table.size <= length or table.table_end == table.span.end:
        return None
    problem = (f"{_hex(table.span.end)}: length differs: ours {table.size} bytes, original "
               f"{length} bytes; the original's span holds filler after its table")
    return RelocResult(False, (problem,), frozenset(), frozenset())


def with_relocs(
    module: Module, defined: Iterable[Defined], rows: Sequence[FunctionRow], exe: ExeInputs
) -> list[tuple[Defined, RelocResult]]:
    """Each of `defined` with its relocation check. A leading table (DI-02) belongs to its head,
    the function whose row follows the table's row:
    - only the head's check may resolve a reference into the table, through its entry; any
      other function's reference to [0, first public) is refused ("needs the unit's
      public-to-row map"), as before 06-10;
    - the head passes only when the table's span [table row start, head start) passes the
      relocation check like a function: equal length (or ours short only by original alignment
      filler before a 16-aligned head, 07-48's conditions 1, 2, 3 and 5, 07-48b), equal bytes
      (filler included), and each entry an off32 that resolves inside the head or inside the
      span itself to the VA the original LE fixup targets. An entry into any other function is
      refused (06-10 fix round 1, C1 and M1).
    If the account dropped the head, nothing resolves into the table."""
    maps: dict[int, _SegmentMap] = {}
    out = []
    for d in defined:
        seg_map = maps.get(d.segment.index)
        if seg_map is None:
            seg_map = maps[d.segment.index] = _segment_map(module, d.segment, rows, exe.symbols)
        table = seg_map.table
        if table is not None and table.head == d.row:
            out.append((d, _head_reloc(d, exe, seg_map, table)))
        else:
            out.append((d, _reloc(d, exe, seg_map.publics)))
    return out


def checked_functions(
    module: Module, rows: Sequence[FunctionRow], exe: ExeInputs
) -> list[tuple[Defined, RelocResult]]:
    """Every defined function of `module` with its relocation check."""
    return with_relocs(module, defined_functions(module, rows, exe.symbols), rows, exe)


# ---- the unit's account: every game/thunk row exported or marked, nothing else exported ----

CONFIGURE = "configure.py"  # owns the D-12 parser of unit files; check imports it, never copies
STUB_STATUS = "stub, not checked"
SOURCE_PROBLEM = "source"  # the name of a problem that belongs to the unit file, not a row
_REQUIRED_KINDS = (KIND_GAME, KIND_THUNK)  # runtime and data-in-code rows stay exempt (F5)


@functools.cache
def _configure() -> ModuleType:
    """configure.py of this checkout, loaded by path (it is a script, not part of the
    package), or the one already imported from the same file (unitdefs.load_configure, which
    the shared finder loads it with too, so both read through the same module)."""
    try:
        return unitdefs.load_configure(REPO_ROOT / CONFIGURE)
    except unitdefs.UnitDefsError as exc:
        raise CheckError(str(exc)) from None


@dataclass(frozen=True)
class SourceMarks:
    marked: frozenset[str]  # the names markers of the unit's rows use, as written
    defined: frozenset[str]  # the names file-scope definitions of the unit's rows use
    problems: tuple[str, ...]  # the file's own D-12 problems (not a row's completeness)
    marked_starts: frozenset[int] = frozenset()  # starts of the rows marked INCLUDE_ASM
    defined_starts: frozenset[int] = frozenset()  # starts of the rows defined in C


def source_marks(
    text: str,
    rows: Sequence[FunctionRow],
    *,
    names: Mapping[str, int] | None = None,
    all_names: Mapping[str, int] | None = None,
) -> SourceMarks:
    """The unit file read by the shared finder (unitdefs.find, through configure.py's
    translation phases), so configure and check agree on what is marked and defined (D-29).
    `names` and `all_names` map C names to starts as for unitdefs.find (account_unit passes the
    EXE's C names as `all_names`; with neither, the rows' placeholders, the pre-rename reading).
    Its problems are configure's include problems (an #include of anything but a bare header
    name, 06-REVIEW CR-02) and the finder's source
    problems: a conditional the parser refuses, a stale placeholder definition of a renamed row,
    or a marker or definition naming something outside the unit."""
    cfg = _configure()
    try:
        includes = tuple(cfg.include_problems(text))
    except cfg._ConditionalError as exc:
        return SourceMarks(frozenset(), frozenset(), (str(exc),))
    defs = unitdefs.find(text, rows, placeholders=unitdefs.placeholders(rows), names=names,
                         all_names=all_names)  # fmt: skip
    return SourceMarks(frozenset(defs.marked.values()), frozenset(defs.defined.values()),
                       includes + defs.source_problems, frozenset(defs.marked),
                       frozenset(defs.defined))  # fmt: skip


def exe_c_names(symbols: SymbolTable) -> dict[str, int]:
    """C name -> start for every game and thunk row of the EXE `symbols` describes (D-29):
    unitdefs.c_names of its rows and symbols.csv names. CheckError for a func name without
    Watcom's trailing `_`."""
    try:
        return unitdefs.c_names(symbols.rows, symbols.symbols.values())
    except unitdefs.UnitDefsError as exc:
        raise CheckError(f"symbols.csv: {exc}") from None


def refuse_includes(src: Path, text: str) -> None:
    """06-REVIEW CR-02: a unit file whose #include names anything but a bare header name is
    refused before it is compiled (a CheckError naming each include), so the compiler never
    reads an unscanned file such as an attempt's notes.md. configure's include_problems decides;
    text it cannot read (a lone CR) could hide an include, so it is refused here too, naming why."""
    cfg = _configure()
    try:
        problems = cfg.include_problems(text)
    except cfg._ConditionalError as exc:
        raise CheckError(f"{src}: refused before compiling: {exc}") from None
    if problems:
        raise CheckError(f"{src}: refused before compiling: {'; '.join(problems)}")


@dataclass(frozen=True)
class Unaccounted:
    """A mismatch of the unit's account: a row neither checked nor a stub, or a stray public."""

    name: str
    va: int | None  # the row start; None for a public that is no row
    reason: str

    def to_json(self) -> dict[str, Any]:
        return {"name": self.name, "va": None if self.va is None else _hex(self.va),
                "reason": self.reason}  # fmt: skip

    def format(self) -> str:
        where = "" if self.va is None else f"  {_hex(self.va)}"
        return f"MISMATCH  {self.name}{where}  {self.reason}"


@dataclass(frozen=True)
class UnitAccount:
    defined: tuple[Defined, ...]  # checked and landed
    stubs: tuple[FunctionRow, ...]  # marked INCLUDE_ASM: reported, not checked, not landed
    problems: tuple[Unaccounted, ...]


# Where a public of a row's linker name sits when defined_functions did not take it.
_IN_CODE = "in a code segment, but not as a function check can pair with its row"
_AS_DATA = "outside a code segment (data)"


def _place(public: Public, code: Collection[int]) -> str:
    """As 17c's _stray_reason does: data only for a public outside every code segment."""
    return _IN_CODE if public.segment_index in code else _AS_DATA


def _row_reason(linker: str, exported: bool, marked: bool, where: str | None, in_c: bool) -> str:
    """`where` is _place of a public of `linker` that defined_functions did not take, or None."""
    if exported and marked:
        return f"both exported as {linker} and marked INCLUDE_ASM"
    if marked and where:  # 05-REVIEW 17a: such a public of the row's name is no stub
        return f"marked INCLUDE_ASM but exported as {linker} {where}"
    if where:
        return f"exported as {linker} {where}"
    if in_c:
        return f"defined in C but not exported as {linker}"
    return f"neither exported nor marked INCLUDE_ASM (expected public {linker})"


def _stray_reason(public: Public, code: Collection[int]) -> str:
    """Why a public that names no row of the unit is a mismatch. A `static` is an LPUBDEF
    (code review IN-01): check pairs publics with rows by their row names, which a static's
    own name never is, so it can only fail; the reason says so."""
    if not public.local:
        kind = "" if public.segment_index in code else "data, "  # 05-REVIEW 17c
        return f"public {public.name} is {kind}not a function of the unit"
    if public.segment_index in code:
        return (f"public {public.name} is a static (LPUBDEF) function, which check cannot pair "
                "with a row: give it its row's func_ name or keep the row INCLUDE_ASM")  # fmt: skip
    return (f"public {public.name} is static (LPUBDEF) data, which check cannot pair with a "
            "row: make it non-static")  # fmt: skip


def account_unit(
    module: Module,
    rows: Sequence[FunctionRow],
    symbols: SymbolTable,
    text: str,
    *,
    unit_file: bool = True,
) -> UnitAccount:
    """Orchestrator ruling (review round 1): every game and thunk row of `rows` is exactly one
    of (a) exported under its linker name in a code segment, then checked and landed, or (b)
    marked INCLUDE_ASM in `text` with no public of its linker name, then a stub; anything else
    is a mismatch naming the row (a marked row whose name the object exports as data included,
    05-REVIEW 17a). A public of the object that names no row of `rows` is a mismatch too.

    `text` is a unit file (src/<exe>/<unit>.c) unless `unit_file` is False: its D-12 source
    problems (a refused conditional, a marker or definition naming another unit's function)
    are mismatches even when the unit has no game or thunk row, as configure.py refuses that
    file (code review IN-03). A file that is no unit file (the 05-18 runtime pair, Watcom's own
    CMAIN386.C, which configure never reads) gets them only when a row requires them."""
    defined = defined_functions(module, rows, symbols)
    exported = {d.row.start for d in defined}
    first: dict[str, Public] = {}
    for public in module.publics:
        first.setdefault(public.name, public)
    publics = list(first)
    code = {seg.index for seg in module.segments if seg.is_code}
    required = [row for row in rows if row.kind in _REQUIRED_KINDS]
    checked = unit_file or required
    marks = (source_marks(text, rows, all_names=exe_c_names(symbols)) if checked
             else SourceMarks(frozenset(), frozenset(), ()))  # fmt: skip
    stubs, problems, failed = [], [], set()
    for row in required:
        linker = symbols.linker_name(row.start)
        is_exported, is_marked = row.start in exported, row.start in marks.marked_starts
        # A public of the row's name that defined_functions did not take (data, mostly).
        where = _place(first[linker], code) if linker in first and not is_exported else None
        if is_exported != is_marked and not (is_marked and where):
            stubs += [] if is_exported else [row]
            continue
        reason = _row_reason(linker, is_exported, is_marked, where,
                             row.start in marks.defined_starts)  # fmt: skip
        problems.append(Unaccounted(row.name, row.start, reason))
        failed.add(row.start)
    names = _linker_names(rows, symbols)
    problems += [Unaccounted(name, None, _stray_reason(first[name], code))
                 for name in publics if name not in names]  # fmt: skip
    problems += [Unaccounted(SOURCE_PROBLEM, None, p) for p in marks.problems]
    kept = tuple(d for d in defined if d.row.start not in failed)
    return UnitAccount(kept, tuple(stubs), tuple(problems))


@dataclass(frozen=True)
class ByteCompare:
    ok: bool
    differing: int  # bytes outside the relocated fields that differ, plus any length difference
    first_va: int | None
    regions: tuple[int, ...] = ()  # `differing` per BOARD_REGION_BYTES region; they sum to it


# The window around the first differing byte, in instructions per side: the lead-in decodes the
# same bytes, so 3 only place it and show the operand setup; a divergence shows within 4; and
# attempt prints it after every check, so the agent re-reads it each time (261109-gzv).
WINDOW_BEFORE = 3
WINDOW_AFTER = 4
# The region board's grid, counted from the row start (999.7; D-03's plan REGIONs at 256 B and up
# use the same grid). Not flags.py's REGION_SIZE, the 0x10000 fixup-region size (D-33).
BOARD_REGION_BYTES = 0x100


def _masked(reloc: RelocResult) -> set[int]:
    """Every VA inside a relocated field of either side: the bytes compare_bytes ignores."""
    return {va + i for va in reloc.ours | reloc.theirs for i in range(FIELD_SIZE)}


def compare_bytes(ours: bytes, row: FunctionRow, flat: bytes, reloc: RelocResult) -> ByteCompare:
    """Our bytes against the row, ignoring every relocated field of either side (as land.py's
    patch builder keeps the original there). The verdict's kept filler (`reloc.filler`) is the
    original's trailing Watcom filler, judged by relocs (07-48): land keeps those bytes, so they
    count as ours. The verdict's surplus (`reloc.surplus`, rule 1b) is our own filler past the
    row, proven equal to the original's bytes there, so it is not a difference; any other
    length difference counts as differing bytes."""
    masked = _masked(reloc)
    length = row.end - row.start
    ours = ours[: len(ours) - reloc.surplus]
    common = min(len(ours), length)
    diffs = [row.start + i for i in range(common)
             if row.start + i not in masked and ours[i] != flat[row.start + i]]  # fmt: skip
    extra = abs(len(ours) + reloc.filler - length)
    first = diffs[0] if diffs else (row.start + common if extra else None)
    regions = _region_counts(diffs, row, len(ours) + reloc.filler, length)
    return ByteCompare(not diffs and not extra, len(diffs) + extra, first, regions)


def _region_counts(
    diffs: Sequence[int], row: FunctionRow, ours_length: int, length: int
) -> tuple[int, ...]:
    """compare_bytes' differing count per BOARD_REGION_BYTES region from the row start: each
    differing VA in its region, and the length difference byte by byte from the shorter side's
    end to the longer side's (`ours_length` counts the kept filler as ours, as `extra` does). The
    tuple covers the longer side; counts only, never a byte (999.7)."""
    longer = max(ours_length, length)
    counts = [0] * -(-longer // BOARD_REGION_BYTES)
    for va in diffs:
        counts[(va - row.start) // BOARD_REGION_BYTES] += 1
    for offset in range(min(ours_length, length), longer):
        counts[offset // BOARD_REGION_BYTES] += 1
    return tuple(counts)


@dataclass(frozen=True)
class WindowInsn:
    """One instruction of the difference window: its address, mnemonic and operands, never its
    bytes. `relocated`: one of its bytes is in a relocated field of either side (the union
    compare_bytes ignores, batch.tokens' rule)."""

    va: int
    mnemonic: str
    operands: str
    relocated: bool

    def to_json(self) -> dict[str, Any]:
        return {"va": _hex(self.va), "mnemonic": self.mnemonic, "operands": self.operands,
                "relocated": self.relocated}  # fmt: skip


@dataclass(frozen=True)
class WindowRow:
    """One row of the window: our instruction beside the original's, None where that side has
    none. `first` marks the row of the first differing instruction."""

    first: bool
    ours: WindowInsn | None
    original: WindowInsn | None

    def to_json(self) -> dict[str, Any]:
        return {"first": self.first,
                "ours": None if self.ours is None else self.ours.to_json(),
                "original": None if self.original is None else self.original.to_json()}  # fmt: skip


def _window_side(
    code: bytes, va: int, sites: frozenset[int], masked: set[int], first_va: int
) -> tuple[int, list[WindowInsn]]:
    """(before-count, cells) of one side: the instruction that ends past `first_va` (or none,
    when the side ends first), up to WINDOW_BEFORE before it and WINDOW_AFTER after it.
    `sites` are that side's fixup fields, inline data for the decode (as relocs decodes)."""
    insns = list(decode(code, va, data_sites=sites))
    at = next((i for i, insn in enumerate(insns) if insn.va + insn.size > first_va), len(insns))
    start = max(0, at - WINDOW_BEFORE)
    cells = [WindowInsn(insn.va, insn.mnemonic, insn.op_str,
                        any(a in masked for a in range(insn.va, insn.va + insn.size)))
             for insn in insns[start : at + WINDOW_AFTER + 1]]  # fmt: skip
    return at - start, cells


def difference_window(
    ours: bytes, row: FunctionRow, flat: bytes, reloc: RelocResult, first_va: int
) -> tuple[WindowRow, ...]:
    """Our instructions beside the original's around `first_va`, the first differing byte, at
    most WINDOW_BEFORE + 1 + WINDOW_AFTER rows. The two sides are aligned on the instruction
    that holds the difference (the `first` row); a side with fewer instructions before it gets
    None cells at the top. Feeds no verdict: attempt prints it (261109-gzv)."""
    masked = _masked(reloc)
    sides = (_window_side(ours, row.start, reloc.ours, masked, first_va),
             _window_side(flat[row.start : row.end], row.start, reloc.theirs, masked, first_va))
    before = max(count for count, _ in sides)
    columns = [[None] * (before - count) + cells for count, cells in sides]
    height = max(len(column) for column in columns)
    ours_col, original_col = (column + [None] * (height - len(column)) for column in columns)
    rows = list(zip(ours_col, original_col, strict=True))
    while rows and rows[-1] == (None, None):
        rows.pop()
    return tuple(WindowRow(i == before, mine, theirs) for i, (mine, theirs) in enumerate(rows))


def _shapes(
    ours: bytes, row: FunctionRow, flat: bytes, reloc: RelocResult
) -> tuple[structure.Shape, structure.Shape]:
    """Code length, blocks and branches of ours and of the original row, each side decoded
    over its own relocated fields. Feeds no verdict: attempt prints it beside the window."""
    return (structure.shape(ours, row.start, reloc.ours),
            structure.shape(bytes(flat[row.start : row.end]), row.start, reloc.theirs))


# ---- objdiff ----


def objdiff_argv(target_o: Path, base_o: Path, symbol: str) -> list[str]:
    """The one-shot diff spike 005 ran: left (-1) is the target, right (-2) our base."""
    return [OBJDIFF, "diff", "-1", str(target_o), "-2", str(base_o), "-o", "-", symbol]


def match_percent(doc: object, symbol: str) -> float:
    """`match_percent` of `symbol` in `left.symbols`; absent, malformed or out of [0, 100]
    counts as 0.0, never as a match."""
    left = doc.get("left") if isinstance(doc, dict) else None
    entries = left.get("symbols") if isinstance(left, dict) else None
    for entry in entries if isinstance(entries, list) else ():
        if not isinstance(entry, dict) or entry.get("name") != symbol:
            continue
        value = entry.get("match_percent")
        if isinstance(value, bool) or not isinstance(value, int | float):
            return 0.0
        return float(value) if math.isfinite(value) and 0.0 <= value <= PERFECT else 0.0
    return 0.0


def objdiff_percent(target_o: Path, base_o: Path, symbol: str, *, runner: Runner) -> float:
    text = runner(objdiff_argv(target_o, base_o, symbol))
    try:
        doc = json.loads(text)
    except ValueError as exc:
        raise CheckError(f"{OBJDIFF} printed no JSON for {symbol}: {exc}") from exc
    return match_percent(doc, symbol)


def default_objdiff_runner(target: str = "<exe>/<unit>") -> Runner:
    """Runs objdiff-cli from PATH; CheckError when it is absent (the host: it exists only in the
    container)."""
    path = shutil.which(OBJDIFF)
    if path is None:
        raise CheckError(
            f"{OBJDIFF} is not on PATH; it exists only in the container: run "
            f"`{CONTAINER_HINT.format(target=target)}`"
        )

    def run(argv: Sequence[str]) -> str:
        proc = subprocess.run([path, *argv[1:]], capture_output=True, text=True,
                              timeout=OBJDIFF_TIMEOUT, check=False)  # fmt: skip
        if proc.returncode != 0:
            detail = (proc.stderr or "").strip().splitlines()
            raise CheckError(f"{OBJDIFF} exited {proc.returncode}"
                             + (f": {detail[0]}" if detail else ""))  # fmt: skip
        return proc.stdout

    return run


# ---- results ----


def _raw_fields_json(fields: Iterable[RawField]) -> list[dict[str, str]]:
    return [{"va": _hex(f.va), "kind": f.kind} for f in fields]


@dataclass(frozen=True)
class FunctionCheck:
    name: str
    va: int
    size: int
    objdiff_percent: float
    reloc: RelocResult
    bytes_ok: bool
    differing: int
    first_va: int | None
    raw_fields: tuple[RawField, ...] = ()  # the unit's raw fields inside this row (18b)
    window: tuple[WindowRow, ...] = ()  # ours beside the original at the first difference
    regions: tuple[int, ...] = ()  # compare_bytes' differing count per 0x100 region (999.7)
    # structure.shape of ours and of the original (todo structure-first-large-functions)
    shape: tuple[structure.Shape, structure.Shape] | None = None

    @property
    def ok(self) -> bool:
        return self.objdiff_percent == PERFECT and self.reloc.ok and self.bytes_ok

    @property
    def surplus(self) -> int:
        """Our own alignment filler past the row the verdict accepted (rule 1b)."""
        return self.reloc.surplus

    @property
    def filler(self) -> int:
        """The original trailing filler kept after our bytes: the verdict's own count, the one
        land reads too (07-48)."""
        return self.reloc.filler

    def to_json(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "va": _hex(self.va),
            "size": self.size,
            "objdiff_percent": self.objdiff_percent,
            "reloc": {"ok": self.reloc.ok, "problems": list(self.reloc.problems)},
            "bytes": {"ok": self.bytes_ok, "differing": self.differing,
                      "first_va": None if self.first_va is None else _hex(self.first_va),
                      "filler": self.filler, "regions": list(self.regions)},
            "raw_fields": _raw_fields_json(self.raw_fields),
            "window": [row.to_json() for row in self.window],
            **({} if self.shape is None else {"shape": {"ours": self.shape[0].to_json(),
                                                        "original": self.shape[1].to_json()}}),
        }  # fmt: skip

    def _bytes_line(self) -> str:
        if not self.bytes_ok:
            return f"bytes {self.differing} differ from {_hex(self.first_va or self.va)}"
        if self.surplus:
            return f"bytes ok, {self.surplus} bytes of our filler past the row equal the original"
        if not self.filler:
            return "bytes ok"
        # Only a passing verdict lands, so only then is the original's filler kept (07-48).
        kept = " kept" if self.reloc.ok else ""
        return f"bytes ok, {self.filler} bytes of trailing filler{kept}"

    def format(self) -> list[str]:
        reloc = "reloc ok" if self.reloc.ok else f"reloc FAILED ({len(self.reloc.problems)})"
        same = self._bytes_line()
        head = "OK      " if self.ok else "MISMATCH"
        lines = [f"{head}  {self.name}  {_hex(self.va)}  {self.size} bytes  "
                 f"objdiff {self.objdiff_percent:g}%  {reloc}  {same}"]  # fmt: skip
        return lines + [f"          {problem}" for problem in self.reloc.problems]


@dataclass(frozen=True)
class Refused:
    """What the land step did not land and fails the splice: a function whose relocation check
    failed, or a mismatch of the unit's account (a row neither exported nor marked, a stray
    public, whose va is None)."""

    name: str
    va: int | None
    problems: tuple[str, ...]

    def lines(self) -> list[str]:
        where = "" if self.va is None else f" at {_hex(self.va)}"
        return [f"  REFUSED {self.name}{where}: {p}"
                for p in self.problems or ("relocation check failed",)]  # fmt: skip


@dataclass(frozen=True)
class ExeLand:
    """The land step for one EXE: every checked function spliced, and the SHA-1."""

    exe: str
    result: LandResult
    refused: tuple[Refused, ...] = ()

    @property
    def ok(self) -> bool:
        return self.result.ok and not self.refused

    def to_json(self) -> dict[str, Any]:
        first = self.result.first_difference
        return {
            "exe": self.exe,
            "sha1": self.result.sha1,
            "expected": self.result.expected,
            "ok": self.ok,
            "landed": len(self.result.landed),
            "refused": [r.name for r in self.refused],
            "first_difference": None if first is None else _hex(first),
        }

    def format(self) -> list[str]:
        r = self.result
        landed = f"landed {len(r.landed)}"
        if r.ok:
            line = f"{'OK' if self.ok else 'MISMATCH'} {self.exe} sha1 {r.sha1} {landed}"
        else:
            line = f"MISMATCH {self.exe} sha1 {r.sha1} != manifest {r.expected} {landed}"
            if r.first_difference is not None:
                line += f"; first difference at VA {_hex(r.first_difference)}"
        return [line, *(text for f in self.refused for text in f.lines())]


@dataclass(frozen=True)
class CheckResult:
    exe: str  # config stem, as given on the command line
    unit: str
    compiler: str
    flags: tuple[str, ...]
    functions: tuple[FunctionCheck, ...]
    splices: tuple[ExeLand, ...]
    target: TargetResult | None = None
    compile_output: str = ""
    problems: tuple[Unaccounted, ...] = ()  # the unit's account (review round 1)
    stubs: tuple[FunctionRow, ...] = ()  # marked INCLUDE_ASM: not checked, not landed
    timings: dict[str, float] = field(default_factory=dict)  # compile, land, diff (JSON only)

    @property
    def ok(self) -> bool:
        return (bool(self.functions) and all(fn.ok for fn in self.functions)
                and not self.problems
                and bool(self.splices) and all(s.ok for s in self.splices))  # fmt: skip

    @property
    def exit_code(self) -> int:
        return EXIT_OK if self.ok else EXIT_MISMATCH

    def _target_json(self) -> dict[str, Any]:
        if self.target is None:
            return {"raw_fields": [], "undecoded": []}
        return {"raw_fields": _raw_fields_json(self.target.raw_fields),
                "undecoded": [_hex(va) for va in self.target.undecoded]}  # fmt: skip

    def to_json(self) -> dict[str, Any]:
        return {
            "exe": self.exe,
            "unit": self.unit,
            "compiler": self.compiler,
            "flags": list(self.flags),
            "functions": [fn.to_json() for fn in self.functions],
            "problems": [p.to_json() for p in self.problems],
            "stubs": [{"name": row.name, "va": _hex(row.start), "status": STUB_STATUS}
                      for row in self.stubs],  # fmt: skip
            "splice": [s.to_json() for s in self.splices],
            "target": self._target_json(),
            "timings": dict(self.timings),
            "ok": self.ok,
        }

    def format(self) -> str:
        lines = [f"check {self.exe}/{self.unit}  {self.compiler} {' '.join(self.flags)}"]
        for fn in self.functions:
            lines += fn.format()
        lines += [p.format() for p in self.problems]
        lines += [f"STUB      {row.name}  {_hex(row.start)}  {STUB_STATUS}" for row in self.stubs]
        target = self._target_json()
        if target["raw_fields"] or target["undecoded"]:
            raw = ", ".join(f"{f['va']} {f['kind']}" for f in target["raw_fields"]) or "none"
            lines.append(f"target: raw fields {raw}; undecoded "
                         f"{', '.join(target['undecoded']) or 'none'}")  # fmt: skip
        for s in self.splices:
            lines += [f"splice {line}" if i == 0 else line for i, line in enumerate(s.format())]
        lines.append("ok" if self.ok else "MISMATCH")
        return "\n".join(lines)


# ---- one source ----


@dataclass(frozen=True)
class SourceCheck:
    compiler: str
    flags: tuple[str, ...]
    functions: tuple[FunctionCheck, ...]
    target: TargetResult
    compile_output: str
    problems: tuple[Unaccounted, ...] = ()
    stubs: tuple[FunctionRow, ...] = ()


def read_source(src: Path) -> str:
    """The unit file's text for the D-12 parser, decoded as configure.py's _check_source does:
    from its bytes, with no newline translation (so the parser sees, and refuses, a lone CR),
    and strictly, so a file that is not UTF-8 is refused (05-REVIEW 17b), never read with
    replacement characters that could hide a marker."""
    try:
        return Path(src).read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CheckError(f"{src}: not UTF-8 ({exc})") from None


def _target_rows(
    rows: Sequence[FunctionRow], checked: Iterable[tuple[Defined, RelocResult]]
) -> list[FunctionRow]:
    """`rows` with each row whose verdict passed with kept trailing filler cut at our length
    (start + reloc.length, 07-48): objdiff then compares only what relocs proved, never the
    original's filler as instructions we lack. A row whose verdict passed with our own filler
    past it (rule 1b) runs to our end instead, over original bytes relocs proved equal to ours,
    never past the next row. Every other row stays whole."""
    cut = {d.row.start: dataclasses.replace(d.row, end=d.row.start + reloc.length)
           for d, reloc in checked if reloc.ok and reloc.filler and reloc.length}  # fmt: skip
    cut |= {d.row.start: dataclasses.replace(d.row, end=d.row.end + reloc.surplus)
            for d, reloc in checked if reloc.ok and reloc.surplus}  # fmt: skip
    return [cut.get(row.start, row) for row in rows]


def check_source(
    exe: ExeInputs,
    unit: str,
    src: Path,
    rows: Sequence[FunctionRow],
    *,
    build_dir: Path,
    compile_fn: Callable[..., Any],
    objdiff_runner: Runner,
    options: CompileOptions | None = None,
    unit_file: bool = True,
    rule_path: str | None = None,
) -> SourceCheck:
    """Compile `src`, convert it, cut the target of `rows` and check every function the object
    defines among `rows` (objdiff, relocation check, bytes). `unit` names the outputs
    <root>/<exe>/obj|base|target/<unit>.*, where <root> is object_root(build_dir, options).
    A unit file is compiled under its unit's cflags rule, selected by `rule_path` (None:
    unit_rule_path of `exe` and `unit`), wherever `src` is (D-27 P1).
    Plan 05-18 calls this for the cmain386 runtime pair with `unit_file=False`: that source is
    Watcom's own CMAIN386.C, read in place, not a unit file configure.py checks (IN-03), and
    takes the rule of its own path unless `rule_path` is given. A
    unit file with a path include is refused before it compiles (refuse_includes).

    The target is cut after the relocation check: a row whose verdict passed with kept
    trailing filler (07-48) is cut at our length (`_target_rows`), so objdiff compares only
    what relocs proved. The land step, `write_target` and the sweep's own cut are unchanged."""
    check_unit_name(unit)
    options = options or CompileOptions()
    paths = UnitPaths.of(object_root(build_dir, options), exe.stem, unit)
    text = read_source(src)
    if unit_file:
        refuse_includes(src, text)
        rule_path = rule_path or unit_rule_path(exe.stem, unit)
    compiled = _compile(compile_fn, Path(src), paths.obj, options, rule_path=rule_path)
    module = read_module(paths.obj)
    _write(paths.base, write_elf(convert(module)))
    # The target is written only after the relocation check (its rows depend on the verdicts),
    # so an earlier run's target must not outlive a run that raises before it (07-48 review).
    paths.target.unlink(missing_ok=True)
    account = account_unit(module, rows, exe.symbols, text, unit_file=unit_file)
    checked = with_relocs(module, account.defined, rows, exe)
    if not checked and not account.problems:
        raise CheckError(f"{src} defines no function of unit {unit}")
    target_rows = _target_rows(rows, checked)
    target = build_target(exe.le, target_rows, exe.symbols, flat=exe.flat, fixups=exe.fixups)
    _write(paths.target, target.data)
    functions = []
    for d, reloc in checked:
        same = compare_bytes(d.ours, d.row, exe.flat, reloc)
        window = ()
        if same.first_va is not None:
            window = difference_window(d.ours, d.row, exe.flat, reloc, same.first_va)
        percent = objdiff_percent(paths.target, paths.base, d.symbol, runner=objdiff_runner)
        raw = tuple(f for f in target.raw_fields if d.row.start <= f.va < d.row.end)
        functions.append(FunctionCheck(d.row.name, d.row.start, d.size, percent, reloc,
                                       same.ok, same.differing, same.first_va, raw,
                                       window=window, regions=same.regions,
                                       shape=_shapes(d.ours, d.row, exe.flat, reloc)))  # fmt: skip
    return SourceCheck(compiled.rule.spec, tuple(compiled.rule.flags), tuple(functions), target,
                       compiled.output, account.problems, account.stubs)  # fmt: skip


# ---- the land step check and `ninja verify` share ----

# What each provenance field records, for the refusal message (compiler.PROV_KEYS).
_PROV_FIELDS = {"compiler": "the compiler", "flags": "the flags",
                "source_sha256": "the source", "version": "the stamp format"}  # fmt: skip


def _unread_state(stamp: Path) -> str:
    """Why read_provenance gave nothing for `stamp`: missing, of another stamp format (a
    format-1 stamp lacks the header and object hashes), or unreadable."""
    if not stamp.exists():
        return "missing"
    try:
        version = json.loads(stamp.read_text(encoding="utf-8")).get("version")
    except (OSError, ValueError, AttributeError):
        version = None
    if isinstance(version, int) and not isinstance(version, bool) and version != PROV_VERSION:
        return f"of stamp format {version}, not format {PROV_VERSION}"
    return "unreadable or of the wrong shape"


def _stale(obj: Path, src: Path, why: str) -> CheckError:
    return CheckError(f"stale object {obj}: {why}; run ninja (`ninja objects`) to rebuild it "
                      f"from {src}")  # fmt: skip


def check_provenance(
    obj: Path,
    src: Path,
    options: CompileOptions,
    *,
    src_root: Path,
    data: bytes,
    rule_path: str | None = None,
) -> None:
    """DI-06 part a: ninja's land step lands `obj` only while its provenance stamp equals what
    `reverseapoc cc` would record for `src` today (the source, the cflags table and Watcom
    manifest of `options`, the rule the table assigns, the headers under include/) and for
    `obj` as it is on disk (its bytes are the ones stamped). The rule and the compile root are
    selected as a compile of `src` selects them: by `rule_path` (unit_rule_path; None: the
    source's own path) and _compile_root_for(`src_root`) (D-27 P1). A stamp that is missing,
    unreadable, of another shape or format, or stale is a CheckError naming the object. Nothing
    turns this off: the land step has no option or variable that skips it."""
    why = _stale_reasons(obj, src, options, src_root=src_root, data=data, rule_path=rule_path)
    if why:
        raise _stale(obj, src, "; ".join(why))


def _stale_reasons(
    obj: Path,
    src: Path,
    options: CompileOptions,
    *,
    src_root: Path,
    data: bytes,
    rule_path: str | None = None,
) -> list[str]:
    """check_provenance's comparison, returned instead of raised: why `obj`'s stamp is not what
    a compile of `src` would record today for the bytes `data`, empty when it is. A file the
    comparison cannot read is a CheckError, as a compile reading it would fail."""
    stamp = provenance_path(obj)
    found = read_provenance(obj)
    if found is None:
        return [f"no provenance stamp: {stamp} is {_unread_state(stamp)}"]
    cflags = Path(options.cflags) if options.cflags is not None else DEFAULT_CFLAGS
    manifest = (Path(options.watcom_manifest) if options.watcom_manifest is not None
                else DEFAULT_WATCOM_MANIFEST)  # fmt: skip
    root = _compile_root_for(src_root)
    try:
        rule = source_rule(src, cflags=cflags, root=root, manifest=manifest, rule_path=rule_path)
        today = provenance(rule, src, data, cflags=cflags, manifest=manifest, root=root)
    except (OSError, ValueError) as exc:
        raise CheckError(f"cannot check the provenance of {obj}: {exc}") from exc
    names = {**_PROV_FIELDS, "cflags_sha256": str(cflags), "watcom_sha256": str(manifest),
             "include_sha256": f"the headers under {root / INCLUDE_DIR}"}  # fmt: skip
    changed = [names[key] for key in PROV_KEYS
               if key != "object_sha256" and found.get(key) != today[key]]  # fmt: skip
    why = [f"{', '.join(changed)} changed since it was built"] if changed else []
    if found.get("object_sha256") != today["object_sha256"]:
        why.append("the object is not the one its stamp was written for (its bytes changed)")
    return why


def _reused_object(
    obj: Path, src: Path, options: CompileOptions, *, src_root: Path, rule_path: str
) -> bytes | None:
    """The stored bytes of a sibling unit's object when a check may land them without compiling
    (261107-qzx): only for a D-24 view (_is_view), so the gate, `gate --all`, a flag re-gate and
    `ninja verify` never reuse, and only while _stale_reasons over exactly these bytes is empty,
    so the stamp's PROV_KEYS (source, rule compiler and flags, cflags table, Watcom manifest,
    headers, the object's own hash, the stamp format) are what check_provenance compares. None
    means compile it. The object is read once: the bytes compared are the bytes landed."""
    if not _is_view(Path(src_root).resolve()) or not obj.is_file():
        return None
    data = obj.read_bytes()
    stale = _stale_reasons(obj, src, options, src_root=src_root, data=data, rule_path=rule_path)
    return None if stale else data


def _sibling_object(
    compile_fn: Callable[..., Any],
    src: Path,
    obj: Path,
    options: CompileOptions,
    *,
    src_root: Path,
    rule_path: str,
    main_obj: Path,
) -> bytes:
    """The bytes of a unit the land step compiles: its stored object while _reused_object takes
    it, else the main build's (`main_obj`) on the same terms (run 20261225-spend: a view's first
    check compiled all 233 units), else a fresh compile's."""
    for stored in (obj, main_obj):
        data = _reused_object(stored, src, options, src_root=src_root, rule_path=rule_path)
        if data is not None:
            return data
    _compile(compile_fn, src, obj, options, rule_path=rule_path,
             root=_compile_root_for(src_root))  # fmt: skip
    return obj.read_bytes()


def landed_function(d: Defined, reloc: RelocResult) -> LandedFunction:
    """What land patches for `d`: our bytes up to the row's end. Our own filler past the row
    (rule 1b, `reloc.surplus`) is never landed: it equals the original's bytes there."""
    return LandedFunction(d.row, d.ours[: len(d.ours) - reloc.surplus], reloc)


def _land_exe(
    exe: ExeInputs,
    *,
    src_root: Path,
    build_dir: Path,
    compile_fn: Callable[..., Any] | None,
    options: CompileOptions,
    fresh: Collection[tuple[str, str]],
) -> ExeLand:
    landed, refused = [], []
    # Without compile_fn the objects are ninja's; compiled here, they go where check_source puts
    # them for the same options, never over ninja's with other options (WR-01). In a D-24 view a
    # unit not in `fresh` lands its stored object, or the main build's, while its stamp is
    # fresh, and is compiled otherwise (_sibling_object, 261107-qzx).
    root = Path(build_dir) if compile_fn is None else object_root(build_dir, options)
    for unit in exe.units:
        src = Path(src_root) / exe.stem / f"{unit.unit}{SOURCE_SUFFIX}"
        if not src.is_file():
            continue  # a unit without C has nothing to land
        obj = UnitPaths.of(root, exe.stem, unit.unit).obj
        text = read_source(src)
        rule_path = unit_rule_path(exe.stem, unit.unit)
        # Each object is read once: the stamp check hashes what is parsed and landed.
        if compile_fn is not None and (exe.target.name, unit.unit) not in fresh:
            refuse_includes(src, text)
            main_obj = UnitPaths.of(REPO_ROOT / "build", exe.stem, unit.unit).obj
            data = _sibling_object(compile_fn, src, obj, options, src_root=src_root,
                                   rule_path=rule_path, main_obj=main_obj)  # fmt: skip
        elif not obj.is_file():
            raise CheckError(f"{obj} not found: run ninja first (`ninja objects`) to compile "
                             f"{src}")  # fmt: skip
        else:
            data = obj.read_bytes()
        if compile_fn is None:
            check_provenance(obj, src, options, src_root=src_root, data=data, rule_path=rule_path)
        rows = [row for row in exe.rows if row.unit == unit.unit]
        module = parse_module(data, obj)
        account = account_unit(module, rows, exe.symbols, text)
        refused += [Refused(p.name, p.va, (p.reason,)) for p in account.problems]
        for d, reloc in with_relocs(module, account.defined, rows, exe):
            if reloc.ok:
                landed.append(landed_function(d, reloc))
            else:
                refused.append(Refused(d.row.name, d.row.start, reloc.problems))
    result = land(exe.le, landed, expected_sha1=exe.target.sha1, flat=exe.flat)
    return ExeLand(exe.target.name, result, tuple(refused))


def land_all(
    manifest: Path,
    *,
    orig_dir: Path,
    config_root: Path,
    src_root: Path,
    build_dir: Path,
    compile_fn: Callable[..., Any] | None = None,
    options: CompileOptions | None = None,
    fresh: Collection[tuple[str, str]] = frozenset(),
    loaded: Mapping[str, ExeInputs] | None = None,
) -> list[ExeLand]:
    """Land every defined function of every compiled unit (a unit with src/<exe>/<unit>.c) of
    every manifest target that has config/<exe>/units.csv (orchestrator ruling F4: an EXE
    without units.csv is skipped, so SMKP.EXE never appears). With `compile_fn` each unit is
    compiled first, into object_root(build_dir, options), except the (name, unit) pairs in
    `fresh` whose object is already built there, and, when `src_root` is a D-24 view, a unit
    whose stored object's stamp is still fresh (_reused_object, 261107-qzx); without it, the
    objects ninja built under `build_dir` are landed. `loaded` reuses ExeInputs by manifest name.
    `src_root` and `config_root` go into the options (with_roots), so compiling another tree
    never writes ninja's objects (DI-06 part b)."""
    loaded = loaded or {}
    options = with_roots(options or CompileOptions(), src_root=src_root, config_root=config_root)
    out = []
    for target in load_manifest(manifest):
        if not (Path(config_root) / exe_stem(target.name) / "units.csv").is_file():
            continue
        exe = loaded.get(target.name) or load_exe(target, orig_dir=orig_dir, manifest=manifest,
                                                  config_root=config_root)  # fmt: skip
        out.append(_land_exe(exe, src_root=src_root, build_dir=build_dir,
                             compile_fn=compile_fn, options=options, fresh=fresh))  # fmt: skip
    return out


# ---- the target object of one unit (the ninja `target` edge) ----


def write_target(
    exe: str, unit: str, out: Path, *, orig_dir: Path, manifest: Path, config_root: Path
) -> tuple[TargetResult, int]:
    """Cut the target object of `unit` and write it to `out`; returns it with its row count."""
    target = select_exe(load_manifest(manifest), exe, manifest)
    inputs = load_exe(target, orig_dir=orig_dir, manifest=manifest, config_root=config_root)
    rows = inputs.unit_rows(unit)
    result = build_target(inputs.le, rows, inputs.symbols, flat=inputs.flat, fixups=inputs.fixups)
    _write(Path(out), result.data)
    return result, len(rows)


def format_target(out: Path, result: TargetResult, rows: int) -> str:
    """One line: the object, its row count, and the raw fields and undecoded sites (05-08)."""
    raw = ", ".join(f"{_hex(f.va)} {f.kind}" for f in result.raw_fields) or "none"
    undecoded = ", ".join(_hex(va) for va in result.undecoded) or "none"
    return f"wrote {out}: {rows} rows; raw fields {raw}; undecoded {undecoded}"


# ---- one unit ----


def check_unit(
    exe: str,
    unit: str,
    *,
    orig_dir: Path,
    manifest: Path,
    config_root: Path,
    src_root: Path,
    build_dir: Path,
    watcom_dir: Path | None = None,
    cflags: Path | None = None,
    watcom_manifest: Path | None = None,
    log: Path | None = None,
    compile_fn: Callable[..., Any] | None = None,
    objdiff_runner: Runner | None = None,
) -> CheckResult:
    """The D-16 evidence for one unit: every defined function checked, then every EXE landed."""
    check_unit_name(unit)
    targets = load_manifest(manifest)
    target = select_exe(targets, exe, manifest)
    runner = objdiff_runner or default_objdiff_runner(f"{exe}/{unit}")
    inputs = load_exe(target, orig_dir=orig_dir, manifest=manifest, config_root=config_root)
    rows = inputs.unit_rows(unit)
    src = Path(src_root) / inputs.stem / f"{unit}{SOURCE_SUFFIX}"
    if not src.is_file():
        raise CheckError(f"{src} not found: scaffold it with `uv run reverseapoc units "
                         f"{target.name} --write-src {unit}`")  # fmt: skip
    compile_fn = compile_fn or compile_source
    options = CompileOptions(cflags, watcom_manifest, watcom_dir, log, src_root=Path(src_root),
                             config_root=Path(config_root))  # fmt: skip
    compiling = 0.0

    def timed_compile(*args: Any, **kwargs: Any) -> Any:
        nonlocal compiling
        began = time.perf_counter()
        try:
            return compile_fn(*args, **kwargs)
        finally:
            compiling += time.perf_counter() - began

    began = time.perf_counter()
    source = check_source(inputs, unit, src, rows, build_dir=build_dir, compile_fn=timed_compile,
                          objdiff_runner=runner, options=options)  # fmt: skip
    checked = time.perf_counter()
    splices = land_all(manifest, orig_dir=orig_dir, config_root=config_root, src_root=src_root,
                       build_dir=build_dir, compile_fn=compile_fn, options=options,
                       fresh={(target.name, unit)}, loaded={target.name: inputs})  # fmt: skip
    landed = time.perf_counter()
    timings = {"compile": compiling, "land": landed - checked,
               "diff": max(0.0, checked - began - compiling)}  # fmt: skip
    return CheckResult(exe, unit, source.compiler, source.flags, source.functions,
                       tuple(splices), source.target, source.compile_output,
                       source.problems, source.stubs, timings)  # fmt: skip


# ---- the D-17 sweep ----

SWEEP_COMPILER = "wcc386"
SWEEP_VERSIONS = ("10.6", "10.5", "11.0")
SWEEP_CPU = ("-4r", "-5r")
SWEEP_OPT = ((), ("-ox",), ("-os",), ("-ot",), ("-oneatx",))
NO_STACK_CHECKS = "-s"
SWEEP_FPU = "-fpi"
NOT_INSTALLED = "not installed"
COMPILE_FAILED = "compile failed"
NOT_DEFINED = "not defined"
SWEEP_RULE = "*  {spec}  {flags}\n"  # one `*` rule: every source takes it


def sweep_cells(*, chk: bool) -> list[tuple[str, tuple[str, ...]]]:
    """(version, flags) of every D-17 cell: 30, or 60 when -s is toggled for a __CHK caller."""
    stacks = ((NO_STACK_CHECKS,), ()) if chk else ((NO_STACK_CHECKS,),)
    return [(version, (cpu, *opt, *stack, SWEEP_FPU)) for version in SWEEP_VERSIONS
            for cpu in SWEEP_CPU for opt in SWEEP_OPT for stack in stacks]  # fmt: skip


@dataclass(frozen=True)
class SweepCell:
    number: int  # 1-based
    version: str
    flags: tuple[str, ...]
    status: str = ""  # NOT_INSTALLED, COMPILE_FAILED, NOT_DEFINED, or "" once measured
    percent: float = 0.0
    reloc_ok: bool = False
    differing: int = 0
    first_va: int | None = None  # the first differing byte; None when exact or not measured
    size: int | None = None  # our function's bytes under this cell; None when not measured

    @property
    def measured(self) -> bool:
        return not self.status

    def rank(self) -> tuple[bool, float, int]:
        """Smaller is better: a passing relocation check, then objdiff, then fewer bytes."""
        return (not self.reloc_ok, -self.percent, self.differing)

    def line(self) -> str:
        head = f"cell {self.number:02d}  {SWEEP_COMPILER}@{self.version}  {' '.join(self.flags)}"
        if not self.measured:
            return f"{head}  {self.status}"
        reloc = "reloc ok" if self.reloc_ok else "reloc FAILED"
        first = "none" if self.first_va is None else _hex(self.first_va)
        size = "none" if self.size is None else self.size
        return (f"{head}  objdiff {self.percent:g}%  {reloc}  differing {self.differing}  "
                f"first_va {first}  size {size}")  # fmt: skip

    def to_json(self) -> dict[str, Any]:
        measured = self.measured
        first_va = self.first_va if measured else None
        return {
            "cell": self.number,
            "compiler": f"{SWEEP_COMPILER}@{self.version}",
            "flags": list(self.flags),
            "status": self.status or "measured",
            "objdiff_percent": self.percent if measured else None,
            "reloc_ok": self.reloc_ok if measured else None,
            "differing": self.differing if measured else None,
            "first_va": None if first_va is None else _hex(first_va),
            "size": self.size if measured else None,
        }


@dataclass(frozen=True)
class SweepReport:
    exe: str
    unit: str
    function: str
    chk: bool
    cells: tuple[SweepCell, ...]
    best: tuple[SweepCell, ...]
    log_path: Path
    # D-15's second stage: None when it did not run (ruling F11: defaults keep the seven-field
    # positional construction working).
    stage2: tuple[SweepCell, ...] | None = None
    stage2_best: tuple[SweepCell, ...] | None = None

    @property
    def stage2_from(self) -> int | None:
        """The stage-1 cell stage 2 varies: the first best cell."""
        return self.best[0].number if self.stage2 is not None and self.best else None

    @property
    def lines(self) -> list[str]:
        caller = "yes" if self.chk else "no"
        head = f"sweep {self.exe}/{self.unit} {self.function}  calls __CHK: {caller}"
        lines = [head, *(cell.line() for cell in self.cells), f"best: {_cell_list(self.best)}"]
        if self.stage2 is None:
            return lines
        return [*lines, f"stage 2 from cell {self.stage2_from:02d}",
                *(cell.line() for cell in self.stage2),
                f"stage 2 best: {_cell_list(self.stage2_best or ())}"]  # fmt: skip

    def to_json(self) -> dict[str, Any]:
        stage2 = None
        if self.stage2 is not None:
            stage2 = {"from": self.stage2_from,
                      "cells": [cell.to_json() for cell in self.stage2],
                      "best": [cell.number for cell in self.stage2_best or ()]}  # fmt: skip
        return {
            "exe": self.exe,
            "unit": self.unit,
            "function": self.function,
            "chk": self.chk,
            "cells": [cell.to_json() for cell in self.cells],
            "best": [cell.number for cell in self.best],
            "stage2": stage2,
            "log": str(self.log_path),
        }


def _cell_list(cells: Sequence[SweepCell]) -> str:
    return ", ".join(f"cell {cell.number:02d}" for cell in cells) or "none"


def calls_chk(row: FunctionRow, exe: ExeInputs) -> bool:
    """Whether `row` calls a functions.csv runtime row named __CHK."""
    chk = {r.start for r in exe.rows if r.name == CHK_PUBLIC}
    if not chk:
        return False
    sites = {fx.src_va: fx.size for fx in exe.fixups}
    return any(dest in chk for _, dest in branch_fields(row, exe.flat, sites))


def _sweep_row(exe: ExeInputs, rows: Sequence[FunctionRow], function: str) -> FunctionRow:
    for row in rows:
        if function in (row.name, exe.symbols.linker_name(row.start)):
            return row
    raise CheckError(f"{function} is not a function of the unit")


@dataclass(frozen=True)
class _SweepSetup:
    exe: ExeInputs
    rows: Sequence[FunctionRow]
    row: FunctionRow
    src: Path
    work: Path  # build/sweep/<exe>/<unit>
    target_o: Path
    compile_fn: Callable[..., Any]
    runner: Runner
    options: CompileOptions


def _compile_cell(setup: _SweepSetup, number: int, version: str, flags: Sequence[str]) -> Path:
    """The cell's object, compiled with a temporary one-rule cflags file in `setup.work`."""
    rule = setup.work / f"cell-{number:02d}.cflags"
    if rule.resolve() == Path(DEFAULT_CFLAGS).resolve():  # T-05-38: never the committed table
        raise CheckError(f"refusing to write the sweep rule over {DEFAULT_CFLAGS}")
    spec = f"{SWEEP_COMPILER}@{version}"
    _write(rule, SWEEP_RULE.format(spec=spec, flags=" ".join(flags)).encode("ascii"))
    obj = setup.work / f"cell-{number:02d}{OBJECT_SUFFIX}"
    o = setup.options
    _compile(setup.compile_fn, setup.src, obj, dataclasses.replace(o, cflags=rule))
    return obj


def _measure(setup: _SweepSetup, number: int, version: str, flags: tuple[str, ...]) -> SweepCell:
    if not (Path(setup.options.watcom_dir or DEFAULT_INSTALL) / version).is_dir():
        return SweepCell(number, version, flags, NOT_INSTALLED)
    try:
        obj = _compile_cell(setup, number, version, flags)
    except (CheckError, CompilerError, CflagsError):
        return SweepCell(number, version, flags, COMPILE_FAILED)
    module = read_module(obj)
    found = [pair for pair in checked_functions(module, setup.rows, setup.exe)
             if pair[0].row == setup.row]  # fmt: skip
    if not found:
        return SweepCell(number, version, flags, NOT_DEFINED)
    d, reloc = found[0]
    base = setup.work / f"cell-{number:02d}{ELF_SUFFIX}"
    _write(base, write_elf(convert(module)))
    same = compare_bytes(d.ours, d.row, setup.exe.flat, reloc)
    percent = objdiff_percent(_cell_target(setup, number, d, reloc), base, d.symbol,
                              runner=setup.runner)  # fmt: skip
    return SweepCell(number, version, flags, "", percent, reloc.ok, same.differing, same.first_va,
                     d.size)


def _cell_target(setup: _SweepSetup, number: int, d: Defined, reloc: RelocResult) -> Path:
    """The objdiff target of one cell: the sweep's whole-row target, or, for a cell whose
    verdict kept trailing filler, its own target with the row cut at our length, as
    check_source cuts it (07-48 review), so a cell check would pass scores 100."""
    rows = _target_rows(setup.rows, [(d, reloc)])
    if rows == list(setup.rows):
        return setup.target_o
    exe = setup.exe
    cut = build_target(exe.le, rows, exe.symbols, flat=exe.flat, fixups=exe.fixups)
    path = setup.work / f"cell-{number:02d}-target{ELF_SUFFIX}"
    _write(path, cut.data)
    return path


def _best(cells: Sequence[SweepCell]) -> tuple[SweepCell, ...]:
    measured = [cell for cell in cells if cell.measured]
    if not measured:
        return ()
    top = min(cell.rank() for cell in measured)
    return tuple(cell for cell in measured if cell.rank() == top)


# ---- the D-15 second stage ----

SWEEP2_VERSION = "10.6"
SWEEP2_LETTERS = ("-od", "-of+", "-or", "-oi", "-om", "-ol", "-on", "-op")
SWEEP2_KKND = ("-of+", "-omiler")  # KKND's optimisation set (docs/toolchain.md)
SWEEP2_PACK = ("-zp1", "-zp2", "-zp4", "-zp8")
# Research A14, settled by tests/test_check.py::test_zm_object_accounting: unit accounting takes
# a -zm object (one code segment per function), so stage 2 tries -zm. A call into a sibling's own
# segment fails the relocation check ("local segment reference"), so such a cell is never a hit.
SWEEP2_ZM = True
SWEEP2_SEGMENT = "-zm"
SWEEP2_FP = ("-fp3", "-fp5")
SWEEP2_FLOOR = 90.0  # the best stage-1 cell's objdiff percent at which stage 2 runs
_OPT_PREFIX = "-o"


def sweep2_cells(best: SweepCell) -> list[tuple[str, tuple[str, ...]]]:
    """(version, flags) of every D-15 second-stage cell for the best stage-1 cell `best`, at most
    24, all under 10.6 and keeping its CPU, stack and -fpi flags: O1 replaces its -o set with each
    single letter and with KKND's set (9); O2 adds each letter to its -o set, when it has one (8);
    Z appends a packing (4); M -zm, when SWEEP2_ZM (1); F an FP scheduling (2). A cell equal to
    `best` or to an earlier cell is left out."""
    cpu, rest = best.flags[0], best.flags[1:]
    opt = tuple(f for f in rest if f.startswith(_OPT_PREFIX))
    others = tuple(f for f in rest if not f.startswith(_OPT_PREFIX))
    o1 = [(cpu, *letters, *others) for letters in (*((x,) for x in SWEEP2_LETTERS), SWEEP2_KKND)]
    o2 = [(cpu, *opt, letter, *others) for letter in SWEEP2_LETTERS if opt and letter not in opt]
    m = (SWEEP2_SEGMENT,) if SWEEP2_ZM else ()
    extra = [(*best.flags, flag) for flag in (*SWEEP2_PACK, *m, *SWEEP2_FP)]
    unique = dict.fromkeys(flags for flags in (*o1, *o2, *extra) if flags != best.flags)
    return [(SWEEP2_VERSION, flags) for flags in unique]


def _perfect(cell: SweepCell) -> bool:
    return cell.measured and cell.percent == PERFECT and cell.reloc_ok and cell.differing == 0


def sweep2_trigger(cells: Sequence[SweepCell]) -> SweepCell | None:
    """The stage-1 cell D-15's second stage varies, or None when it does not run: it runs only
    when no cell is perfect (objdiff 100.0, relocation check passing, 0 differing bytes) and the
    first best cell reaches SWEEP2_FLOOR with its relocation check passing."""
    best = _best(cells)
    if not best or any(_perfect(cell) for cell in cells):
        return None
    top = best[0]
    return top if top.reloc_ok and top.percent >= SWEEP2_FLOOR else None


def sweep(
    exe: str,
    unit: str,
    function: str,
    *,
    orig_dir: Path,
    manifest: Path,
    config_root: Path,
    src_root: Path,
    build_dir: Path,
    watcom_dir: Path | None = None,
    watcom_manifest: Path | None = None,
    log: Path | None = None,
    compile_fn: Callable[..., Any] | None = None,
    objdiff_runner: Runner | None = None,
) -> SweepReport:
    """Run the D-17 matrix for one function of `unit`, then D-15's second stage when stage 1
    comes close, and log every cell (see the module docstring). Never lands and never writes
    config/cflags.txt."""
    check_unit_name(unit)
    target = select_exe(load_manifest(manifest), exe, manifest)
    runner = objdiff_runner or default_objdiff_runner(f"{exe}/{unit}")
    inputs = load_exe(target, orig_dir=orig_dir, manifest=manifest, config_root=config_root)
    rows = inputs.unit_rows(unit)
    row = _sweep_row(inputs, rows, function)
    src = Path(src_root) / inputs.stem / f"{unit}{SOURCE_SUFFIX}"
    if not src.is_file():
        raise CheckError(f"{src} not found")
    work = Path(build_dir) / "sweep" / inputs.stem / unit
    target_o = work / f"target{ELF_SUFFIX}"
    cut = build_target(inputs.le, rows, inputs.symbols, flat=inputs.flat, fixups=inputs.fixups)
    _write(target_o, cut.data)
    # The src root picks the compile root (_compile_root_for): a D-24 view's cells compile against
    # the view's include/ (07-11), every other tree's from the repository root, as before.
    options = CompileOptions(None, watcom_manifest, watcom_dir, log, src_root=Path(src_root))
    setup = _SweepSetup(inputs, rows, row, src, work, target_o, compile_fn or compile_source,
                        runner, options)  # fmt: skip
    chk = calls_chk(row, inputs)
    cells = tuple(_measure(setup, n, version, flags)
                  for n, (version, flags) in enumerate(sweep_cells(chk=chk), start=1))  # fmt: skip
    best = _best(cells)
    stage2 = stage2_best = None
    near = sweep2_trigger(cells)
    if near is not None:  # D-15: numbered on from stage 1, through the same _measure
        stage2 = tuple(_measure(setup, n, version, flags) for n, (version, flags)
                       in enumerate(sweep2_cells(near), start=len(cells) + 1))  # fmt: skip
        stage2_best = _best(stage2)
    log_path = Path(build_dir) / "logs" / f"sweep-{inputs.stem}-{unit}-{row.name}.log"
    report = SweepReport(exe, unit, row.name, chk, cells, best, log_path, stage2, stage2_best)
    _write(log_path, ("\n".join(report.lines) + "\n").encode("utf-8"))
    return report

