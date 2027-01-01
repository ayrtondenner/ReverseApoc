"""`reverseapoc` command line: ingest, check-orig, parse-le, rebuild, cc, omf2elf, libmatch,
cppscan, probe, asm, score, discover, functions, units, ghidra-export, lint, readlint, check, judge,
batch, search, lift, target, land, gate, context, signatures, structs, attempt, drive, drive-stop,
drive-status, mechanics, flags, stats, causes, requests, meters, compare-objects, twins, cd-map,
fetch-watcom, install-watcom, check-watcom."""

from __future__ import annotations

import argparse
import contextlib
import dataclasses
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from . import (
    asmclass,
    attempt,
    backends,
    batch,
    broker,
    buildlock,
    candidates,
    causes,
    classify,
    compare_objects,
    drivectl,
    driver,
    flags,
    handoff,
    leakage,
    leakage_run,
    leakage_score,
    lift,
    locate,
    mechanics,
    meters,
    picker,
    probe,
    quota,
    requests,
    search,
    session,
    signatures,
    splits,
    stats,
    structs,
    twins,
)
from .asm import AsmError, data_ranges, select_rows, write_listings
from .asmclass import AsmClassError
from .attempt import AttemptError
from .cflags import DEFAULT_CFLAGS, CflagsError, load_cflags
from .check import (
    DEFAULT_CONFIG,
    DEFAULT_SRC,
    EXIT_TOOL,
    CheckError,
    CompileOptions,
    ExeInputs,
    check_unit,
    format_target,
    land_all,
    object_root,
    select_exe,
    sweep,
    write_target,
)
from .compiler import DEFAULT_LOG, CompilerError, compile_source
from .contextpack import ContextPackError, write_pack
from .cppscan import CppScanError
from .cppscan import scan as cpp_scan
from .discover import DiscoverError, discover
from .elf import ElfError
from .fileio import write_atomic
from .functions import (
    BOUNDARY_FIXES_CSV,
    KIND_DATA_IN_CODE,
    KINDS,
    RUNTIME_VERSION,
    VERDICT_RULE,
    FunctionRow,
    FunctionsError,
    Reconciled,
    apply_boundary_fixes,
    functions_csv_path,
    read_boundaries_csv,
    read_boundary_fixes_csv,
    read_functions_csv,
    read_symbols_csv,
    read_units_csv,
    reconcile,
    seed_runtime_rows,
    symbols_csv_path,
    write_boundaries_csv,
    write_functions_csv,
    write_units_csv,
)
from .gate import GateResult, GateRoots, gate_all, gate_partial, gate_units
from .ghidra import (
    DEFAULT_ASM_DIR,
    DEFAULT_EXPORT_DIR,
    GhidraError,
    export_drafts,
    export_functions,
    read_ghidra_export,
)
from .ingest import CD_DIR, IngestError, ingest, ingest_cd
from .iso9660 import ISOError
from .land import LandError, write_landed
from .le import LE, LEError, format_summary
from .libmatch import (
    SWEPT_VERSIONS,
    LibMatchError,
    LoadedLibrary,
    MatchRange,
    check_versions,
    load_libraries,
    read_runtime_csv,
    read_target,
    refuse_output,
    runtime_csv_path,
    scan_exe,
    select_target,
    write_runtime_csv,
)
from .lint import LintError, run_lint
from .locate import LocateError
from .mechanics import MechanicsError
from .omf import OMFError
from .omf2elf import Omf2ElfError, convert_file
from .probe import CHK_PUBLIC, ProbeError
from .readlint import EXIT_TOOL as READLINT_EXIT_TOOL
from .readlint import ReadlintError, run_readlint
from .relocs import RelocError
from .score import ScoreError, ScoreReport, assess
from .splice import DEFAULT_OUT, SpliceError, rebuild
from .status import MATCHED, STATUS_FILE, StatusError, read_status
from .symbols import SymbolError, SymbolTable
from .target import TargetError
from .targets import (
    DEFAULT_MANIFEST,
    DEFAULT_ORIG,
    REPO_ROOT,
    ManifestError,
    Target,
    check_orig,
    config_dir,
    load_manifest,
)
from .units import (
    UnitsError,
    assign_units,
    chk_callers,
    draft_units,
    scaffold_unit,
    write_unit_source,
)
from .watcom import (
    ARCHIVE_BASE,
    DEFAULT_INSTALL,
    DEFAULT_MEDIA,
    DEFAULT_WATCOM_MANIFEST,
    MEDIA_NOTICE,
    WatcomError,
    check_watcom,
    fetch_watcom,
    install_version,
    load_watcom_manifest,
    select,
)


def _cmd_ingest(args: argparse.Namespace) -> int:
    if args.cd is not None:
        cd = ingest_cd(args.cd, orig_dir=args.orig, manifest=args.manifest)
        print(cd.format())
        return 0 if cd.ok else 1
    result = ingest(orig_dir=args.orig, manifest=args.manifest, dotenv_path=args.env_file)
    print(result.format())
    return 0 if result.report.ok else 1


def _cmd_check_orig(args: argparse.Namespace) -> int:
    report = check_orig(args.orig, args.manifest)
    print(report.format())
    return 0 if report.ok else 1


def _cmd_parse_le(args: argparse.Namespace) -> int:
    summary = LE(args.file).summary()
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(format_summary(summary))
    return 0


def _cmd_rebuild(args: argparse.Namespace) -> int:
    try:
        buildlock.refuse_if_held(args.out)
        report = rebuild(args.orig, args.out, args.manifest, exe=args.exe)
    except (LEError, ManifestError, OSError, buildlock.BuildLockHeld):
        # A failure before any target (manifest, --exe, --out): with --json, stdout is still a
        # list, and main() prints the error line (WR-04).
        if args.json:
            print("[]")
        raise
    if args.json:
        print(json.dumps(report.to_json(), indent=2))
    else:
        print(report.format())
    return 0 if report.ok else 1


def _cmd_cc(args: argparse.Namespace) -> int:
    buildlock.refuse_if_held(BUILDDIR)  # ninja's builddir: cc runs in build.ninja's directory
    result = compile_source(
        args.src,
        args.obj,
        cflags=args.cflags,
        manifest=args.manifest,
        watcom_dir=args.watcom_dir,
        log=args.log,
    )
    if result.output.strip():
        # With --json, stdout stays one JSON document; the compiler's messages go to stderr.
        print(result.output.rstrip("\n"), file=sys.stderr if args.json else sys.stdout)
    if args.json:
        print(json.dumps(result.to_json(), indent=2))
    else:
        print(result.format())
    return 0 if result.ok else 1


def _add_cc_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "cc",
        help="compile one C source with the Watcom version and flags config/cflags.txt assigns "
        "to it",
    )
    p.add_argument("src", type=Path, help="the C source, inside the repository")
    p.add_argument("-o", "--obj", type=Path, required=True, help="the object to write")
    p.add_argument("--cflags", type=Path, default=DEFAULT_CFLAGS, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_WATCOM_MANIFEST, help=default)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    p.add_argument("--log", type=Path, default=DEFAULT_LOG, help=default)
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.set_defaults(func=_cmd_cc)


def _cmd_omf2elf(args: argparse.Namespace) -> int:
    result = convert_file(args.src, args.output)
    print(json.dumps(result.to_json(), indent=2) if args.json else result.format())
    return 0


def _add_omf2elf_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "omf2elf",
        help="convert a Watcom OMF object into an ELF32 relocatable object for objdiff",
    )
    p.add_argument("src", type=Path, help="the OMF object to convert")
    p.add_argument("-o", "--output", type=Path, required=True, help="the ELF object to write")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.set_defaults(func=_cmd_omf2elf)


def _refuse_partial_sweep(
    libraries: list[LoadedLibrary], versions: list[str], watcom_dir: Path
) -> None:
    """--write replaces the committed D-06 map, whose rows do not record which versions were
    swept: every SWEPT_VERSIONS entry and every --versions entry must load at least one OMF
    library, or a version would drop out of the rows without anyone seeing it."""
    loaded = {library.version for library in libraries}
    missing = [v for v in dict.fromkeys([*SWEPT_VERSIONS, *versions]) if v not in loaded]
    if missing:
        raise LibMatchError(
            f"--write needs the libraries of every swept version; none loaded under {watcom_dir} "
            f"for {', '.join(missing)} (install it, or use --output PATH for a partial sweep)"
        )


def _cmd_libmatch(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    output = runtime_csv_path(target.name) if args.write else args.output
    if output is not None:
        # The default trees stay protected when --orig or --watcom-dir point elsewhere.
        refuse_output(output, args.orig, DEFAULT_ORIG, args.watcom_dir, DEFAULT_INSTALL)
    check_versions(args.versions)
    data = read_target(target, args.orig, args.manifest)
    libraries, skipped = load_libraries(args.watcom_dir, args.versions)
    if not libraries:
        raise LibMatchError(
            f"no OMF library found under {args.watcom_dir} for versions {' '.join(args.versions)}"
        )
    if args.write:
        _refuse_partial_sweep(libraries, args.versions, args.watcom_dir)
    report = scan_exe(LE(data), libraries, exe=target.name, skipped=skipped)
    if args.json:
        print(json.dumps(report.to_json(), indent=2))
    else:
        print(report.format())
    if output is not None:
        write_runtime_csv(output, report, target.name)
        print(f"wrote {output}", file=sys.stderr)
    return 0


def _add_libmatch_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "libmatch",
        help="place Watcom runtime library modules in an EXE's code object and write "
        "config/<exe>/runtime.csv",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    p.add_argument(
        "--versions", nargs="+", default=list(SWEPT_VERSIONS), metavar="VERSION", help=default
    )
    where = p.add_mutually_exclusive_group()
    where.add_argument(
        "--write", action="store_true", help="write config/<exe>/runtime.csv (D-06, D-16)"
    )
    where.add_argument("--output", type=Path, metavar="PATH", help="write the CSV to PATH")
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    p.set_defaults(func=_cmd_libmatch)


def _cmd_cppscan(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    runtime = args.runtime if args.runtime is not None else runtime_csv_path(target.name)
    if not Path(runtime).is_file():
        raise CppScanError(
            f"runtime map {runtime} not found; run `uv run reverseapoc libmatch {target.name} "
            "--write` (or --output PATH, then pass --runtime PATH)"
        )
    data = read_target(target, args.orig, args.manifest)
    report = cpp_scan(LE(data), read_runtime_csv(runtime), args.watcom_dir, exe=target.name)
    if args.json:
        print(json.dumps(report.to_json(), indent=2))
    else:
        print(report.format())
    return 0  # the verdict is information, not a failure


def _add_cppscan_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "cppscan",
        help="look for C++ evidence (static init/destructor tables, C++ runtime, mangled names) "
        "and report C or C++ per EXE",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    p.add_argument(
        "--runtime",
        type=Path,
        metavar="CSV",
        help="the runtime map from libmatch; default: config/<exe>/runtime.csv",
    )
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    p.set_defaults(func=_cmd_cppscan)


def _read_calibration(path: Path) -> probe.Calibration:
    """The calibration JSON at `path`; a file that is not JSON or not the to_json() shape is
    refused with an error naming the file."""
    try:
        return probe.Calibration.from_json(json.loads(Path(path).read_text(encoding="utf-8")))
    except (ValueError, UnicodeDecodeError) as exc:  # JSONDecodeError and ProbeError included
        raise ProbeError(
            f"{path}: not a calibration from `reverseapoc probe calibrate`: {exc}"
        ) from exc


def _consistent_lines(calibration: probe.Calibration, cells: list[probe.Cell]) -> list[str]:
    """The consistent cells as "<version> <flags>", then the ties among them only (D-10). The
    header keeps the `consistent:` prefix (plan 04-10 greps it) and names the filter after the
    count: the decisive idiom families, not the other evidence lines."""
    families = ", ".join(probe.DECISIVE_FAMILIES)
    lines = [
        f"consistent: {len(cells)} of {len(calibration.cells)} calibration cells "
        f"(decisive idiom families {families} only; not checked against the other evidence lines)"
    ]
    lines += [f"  {cell.version} {' '.join(cell.flags)}" for cell in cells]
    ties = probe.Calibration(tuple(cells), ()).ties()
    lines += [f"ties: {' '.join(flags)}: {' '.join(vs)}" for flags, vs in ties] or ["ties: none"]
    lines += [f"calibration skipped: {version}" for version, _ in calibration.skipped]
    return lines


def _probe_scan(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    rows = probe.runtime_rows(target.name, args.runtime)
    calibration = _read_calibration(args.calibration) if args.calibration else None
    data = read_target(target, args.orig, args.manifest)
    scan = probe.scan_exe(LE(data), rows, exe=target.name)
    cells = probe.consistent_cells(calibration, scan) if calibration is not None else []
    if args.json:
        report = scan.to_json()
        if calibration is not None:
            report["consistent"] = [{"version": c.version, "flags": list(c.flags)} for c in cells]
            ties = probe.Calibration(tuple(cells), ()).ties()
            report["ties"] = [{"flags": list(f), "versions": list(vs)} for f, vs in ties]
            report["calibration_skipped"] = [version for version, _ in calibration.skipped]
        print(json.dumps(report, indent=2))
        return 0
    print(scan.format())
    if calibration is not None:
        print("\n".join(_consistent_lines(calibration, cells)))
    return 0  # the verdict is information, not a failure


def _probe_calibrate(args: argparse.Namespace) -> int:
    refuse_output(args.output, DEFAULT_ORIG, args.watcom_dir, DEFAULT_INSTALL)
    check_versions(args.versions)
    calibration = probe.calibrate(args.versions, manifest=args.manifest, watcom_dir=args.watcom_dir)
    print(json.dumps(calibration.to_json(), indent=2) if args.json else calibration.format())
    if calibration.skipped or not calibration.cells:
        # A gate refusal is fatal, as in `cc`: a calibration without the refused version would
        # let a later `probe scan --calibration` leave it out without saying so.
        refused = "; ".join(f"{version}: {reason}" for version, reason in calibration.skipped)
        raise ProbeError(
            f"not writing {args.output}: the gate refused {refused or 'every version'}; "
            "fix or install the version, or leave it out of --versions"
        )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(calibration.to_json(), indent=2) + "\n"
    write_atomic(output, text.encode("utf-8"))
    print(f"wrote {output}", file=sys.stderr)
    return 0


def _cmd_probe(args: argparse.Namespace) -> int:
    return {"calibrate": _probe_calibrate, "scan": _probe_scan}[args.probe_command](args)


def _add_probe_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "probe",
        help="calibrate the codegen idioms per Watcom version and flag set, and count them in an "
        "EXE's non-library code (CID-03, D-10)",
    )
    probe_sub = p.add_subparsers(dest="probe_command", required=True)
    c = probe_sub.add_parser(
        "calibrate",
        help="compile probe/cg_basic.c with every version and flag set and write the idiom table "
        "as JSON",
    )
    c.add_argument(
        "--versions", nargs="+", default=list(SWEPT_VERSIONS), metavar="VERSION", help=default
    )
    c.add_argument("--manifest", type=Path, default=DEFAULT_WATCOM_MANIFEST, help=default)
    c.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    c.add_argument(
        "--output", type=Path, default=probe.DEFAULT_PROBE_OUT / "calibration.json", help=default
    )
    c.add_argument("--json", action="store_true", help="print the calibration as JSON")
    s = probe_sub.add_parser(
        "scan",
        help="count the idioms in an EXE's code object outside its runtime map, with one "
        "evidence line per observable flag",
    )
    s.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    s.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    s.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    s.add_argument(
        "--runtime",
        type=Path,
        metavar="CSV",
        help="the runtime map from libmatch; default: config/<exe>/runtime.csv",
    )
    s.add_argument(
        "--calibration",
        type=Path,
        metavar="JSON",
        help="the output of `probe calibrate`: also list the consistent cells and their ties",
    )
    s.add_argument("--json", action="store_true", help="print the scan as JSON")
    p.set_defaults(func=_cmd_probe)


# ---- split reading aids: asm ----

DEFAULT_ASM = REPO_ROOT / "asm"


@dataclass(frozen=True)
class _SplitInputs:
    target: Target
    le: LE
    rows: list[FunctionRow]
    symbols: SymbolTable


def _split_inputs(args: argparse.Namespace, target: Target) -> _SplitInputs:
    """The EXE (checked against the manifest), its functions.csv rows and its symbol table."""
    functions = args.functions or functions_csv_path(target.name)
    symbols = args.symbols or symbols_csv_path(target.name)
    rows = read_functions_csv(functions)
    le = LE(read_target(target, args.orig, args.manifest))
    table = SymbolTable.build(rows, read_symbols_csv(symbols), data_ranges=data_ranges(le))
    return _SplitInputs(target, le, rows, table)


def _hex_address(value: str) -> int:
    try:
        return int(value, 16)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{value!r} is not a hex address") from exc


def _cmd_asm(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    out_dir = Path(args.out) / config_dir(target.name).name
    # Listings are disassembly-class output: never inside orig/ or the Watcom tree (T-05-25).
    refuse_output(out_dir, args.orig, DEFAULT_ORIG, DEFAULT_INSTALL)
    inputs = _split_inputs(args, target)
    rows = select_rows(inputs.rows, inputs.symbols, only=args.only)
    report = write_listings(
        rows,
        flat=inputs.le.load_flat(relocate=False),
        fixups=inputs.le.fixups(),
        symbols=inputs.symbols,
        out_dir=out_dir,
    )
    print(json.dumps(report.to_json(), indent=2) if args.json else report.format())
    return 0


def _add_split_inputs(p: argparse.ArgumentParser) -> None:
    default = "default: %(default)s"
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument(
        "--functions", type=Path, metavar="CSV", help="default: config/<exe>/functions.csv"
    )
    p.add_argument("--symbols", type=Path, metavar="CSV", help="default: config/<exe>/symbols.csv")


def _add_asm_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "asm",
        help="write one Intel-syntax listing per functions.csv row into the gitignored "
        "asm/<exe>/ (SPL-05)",
    )
    _add_split_inputs(p)
    p.add_argument(
        "--out", type=Path, default=DEFAULT_ASM, help="listing root; default: %(default)s"
    )
    p.add_argument(
        "--only",
        type=_hex_address,
        metavar="ADDR",
        help="list only the row containing this hex address",
    )
    p.add_argument("--json", action="store_true", help="print the count and directory as JSON")
    p.set_defaults(func=_cmd_asm)


def _runtime_starts(target: Target) -> set[int]:
    """The starts of the committed runtime.csv rows (D-06), when that file exists."""
    path = runtime_csv_path(target.name)
    return {row.start for row in read_runtime_csv(path)} if path.is_file() else set()


def _chk_targets(inputs: _SplitInputs) -> set[int]:
    """Where __CHK lives: rows named so, and the runtime public of that name."""
    targets = {row.start for row in inputs.rows if row.name == CHK_PUBLIC}
    if CHK_PUBLIC in inputs.symbols.names:
        targets.add(inputs.symbols.names[CHK_PUBLIC])
    return targets


def _cmd_score(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    inputs = _split_inputs(args, target)
    assessments = assess(
        inputs.rows,
        flat=inputs.le.load_flat(relocate=False),
        fixups=inputs.le.fixups(),
        symbols=inputs.symbols,
        chk_targets=_chk_targets(inputs),
        runtime_starts=_runtime_starts(target),
        page_size=inputs.le.page_size,
    )
    report = ScoreReport.build(target.name, assessments, inputs.symbols, args.top)
    print(json.dumps(report.to_json(), indent=2) if args.json else report.format())
    return 0


def _add_score_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "score",
        help="apply the P16 first-match filter and rank the survivors easiest-first (D-15); "
        "prints addresses and names only",
    )
    _add_split_inputs(p)
    p.add_argument("--top", type=int, default=10, help="candidates to print; default: %(default)s")
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    p.set_defaults(func=_cmd_score)


# ---- the function list: discover, functions (SPL-02, D-07, D-08, D-10) ----


def _cmd_discover(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    le = LE(read_target(target, args.orig, args.manifest))
    found = discover(le, runtime_starts=_runtime_starts(target))
    print(json.dumps(found.to_json(), indent=2) if args.json else found.format())
    return 0


def _add_discover_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "discover",
        help="run the capstone recursive descent over an EXE's code object and print the counts "
        "(starts per evidence kind, decoded bytes, jump tables)",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--json", action="store_true", help="print the counts as JSON")
    p.set_defaults(func=_cmd_discover)


def _runtime_matches(runtime: Path | None, target: Target) -> list[MatchRange]:
    """The runtime.csv rows (04 D-06): `runtime`, else the committed config/<exe>/runtime.csv."""
    path = runtime if runtime is not None else runtime_csv_path(target.name)
    if not Path(path).is_file():
        raise FunctionsError(
            f"runtime map {path} not found; run `uv run reverseapoc libmatch {target.name} "
            "--write` (or --output PATH, then pass --runtime PATH)"
        )
    return read_runtime_csv(path)


def _seeded_runtime_rows(matches: list[MatchRange], watcom_dir: Path) -> list[FunctionRow]:
    """The runtime functions.csv rows, split at the public offsets of the installed LIB386 of
    the version each row is seeded from (10.6 where the row lists it, else its first)."""
    if not matches:
        return []
    versions = {RUNTIME_VERSION if RUNTIME_VERSION in m.versions else m.versions[0]
                for m in matches if m.versions}  # fmt: skip
    libraries, _ = load_libraries(watcom_dir, sorted(versions))
    return seed_runtime_rows(matches, libraries)


def _existing(out: Path, committed: Path) -> Path | None:
    """The file a regeneration keeps hand-written columns from: the one it is about to replace,
    else the committed one."""
    return next((path for path in (out, committed) if path.is_file()), None)


def _functions_report(name: str, result: Reconciled) -> dict:
    kinds = {kind: sum(1 for r in result.functions if r.kind == kind) for kind in KINDS}
    verdicts = [row.verdict for row in result.boundaries]
    auto = sum(1 for v in verdicts if v == VERDICT_RULE)
    missing = sum(1 for v in verdicts if not v)
    return {
        "exe": name,
        "functions": len(result.functions),
        "kinds": kinds,
        "disagreements": len(verdicts),
        "verdicts": {"auto": auto, "hand": len(verdicts) - auto - missing, "missing": missing},
        "dropped_ghidra": result.dropped_ghidra,
        # Hand verdicts that did not survive (review round 1): addresses and verdict words only.
        "replaced": [{"address": f"0x{a:08X}", "verdict": v} for a, v in result.replaced],
        "dropped_hand": [f"0x{a:08X}" for a in result.dropped_hand],
    }


def _plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


def _format_functions_report(report: dict) -> str:
    kinds = ", ".join(f"{n} {kind}" for kind, n in report["kinds"].items())
    verdicts = report["verdicts"]
    missing = verdicts["missing"]
    lines = [
        f"{report['exe']}: {report['functions']} functions ({kinds})",
        f"{report['disagreements']} disagreements: {verdicts['auto']} auto (rule), "
        f"{verdicts['hand']} hand, {_plural(missing, 'missing verdict')}",
        f"{report['dropped_ghidra']} Ghidra entries outside the code object dropped",
    ]
    if replaced := report["replaced"]:
        changes = ", ".join(f"{r['address']} {r['verdict']} -> {VERDICT_RULE}" for r in replaced)
        lines.append(f"{_plural(len(replaced), 'hand verdict')} replaced by the rule: {changes}")
    if dropped := report["dropped_hand"]:
        lines.append(f"{_plural(len(dropped), 'hand row')} no longer a disagreement, dropped: "
                     f"{', '.join(dropped)}")  # fmt: skip
    return "\n".join(lines)


def _boundary_fixed(result: Reconciled, out_dir: Path, committed: Path) -> Reconciled:
    """`result` with the owner's boundary-fixes.csv rulings applied (none: unchanged); a ruling
    on a status.csv `matched` row is refused."""
    fixes = _existing(out_dir / BOUNDARY_FIXES_CSV, committed / BOUNDARY_FIXES_CSV)
    if fixes is None:
        return result
    status = _existing(out_dir / STATUS_FILE, committed / STATUS_FILE)
    rows = read_status(status) if status else []
    matched = frozenset(row.start for row in rows if row.status == MATCHED)
    return dataclasses.replace(result, functions=apply_boundary_fixes(
        result.functions, read_boundary_fixes_csv(fixes), matched=matched))  # fmt: skip


def _cmd_functions(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    out_dir = config_dir(target.name) if args.write else Path(args.output)
    refuse_output(out_dir, args.orig, DEFAULT_ORIG, args.watcom_dir, DEFAULT_INSTALL)
    le = LE(read_target(target, args.orig, args.manifest))
    matches = _runtime_matches(args.runtime, target)
    runtime_rows = _seeded_runtime_rows(matches, args.watcom_dir)
    found = discover(le, runtime_starts=[row.start for row in runtime_rows])
    boundaries_out = out_dir / "boundaries.csv"
    kept = _existing(boundaries_out, config_dir(target.name) / "boundaries.csv")
    result = reconcile(le, read_ghidra_export(args.ghidra_export), found, runtime_rows,
                       existing=read_boundaries_csv(kept) if kept else (),
                       modules=matches)  # fmt: skip
    result = _boundary_fixed(result, out_dir, config_dir(target.name))
    units = _existing(out_dir / "units.csv", config_dir(target.name) / "units.csv")
    rows = assign_units(result.functions, read_units_csv(units)) if units else result.functions
    write_functions_csv(out_dir / "functions.csv", rows, target.name)
    write_boundaries_csv(boundaries_out, result.boundaries, target.name)
    report = _functions_report(target.name, result)
    print(json.dumps(report, indent=2) if args.json else _format_functions_report(report))
    print(f"wrote {out_dir / 'functions.csv'} and {boundaries_out}", file=sys.stderr)
    return 0  # open verdicts are reported; the boundaries check (D-08) fails on them


def _add_functions_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "functions",
        help="reconcile the Ghidra export with the capstone pass (D-07) into functions.csv and "
        "boundaries.csv, keeping hand-written verdicts (D-08)",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    p.add_argument(
        "--runtime", type=Path, metavar="CSV", help="default: config/<exe>/runtime.csv"
    )
    p.add_argument(
        "--ghidra-export",
        type=Path,
        required=True,
        metavar="PATH",
        help="the functions.raw.csv written by `reverseapoc ghidra-export`",
    )
    where = p.add_mutually_exclusive_group(required=True)
    where.add_argument(
        "--write",
        action="store_true",
        help="write config/<exe>/functions.csv and boundaries.csv",
    )
    where.add_argument("--output", type=Path, metavar="DIR", help="write both CSVs into DIR")
    p.add_argument("--json", action="store_true", help="print the counts as JSON")
    p.set_defaults(func=_cmd_functions)


# ---- units: the D-11 draft and the D-12 scaffold (SPL-03, SPL-04) ----


def _draft(args: argparse.Namespace, target: Target, out_dir: Path) -> tuple[list, list]:
    """Draft units.csv from functions.csv and write both into `out_dir`; returns the units and
    the functions with their unit column filled."""
    units_out = out_dir / "units.csv"
    if args.write and units_out.is_file() and not args.redraft:
        raise UnitsError(
            f"{units_out} exists and may hold hand re-cuts; pass --redraft to replace it"
        )
    rows = read_functions_csv(args.functions or config_dir(target.name) / "functions.csv")
    le = LE(read_target(target, args.orig, args.manifest))
    matches = _runtime_matches(args.runtime, target)
    flat = le.load_flat(relocate=False)
    chk = [(m.start, m.end) for m in matches if CHK_PUBLIC in m.publics]
    units = draft_units(le, rows, runtime=matches, chk_callers=chk_callers(rows, flat, chk),
                        flat=flat, fixups=le.fixups())  # fmt: skip
    assigned = assign_units(rows, units)
    write_units_csv(units_out, units, target.name)
    write_functions_csv(out_dir / "functions.csv", assigned, target.name)
    reasons = ", ".join(f"{n} {reason}" for reason, n in
                        sorted(Counter(u.reason for u in units).items()))  # fmt: skip
    print(f"{target.name}: {len(units)} units ({reasons}); wrote {units_out}")
    return units, assigned


def _cmd_units(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    if (args.write or args.output is not None) and args.units is not None:
        raise UnitsError("--units names the units.csv --write-src reads on its own; a draft "
                         "(--write or --output) writes units.csv, so drop --units")  # fmt: skip
    if args.write or args.output is not None:
        out_dir = config_dir(target.name) if args.write else Path(args.output)
        refuse_output(out_dir, args.orig, DEFAULT_ORIG, DEFAULT_INSTALL)
        units, functions = _draft(args, target, out_dir)
    elif args.write_src is not None:  # orchestrator ruling F2: scaffold from the committed CSVs
        units = read_units_csv(args.units or config_dir(target.name) / "units.csv")
        functions = read_functions_csv(args.functions or config_dir(target.name) / "functions.csv")
    else:
        raise UnitsError("give --write, --output DIR or --write-src UNIT")
    if args.write_src is not None:
        unit = next((u for u in units if u.unit == args.write_src), None)
        if unit is None:
            raise UnitsError(f"no unit named {args.write_src!r} in units.csv")
        path = Path(args.src_root) / config_dir(target.name).name / f"{unit.unit}.c"
        refuse_output(path, args.orig, DEFAULT_ORIG, DEFAULT_INSTALL)
        write_unit_source(path, scaffold_unit(target.name, unit, functions))
        print(f"wrote {path}")
    return 0


def _add_units_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "units",
        help="draft config/<exe>/units.csv from functions.csv (D-11) and fill its unit column; "
        "with --write-src UNIT scaffold src/<exe>/<unit>.c with INCLUDE_ASM markers (D-12)",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument(
        "--functions", type=Path, metavar="CSV", help="default: config/<exe>/functions.csv"
    )
    p.add_argument(
        "--runtime", type=Path, metavar="CSV", help="default: config/<exe>/runtime.csv"
    )
    p.add_argument(
        "--units",
        type=Path,
        metavar="CSV",
        help="the units.csv --write-src reads on its own; default: config/<exe>/units.csv",
    )
    where = p.add_mutually_exclusive_group()  # optional with --write-src (ruling F2)
    where.add_argument(
        "--write",
        action="store_true",
        help="write config/<exe>/units.csv and the unit column of config/<exe>/functions.csv",
    )
    where.add_argument(
        "--output", type=Path, metavar="DIR", help="write units.csv and functions.csv into DIR"
    )
    p.add_argument(
        "--redraft",
        action="store_true",
        help="let --write replace an existing units.csv (its hand re-cuts are lost)",
    )
    p.add_argument(
        "--write-src",
        metavar="UNIT",
        help="create src/<exe>/<UNIT>.c with one INCLUDE_ASM marker per game and thunk "
        "function; an existing file is never overwritten",
    )
    p.add_argument("--src-root", type=Path, default=DEFAULT_SRC, help=default)
    p.set_defaults(func=_cmd_units)


# ---- headless Ghidra: ghidra-export (container only, D-05) ----


def _cmd_ghidra_export(args: argparse.Namespace) -> int:
    target = select_target(load_manifest(args.manifest), args.exe, args.manifest)
    if args.drafts:
        result = export_drafts(
            target.name, args.orig, args.drafts, args.asm, manifest=args.manifest
        )
        ok = not result.missing
    else:
        result = export_functions(target.name, args.orig, args.out, manifest=args.manifest)
        ok = True
    print(json.dumps(result.to_json(), indent=2) if args.json else result.format())
    return 0 if ok else 1


def _add_ghidra_export_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "ghidra-export",
        help="run headless Ghidra on an EXE and write <out>/<exe>/functions.raw.csv, or with "
        "--drafts the decompile drafts asm/<exe>/ghidra/func_XXXXXXXX.c (in the container)",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--out", type=Path, default=DEFAULT_EXPORT_DIR, help=default)
    p.add_argument(
        "--drafts",
        nargs="+",
        type=_hex_address,
        metavar="ADDR",
        help="write decompile drafts for these hex addresses instead of the function list",
    )
    p.add_argument("--asm", type=Path, default=DEFAULT_ASM_DIR, help="drafts root; " + default)
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.set_defaults(func=_cmd_ghidra_export)


# ---- the C89 lint gate: lint (container, SPL-12) ----


def _cmd_lint(args: argparse.Namespace) -> int:
    # Before plan 05-13 writes the first unit there is no src/: that is 0 files, not an error.
    paths = args.paths or ([DEFAULT_SRC] if DEFAULT_SRC.is_dir() else [])
    result = run_lint(paths)
    print(json.dumps(result.to_json(), indent=2) if args.json else result.format())
    if not result.ok:
        return 1
    if args.stamp is not None:  # ninja's lint edge depends on this file
        args.stamp.parent.mkdir(parents=True, exist_ok=True)
        stamp = f"lint ok: {len(result.files)} files\n"
        write_atomic(args.stamp, stamp.encode("ascii"))
    return 0


def _add_lint_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "lint",
        help="check C sources with clang -fsyntax-only -std=gnu89 and the Watcom compat header "
        "(D-14; in the container)",
    )
    p.add_argument(
        "paths", nargs="*", type=Path, metavar="PATHS", help="files or directories; default: src"
    )
    p.add_argument("--stamp", type=Path, metavar="FILE", help="write FILE when the lint passes")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.set_defaults(func=_cmd_lint)


# ---- the readability linter: readlint (host, DEC-04, D-20) ----


def _cmd_readlint(args: argparse.Namespace) -> int:
    units = [u for cell in args.units or () for u in cell.split(",") if u]
    try:
        result = run_readlint(args.paths or [args.src], src_root=args.src, config_root=args.config,
                              units=units or None, tier=args.tier, report=args.report)  # fmt: skip
    except ReadlintError as exc:
        print(f"reverseapoc readlint: error: {exc}", file=sys.stderr)
        return READLINT_EXIT_TOOL
    print(json.dumps(result.to_json(), indent=2) if args.json else result.format())
    return result.exit_code()


def _add_readlint_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "readlint",
        help="check matched units for readability: placeholder names, header comments, unnamed "
        "fields, raw offsets, magic literals (D-20; exit 0 clean, 1 violations, 2 tool error)",
    )
    p.add_argument(
        "paths", nargs="*", type=Path, metavar="PATHS", help="files or directories; default: --src"
    )
    p.add_argument(
        "--units", action="append", metavar="EXE/UNIT,...",
        help="check only these units (e.g. ufo2p/u_000a34f0)",
    )  # fmt: skip
    p.add_argument(
        "--tier", type=int, metavar="N",
        help="check only the units holding tier N members (config/mechanics-members.csv)",
    )  # fmt: skip
    p.add_argument(
        "--report", action="store_true",
        help="exit 0; print per-rule and per-file counts and the floating literals",
    )  # fmt: skip
    p.add_argument("--src", type=Path, default=DEFAULT_SRC, help="src root; default: %(default)s")
    p.add_argument(
        "--config", type=Path, default=DEFAULT_CONFIG, help="config root; default: %(default)s"
    )
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.set_defaults(func=_cmd_readlint)


# ---- the single-unit check (SPL-11, D-16) ----

# DEFAULT_SRC and DEFAULT_CONFIG come from check.py, the one definition object_root also uses.
DEFAULT_BUILD = REPO_ROOT / "build"


def _build_lock(build: Path, options: CompileOptions) -> contextlib.AbstractContextManager:
    """The build lock (buildlock.hold) when `options` compile into ninja's own object paths
    under `build`; nothing for build/check-custom, which no other build writes."""
    if object_root(build, options) == Path(build):
        return buildlock.hold(build)
    return contextlib.nullcontext()


def _split_unit(text: str) -> tuple[str, str]:
    exe, sep, unit = text.partition("/")
    if not (sep and exe and unit) or "/" in unit:
        raise CheckError(f"expected EXE/UNIT (e.g. ufo2p/u_000a1b2c), got {text!r}")
    return exe, unit


def _run_sweep(args: argparse.Namespace, exe: str, unit: str) -> int:
    report = sweep(
        exe, unit, args.sweep, orig_dir=args.orig, manifest=args.manifest,
        config_root=args.config, src_root=args.src, build_dir=args.build,
        watcom_dir=args.watcom_dir, watcom_manifest=args.watcom_manifest, log=args.log,
    )  # fmt: skip
    print(json.dumps(report.to_json(), indent=2) if args.json else "\n".join(report.lines))
    print(f"wrote {report.log_path}", file=sys.stderr)
    return 0  # the sweep is evidence for a cflags rule (D-18), never a match


def _run_check(args: argparse.Namespace) -> int:
    exe, unit = _split_unit(args.target)
    if args.sweep is not None:
        return _run_sweep(args, exe, unit)
    options = CompileOptions(args.cflags, args.watcom_manifest, args.watcom_dir, args.log,
                             src_root=args.src, config_root=args.config)  # fmt: skip
    with _build_lock(args.build, options):
        result = check_unit(
            exe, unit, orig_dir=args.orig, manifest=args.manifest, config_root=args.config,
            src_root=args.src, build_dir=args.build, watcom_dir=args.watcom_dir,
            cflags=args.cflags, watcom_manifest=args.watcom_manifest, log=args.log,
        )  # fmt: skip
    if result.compile_output.strip():
        print(result.compile_output.rstrip("\n"), file=sys.stderr)
    print(json.dumps(result.to_json(), indent=2) if args.json else result.format())
    return result.exit_code


def _cmd_check(args: argparse.Namespace) -> int:
    """Exit 0 matched, 1 mismatch, 2 for any tool or usage error (never a pass)."""
    try:
        return _run_check(args)
    except (*_ERRORS, CheckError) as exc:
        print(f"reverseapoc check: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _add_unit_roots(p: argparse.ArgumentParser) -> None:
    default = "default: %(default)s"
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.add_argument("--src", type=Path, default=DEFAULT_SRC, help=default)
    p.add_argument("--build", type=Path, default=DEFAULT_BUILD, help=default)


def _add_check_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "check",
        help="compile one unit, objdiff and relocation-check every function it defines, land "
        "every compiled unit and compare each EXE's SHA-1 (SPL-11; objdiff-cli: in the container)",
    )
    p.add_argument("target", metavar="EXE/UNIT", help="e.g. ufo2p/u_000a1b2c")
    _add_unit_roots(p)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    p.add_argument("--watcom-manifest", type=Path, default=DEFAULT_WATCOM_MANIFEST, help=default)
    p.add_argument("--cflags", type=Path, default=DEFAULT_CFLAGS, help=default)
    p.add_argument("--log", type=Path, default=DEFAULT_LOG, help=default)
    p.add_argument(
        "--sweep",
        metavar="FUNC",
        help="run the fixed D-17 flag matrix for FUNC and log every cell to "
        "build/logs/sweep-<exe>-<unit>-<func>.log; never lands, never edits config/cflags.txt",
    )
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.set_defaults(func=_cmd_check)


# ---- the batch judge (spikes 010/011, ported; never a match, D-16) ----


class _Refused(Exception):
    """A source the batch verbs will not compile (inline assembly, or any #pragma but
    `#pragma intrinsic` of library functions)."""


def _judged_text(path: Path) -> str:
    """FILE as ASCII; _Refused for inline assembly or any #pragma but `#pragma intrinsic` of
    library functions."""
    text = batch.read_ascii(path)
    reason = batch.refusal(text)
    if reason is not None:
        raise _Refused(f"{path}: {reason}")
    return text


def _compile_failure(compiled: batch.Compiled) -> str:
    lines = [ln for ln in compiled.output.splitlines() if "Error" in ln or "Warning" in ln]
    return " | ".join(lines[:4])


def _cell_line(record: dict, compiled: batch.Compiled) -> str:
    head = f"{record['cell']} [{record['flags']}]"
    if not compiled.ok:
        return f"{head} COMPILE FAILED: {_compile_failure(compiled)}"
    ours, row = record["len"]
    return (f"{head} exact={record['exact']} score={record['score']} len ours/row={ours}/{row} "
            f"first diff: {record['key'] or '-'}")  # fmt: skip


def _run_judge(args: argparse.Namespace) -> int:
    text = _judged_text(args.file)
    start = batch.parse_address(args.address)
    rules = load_cflags(args.cflags)
    batch.check_cells(rules, args.cell)  # every --cell is refused before anything loads
    exe = batch.load_exe_inputs(args.exe, orig_dir=args.orig, manifest=args.manifest,
                                config_root=args.config)  # fmt: skip
    row = batch.row_at(exe, start)
    cells = batch.cells_for(batch.committed_rule(rules, exe.stem, row.unit), args.cell)
    out = batch.BUILD_ROOT / "judge" / exe.stem / f"{start:08x}"
    jobs = batch.write_cell_jobs(out, text, exe.flat[row.start : row.end], row.start, cells)
    result = batch.compile_batch(jobs, len(jobs), watcom_dir=args.watcom_dir)
    records = [batch.judged_record(exe, start, name, compiled)
               for (name, _rule), compiled in zip(cells, result.compiled, strict=True)]  # fmt: skip
    if args.json:
        doc = {"exe": exe.stem, "address": f"0x{start:08X}", "cells": records}
        print(json.dumps(doc, indent=2))
    else:
        for record, compiled in zip(records, result.compiled, strict=True):
            print(_cell_line(record, compiled))
    return 0 if any(record["exact"] for record in records) else 1


def _cmd_judge(args: argparse.Namespace) -> int:
    """Exit 0 when some cell is exact, 1 otherwise, 2 for any tool or usage error."""
    try:
        return _run_judge(args)
    except _Refused as exc:
        print(f"reverseapoc judge: refused: {exc}", file=sys.stderr)
        return EXIT_TOOL
    except (*_ERRORS, batch.BatchError) as exc:
        print(f"reverseapoc judge: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _add_judge_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "judge",
        help="compile one function file under its unit's committed cflags rule and judge it "
        "like `check` (relocation check + byte compare); never lands, never writes status.csv "
        "(exit 0 exact, 1 not, 2 tool error)",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("address", metavar="ADDR", help="the function's start, hex (0x optional)")
    p.add_argument("file", type=Path, metavar="FILE",
                   help="C89 source: no #pragma but intrinsic, no asm")  # fmt: skip
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.add_argument("--cflags", type=Path, default=DEFAULT_CFLAGS, help=default)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    _add_cell_option(p)
    p.add_argument("--json", action="store_true", help="print one JSON document")
    p.set_defaults(func=_cmd_judge)


def _add_cell_option(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--cell", action="append", default=[], metavar="FLAGS",
        help="also compile under these flags, e.g. --cell \"-4r -oneatx -s -fpi\" (one flag: "
        "--cell=-ox); validated like a cflags.txt rule; repeatable",
    )  # fmt: skip


@dataclass
class _BatchFile:
    """One converter output: its cells, and either its jobs or the records that refused it, with
    its path and text (None when not ASCII), which every record names (batch.with_source)."""

    exe: ExeInputs
    start: int
    cells: list
    jobs: list
    refused: list
    path: Path
    text: str | None


def _batch_out(out: Path) -> Path:
    build = DEFAULT_BUILD.resolve()
    if not out.resolve().is_relative_to(build):
        raise batch.BatchError(f"--out {out} must lie inside {build}")
    return out


def _batch_exes(args: argparse.Namespace, sources) -> dict:
    """Every exe dir name, checked against the manifest first, then each EXE loaded once."""
    targets = load_manifest(args.manifest)
    names = sorted({exe for exe, _, _ in sources})
    for name in names:
        select_exe(targets, name, args.manifest)
    return {name: batch.load_exe_inputs(name, orig_dir=args.orig, manifest=args.manifest,
                                        config_root=args.config) for name in names}  # fmt: skip


def _batch_file(args, rules, exe, start: int, path: Path) -> _BatchFile:
    try:
        row = batch.row_at(exe, start)
    except batch.BatchError as exc:
        raise batch.BatchError(f"{path}: {exc}") from exc
    cells = batch.cells_for(batch.committed_rule(rules, exe.stem, row.unit), args.cell)
    text: str | None = None
    try:
        text = batch.read_ascii(path)  # read once: compiled, and named by every record
        reason = batch.refusal(text)
        if reason is not None:
            raise _Refused(f"{path}: {reason}")
    except (_Refused, batch.BatchError) as exc:
        never = batch.unjudged(row.end - row.start)
        refused = [batch.cell_record(exe.stem, start, name, rule, None, never,
                                     key=f"refused: {exc}") for name, rule in cells]  # fmt: skip
        return _BatchFile(exe, start, cells, [], refused, path, text)
    out = batch.BUILD_ROOT / "run" / exe.stem / f"{start:08x}"
    jobs = batch.write_cell_jobs(out, text, exe.flat[row.start : row.end], row.start, cells)
    return _BatchFile(exe, start, cells, jobs, [], path, text)


def _file_records(item: _BatchFile, compiled: dict) -> list[dict]:
    done = [compiled[job] for job in item.jobs]
    records = item.refused or [
        batch.judged_record(item.exe, item.start, name, cell)
        for (name, _rule), cell in zip(item.cells, done, strict=True)
    ]  # fmt: skip
    cells = done or [None] * len(records)  # a refused file compiled nothing
    hole = lift.HOLE_MARK in (item.text or "")
    classed = [classify.with_class(record, item.exe, item.start, cell, hole=hole)
               for record, cell in zip(records, cells, strict=True)]  # fmt: skip
    return [batch.with_source(record, item.path, item.text) for record in classed]


def _route_line(records: list[dict]) -> str:
    """Rows per route, each row counted once, by its best cell."""
    rows: dict[tuple[str, str], list[dict]] = {}
    for record in records:
        rows.setdefault((record["exe"], record["address"]), []).append(record)
    counts = Counter(classify.best_cell(cells)["route"] for cells in rows.values())
    return "routes: " + ", ".join(f"{name} {counts[name]}" for name in classify.ROUTES)


def _cell_summary(records: list[dict]) -> list[str]:
    """Per cell: compiled C/N, exact E, exact_trim T, refused R. Then the rows per route."""
    lines = []
    for cell in dict.fromkeys(record["cell"] for record in records):
        mine = [record for record in records if record["cell"] == cell]
        flags = sorted({record["flags"] for record in mine})
        shown = flags[0] if len(flags) == 1 else f"{len(flags)} rules"
        refused = sum(record["key"].startswith("refused: ") for record in mine)
        lines.append(
            f"{cell} [{shown}]: compiled {sum(r['compiled'] for r in mine)}/{len(mine)}, "
            f"exact {sum(r['exact'] for r in mine)}, exact_trim "
            f"{sum(r['exact_trim'] for r in mine)}, refused {refused}"
        )
    lines.append(_route_line(records))
    return lines


def _run_batch(args: argparse.Namespace) -> int:
    out = _batch_out(args.out)
    if args.workers < 1:
        raise batch.BatchError(f"--workers must be at least 1, got {args.workers}")
    sources = batch.batch_sources(args.dir)
    if not sources:
        raise batch.BatchError(f"{args.dir}: no <exe>/f_<addr8hex>.c files")
    rules = load_cflags(args.cflags)
    batch.check_cells(rules, args.cell)  # every --cell is refused before anything loads
    exes = _batch_exes(args, sources)
    items = [_batch_file(args, rules, exes[name], start, path) for name, start, path in sources]
    jobs = [job for item in items for job in item.jobs]
    result = batch.compile_batch(jobs, args.workers, watcom_dir=args.watcom_dir)
    compiled = {c.job: c for c in result.compiled}
    records = [record for item in items for record in _file_records(item, compiled)]
    out.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(out, "".join(json.dumps(record) + "\n" for record in records).encode("utf-8"))
    for line in _cell_summary(records):
        print(line)
    print(f"batch: {len(items)} files, {len(jobs)} compiles, gate {result.gate_s:.2f}s, "
          f"compile wall {result.compile_wall_s:.2f}s, wrote {out}")  # fmt: skip
    return 0  # the JSONL is evidence, never a match (D-16), as `check --sweep`


def _cmd_batch(args: argparse.Namespace) -> int:
    """Exit 0 when the run completes (even with nothing exact), 2 for a tool or usage error."""
    try:
        return _run_batch(args)
    except (*_ERRORS, batch.BatchError) as exc:
        print(f"reverseapoc batch: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _add_batch_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "batch",
        help="compile and judge every DIR/<exe>/f_<addr8hex>.c under its unit's committed rule "
        "and each --cell in one batch, and write one JSONL record per (file, cell); evidence, "
        "never a match (exit 0 done, 2 tool error)",
    )
    p.add_argument("dir", type=Path, metavar="DIR", help="holds <exe>/f_<addr8hex>.c files")
    p.add_argument("--workers", type=int, default=8, help=default)
    p.add_argument("--out", type=Path, default=batch.BUILD_ROOT / "batch.jsonl",
                   help="the JSONL to write, inside build/; " + default)  # fmt: skip
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.add_argument("--cflags", type=Path, default=DEFAULT_CFLAGS, help=default)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    _add_cell_option(p)
    p.set_defaults(func=_cmd_batch)


def _run_search(args: argparse.Namespace) -> int:
    text = _judged_text(args.file)
    start = batch.parse_address(args.address)
    rules = load_cflags(args.cflags)
    exe = batch.load_exe_inputs(args.exe, orig_dir=args.orig, manifest=args.manifest,
                                config_root=args.config)  # fmt: skip
    row = batch.row_at(exe, start)
    result = search.archived_search(exe, row, text, rules, watcom_dir=args.watcom_dir)
    print(f"search: {result.compiles} compiles, {result.bodies} distinct bodies, "
          f"exact {result.exact}, score {result.score}, stack score {result.stack_score}, "
          f"axes {','.join(result.axes) or '-'}, best {result.best}")  # fmt: skip
    if not any(record["compiled"] for record in result.records):
        print(f"not compiled: {result.records[0]['key']}")
    slots = result.slots
    print(f"frame: ours {slots.frame_ours:#x}, theirs {slots.frame_theirs:#x}")
    print(f"slots: bijection {slots.bijection}" if slots.pairs else "slots: none compared")
    for ours, theirs in slots.pairs:
        if ours != theirs:
            print(f"slot {ours:#x} -> {theirs:#x}")
    if result.scalars:
        held = ", ".join(f"{slot:#x}" for slot in result.scalars)
        print(f"scalars: slots {held}; declaration moves cannot reach them")
    return 0 if result.exact else 1


def _cmd_search(args: argparse.Namespace) -> int:
    """Exit 0 when a cell is exact, 1 when none is, 2 for a refusal or a tool error."""
    try:
        return _run_search(args)
    except _Refused as exc:
        print(f"reverseapoc search: refused: {exc}", file=sys.stderr)
        return EXIT_TOOL
    except (*_ERRORS, batch.BatchError) as exc:
        print(f"reverseapoc search: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _add_search_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    about = ("search one function's C for a better variant, ranked by the stack-masked score, "
             "and write the best to build/; never lands, never writes status.csv "
             "(exit 0 exact, 1 not, 2 tool error)")  # fmt: skip
    p = sub.add_parser("search", help=about, description=about)
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("address", metavar="ADDR", help="the function's start, hex (0x optional)")
    p.add_argument("file", type=Path, metavar="FILE",
                   help="C89 source: no #pragma but intrinsic, no asm")  # fmt: skip
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.add_argument("--cflags", type=Path, default=DEFAULT_CFLAGS, help=default)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    p.set_defaults(func=_cmd_search)


def _run_lift(args: argparse.Namespace) -> int:
    start = batch.parse_address(args.address)
    exe = batch.load_exe_inputs(args.exe, orig_dir=args.orig, manifest=args.manifest,
                                config_root=args.config)  # fmt: skip
    row = batch.row_at(exe, start)  # an address with no row is a tool error, not a refusal
    if row.kind == KIND_DATA_IN_CODE:
        raise batch.BatchError(f"0x{start:08X} is a data-in-code row, which holds no code to lift")
    sys.stdout.write(lift.lift_row(exe, start))
    return 0


def _cmd_lift(args: argparse.Namespace) -> int:
    """Exit 0 when the draft printed, 1 when the lifter refused the row, 2 for a tool error."""
    try:
        return _run_lift(args)
    except lift.Unliftable as exc:
        print(f"reverseapoc lift: refused: {exc}", file=sys.stderr)
        return 1
    except (*_ERRORS, batch.BatchError) as exc:
        print(f"reverseapoc lift: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _add_lift_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    about = ("print one function's C draft from the converter to the terminal; a game function's "
             "C is never committed (exit 0 printed, 1 refused, 2 tool error)")  # fmt: skip
    p = sub.add_parser("lift", help=about, description=about)
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("address", metavar="ADDR", help="the function's start, hex (0x optional)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.set_defaults(func=_cmd_lift)


def _cmd_target(args: argparse.Namespace) -> int:
    # The target object is cut from the game: never written inside orig/ or the Watcom tree.
    refuse_output(args.output, args.orig, DEFAULT_ORIG, DEFAULT_INSTALL)
    result, rows = write_target(args.exe, args.unit, args.output, orig_dir=args.orig,
                                manifest=args.manifest, config_root=args.config)  # fmt: skip
    print(format_target(args.output, result, rows))
    return 0


def _add_target_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "target",
        help="cut one unit's target ELF object from the LE image (the ninja `target` edge)",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("unit", metavar="UNIT", help="a unit of config/<exe>/units.csv")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.add_argument("-o", "--output", type=Path, required=True, help="the ELF object to write")
    p.set_defaults(func=_cmd_target)


def _cmd_land(args: argparse.Namespace) -> int:
    buildlock.refuse_if_held(args.build)
    out = args.out if args.out is not None else args.build / "land"
    refuse_output(out, args.orig, DEFAULT_ORIG, DEFAULT_INSTALL)
    lands = land_all(args.manifest, orig_dir=args.orig, config_root=args.config,
                     src_root=args.src, build_dir=args.build)  # fmt: skip
    for landed in lands:
        write_landed(landed.result, out / landed.exe, orig_dir=args.orig,
                     source=args.orig / landed.exe)  # fmt: skip
    if args.json:
        print(json.dumps([landed.to_json() for landed in lands], indent=2))
    else:
        lines = [line for landed in lands for line in landed.format()]
        print("\n".join(lines) or "no EXE has config/<exe>/units.csv: nothing to land")
    return 0 if all(landed.ok for landed in lands) else 1


def _add_land_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "land",
        help="land every function of every built unit object into its EXE, write the result to "
        "build/land/ and compare each SHA-1 with config/targets.toml (SPL-10, `ninja verify`)",
    )
    _add_unit_roots(p)
    p.add_argument("--out", type=Path, help="where the landed EXEs go; default: <build>/land")
    p.add_argument("--json", action="store_true", help="print the results as JSON")
    p.set_defaults(func=_cmd_land)


BUILDDIR = Path("build")  # build.ninja's builddir, relative to the directory ninja runs in


def _cmd_build_lock(args: argparse.Namespace) -> int:
    if not args.argv:
        raise CheckError("build-lock needs a command to run, e.g. `ninja verify-steps`")
    with buildlock.hold(BUILDDIR):
        return subprocess.run(args.argv, check=False).returncode


def _add_build_lock_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "build-lock",
        help="run COMMAND holding build/build.lock, refused while another build of this "
        "checkout holds it (`ninja verify` runs its steps this way; docs/toolchain.md)",
    )
    p.add_argument("argv", nargs=argparse.REMAINDER, metavar="COMMAND",
                   help="the command and its arguments")  # fmt: skip
    p.set_defaults(func=_cmd_build_lock)


# ---- the status table writer and zero-regression gate (D-21, D-24) ----


def _gate_roots(args: argparse.Namespace) -> GateRoots:
    return GateRoots(orig_dir=args.orig, manifest=args.manifest, config_root=args.config,
                     src_root=args.src, build_dir=args.build, watcom_dir=args.watcom_dir,
                     cflags=args.cflags, watcom_manifest=args.watcom_manifest,
                     log=args.log)  # fmt: skip


def _attempts(values: list[str] | None) -> tuple[int | None, dict[int, int]]:
    """`--attempts N` (at most once) and `--attempts START=N` (repeatable, START in hex, each
    start once; owner ruling R1, 2026-11-21): (N or None, start -> N). A bad value is a
    CheckError (exit 2)."""
    plain: list[int] = []
    by_start: dict[int, int] = {}
    for value in values or ():
        start_text, sep, count_text = value.rpartition("=")
        try:
            count = int(count_text)
            start = int(start_text, 16) if sep else None
        except ValueError:
            raise CheckError(f"--attempts {value!r}: expected N or START=N "
                             "(START in hex)") from None  # fmt: skip
        if start is None:
            plain.append(count)
            continue
        if start in by_start:
            raise CheckError(f"--attempts names 0x{start:08X} twice")
        by_start[start] = count
    if len(plain) > 1:
        raise CheckError("--attempts N is given once; name single functions with START=N")
    return (plain[0] if plain else None), by_start


def _gate(args: argparse.Namespace) -> GateResult:
    """The gate mode the arguments name; a CheckError for a combination that makes no sense."""
    if args.all:
        if args.targets:
            raise CheckError("--all re-checks every matched unit; it takes no EXE/UNIT")
        if args.attempts is not None:
            raise CheckError("--attempts has no meaning with --all, which writes nothing")
        if args.partial:
            raise CheckError("--partial scores one saved attempt; it does not combine with --all")
        roots = _gate_roots(args)
        with _build_lock(roots.build_dir, roots.options()):
            return gate_all(roots=roots)
    if not args.targets:
        raise CheckError("expected EXE/UNIT [EXE/UNIT ...] or --all")
    targets = [_split_unit(text) for text in args.targets]
    if args.partial:
        return _gate_partial(args, targets)
    attempts, by_start = _attempts(args.attempts)
    roots = _gate_roots(args)
    with _build_lock(roots.build_dir, roots.options()):
        return gate_units(targets, roots=roots, attempts=attempts or 0,
                          attempts_by_start=by_start)  # fmt: skip


def _gate_partial(args: argparse.Namespace, targets: list[tuple[str, str]]) -> GateResult:
    """`--partial --src FILE` (ruling F7): FILE is the saved attempt, never a src root."""
    if len(targets) != 1:
        raise CheckError("--partial scores one saved attempt: give exactly one EXE/UNIT")
    src = Path(args.src)
    if src.resolve() == Path(DEFAULT_SRC).resolve() or src.suffix != ".c" or not src.is_file():
        raise CheckError("--partial needs --src FILE naming the saved attempt's existing .c "
                         f"file, got {src}")  # fmt: skip
    attempts, by_start = _attempts(args.attempts)
    if by_start:
        raise CheckError("--attempts START=N names a matched row's count; --partial takes N")
    (exe, unit), roots = targets[0], _gate_roots(args)
    roots = dataclasses.replace(roots, src_root=src.parent)
    return gate_partial(exe, unit, src, roots=roots, attempts=attempts or 0)


def _run_gate(args: argparse.Namespace) -> int:
    result = _gate(args)
    print(json.dumps(result.to_json(), indent=2) if args.json else result.format())
    return result.exit_code


def _cmd_gate(args: argparse.Namespace) -> int:
    """Exit 0 gated (rows written; --all writes none), 1 on a mismatch, with nothing written, 2
    for any tool or usage error, never a pass. A 2 writes nothing, except when a write fails
    after another EXE's table was already written: the message names that table, so config/ is
    restored before anything is committed."""
    try:
        return _run_gate(args)
    except (*_ERRORS, CheckError, StatusError) as exc:
        print(f"reverseapoc gate: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _add_gate_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "gate",
        help="run check for each EXE/UNIT and, only when every check exits 0 and the landed set "
        "equals status.csv's matched set plus the units' functions, write matched rows to "
        "config/<exe>/status.csv (D-21, D-24; the only writer of status.csv; in the container)",
    )
    # One or more targets, or --all (argparse cannot put a nargs="+" positional in a mutually
    # exclusive group; _gate enforces "one or the other").
    p.add_argument("targets", nargs="*", metavar="EXE/UNIT",
                   help="e.g. ufo2p/u_000a1b2c; several are checked, cross-checked and written "
                   "together, all or nothing")  # fmt: skip
    p.add_argument("--all", action="store_true",
                   help="re-check every unit with matched rows (check_source each, one land) and "
                   "the cross-check; writes nothing")  # fmt: skip
    p.add_argument("--partial", action="store_true",
                   help="with one EXE/UNIT and --src FILE (the saved attempt's .c file, not a src "
                   "root): score FILE under build/check-custom and write partial rows with the "
                   "best percent; never touches a matched row")  # fmt: skip
    _add_unit_roots(p)
    p.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    p.add_argument("--watcom-manifest", type=Path, default=DEFAULT_WATCOM_MANIFEST, help=default)
    p.add_argument("--cflags", type=Path, default=DEFAULT_CFLAGS, help=default)
    p.add_argument("--log", type=Path, default=DEFAULT_LOG, help=default)
    p.add_argument("--attempts", action="append", default=None, metavar="N|START=N",
                   help="matching attempts the rows record; 0 (the default) = matched by hand. "
                        "START=N (START in hex, repeatable) gives the function at START its own "
                        "count (owner ruling R1, 2026-11-21)")  # fmt: skip
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.set_defaults(func=_cmd_gate)


# ---- Watcom media: fetch-watcom, install-watcom, check-watcom ----


def _cmd_fetch_watcom(args: argparse.Namespace) -> int:
    print(MEDIA_NOTICE, file=sys.stderr)
    report = fetch_watcom(
        args.versions, manifest=args.manifest, media_dir=args.media, base=args.base_url
    )
    print(report.format())
    return 0 if report.ok else 1


def _cmd_install_watcom(args: argparse.Namespace) -> int:
    chosen = select(load_watcom_manifest(args.manifest), args.versions)
    ok = True
    for media in chosen:
        try:
            result = install_version(media, args.media, args.dest, force=args.force)
        except WatcomError as exc:
            print(f"reverseapoc install-watcom: {media.version}: {exc}", file=sys.stderr)
            ok = False
            continue
        print(result.format())
        ok = ok and result.ok
    return 0 if ok else 1


def _cmd_check_watcom(args: argparse.Namespace) -> int:
    report = check_watcom(args.versions, manifest=args.manifest, install_dir=args.dest)
    print(report.format())
    return 0 if report.ok else 1


# ---- the attempt wrapper: the only Bash a matching session runs (D-44) ----


def _cmd_attempt(args: argparse.Namespace) -> int:
    """`attempt check`: exit 0 only when the claimed function matches and check passes its
    unit, 1 for a mismatch or a claimed function that was not compiled, 2 for a refusal or any
    tool error (never a pass). `attempt check --sweep` exits 0 when it ran (never a match) and
    2 when it did not. `attempt giveup` and `attempt plan` exit 0 when giveup.json or plan.json
    is valid, 2 otherwise. The
    arguments after `attempt` must be one of hooks.forms_for(kind) exactly (ruling F27), the
    session kind read as the hook reads it (D-26: no matching-only verb in a readability
    session; Claim.from_env then validates the kind itself). Owner ruling 2026-11-11: in a
    Codex session (REVERSEAPOC_WRAPPER_BROKER set) the form is queued for the driver's broker,
    which runs the real wrapper outside Codex's sandbox, and its reply is printed and returned
    (broker.request)."""
    raw = args.raw_argv
    rest = raw[raw.index("attempt") + 1 :]
    kind = os.environ.get(attempt.SESSION_KIND_ENV, attempt.SESSION_KINDS[0])
    try:
        if not attempt.form_allowed(rest, kind):
            raise AttemptError(f"accepts only: {attempt.forms_text(kind)}")
        if os.environ.get(broker.BROKER_ENV):
            reply = broker.request(rest, os.environ)
            sys.stdout.write(reply.stdout)
            sys.stderr.write(reply.stderr)
            return reply.exit
        if args.attempt_command == "check":
            return attempt.cmd_check(sweep=args.sweep)
        if args.attempt_command == "asm":
            return attempt.cmd_asm(args.name, args.lines)
        if args.attempt_command == "giveup":
            return attempt.cmd_giveup()
        if args.attempt_command == "plan":
            return attempt.cmd_plan()
        if args.attempt_command == "diff":
            return attempt.cmd_diff(args.lines)
        return attempt.cmd_context(args.lines)
    except _ERRORS as exc:
        print(f"reverseapoc attempt: error: {_one_line(exc)}", file=sys.stderr)
        return EXIT_TOOL
    except Exception as exc:  # M9: any other failure is a tool error (2), never a mismatch (1)
        print(f"reverseapoc attempt: error: {type(exc).__name__}: {_one_line(exc)}",
              file=sys.stderr)  # fmt: skip
        return EXIT_TOOL


def _one_line(exc: BaseException) -> str:
    """The exception's text on one line (fix round 2 N1): every CR/LF run becomes a space."""
    return re.sub(r"[\r\n]+", " ", str(exc))


def _cmd_context(args: argparse.Namespace) -> int:
    # the other EXE's look-alikes (todo cross-exe-lookalikes-in-pack) load from --orig too
    roots = dataclasses.replace(attempt.ROOTS, orig=args.orig, manifest=args.manifest)
    data = attempt.exe_inputs(args.exe, orig=args.orig, manifest=args.manifest, config=args.config)
    row = attempt.resolve_row(data, args.function)
    out = args.out
    if out is None:
        driver = Path(roots.repo).joinpath(*attempt.DRIVER_PARTS)
        out = driver / attempt.MANUAL_RUN / data.stem / attempt.placeholder(row)
    pack = attempt.make_pack(data, row, src=args.src, config=args.config, asm_root=args.asm,
                             roots=roots)  # fmt: skip
    path = write_pack(pack, out, root=roots.repo)
    if args.json:
        print(json.dumps({"path": str(path), **pack.to_json()}, indent=2))
    else:
        cut = ", ".join(pack.truncated) or "nothing"
        print(f"wrote {path} ({pack.pack_bytes} bytes; cut: {cut})")
    return 0


def _add_context_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "context",
        help="write the D-13 context pack of one function to build/driver/ (gitignored; "
        "default build/driver/manual/<exe>/<func>/context.md)",
    )
    # check's loader (fix round 1 M12): every CSV comes from --config, as for check.
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("function", metavar="FUNC", help="func_XXXXXXXX or the row's symbols.csv name")
    p.add_argument("--src", type=Path, default=DEFAULT_SRC, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.add_argument("--asm", type=Path, default=DEFAULT_ASM, help="listing root; " + default)
    p.add_argument("--out", type=Path, help="the pack's directory, under build/driver/")
    p.add_argument("--json", action="store_true", help="print the path, size and cuts as JSON")
    p.set_defaults(func=_cmd_context)


def _cmd_signatures(args: argparse.Namespace) -> int:
    data = attempt.exe_inputs(args.exe, orig=args.orig, manifest=args.manifest, config=args.config)
    table = signatures.build(data)
    path = signatures.table_path(attempt.ROOTS.repo, data.stem)
    signatures.write(path, data, table)
    refused = sum(1 for entry in table.values() if entry.refused)
    print(f"wrote {path} ({len(table) - refused} inferred, {refused} refused)")
    return 0


def _add_signatures_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "signatures",
        help="write the whole-program signature table (every game/thunk row's register and "
        "stack arguments and result, as the lifter infers them) to build/signatures/<exe>.json "
        "(gitignored), which the context pack reads for a function's callees",
    )
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.set_defaults(func=_cmd_signatures)


def _add_attempt_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "attempt",
        allow_abbrev=False,
        help="the matching session's wrapper: check, asm, context, giveup or plan for the function "
        "the driver claimed (REVERSEAPOC_CLAIM, REVERSEAPOC_FUNC, REVERSEAPOC_ATTEMPT_DIR; D-44)",
        description="Takes its target only from the driver's environment. attempt check: exit "
        "0 only when the claimed function matches (objdiff 100, relocations and bytes ok) and "
        "check passes its unit; 1 for a mismatch or a claimed function that was not compiled "
        "(still INCLUDE_ASM); 2 refused or tool error. attempt check --sweep: 0 when it ran, "
        "2 when it did not; a sweep is a diagnostic, never a match. attempt giveup and attempt "
        "plan (matching sessions only): 0 when giveup.json or plan.json is valid, 2 otherwise. "
        "A matching check also needs plan.json and check-note.json beside notes.md.",
    )
    asub = p.add_subparsers(dest="attempt_command", required=True,
                            metavar="{check,asm,context,giveup,plan,diff}")  # fmt: skip
    c = asub.add_parser(
        "check",
        allow_abbrev=False,
        help=f"run `reverseapoc check <claim> --json` in the container (at most "
        f"{attempt.CHECK_BUDGET} runs per attempt) and log it under the attempt directory",
    )
    c.add_argument(
        "--sweep",
        action="store_true",
        help="run the D-17 flag matrix for the claimed function instead (a diagnostic; a hit "
        "is logged for the owner, cflags.txt is owner-only)",
    )
    a = asub.add_parser(
        "asm",
        allow_abbrev=False,
        help="print the listing of the claimed function, or of NAME (another row of its EXE)",
    )
    a.add_argument("name", nargs="?", metavar="NAME", help="a func_XXXXXXXX or symbols.csv name")
    ctx = asub.add_parser(
        "context",
        allow_abbrev=False,
        help="rebuild the claimed function's context pack into the attempt directory and print it",
    )
    asub.add_parser(
        "giveup",
        allow_abbrev=False,
        help="validate giveup.json beside notes.md (category, tried, still_differs, "
        "suspected_cause) and print what the driver records; a matching session only",
    )
    asub.add_parser(
        "plan",
        allow_abbrev=False,
        help="validate plan.json beside notes.md (frame, slots, calls, regions covering the "
        "claimed function) and print the accepted regions; a matching session only",
    )
    d = asub.add_parser(
        "diff",
        allow_abbrev=False,
        help="print the latest plain check's full diff: every differing run, ours beside the "
        "original, each with its class (no check used); a matching session only",
    )
    for printing in (a, ctx, d):  # spike 015 (owner ruling 2026-12-16): read-only pages
        printing.add_argument("--lines", metavar="A-B", help="print only lines A to B "
                              "(1-based) of the output, then which lines were shown of how many")
    p.set_defaults(func=_cmd_attempt)


# ---- the night driver: drive (06-25; D-10, D-24, D-34, D-36, D-48) ----


def _positive(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{value!r} is not a whole number") from exc
    if number < 1:
        raise argparse.ArgumentTypeError(f"{value} is below 1")
    return number


def _non_negative(value: str) -> int:
    """A whole number of 0 or more (drive --target-matched: 0 is off, 07-21)."""
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{value!r} is not a whole number") from exc
    if number < 0:
        raise argparse.ArgumentTypeError(f"{value} is below 0")
    return number


def _positive_float(value: str) -> float:
    """A finite number above 0 (drive's per-session budgets in USD, 07-30)."""
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{value!r} is not a number") from exc
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError(f"{value} is not above 0")
    return number


def _model(value: str) -> str:
    """A model id the driver can run and attribute (session.MODEL_NAMES, 07-42)."""
    if value not in session.MODEL_NAMES:
        raise argparse.ArgumentTypeError(f"model {value!r} is not one of "
                                         f"{', '.join(session.MODEL_NAMES)}")  # fmt: skip
    return value


def _arm_name(value: str) -> str:
    """07.2-12: an arm of config/driver/backends.toml (the Claude arms are keyed by their
    model id, so a Claude id still works)."""
    try:
        arms = backends.load_arms()
    except backends.ArmError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc
    if value not in arms:
        raise argparse.ArgumentTypeError(f"arm {value!r} is not one of {', '.join(arms)}")
    return value


def _name_count(value: str, form: str) -> tuple[str, int]:
    """`NAME=COUNT`: an arm of config/driver/backends.toml and a whole number of 1 or more;
    `form` is the flag's own spelling of it in the error."""
    name, sep, count = value.partition("=")
    if not sep:
        raise argparse.ArgumentTypeError(f"{value!r} is not {form}")
    return _arm_name(name), _positive(count)


def _arm_spec(value: str) -> tuple[str, int]:
    """07.2-16 (D-22): `--arm NAME=WORKERS`, an arm of config/driver/backends.toml and its
    worker count, a whole number of 1 or more."""
    return _name_count(value, "NAME=WORKERS")


def _arm_cap(value: str) -> tuple[str, int]:
    """Quick 261112-fds: `--arm-cap NAME=N`, a cascade arm and its session cap tonight."""
    return _name_count(value, "NAME=N")


def _arm_budget(value: str) -> tuple[str, quota.Budget]:
    """Todo budget-runs-and-contributors: `--arm-budget NAME=BUDGET`, an arm of
    config/driver/backends.toml and a quota.parse_budget amount."""
    name, sep, budget = value.partition("=")
    if not sep:
        raise argparse.ArgumentTypeError(f"{value!r} is not NAME=BUDGET")
    try:
        return _arm_name(name), quota.parse_budget(budget)
    except quota.QuotaError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def _near_miss_percent(value: str) -> float:
    """Todo near-miss-lane: `--near-miss MIN_PERCENT`, a best_percent from 0 to 100."""
    try:
        percent = float(value)
    except ValueError:
        percent = math.nan
    if not 0.0 <= percent <= 100.0:  # NaN fails too
        raise argparse.ArgumentTypeError(f"{value!r} is not a percent from 0 to 100")
    return percent


class _Cascade(argparse.Action):
    """Quick 261112-fds (backlog 999.12a): `--cascade` stores backends.load_routing()'s rows;
    a malformed [routing] table exits 2 here, as a bad --arm does."""

    def __call__(self, parser, namespace, values, option_string=None) -> None:
        try:
            setattr(namespace, self.dest, backends.load_routing())
        except backends.ArmError as exc:
            parser.error(str(exc))


class _Given(argparse.Action):
    """Store the value and note that the flag was given (07.2-16: --arm refuses --workers,
    whose default is still shown)."""

    def __call__(self, parser, namespace, values, option_string=None) -> None:
        setattr(namespace, self.dest, values)
        setattr(namespace, f"{self.dest}_given", True)


def _run_id(value: str | None) -> str:
    """The run's id: `--run ID`, else the UTC time it starts (YYYYMMDD-HHMMSS)."""
    if value is None:
        return datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
        raise argparse.ArgumentTypeError(f"run id {value!r} is not [A-Za-z0-9_.-]+")
    return value


def _cmd_drive(args: argparse.Namespace) -> int:
    """Exit 0 for a night that ENDED with every end-of-run check passing, a dry run or a
    passing canary; 1 for a STOPPED night, a failed end-of-run check or a failing canary; 2
    when it refused to start (preflight, dirty outputs, or a canary refused before its
    session; once the canary's session ran, any error is a canary FAIL, exit 1). `--model`
    without `--canary` is refused (exit 2): a night takes each pass's model from D-09.
    `--fable-trial` (quick 261101-b5f) is for a matching night: with `--canary` or
    `--session readability` it is refused (exit 2) before any preflight. On Windows the
    console Ctrl-C is taken back first (driver.take_console_ctrl_c), so it stops a drive
    whichever shell started it, a detached one included (the flag is inherited)."""
    driver.take_console_ctrl_c()
    if args.detach or args.log is not None:
        return _detach_drive(args)
    harness = _harness_conflict(args)  # 07.2-06: before --model's own rule names it
    if harness is not None:
        print(HARNESS_FLAGS_REFUSED.format(conflict=harness), file=sys.stderr)
        return 2
    if args.model is not None and not args.canary:
        print("reverseapoc drive: error: --model needs --canary (a night runs passes 1-2 on "
              f"{session.OPUS_MODEL} and later passes on {session.FABLE_MODEL}, D-09)",
              file=sys.stderr)  # fmt: skip
        return 2
    conflict = _fable_trial_conflict(args)
    if conflict is not None:
        print(FABLE_TRIAL_REFUSED.format(conflict=conflict), file=sys.stderr)
        return 2
    # 07.2-16 (D-22): `--arm`'s arms, or `--night-model X` as the one arm (X, --workers)
    arms = tuple(args.arm or ()) or (
        ((args.night_model, args.workers),) if args.night_model is not None else ())
    workers = sum(n for _, n in arms) if args.arm else args.workers
    options = driver.DriveOptions(repo=REPO_ROOT, run_id=args.run or _run_id(None),
                                  max_sessions=args.max_sessions,
                                  target_matched=args.target_matched, workers=workers,
                                  dry_run=args.dry_run,
                                  canary=args.canary, json=args.json,
                                  max_budget_usd=args.max_budget_usd,
                                  fable_budget_usd=args.fable_budget_usd,
                                  max_turns=args.max_turns,
                                  session_minutes=args.session_minutes,
                                  canary_model=args.night_model or args.model or session.MODEL,
                                  session=args.session,
                                  fable_trial=args.fable_trial,
                                  night_model=args.night_model,
                                  picks=args.picks, stratify=args.stratify,
                                  write_picks=args.write_picks, max_picks=args.max_picks,
                                  order=args.order, hold=args.hold,
                                  land_held=tuple(args.land_held or ()),
                                  allow_egress=tuple(args.allow_egress or ()),
                                  arms=arms, routing=tuple(args.cascade),
                                  arm_caps=tuple(args.arm_cap or ()),
                                  arm_budgets=tuple(args.arm_budget or ()),
                                  near_miss=args.near_miss,
                                  near_miss_arms=tuple(args.near_miss_arm or ()),
                                  pack_variants=tuple(sorted(args.pack_variant or ())),
                                  attempts_1k=args.attempts_1k,
                                  attempts=args.attempts)  # fmt: skip
    return driver.run_drive(options, driver.default_seams(REPO_ROOT))


DETACH_LAUNCHER = ("uv", "run", "reverseapoc")  # as the session launcher ran the drive


def _detach_drive(args: argparse.Namespace) -> int:
    """Todo drive-outlives-session: start this same drive, without --detach and --log, in its
    own hidden console outside the session's job (driver.spawn_detached), in the repo root with
    the launcher's env (driver.detached_env), output to --log; print its pid and exit 0. The
    run id is fixed here when --run is absent, so the console Ctrl-C helper can find it."""
    if not (args.detach and args.log is not None):
        print("reverseapoc drive: error: --detach and --log PATH go together", file=sys.stderr)
        return 2
    if sys.platform != "win32":
        print("reverseapoc drive: error: --detach is for Windows only", file=sys.stderr)
        return 2
    argv, tokens = [], iter(args.raw_argv)
    for token in tokens:
        if token == "--log":
            next(tokens, None)  # its PATH
        elif token != "--detach" and not token.startswith("--log="):
            argv.append(token)
    again = build_parser().parse_args(argv)
    if again.detach or again.log is not None:  # an abbreviated --det or --lo got through
        print("reverseapoc drive: error: write --detach and --log in full", file=sys.stderr)
        return 2
    run = args.run or _run_id(None)
    argv += [] if args.run else ["--run", run]
    log = args.log.resolve()
    pid = driver.spawn_detached([*DETACH_LAUNCHER, *argv], cwd=REPO_ROOT, log=log,
                                env=driver.detached_env(os.environ, driver.saved_env))
    print(f"reverseapoc drive {run}: detached as pid {pid}, output in {log}")
    return 0


FABLE_TRIAL_REFUSED = ("reverseapoc drive: error: --fable-trial is for a matching night; it "
                       "cannot be used with {conflict}")  # quick 261101-b5f (OD-1)


def _fable_trial_conflict(args: argparse.Namespace) -> str | None:
    """The flag `--fable-trial` cannot run with (OD-1), or None."""
    if not args.fable_trial:
        return None
    if args.canary:
        return "--canary"
    if args.session == driver.READABILITY:
        return "--session readability"
    return None


HARNESS_FLAGS_REFUSED = "reverseapoc drive: error: {conflict}"  # 07.2-06 (D-17)
_LAND_HELD_WITH = (("picks", "--picks"), ("hold", "--hold"), ("night_model", "--night-model"),
                   ("stratify", "--stratify"), ("dry_run", "--dry-run"), ("canary", "--canary"),
                   ("fable_trial", "--fable-trial"), ("arm", "--arm"))  # fmt: skip
# 07.2-16 (D-22): what `--arm` cannot run with; --night-model is its one-arm shorthand and
# each --arm names its own workers
_ARM_WITH = (("night_model", "--night-model"), ("workers_given", "--workers"),
             ("fable_trial", "--fable-trial"), ("canary", "--canary"))  # fmt: skip


def _arm_conflict(args: argparse.Namespace) -> str | None:
    """07.2-16 (D-22): an arm named twice, or a flag --arm cannot run with, or None."""
    names = [name for name, _ in args.arm or ()]
    twice = sorted({name for name in names if names.count(name) > 1})
    if twice:
        return f"--arm {twice[0]} is given twice; name each arm once"
    if not names:
        return None
    clash = [flag for name, flag in _ARM_WITH if getattr(args, name, False)]
    if args.session == driver.READABILITY:
        clash.append("--session readability")
    return f"--arm cannot be used with {', '.join(clash)}" if clash else None


# quick 261112-fds (backlog 999.12a): what `--cascade` cannot run with besides --hold, whose
# refusal names --arm, and --session readability
_CASCADE_WITH = (("arm", "--arm"), ("night_model", "--night-model"),
                 ("fable_trial", "--fable-trial"), ("canary", "--canary"),
                 ("land_held", "--land-held"))  # fmt: skip


def _cascade_conflict(args: argparse.Namespace) -> str | None:
    """Quick 261112-fds: a flag `--cascade` cannot run with, or None. A held comparison keeps
    using --arm (RULINGS fds, YAGNI)."""
    if not args.cascade:
        return None
    if args.hold:
        return ("--cascade cannot be used with --hold: a held comparison runs its arms with "
                "--arm NAME=WORKERS")  # fmt: skip
    clash = [flag for name, flag in _CASCADE_WITH if getattr(args, name)]
    if args.session == driver.READABILITY:
        clash.append("--session readability")
    return f"--cascade cannot be used with {', '.join(clash)}" if clash else None


def _arm_cap_conflict(args: argparse.Namespace) -> str | None:
    """Quick 261112-fds: `--arm-cap` without --cascade, an arm capped twice, or one in none of
    the cascade's rows, or None."""
    names = [name for name, _ in args.arm_cap or ()]
    if not names:
        return None
    if not args.cascade:
        return "--arm-cap needs --cascade"
    twice = sorted({name for name in names if names.count(name) > 1})
    if twice:
        return f"--arm-cap {twice[0]} is given twice; cap each arm once"
    cascade = backends.routing_arms(args.cascade)
    stray = [name for name in names if name not in cascade]
    if stray:
        return f"--arm-cap {stray[0]} names no arm of the cascade's rows ({', '.join(cascade)})"
    return None


def _arm_budget_conflict(args: argparse.Namespace) -> str | None:
    """Todo budget-runs-and-contributors: an `--arm-budget` on a canary or a --land-held run
    (which launch no night), an arm budgeted twice in one unit, one that is no arm of this run
    (an --arm, the --night-model arm, or an arm of the --cascade rows), or one also given an
    --arm-cap (each is that arm's cap), or None."""
    names = [name for name, _ in args.arm_budget or ()]
    if not names:
        return None
    clash = [flag for name, flag in (("canary", "--canary"), ("land_held", "--land-held"))
             if getattr(args, name)]  # fmt: skip
    if clash:
        return f"--arm-budget cannot be used with {', '.join(clash)}"
    given = [(name, budget.unit) for name, budget in args.arm_budget]
    twice = sorted({pair for pair in given if given.count(pair) > 1})
    if twice:
        return (f"--arm-budget {twice[0][0]} is given twice in {twice[0][1]}; budget each arm "
                "once per unit")  # fmt: skip
    night = _night_names(args)
    stray = [name for name in names if name not in night]
    if stray:
        shown = ", ".join(name for name in night if name) or "no --arm, --night-model or --cascade"
        return f"--arm-budget {stray[0]} names no arm of this run ({shown})"
    capped = [name for name, _ in args.arm_cap or () if name in names]
    if capped:
        return (f"--arm-budget {capped[0]} and --arm-cap {capped[0]}: each is that arm's cap "
                "tonight; give one")  # fmt: skip
    return None


def _pack_variant_conflict(args: argparse.Namespace) -> str | None:
    """Todo held-context-ablations: a `--pack-variant` named twice, two effort ones, or one on
    a run that launches no matching session it could change (a canary, a --land-held run, a
    readability night), or None."""
    names = list(args.pack_variant or ())
    if not names:
        return None
    twice = sorted({name for name in names if names.count(name) > 1})
    if twice:
        return f"--pack-variant {twice[0]} is given twice; name each variant once"
    if sum(name.startswith(attempt.EFFORT_PREFIX) for name in names) > 1:
        return "--pack-variant names one effort at most"
    clash = [flag for name, flag in (("canary", "--canary"), ("land_held", "--land-held"))
             if getattr(args, name)]  # fmt: skip
    if args.session == driver.READABILITY:
        clash.append("--session readability")
    return f"--pack-variant cannot be used with {', '.join(clash)}" if clash else None


def _night_names(args: argparse.Namespace) -> list[str | None]:
    """The arms of this run: the --cascade rows' arms, else the --arm arms (or the --night-model
    one, None without it), then (todo near-miss-lane) the --near-miss-arm arms."""
    if args.cascade:
        return list(backends.routing_arms(args.cascade))
    own = [name for name, _ in args.arm or ()] or [args.night_model]
    return [*own, *(name for name, _ in args.near_miss_arm or ())]


# todo near-miss-lane: what `--near-miss` and `--near-miss-arm` cannot run with
_NEAR_MISS_WITH = (("cascade", "--cascade"), ("fable_trial", "--fable-trial"),
                   ("picks", "--picks"), ("stratify", "--stratify"), ("canary", "--canary"),
                   ("land_held", "--land-held"))  # fmt: skip


def _near_miss_conflict(args: argparse.Namespace) -> str | None:
    """Todo near-miss-lane: a flag the lane cannot run with, a --near-miss night without a
    --near-miss-arm (a dry run lists the lane without one), an arm named twice or also an
    --arm or the --night-model arm (an arm runs one lane), or --workers with no --night-model
    lane to give them to; None otherwise."""
    names = [name for name, _ in args.near_miss_arm or ()]
    if args.near_miss is None and not names:
        return None
    clash = [flag for name, flag in _NEAR_MISS_WITH if getattr(args, name)]
    if args.session == driver.READABILITY:
        clash.append("--session readability")
    if clash:
        return f"the near-miss lane cannot be used with {', '.join(clash)}"
    if not names and not args.dry_run:
        return ("--near-miss needs --near-miss-arm NAME=WORKERS for its lane (--dry-run lists "
                "the lane without one)")  # fmt: skip
    twice = sorted({name for name in names if names.count(name) > 1})
    if twice:
        return f"--near-miss-arm {twice[0]} is given twice; name each arm once"
    own = {name for name, _ in args.arm or ()} | {args.night_model}
    both = [name for name in names if name in own]
    if both:
        return (f"--near-miss-arm {both[0]} is also an --arm or the --night-model; an arm runs "
                "one lane")  # fmt: skip
    if getattr(args, "workers_given", False) and args.night_model is None:
        return ("--workers names no lane beside --near-miss-arm (give --night-model, or --arm "
                "NAME=WORKERS)")  # fmt: skip
    return None


def _harness_conflict(args: argparse.Namespace) -> str | None:
    """07.2-06 (D-17): the one refusal point of the spike 012 harness flags, or None. A night
    model is for a matching night that is no Fable trial; a hold run is a matching night that
    launches sessions; --stratify writes its picks file from a dry run; --land-held lands
    and launches nothing. 07.2-12 (D-11): each --allow-egress names an arm of the night (07.2-16:
    the --night-model arm or an --arm; quick 261112-fds: an arm of the --cascade rows), and
    that arm sends the context pack to a non-Anthropic backend."""
    for conflict in (_cascade_conflict(args), _arm_cap_conflict(args),
                     _near_miss_conflict(args), _arm_budget_conflict(args),
                     _pack_variant_conflict(args)):  # fmt: skip
        if conflict is not None:
            return conflict
    readability = args.session == driver.READABILITY
    night = _night_names(args)
    for name in args.allow_egress or ():
        if name not in night and args.cascade:
            return f"--allow-egress {name} names no arm of the cascade's rows (D-11)"
        if name not in night:
            return f"--allow-egress {name} names no --night-model or --arm arm of this run (D-11)"
        if not backends.load_arms()[name].egress:
            return (f"--allow-egress {name}: that arm sends nothing to a non-Anthropic backend, "
                    "so it takes no --allow-egress (D-11)")  # fmt: skip
    if (arm := _arm_conflict(args)) is not None:
        return arm
    if args.land_held:
        clash = [flag for name, flag in _LAND_HELD_WITH if getattr(args, name)]
        if clash:
            return f"--land-held cannot be used with {', '.join(clash)}"
    if args.night_model is not None and (args.fable_trial or readability):
        return ("--night-model cannot be used with "
                f"{'--fable-trial' if args.fable_trial else '--session readability'}")
    if args.night_model is not None and args.model is not None:
        return "--night-model cannot be used with --model (--canary --night-model X asks for X)"
    if args.hold and (readability or args.canary or args.dry_run):
        return ("--hold cannot be used with " + ("--session readability" if readability
                                                 else "--canary" if args.canary
                                                 else "--dry-run"))  # fmt: skip
    near_miss = args.near_miss is not None or bool(args.near_miss_arm)
    if args.write_picks is not None and args.stratify is None and not near_miss:
        return "--write-picks needs --stratify or --near-miss"
    if args.write_picks is not None and near_miss and not args.dry_run:
        return "--write-picks needs --dry-run"
    if args.stratify is not None and (args.write_picks is None or not args.dry_run):
        return f"--stratify needs {'--write-picks' if args.write_picks is None else '--dry-run'}"
    if args.picks is not None and args.stratify is not None:
        return "--picks cannot be used with --stratify (which writes a picks file)"
    if args.max_picks is not None and not (near_miss and args.write_picks is not None):
        return "--max-picks needs --near-miss and --write-picks"
    if args.order == picker.ORDER_SIMILARITY and (readability or args.land_held):
        return ("--order similarity cannot be used with "
                + ("--session readability" if readability else "--land-held"))  # fmt: skip
    return None


def _attempts_1k(value: str) -> int:
    """`--attempts-1k N`: 1 to ATTEMPTS_PER_FUNCTION sessions."""
    n = _positive(value)
    if n > driver.ATTEMPTS_PER_FUNCTION:
        raise argparse.ArgumentTypeError(f"{value!r} is more than the "
                                         f"{driver.ATTEMPTS_PER_FUNCTION} sessions of a pass")
    return n


def _stratify(value: str) -> tuple[int, int, int]:
    """`A,B,C`: the rows to take under 64 B, of 64 to 255 B and of 256 B and up (STRATA)."""
    parts = value.split(",")
    if len(parts) != len(driver.STRATA):
        raise argparse.ArgumentTypeError(f"{value!r} is not three counts A,B,C")
    try:
        return tuple(_non_negative(part) for part in parts)
    except argparse.ArgumentTypeError as exc:
        raise argparse.ArgumentTypeError(f"{value!r}: {exc}") from exc


def _run_name(value: str) -> str:
    """A run id, or a run id prefix ending in `*` (stats.run_selected)."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\*?", value):
        raise argparse.ArgumentTypeError(f"run name {value!r} is not [A-Za-z0-9_.-]+ with an "
                                         "optional trailing *")  # fmt: skip
    return value


def _add_harness_flags(p: argparse.ArgumentParser) -> None:
    """07.2-06 (D-17): the spike 012 harness (docs/model-routing.md)."""
    p.add_argument("--night-model", type=_arm_name, default=None, metavar="ARM",
                   help="every matching session of the night on ARM, an arm of "
                   "config/driver/backends.toml (a Claude model id is its own arm), instead of "
                   "the pass's model; with --canary, the canary's arm; refused with "
                   "--fable-trial and --session readability")  # fmt: skip
    p.add_argument("--arm", type=_arm_spec, action="append", default=None,
                   metavar="NAME=WORKERS",
                   help="repeatable: run arm NAME of config/driver/backends.toml with WORKERS "
                   "sessions at once, beside the other --arm arms in this one drive (one lock, "
                   "one audit, one commit queue), each under run id <run>-NAME with its own "
                   "queue, usage pause and limits (D-22); refused with --night-model, --workers, "
                   "--fable-trial, --canary, --land-held and --session readability")
    p.add_argument("--cascade", action=_Cascade, nargs=0, default=(),
                   help="the size-routed cascade (backlog 999.12a): each function's attempts "
                   "climb the arms of its size bucket's row in config/driver/backends.toml "
                   "[routing], in this one drive, each arm under run id <run>-ARM with its own "
                   "pause, max_workers, caps, canary and --allow-egress; a paused or capped "
                   "arm passes the attempt to the row's next arm; a busy arm, or a row with no "
                   "arm free, sends the function back to the queue at its attempt "
                   "(docs/model-routing.md); refused "
                   "with --hold, --arm, --night-model, --fable-trial, --canary, --land-held and "
                   "--session readability")  # fmt: skip
    p.add_argument("--arm-cap", type=_arm_cap, action="append", default=None, metavar="NAME=N",
                   help="repeatable, with --cascade: arm NAME launches at most N sessions "
                   "tonight (at most its backends.toml max_sessions)")  # fmt: skip
    p.add_argument("--arm-budget", type=_arm_budget, action="append", default=None,
                   metavar="NAME=BUDGET",
                   help="repeatable, with --arm, --night-model or --cascade: spend at most "
                   "BUDGET of arm NAME's plan tonight, as <p>%%week, <p>%%5h, $<usd>, "
                   "<n>credits (quote a $) or <p>%%fableweek (the Claude plan's Weekly Fable "
                   "bar); its session cap becomes floor(BUDGET / its quota "
                   "per session in config/driver/quota.toml), at most its backends.toml "
                   "max_sessions, and the arm stops early once a wired meter reads the budget "
                   "spent; one budget per unit, so an arm given two stops at the first spent; "
                   "--dry-run prints each budget's sessions and expected matches; "
                   "refused for an arm with no quota entry and beside its own "
                   "--arm-cap")  # fmt: skip
    p.add_argument("--near-miss", type=_near_miss_percent, nargs="?", const=picker.NEAR_MISS_MIN,
                   default=None, metavar="MIN_PERCENT",
                   help="the near-miss lane: only status.csv's partial rows at MIN_PERCENT "
                   f"best_percent or more (bare: {picker.NEAR_MISS_MIN:g}), ranked by bytes left "
                   "(size * (100 - best_percent) / 100, cheapest first), each once tonight, no "
                   "callee wait; the night's other lanes leave its rows out; with --dry-run "
                   "it lists the lane's first --max-sessions rows with best_percent and bytes "
                   "left; a night needs --near-miss-arm")  # fmt: skip
    p.add_argument("--near-miss-arm", type=_arm_spec, action="append", default=None,
                   metavar="NAME=WORKERS",
                   help="repeatable: run the near-miss lane on arm NAME with WORKERS sessions at "
                   "once, beside the --arm or --night-model lanes in this one drive (one lock, "
                   "one audit, one commit queue), under run id <run>-NAME when the night has "
                   "more than one lane; it takes --arm-budget and --allow-egress like an --arm; "
                   "several near-miss arms share the lane's one queue; without --arm or "
                   "--night-model the night runs the near-miss lane only")  # fmt: skip
    p.add_argument("--allow-egress", action="append", default=None, metavar="ARM",
                   help="the owner's opt-in for --night-model or --arm ARM to send context "
                   "packs to its non-Anthropic backend (D-11); without it such an arm is "
                   "refused, and one naming any other arm is refused (docs/legal.md)")
    p.add_argument("--picks", type=Path, default=None, metavar="FILE",
                   help="queue only the functions FILE lists, one `<exe> 0x<8 hex digits>` "
                   "per line; a pick outside the queue or already matched is refused")
    p.add_argument("--stratify", type=_stratify, default=None, metavar="A,B,C",
                   help="with --dry-run and --write-picks: take the first A unattempted rows "
                   "under 64 B, B of 64 to 255 B and C of 256 B and up, in queue order")
    p.add_argument("--write-picks", type=Path, default=None, metavar="FILE",
                   help="with --stratify: write the stratified picks to FILE; with --dry-run "
                   "and a near-miss lane: write the lane's rows that a --picks night can "
                   "queue, ranked by bytes left, for a following --hold --picks FILE (which "
                   "queues them in the tier queue's own order)")
    p.add_argument("--max-picks", type=_positive, default=None, metavar="N",
                   help="with --near-miss and --write-picks: write only the first N of those "
                   "rows by bytes left; default: every one")  # fmt: skip
    p.add_argument("--order", choices=picker.ORDERS, default=picker.ORDER_SCORE,
                   help="the signed tier queue's order inside each group and pass: score "
                   "(callees-first level, then score's rank) or similarity (the best look-alike "
                   "ratio against the matched functions of both EXEs first, difflib over "
                   "mnemonics at the context pack's floor; --dry-run shows each pick's ratio); "
                   "refused with --session readability and --land-held; "
                   "default: %(default)s")  # fmt: skip
    p.add_argument("--hold", action="store_true",
                   help="a hold run: nothing lands (no lint, gate or status.csv write), each "
                   "function is attempted once, the records say hold_run; refused with "
                   "--canary, --dry-run and --session readability")  # fmt: skip
    p.add_argument("--pack-variant", choices=attempt.PACK_VARIANTS, action="append",
                   default=None, metavar="NAME",
                   help="repeatable, for the held context ablations: no-lookalikes packs no "
                   "look-alikes, no-carry no earlier best C, give-ups, notes or records, "
                   "no-struct-shapes no Struct shapes section, effort-LEVEL (one of "
                   + ", ".join(attempt.EFFORTS) + ") runs each claude session with --effort "
                   "LEVEL (Claude-login arms only); named in the STARTED record's environment "
                   "and its digest; refused with --canary, --land-held and --session "
                   "readability; default: none, the full pack and the CLI's "
                   "own effort")  # fmt: skip
    p.add_argument("--land-held", type=_run_name, nargs="+", default=None, metavar="RUN",
                   help="land each function a hold run checked exactly, once, from the "
                   "cheapest attempt of the named runs (a trailing * is a prefix), through "
                   "the land, lint and gate")  # fmt: skip


def _add_drive_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "drive",
        help="run the night driver in the main checkout: one fresh claude session per attempt, "
        "the container gate decides every match (D-24, D-34, D-48)",
        description="Refuses to start (exit 2) outside the main checkout, on a dirty tree, on a "
        f"Claude CLI that is not major {driver.TESTED_MAJOR} and at least "
        f"{'.'.join(map(str, driver.MIN_CLI_VERSION))}, when Docker does not answer or the "
        "container's uv sync fails.",
    )
    p.add_argument("--workers", type=_positive, default=3, metavar="N", action=_Given,
                   help="sessions at once, one unit each (D-06, D-07); " + default)  # fmt: skip
    p.add_argument("--max-sessions", type=_positive, default=60, metavar="N",
                   help="sessions all workers launch before the night ends, a transient one "
                   "included; " + default)  # fmt: skip
    p.add_argument("--attempts", type=_attempts_1k, default=None, metavar="N",
                   help=f"at most N sessions (1 to {driver.ATTEMPTS_PER_FUNCTION}) in every "
                   f"function's pass, e.g. 1 for a held run of one session a pick; default: "
                   f"{driver.ATTEMPTS_PER_FUNCTION} (D-07)")  # fmt: skip
    p.add_argument("--attempts-1k", type=_attempts_1k, default=None, metavar="N",
                   help=f"at most N sessions (1 to {driver.ATTEMPTS_PER_FUNCTION}) in the pass "
                   f"of a function of {driver.ATTEMPTS_1K_MIN} bytes and up; default: "
                   f"{driver.ATTEMPTS_PER_FUNCTION}, as for every function (D-07)")  # fmt: skip
    p.add_argument("--target-matched", type=_non_negative, default=0, metavar="N",
                   help="matches before the night ends, 0 = off; " + default)  # fmt: skip
    p.add_argument("--max-budget-usd", type=_positive_float, default=session.MAX_BUDGET_USD,
                   metavar="USD", help=f"per-session budget of an Opus session "
                   f"({session.OPUS_MODEL}, passes 1-2, D-07); " + default)  # fmt: skip
    p.add_argument("--fable-budget-usd", type=_positive_float,
                   default=session.FABLE_BUDGET_USD, metavar="USD",
                   help=f"per-session budget of a Fable session ({session.FABLE_MODEL}, "
                   "pass 3 on, D-09, D-25); " + default)  # fmt: skip
    p.add_argument("--max-turns", type=_positive, default=session.MAX_TURNS, metavar="N",
                   help="turns per session (D-07); " + default)  # fmt: skip
    p.add_argument("--session-minutes", type=_positive, default=session.TIMEOUT_S // 60,
                   metavar="N", help="each session's wall clock in minutes (D-07); "
                   + default)  # fmt: skip
    p.add_argument("--session", choices=driver.SESSIONS, default=driver.MATCHING,
                   help="the night's session kind (D-17, D-18): matching sessions match "
                   "functions; readability sessions name and document matched units, one "
                   "commit per unit; " + default)  # fmt: skip
    p.add_argument("--fable-trial", action="store_true",
                   help="owner opt-in to D-09 for an A/B night (quick 261101-b5f): every "
                   f"matching session runs on {session.FABLE_MODEL} with --fable-budget-usd, "
                   "whatever its pass, queued only from partial status.csv rows; refused with "
                   "--canary and --session readability")  # fmt: skip
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true",
                      help="print the 10 pilot picks and build their packs (with --session "
                      "readability: the queued units and their readlint violations); no "
                      "claude, no gate")  # fmt: skip
    mode.add_argument("--canary", action="store_true",
                      help="owner only: one real session that proves the guardrails deny "
                      "(PASS/FAIL)")  # fmt: skip
    p.add_argument("--model", type=_model, default=None, metavar="MODEL",
                   help="with --canary only: the model the canary session asks for "
                   f"({', '.join(session.MODEL_NAMES)}); default: {session.MODEL} (D-25)")
    p.add_argument("--run", type=_run_id, default=None, metavar="ID",
                   help="the run id under build/driver/; default: the UTC start time")
    p.add_argument("--json", action="store_true", help="print exactly one JSON document")
    p.add_argument("--detach", action="store_true",
                   help="Windows, with --log: start this same drive in its own hidden console "
                   "outside the calling session's process tree and job, in the repo root with "
                   "the session launcher's env (no CLAUDE* or GIT_EDITOR, the User and Machine "
                   "PATH without WindowsApps), print its pid and exit; it outlives the session "
                   "and stops on the console Ctrl-C (docs/model-routing.md)")  # fmt: skip
    p.add_argument("--log", type=Path, default=None, metavar="PATH",
                   help="with --detach: the file the detached drive's stdout and stderr are "
                   "appended to")  # fmt: skip
    _add_harness_flags(p)
    p.set_defaults(func=_cmd_drive)


# ---- drive-stop and drive-status: stop and inspect a drive (todo drive-stop-helpers-in-repo) ----


def _off_windows(args: argparse.Namespace) -> bool:
    if sys.platform == "win32":
        return False
    print(f"reverseapoc {args.command}: error: Windows only (the console Ctrl-C and the job "
          "check are Win32)", file=sys.stderr)  # fmt: skip
    return True


def _cmd_drive_stop(args: argparse.Namespace) -> int:
    """Exit 0 when the driver exited, 1 when it still runs after --wait-minutes (or the Ctrl-C
    was not sent), 2 when no drive process for RUN exists or off Windows."""
    if _off_windows(args):
        return drivectl.NOT_RUNNING
    return drivectl.stop(args.run, args.wait_minutes, REPO_ROOT, drivectl.default_seams())


def _cmd_drive_status(args: argparse.Namespace) -> int:
    """Exit 0 when a drive process for RUN exists, 2 when none does or off Windows."""
    if _off_windows(args):
        return drivectl.NOT_RUNNING
    return drivectl.status(args.run, args.log, drivectl.default_seams())


def _add_drive_control_commands(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "drive-stop",
        help="Windows: send the console Ctrl-C to run RUN's drive, wait for it to exit and print "
        "its last kind=run record from progress/attempts.jsonl; writes nothing",
        description="Exit 0 when the driver exited, 1 when it is still running after "
        "--wait-minutes, 2 when no drive process for RUN exists. See docs/model-routing.md "
        "\"Stopping and inspecting a detached night\".",
    )
    p.add_argument("run", type=_run_id, metavar="RUN", help="the drive's --run id")
    p.add_argument("--wait-minutes", type=_positive, default=15, metavar="N",
                   help="how long to wait for the driver to exit; default: %(default)s")
    p.set_defaults(func=_cmd_drive_stop)
    p = sub.add_parser(
        "drive-status",
        help="Windows: list run RUN's drive processes (pid, parent, name, in a job or not) and, "
        "with --log, its finished sessions and last log lines; writes nothing",
        description="Exit 0 when a drive process for RUN exists, 2 when none does.",
    )
    p.add_argument("run", type=_run_id, metavar="RUN", help="the drive's --run id")
    p.add_argument("--log", type=Path, default=None, metavar="PATH",
                   help="the drive's --log file (drive --detach)")
    p.set_defaults(func=_cmd_drive_status)


# ---- structs: struct shapes inferred across functions (todo struct-shapes-across-functions) ----


def _cmd_structs(args: argparse.Namespace) -> int:
    exe = batch.load_exe_inputs(args.exe, orig_dir=args.orig, manifest=args.manifest,
                                config_root=args.config)  # fmt: skip
    matched = structs.matched_starts(args.config, exe.stem)
    shapes = structs.analyze(exe)
    header, data = structs.write(shapes, matched, exe=exe, repo=args.repo)
    print(structs.summary(shapes, matched))
    print(f"wrote {header.as_posix()} and {data.as_posix()}")
    return 0


def _add_structs_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    about = ("infer struct shapes from the field accesses of every game and thunk row of the "
             "original code, joined across calls, and write them as build/structs/<exe>/"
             "structs.h (reference C, never included by a unit) and structs.json (what the "
             "context pack reads); never touches src/ or include/")  # fmt: skip
    p = sub.add_parser("structs", help=about, description=about)
    p.add_argument("exe", metavar="EXE", help="manifest name or its stem (case-insensitive)")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG,
                   help="where status.csv says which rows are matched; " + default)  # fmt: skip
    p.add_argument("--repo", type=Path, default=REPO_ROOT, metavar="PATH",
                   help="the checkout whose build/structs/ is written; " + default)  # fmt: skip
    p.set_defaults(func=_cmd_structs)


def _add_watcom_commands(sub: argparse._SubParsersAction) -> None:
    def common(p: argparse.ArgumentParser, *, media: bool, dest: bool) -> None:
        default = "default: %(default)s"
        p.add_argument("versions", nargs="*", metavar="VERSION", help="default: all")
        p.add_argument("--manifest", type=Path, default=DEFAULT_WATCOM_MANIFEST, help=default)
        if media:
            p.add_argument("--media", type=Path, default=DEFAULT_MEDIA, help=default)
        if dest:
            p.add_argument("--dest", type=Path, default=DEFAULT_INSTALL, help=default)

    p = sub.add_parser(
        "fetch-watcom",
        help="download the original Watcom CD images from the Internet Archive into "
        "third_party/watcom-media/ and verify them",
    )
    common(p, media=True, dest=False)
    p.add_argument("--base-url", default=ARCHIVE_BASE, help="default: %(default)s")
    p.set_defaults(func=_cmd_fetch_watcom)

    p = sub.add_parser(
        "install-watcom",
        help="extract verified Watcom CD images into third_party/watcom/<version>/ and check "
        "their key files",
    )
    common(p, media=True, dest=True)
    p.add_argument("--force", action="store_true", help="replace an existing installation")
    p.set_defaults(func=_cmd_install_watcom)

    p = sub.add_parser(
        "check-watcom", help="verify the key files of installed Watcom versions"
    )
    common(p, media=False, dest=True)
    p.set_defaults(func=_cmd_check_watcom)


# ---- mechanics: the DEC-01 item-to-function map (D-01, D-02, D-04, D-22, D-23, D-31) ----


def _mechanics_write(args: argparse.Namespace) -> int:
    rows = mechanics.generate(args.config, args.orig, args.manifest)
    out = Path(args.config) / mechanics.MEMBERS_CSV
    mechanics.write_members(out, rows)
    counts = Counter(row.role for row in rows)
    report = {"rows": len(rows), "roles": {role: counts[role] for role in mechanics.ROLES}}
    print(json.dumps(report, indent=2) if args.json else
          f"{len(rows)} rows: " + ", ".join(f"{n} {r}" for r, n in report["roles"].items()))
    print(f"wrote {out}", file=sys.stderr)
    return 0


def _mechanics_check(args: argparse.Namespace) -> int:
    problems = mechanics.check_committed(args.config)
    if args.json:
        print(json.dumps({"problems": problems}, indent=2))
    else:
        print("\n".join(problems) if problems else "mechanics: no problems")
    return 1 if problems else 0


def _mechanics_digest(args: argparse.Namespace) -> int:
    mech, rows = mechanics.read_committed(args.config)
    digest = mechanics.tier_digest(mech, rows, args.tier)
    print(json.dumps({"tier": args.tier, "members_sha256": digest}) if args.json else digest)
    return 0


def _format_hub_candidates(report: dict) -> str:
    lines = [f"tier {report['tier']} hub-rule candidates (K = min_direct_callers; the other "
             "[hub_rule] criteria as written)"]  # fmt: skip
    for exe, entries in report["exes"].items():
        lines.append(f"{exe}:  K  must-match  direct-only  hubs  asm-removed  members by via")
        for e in entries:
            vias = ", ".join(f"{via} {n}" for via, n in e["members_by_via"].items())
            lines.append(f"  {e['k']:>4}  {e['must_match']:>10}  {e['must_match_direct']:>11}  "
                         f"{len(e['hubs']):>4}  {e['asm_removed']:>11}  {vias}")  # fmt: skip
        for e in entries:
            hubs = ", ".join(f"{h['address']} ({h['callers']})" for h in e["hubs"]) or "none"
            lines.append(f"  hubs at K={e['k']}: {hubs}")
    return "\n".join(lines)


def _mechanics_hubs(args: argparse.Namespace) -> int:
    mech = mechanics.load(Path(args.config) / mechanics.MECHANICS_TOML)
    exes = mechanics.needed_exes(mech)
    asm = mechanics.signed_asm(args.config, mech)
    graphs = mechanics.load_graphs(args.config, args.orig, args.manifest, exes) if exes else {}
    rows = mechanics.read_rows(args.config, exes)
    report = mechanics.hub_candidates(mech, graphs, rows, asm, args.tier, args.k)
    print(json.dumps(report, indent=2) if args.json else _format_hub_candidates(report))
    return 0


def _hex_starts(starts) -> list[list[str]]:
    return [[exe, f"0x{start:08X}"] for exe, start in starts]


def _status_doc(st: mechanics.TierStatus) -> dict:
    """One tier's `mechanics status --json` entry; `held` (07-44) is held_starts' count."""
    doc = dataclasses.asdict(st)
    doc.pop("held_starts")
    return {**doc, "unmatched_starts": _hex_starts(st.unmatched_starts),
            "held": len(st.held_starts), "held_starts": _hex_starts(st.held_starts)}


def _mechanics_status(args: argparse.Namespace) -> int:
    mech, rows = mechanics.read_committed(args.config)
    statuses = mechanics.read_statuses(args.config, sorted({r.exe for r in rows}))
    tiers = [args.tier] if args.tier is not None else [t.id for t in mech.tiers]
    held = mechanics.signed_held(args.config, mech)  # 07-44: an unsigned or changed list exits 2
    found = {tier: mechanics.tier_status(mech, rows, statuses, tier, held=held) for tier in tiers}
    if args.json:
        report = {str(tier): _status_doc(st) for tier, st in found.items()}
        print(json.dumps({"tiers": report}, indent=2))
    else:
        for tier, st in found.items():
            note = f" ({len(st.held_starts)} of them held for an asm-list ruling)" if (
                st.held_starts) else ""  # fmt: skip
            print(f"tier {tier}: {st.total} members, {st.matched} matched, {st.partial} partial, "
                  f"{st.unmatched} unmatched{note}")  # fmt: skip
    if not args.require_matched:
        return 0
    problems = mechanics.done_problems(mech, rows, found)
    for problem in problems:
        print(f"reverseapoc mechanics status: {problem}", file=sys.stderr)
    return 1 if problems else 0


def _format_graph_report(exe: str, report: dict) -> str:
    edges = ", ".join(f"{kind} {n}" for kind, n in report["edges"].items())
    midrow = report["midrow"]
    at_boundary = sum(1 for ref in midrow if ref["boundary"])
    from_data = sum(1 for ref in midrow if ref["origin"] == "data")
    indirect = report["indirect"]
    scc = report["largest_scc"]
    return "\n".join([
        f"{exe} edges: {edges}",
        f"midrow references: {len(midrow)} ({at_boundary} at an instruction start, "
        f"{from_data} from data)",
        f"indirect calls: {sum(e['count'] for e in indirect)} in {len(indirect)} rows",
        f"orphan tables: {len(report['orphan_tables'])}",
        f"largest SCC: direct {scc['direct']}, direct+pointer+table "
        f"{scc['direct_pointer_table']}, all kinds but midrow {scc['all_but_midrow']}",
    ])  # fmt: skip


def _mechanics_graph(args: argparse.Namespace) -> int:
    if args.exe not in mechanics.EXES:
        raise MechanicsError(f"--exe {args.exe!r} is not one of {', '.join(mechanics.EXES)}")
    graph = mechanics.load_graphs(args.config, args.orig, args.manifest, [args.exe])[args.exe]
    report = mechanics.graph_report(graph)
    print(json.dumps(report, indent=2) if args.json else _format_graph_report(args.exe, report))
    return 0


def _cmd_mechanics(args: argparse.Namespace) -> int:
    """Exit 0 clean, 1 problems found (check, status --require-matched), 2 any tool error."""
    try:
        return args.mechanics_func(args)
    except (*_ERRORS, MechanicsError, LocateError, AsmClassError) as exc:
        print(f"reverseapoc mechanics {args.mechanics_command}: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _mechanics_roots(p: argparse.ArgumentParser, *, game: bool) -> None:
    default = "default: %(default)s"
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    if game:
        p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
        p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--json", action="store_true", help="print the result as JSON")


def _add_mechanics_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "mechanics",
        help="the DEC-01 map of OpenApoc checklist items to functions: config/mechanics.toml "
        "(hand-edited) and the generated config/mechanics-members.csv",
    )
    verbs = p.add_subparsers(dest="mechanics_command", required=True, metavar="VERB")
    w = verbs.add_parser(
        "write",
        help="regenerate config/mechanics-members.csv from mechanics.toml, functions.csv and the "
        "call graphs of orig/ (D-02)",
    )
    _mechanics_roots(w, game=True)
    w.set_defaults(mechanics_func=_mechanics_write)
    c = verbs.add_parser(
        "check",
        help="validate the committed mechanics files without game files: members rows, entries, "
        "signed tier digests, the asm list sign-off (exit 1 on any problem)",
    )
    _mechanics_roots(c, game=False)
    c.set_defaults(mechanics_func=_mechanics_check)
    d = verbs.add_parser(
        "digest", help="print a tier's members_sha256 from the committed rows, for its sign-off"
    )
    d.add_argument("--tier", type=_positive, required=True, metavar="N")
    _mechanics_roots(d, game=False)
    d.set_defaults(mechanics_func=_mechanics_digest)
    h = verbs.add_parser(
        "hubs",
        help="print candidate hub-rule numbers for a tier (D-22): must-match counts per K with "
        "all and direct-only edges, the hubs, members per via kind, asm rows removed",
    )
    h.add_argument("--tier", type=_positive, required=True, metavar="N")
    h.add_argument(
        "--k",
        type=_positive,
        nargs="+",
        default=list(mechanics.DEFAULT_HUB_KS),
        metavar="K",
        help="min_direct_callers values to try (several allowed); default: %(default)s",
    )
    _mechanics_roots(h, game=True)
    h.set_defaults(mechanics_func=_mechanics_hubs)
    s = verbs.add_parser(
        "status",
        help="matched/partial/unmatched counts of each tier's must-match members from status.csv "
        "(committed data only)",
    )
    s.add_argument("--tier", type=_positive, metavar="N", help="one tier; default: every tier")
    s.add_argument(
        "--require-matched",
        action="store_true",
        help="exit 1 unless every reported tier is signed off with a valid digest, has members "
        "and has every member matched (the D-05 done rule)",
    )
    _mechanics_roots(s, game=False)
    s.set_defaults(mechanics_func=_mechanics_status)
    g = verbs.add_parser(
        "graph",
        help="print an EXE's call-graph report: edge counts per kind, mid-row references, "
        "indirect calls, orphan tables, largest SCCs (addresses and counts only)",
    )
    g.add_argument("--exe", required=True, metavar="EXE", help="ufo2p or tacp")
    _mechanics_roots(g, game=True)
    g.set_defaults(mechanics_func=_mechanics_graph)
    _add_locate_verb(verbs)
    _add_asm_verb(verbs)
    _add_splits_verb(verbs)
    _add_interior_verb(verbs)
    p.set_defaults(func=_cmd_mechanics)


def _mechanics_asm(args: argparse.Namespace) -> int:
    proposed = []
    for exe in mechanics.EXES:
        inputs = locate.load_inputs(args.config, args.orig, args.manifest, exe)
        proposed += asmclass.classify(inputs)
    path = Path(args.config) / mechanics.ASM_CSV
    existing = mechanics.read_asm_list(path) if path.is_file() else []
    rows, changed = asmclass.merge(existing, proposed)
    if args.write:
        path.parent.mkdir(parents=True, exist_ok=True)
        write_atomic(path, mechanics.format_asm_csv(rows).encode("ascii"))
    counts = asmclass.verdict_counts(rows)
    if args.json:
        print(json.dumps({"rows": len(rows), "verdicts": counts, "changed": changed,
                          "written": bool(args.write)}, indent=2))  # fmt: skip
    else:
        print(f"{len(rows)} rows: " + ", ".join(f"{n} {v}" for v, n in counts.items()))
        print(f"{len(changed)} changed" + "".join(f"\n  {line}" for line in changed))
    if args.write:
        print(f"wrote {path}", file=sys.stderr)
    return 0


def _add_asm_verb(verbs: argparse._SubParsersAction) -> None:
    a = verbs.add_parser(
        "asm",
        help="propose the D-23 asm list from orig/: unaligned and library-unit game rows with "
        "evidence tags and a proposed verdict (asm or unclear); prints counts and the rows whose "
        "tool-owned columns changed (addresses only)",
    )
    a.add_argument(
        "--write",
        action="store_true",
        help="write config/asm-functions.csv, keeping every existing verdict and reason "
        "(a changed list needs the owner's [asm_list] re-sign, D-23)",
    )
    _mechanics_roots(a, game=True)
    a.set_defaults(mechanics_func=_mechanics_asm)


def _mechanics_splits(args: argparse.Namespace) -> int:
    exes = (args.exe,) if args.exe else mechanics.EXES
    signed = splits.signed_list(Path(args.config))
    pairs = []
    for exe in exes:
        inputs = locate.load_inputs(args.config, args.orig, args.manifest, exe)
        pairs += splits.classify_splits(inputs, signed_list=signed)
    if args.json:
        print(json.dumps(splits.splits_json(pairs, exes), indent=2))
    else:
        print(splits.format_splits(pairs, exes))
    return 0


def _add_splits_verb(verbs: argparse._SubParsersAction) -> None:
    s = verbs.add_parser(
        "splits",
        help="print evidence only (07-45): every pair of touching game rows whose first row "
        "decodes no ret or jmp, with the references to the second row and a class (data, "
        "fall-through, label, unclear); addresses, counts and mnemonics only, writes nothing",
    )
    s.add_argument("--exe", choices=mechanics.EXES, help="one EXE; default: both")
    _mechanics_roots(s, game=True)
    s.set_defaults(mechanics_func=_mechanics_splits)


def _mechanics_interior(args: argparse.Namespace) -> int:
    exes = (args.exe,) if args.exe else mechanics.EXES
    statuses = mechanics.read_statuses(Path(args.config), exes)
    reports = []
    for exe in exes:
        inputs = locate.load_inputs(args.config, args.orig, args.manifest, exe)
        mine = {start: status for (owner, start), status in statuses.items() if owner == exe}
        reports.append(splits.interior_branches(inputs, statuses=mine))
    if args.json:
        print(json.dumps(splits.interiors_json(reports), indent=2))
    else:
        print(splits.format_interiors(reports))
    return 0


def _add_interior_verb(verbs: argparse._SubParsersAction) -> None:
    s = verbs.add_parser(
        "interior",
        help="print evidence only: suspected bad splits, every call or jump of a game row that "
        "lands inside another functions.csv row (not on its start), with the proposed fix "
        "(split the target row, or merge the rows) for the owner; writes nothing",
    )
    s.add_argument("--exe", choices=mechanics.EXES, help="one EXE; default: both")
    _mechanics_roots(s, game=True)
    s.set_defaults(mechanics_func=_mechanics_interior)


def _number(value: str) -> int:
    try:
        number = int(value, 0)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{value!r} is not a number (0x1A or 26)") from exc
    if number < 0:
        raise argparse.ArgumentTypeError(f"{value} is below 0")
    return number


def _locate_report(args: argparse.Namespace, exe) -> dict:
    if args.string is not None:
        return locate.report_string(exe, args.string)
    if args.range is not None:
        return locate.report_range(exe, *args.range)
    if args.va is not None:
        return locate.report_va(exe, args.va)
    if args.get_text is not None:
        return locate.report_get_text(exe, *args.get_text)
    return locate.report_interrupt(exe, args.int)


def _mechanics_locate(args: argparse.Namespace) -> int:
    if args.exe not in mechanics.EXES:
        raise MechanicsError(f"--exe {args.exe!r} is not one of {', '.join(mechanics.EXES)}")
    exe = locate.load_inputs(args.config, args.orig, args.manifest, args.exe)
    report = {"exe": args.exe, **_locate_report(args, exe)}
    print(json.dumps(report, indent=2) if args.json else locate.format_report(args.exe, report))
    return 0


def _add_locate_verb(verbs: argparse._SubParsersAction) -> None:
    lo = verbs.add_parser(
        "locate",
        help="locate entry candidates in one EXE (D-01, D-03): rows referencing a string, an "
        "address or a range, get_text call sites, int386_ callers (addresses and counts only; "
        "needs orig/)",
    )
    lo.add_argument("--exe", required=True, metavar="EXE", help="ufo2p or tacp")
    pick = lo.add_mutually_exclusive_group(required=True)
    pick.add_argument(
        "--string", metavar="KEYWORD", help="data strings holding KEYWORD and the rows "
        "with an exact fixup to each (case-insensitive)"
    )  # fmt: skip
    pick.add_argument(
        "--va", type=_hex_address, metavar="0xADDR", help="rows with a fixup to exactly ADDR"
    )
    pick.add_argument(
        "--range", type=_hex_address, nargs=2, metavar=("0xA", "0xB"),
        help="rows with a fixup into [A, B)",
    )  # fmt: skip
    pick.add_argument(
        "--get-text", type=_number, nargs=2, metavar=("SECTION", "INDEX"),
        help="get_text call sites asking for (SECTION, INDEX), and their rows",
    )  # fmt: skip
    pick.add_argument(
        "--int", type=_number, metavar="0x1A",
        help="rows calling int386_ with this interrupt number in eax",
    )  # fmt: skip
    _mechanics_roots(lo, game=True)
    lo.set_defaults(mechanics_func=_mechanics_locate)


# ---- flags: the owner-approval queue of per-unit cflags rules (D-12) ----


_OWNER_OPTIONS = ("exe", "unit", "function", "rule", "candidate", "evidence")


def _flags_propose(args: argparse.Namespace) -> int:
    """--from-attempts (sweep hits of driver attempts), --from-batch with its --cell and
    --author (07-48c), or --owner with --exe --unit --function --rule --candidate --evidence
    (owner ruling 2026-12-09); each source's options belong to it only."""
    given = [f"--{key}" for key in _OWNER_OPTIONS if getattr(args, key) is not None]
    if args.from_batch is None and (args.cell is not None or args.author is not None):
        raise flags.FlagsError("--cell and --author go with --from-batch only")
    if not args.owner and given:
        raise flags.FlagsError(f"{' '.join(given)} go with --owner only")
    if args.owner:
        missing = [f"--{key}" for key in _OWNER_OPTIONS if getattr(args, key) is None]
        if missing:
            raise flags.FlagsError(f"--owner needs {' '.join(missing)}")
        report = flags.propose_owner(args.exe, args.unit, tuple(args.function), args.rule,
                                     args.candidate, tuple(args.evidence), repo=args.repo)
    elif args.from_batch is None:
        report = flags.propose(args.from_attempts, repo=args.repo)
    elif args.cell is None or args.author is None:
        raise flags.FlagsError("--from-batch needs --cell FLAGS and --author WHO")
    else:
        report = flags.propose_batch(args.from_batch, args.cell, args.author, repo=args.repo)
    print(json.dumps(report.to_json(), indent=2) if args.json else report.format())
    return 0


def _flags_regate(args: argparse.Namespace) -> int:
    """Exit 0 when every proposal re-gated, 1 when one failed (recorded in the queue)."""
    report = flags.regate(args.ids, repo=args.repo, orig_dir=args.orig, build_dir=args.build,
                          watcom_dir=args.watcom_dir)  # fmt: skip
    print(json.dumps(report.to_json(), indent=2) if args.json else report.format())
    return report.exit_code


def _flags_rebuild(args: argparse.Namespace) -> int:
    proposals = flags.rebuild(args.ids, repo=args.repo)
    print("\n".join(p.line() for p in proposals))
    return 0


def _flags_adopt(args: argparse.Namespace) -> int:
    proposals = flags.adopt(args.ids, repo=args.repo, rewrites=tuple(args.rewrites or ()),
                            waive_old_rule=tuple(args.waive_old_rule or ()),
                            ruling=args.ruling or "",
                            leave_asm=tuple(args.leave_asm or ()))  # fmt: skip
    print("\n".join(p.line() for p in proposals))
    return 0


def _flags_list(args: argparse.Namespace) -> int:
    proposals = flags.read_queue(args.repo / flags.QUEUE)
    if args.json:
        print(json.dumps({"version": flags.QUEUE_VERSION,
                          "proposals": [p.to_json() for p in proposals]}, indent=2))  # fmt: skip
    else:
        print("\n".join(p.line() for p in proposals) or f"{flags.QUEUE} holds no proposal")
    return 0


def _cmd_flags(args: argparse.Namespace) -> int:
    """Exit 0 done, 2 for any tool or usage error. Nothing here writes config/cflags.txt or
    src/ (D-12): approval is the owner's step."""
    try:
        return args.flags_func(args)
    except _ERRORS as exc:
        print(f"reverseapoc flags: error: {exc}", file=sys.stderr)
        return EXIT_TOOL


def _add_flags_command(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "flags",
        help="per-unit cflags proposals from sweep hits (D-12): propose, re-gate, list; "
        "config/cflags.txt changes only through the owner's approval",
    )
    verbs = p.add_subparsers(dest="flags_verb", required=True, metavar="VERB")
    pr = verbs.add_parser(
        "propose",
        help="turn the sweep hits of driver attempts, or the exact records of one cell of a "
        f"`reverseapoc batch` results file, into proposals in {flags.QUEUE.as_posix()}, copying "
        "the candidate C to build/flags/<id>/ (host); each still needs `flags regate` and the "
        "owner's `flags approve`",
    )
    source = pr.add_mutually_exclusive_group(required=True)
    source.add_argument("--from-attempts", nargs="*", metavar="RUN",
                        help="driver runs under build/driver/ to read; none named: every run")
    source.add_argument("--from-batch", type=Path, metavar="FILE",
                        help="a `reverseapoc batch` results file under build/: one proposal per "
                        "unit from the cell's exact records, the whole unit with each row's C "
                        "at its INCLUDE_ASM marker (07-48c)")  # fmt: skip
    source.add_argument("--owner", action="store_true",
                        help="owner ruling 2026-12-09: file a rule the owner found by hand as an "
                        "owner proposal, with --exe --unit --function --rule --candidate "
                        "--evidence; refused in a matching session")  # fmt: skip
    pr.add_argument("--exe", choices=flags.EXES, help="with --owner: the EXE")
    pr.add_argument("--unit", metavar="UNIT", help="with --owner: the unit, e.g. u_0001f9e0")
    pr.add_argument("--function", action="append", metavar="NAME",
                    help="with --owner, repeatable: a function of the unit the rule is proposed "
                    "for, as functions.csv names it; the candidate must define it")  # fmt: skip
    pr.add_argument("--rule", metavar="SPEC",
                    help="with --owner: the rule, e.g. \"wcc386@10.6 -4r -ox -s -fpi\"")
    pr.add_argument("--candidate", type=Path, metavar="FILE",
                    help="with --owner: the whole unit's C, copied to build/flags/<id>/")
    pr.add_argument("--evidence", action="append", metavar="PATH",
                    help="with --owner, repeatable: a driver attempt's checks/NNNN.json under "
                    "build/driver/ whose C the candidate holds; approve credits its model")
    pr.add_argument("--cell", metavar="FLAGS",
                    help="with --from-batch: the cell, as given to `batch --cell`, e.g. "
                    "--cell \"-4r -oneatx -s -fpi\"")  # fmt: skip
    pr.add_argument("--author", metavar="WHO", choices=flags.AUTHORS,
                    help=f"with --from-batch: who wrote the C, one of {' | '.join(flags.AUTHORS)}"
                    "; a batch landing names it in `Matched-By:`")  # fmt: skip
    pr.add_argument("--json", action="store_true", help="print the report as JSON")
    pr.set_defaults(flags_func=_flags_propose)
    ls = verbs.add_parser(
        "list",
        help="show the queue: functions, unit, rule, alternatives, siblings, evidence and "
        "re-gate status",
    )
    ls.add_argument("--json", action="store_true", help="print the queue as JSON")
    ls.set_defaults(flags_func=_flags_list)
    rg = verbs.add_parser(
        "regate",
        help="re-prove proposals over their whole unit and both EXEs on a copy of src/ under "
        "the committed cflags plus the proposed rule; writes only the queue and build/flags/ "
        "(objdiff-cli: in the container)",
    )
    rg.add_argument("ids", nargs="+", metavar="ID", help="e.g. F-0001")
    rg.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    rg.add_argument("--build", type=Path, default=None,
                    help="check's build dir; default: build/flags/<id>/build")
    rg.add_argument("--watcom-dir", type=Path, default=DEFAULT_INSTALL, help=default)
    rg.add_argument("--json", action="store_true", help="print the report as JSON")
    rg.set_defaults(flags_func=_flags_regate)
    rb = verbs.add_parser(
        "rebuild",
        help="make open sweep proposals' candidates again from their evidence (the hits' "
        "checks/NNNN.c, merged as propose merges them, each hit's declarations kept); resets "
        "the re-gate, so run `flags regate` next (host)",
    )
    rb.add_argument("ids", nargs="+", metavar="ID", help="e.g. F-0001")
    rb.set_defaults(flags_func=_flags_rebuild)
    ad = verbs.add_parser(
        "adopt",
        help="pin open sweep proposals' candidates as they are after a hand merge (functions and "
        "rule from the evidence; an owner proposal keeps its own; every function must be "
        "defined); resets the re-gate, so run "
        "`flags regate` next (host)",
    )
    ad.add_argument("ids", nargs="+", metavar="ID", help="e.g. F-0001")
    ad.add_argument(
        "--rewrites", nargs="+", metavar="NAME",
        help="owner ruling 2026-12-08: the matched functions whose committed C the candidate "
        "deliberately replaces (one proposal only); the re-gate keeps that C and proves it "
        "under the unit's old rule too, and approve names each in the commit",
    )  # fmt: skip
    ad.add_argument(
        "--waive-old-rule", nargs="+", metavar="NAME",
        help="owner ruling 2026-12-09, a named one-off: functions of --rewrites whose old-rule "
        "proof the owner waived; the re-gate skips that proof for them only, and the commit "
        "quotes --ruling for each",
    )  # fmt: skip
    ad.add_argument("--ruling", metavar="TEXT",
                    help="with --waive-old-rule: the owner ruling that allows it, quoted in the "
                    "queue and the commit")  # fmt: skip
    ad.add_argument(
        "--leave-asm", nargs="+", metavar="NAME",
        help="owner approval 2026-12-30: functions of the evidence that stay INCLUDE_ASM in the "
        "candidate while the others land (one proposal only); the rule comes from the others' "
        "hits, and each NAME is listed as a sibling",
    )  # fmt: skip
    ad.set_defaults(flags_func=_flags_adopt)
    for verb in (pr, ls, rg, rb, ad, *_add_flags_owner_verbs(verbs)):
        verb.add_argument("--repo", type=Path, default=REPO_ROOT,
                          help=f"the checkout whose config/ and build/ are read; {default}")
    p.set_defaults(func=_cmd_flags)


# ---- flags approve / default: the owner's verbs (D-12, D-14, D-33; plan 07-24) ----


def _flags_approve(args: argparse.Namespace) -> int:
    """Exit 0 when every proposal landed, 1 when a lint or gate failed (restored, marked
    failed)."""
    report = flags.approve(args.ids, args.by, repo=args.repo, credits=tuple(args.credit or ()))
    print(report.format())
    return report.exit_code


def _flags_reject(args: argparse.Namespace) -> int:
    proposals = flags.reject(args.ids, args.by, args.reason, repo=args.repo)
    print("\n".join(p.line() for p in proposals))
    return 0


def _flags_default(args: argparse.Namespace) -> int:
    report = flags.default(args.rule, args.by, repo=args.repo, evidence_only=args.evidence)
    print(report.format())
    return report.exit_code


def _add_flags_owner_verbs(verbs: argparse._SubParsersAction) -> tuple:
    ap = verbs.add_parser(
        "approve",
        help="OWNER ONLY: land regated proposals in the given order, each as one gated match "
        "commit (rule in config/cflags.txt, the C, status.csv, the feed, the queue, the "
        "docs/matching.md row); refused while a drive runs (host; the C89 lint and the gate run "
        "in the container)",
    )
    ap.add_argument("ids", nargs="+", metavar="ID", help="e.g. F-0001; landed in this order")
    ap.add_argument("--by", required=True, metavar="NAME", help="the approving owner's name")
    ap.add_argument("--credit", action="append", metavar="PATH",
                    help="repeatable: the evidence path of an attempt whose C was edited by hand "
                    "before landing, so its model is a co-author; approve refuses, naming the "
                    "paths, while a function it matches needs one, and names them for a rewrite "
                    "that lacks one")  # fmt: skip
    ap.set_defaults(flags_func=_flags_approve)
    df = verbs.add_parser(
        "default",
        help="OWNER ONLY: change the `*` default of config/cflags.txt on D-33's evidence (3+ "
        "functions matched under per-unit rules equal to SPEC, each with a branch or loop or "
        f"{flags.D33_MIN_BYTES}+ bytes, from both EXEs and different 0x10000 regions), pinning "
        "every matched unit without a rule to the old default; gate --all before and after",
    )
    df.add_argument("--rule", required=True, metavar="SPEC",
                    help='the new default, e.g. "wcc386@10.6 -4r -oneatx -s -fpi"')
    df.add_argument("--by", required=True, metavar="NAME", help="the approving owner's name")
    df.add_argument("--evidence", action="store_true",
                    help="print the D-33 bar's inputs and verdict; change nothing")
    df.set_defaults(flags_func=_flags_default)
    rj = verbs.add_parser(
        "reject",
        help="OWNER ONLY: close open proposals with a reason (status rejected; the reason names "
        "who, when and why); a later sweep hit opens a new proposal (host)",
    )
    rj.add_argument("ids", nargs="+", metavar="ID", help="e.g. F-0001")
    rj.add_argument("--by", required=True, metavar="NAME", help="the rejecting owner's name")
    rj.add_argument("--reason", required=True, help="why the proposals are closed")
    rj.set_defaults(flags_func=_flags_reject)
    return (ap, df, rj)


# ---- stats: the research numbers from committed data (DEC-07, D-09, D-18; plan 07-37) ----


def _cmd_stats(args: argparse.Namespace) -> int:
    """Exit 0 done, 1 when the unattended count is below --min-unattended (AGT-11), 2 when the
    attempt log or the git history cannot be read."""
    repo = args.repo
    log = args.log if args.log is not None else repo / attempt.ATTEMPT_LOG
    config = args.config if args.config is not None else repo / "config"
    if args.compare is not None:
        return _stats_compare(args, log)
    try:
        report = stats.collect(repo, log, config, runs=args.run)
    except stats.StatsError as exc:
        print(f"reverseapoc stats: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(report.to_json() if args.json else report.format())
    if args.min_unattended is not None and report.unattended < args.min_unattended:
        print(f"reverseapoc stats: unattended {report.unattended} is below --min-unattended "
              f"{args.min_unattended}", file=sys.stderr)  # fmt: skip
        return 1
    return 0


def _stats_compare(args: argparse.Namespace, log: Path) -> int:
    """Todo held-benchmark-statistics: exit 0 done, 2 when the log cannot be read, fewer than
    two runs are named, a run has no matching attempt or --min-unattended is given too."""
    if args.min_unattended is not None:
        print("reverseapoc stats: error: --compare does not take --min-unattended",
              file=sys.stderr)  # fmt: skip
        return EXIT_TOOL
    try:
        doc = stats.compare(log, args.compare)
    except stats.StatsError as exc:
        print(f"reverseapoc stats: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(json.dumps(doc, indent=2, sort_keys=True) if args.json else stats.format_comparison(doc))
    return 0


def _add_stats_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "stats",
        help="the research numbers (DEC-07): every match classed unattended, human-hints, tool "
        "(twins, lift) or human-written from git trailers (the flag-approved subset shown "
        "apart), and match rate by size, per-match cost, regressions, hook blocks, per-model/"
        "kind/tier splits from progress/attempts.jsonl (host, stdlib; CI)",
    )
    p.add_argument("--json", action="store_true", help="print the report as JSON (sorted keys)")
    p.add_argument("--log", type=Path, default=None, metavar="PATH",
                   help="the attempt log; default: <repo>/progress/attempts.jsonl")
    p.add_argument("--repo", type=Path, default=REPO_ROOT, metavar="PATH",
                   help="the checkout whose git history is read; default: %(default)s")
    p.add_argument("--config", type=Path, default=None, metavar="DIR",
                   help="functions.csv sizes and the members file; default: <repo>/config")
    p.add_argument("--min-unattended", type=_non_negative, default=None, metavar="N",
                   help="exit 1 when fewer than N matches are unattended (AGT-11)")
    runs = p.add_mutually_exclusive_group()
    runs.add_argument("--run", action="append", default=None, metavar="RUN",
                      help="only the records of run RUN (repeatable; a trailing * names a "
                      "prefix, as in spike012-*), matched by their own logged matches")  # fmt: skip
    runs.add_argument("--compare", nargs="+", default=None, metavar="RUN",
                      help="only compare two or more runs (a trailing * names a prefix): each "
                      "run's exact functions with a Wilson 95%% interval, and every pair of "
                      "runs on the functions both finished (a record a stop cut short is not), "
                      "with an exact McNemar test and its Holm-Bonferroni adjustment over the "
                      "pairs")  # fmt: skip
    p.set_defaults(func=_cmd_stats)


# ---- handoff: the long-tail threshold of the hand-off board (owner ruling 2026-11-19) ----


def _cmd_handoff(args: argparse.Namespace) -> int:
    """Exit 0 done, 2 when the board, the attempt log, a status table, a hint file or the
    tooling ledger cannot be read."""
    config = REPO_ROOT / "config"
    try:
        done = handoff.plan(config, REPO_ROOT / attempt.ATTEMPT_LOG, datetime.now().date())
    except (handoff.HandoffError, picker.PickerError, stats.StatsError, StatusError,
            FunctionsError, ContextPackError) as exc:  # fmt: skip
        print(f"reverseapoc handoff: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    written = handoff.write(config, done) if args.write else None
    print(json.dumps(done.to_json(written is not None), indent=2, sort_keys=True) if args.json
          else handoff.format_plan(done, written))  # fmt: skip
    return 0


def _add_handoff_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "handoff",
        help="the hand-off board's threshold: list the functions with 24+ matching attempts "
        "whose best did not rise over their last 9 (to retire onto config/handoff.csv) and the "
        "long-tail rows an owner hint or landed tooling returns (host, stdlib)",
    )
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="list them; write nothing")
    mode.add_argument("--write", action="store_true",
                      help="remove the returned rows and add the retired ones")  # fmt: skip
    p.add_argument("--json", action="store_true", help="print the plan as JSON (sorted keys)")
    p.set_defaults(func=_cmd_handoff)


# ---- leakage: the recall probe's sample and prompts (docs/research/leakage-controls.md §2) ----


def _cmd_leakage_sample(args: argparse.Namespace) -> int:
    """Exit 0 written, 2 when an input cannot be read, is uncommitted, or an argument is bad."""
    try:
        positives = ([leakage.parse_positive(text) for text in args.positive]
                     or list(leakage.POSITIVES))  # fmt: skip
        sample = leakage.write_probe(REPO_ROOT, args.out, positives)
    except (leakage.LeakageError, LibMatchError, stats.StatsError, StatusError,
            FunctionsError, OSError) as exc:  # fmt: skip
        print(f"reverseapoc leakage sample: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(f"wrote {args.out}: matched {len(sample.matched)}, control {len(sample.controls)}, "
          f"name {len(sample.names)}, positive {len(positives)}")  # fmt: skip
    for which, rows in (("matched", sample.matched), ("control", sample.controls),
                        ("name", sample.names)):  # fmt: skip
        counts = Counter(driver.STRATA_NAMES[leakage.stratum(r.size)] for r in rows)
        print(f"  {which}: " + ", ".join(f"{n} {counts[n]}" for n in driver.STRATA_NAMES))
    return 0


def _cmd_leakage_run(args: argparse.Namespace) -> int:
    """Exit 0 every prompt answered or transient, 1 stopped (budget, limit, init), 2 refused."""
    try:
        arms = backends.load_arms()
        chosen = [arms[name] for name in args.arm]
        claude = driver._which("claude")
        result = leakage_run.run_probe(args.dir, chosen, max_usd=args.max_usd, claude=claude)
    except (leakage_run.RunError, backends.ArmError, OSError, ValueError) as exc:
        print(f"reverseapoc leakage run: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(f"sent {result.sent}, skipped {result.skipped}, spent "
          f"${leakage_run.spent(args.dir):.4f}"
          + (f"; stopped: {result.stopped}" if result.stopped else ""))  # fmt: skip
    return 1 if result.stopped else 0


def _cmd_leakage_objdiff(args: argparse.Namespace) -> int:
    """Exit 0 written, 2 when the probe directory cannot be read."""
    try:
        work = args.dir / "objdiff-build"
        leakage_score.objdiff_answers(args.dir, leakage_score.compile_percent(work))
    except (OSError, ValueError) as exc:
        print(f"reverseapoc leakage objdiff: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(f"wrote {args.dir / leakage_score.OBJDIFF}")
    return 0


def _cmd_leakage_score(args: argparse.Namespace) -> int:
    """Exit 0 scored, 2 when an input is missing or malformed."""
    try:
        arms = leakage_score.score_probe(args.dir, REPO_ROOT)
    except (OSError, ValueError, KeyError) as exc:
        print(f"reverseapoc leakage score: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    for arm in arms:
        flags = f"flags {','.join(arm.flags)}" if arm.flags else "no flags"
        print(f"{arm.arm}: {arm.decision} ({flags}); answers {arm.answers}, abstained "
              f"{arm.abstentions}, build failures {arm.build_failures}, positives "
              f"{arm.positives_recalled}/3, W>=90 {arm.w_matched_90}/{arm.w_matched} vs "
              f"{arm.w_control_90}/{arm.w_control} (p {arm.fisher_p:.3f}), names "
              f"{arm.name_hits}, control exact {arm.control_exact}")  # fmt: skip
    return 0


def _add_leakage_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("leakage", help="the recall probe of docs/research/leakage-controls.md §2")
    verbs = p.add_subparsers(dest="leakage_verb", required=True, metavar="VERB")
    s = verbs.add_parser(
        "sample",
        help="draw the pre-registered sample at HEAD (seed 20261118) and write sample.csv, "
        "marker.json and one prompt file per prompt; sends nothing to any model",
    )
    s.add_argument("--out", type=Path, required=True, metavar="DIR", help="e.g. build/leakage")
    s.add_argument("--positive", action="append", default=[], metavar="REPO:PATH:NAME",
                   help="a positive control (H4), given three times; default: the three "
                   "registered in leakage.POSITIVES")
    s.set_defaults(func=_cmd_leakage_sample)
    r = verbs.add_parser(
        "run",
        help="send each prompt of a sampled probe once per Claude-login arm, one tool-less turn "
        "each, and record the answers under DIR/answers/; spends quota",
    )
    r.add_argument("--dir", type=Path, required=True, metavar="DIR", help="leakage sample's --out")
    r.add_argument("--arm", type=_arm_name, action="append", required=True, metavar="NAME",
                   help="a Claude-login arm of backends.toml, in run order; repeat it")
    r.add_argument("--max-usd", type=_positive_float, required=True, metavar="USD",
                   help="stop before a call once the records under DIR cost this much")
    r.set_defaults(func=_cmd_leakage_run)
    o = verbs.add_parser(
        "objdiff",
        help="compile each C answer of templates W and S alone and write DIR/objdiff.csv "
        "(container only: needs orig/, Watcom and objdiff-cli)",
    )
    o.add_argument("--dir", type=Path, required=True, metavar="DIR", help="leakage sample's --out")
    o.set_defaults(func=_cmd_leakage_objdiff)
    c = verbs.add_parser(
        "score",
        help="score every answer (docs/research/leakage-controls.md 2.5) and write "
        "DIR/scores.csv and DIR/scores.json; needs DIR/objdiff.csv and DIR/reference/P-<n>.c",
    )
    c.add_argument("--dir", type=Path, required=True, metavar="DIR", help="leakage sample's --out")
    c.set_defaults(func=_cmd_leakage_score)


# ---- causes: failed builds and mismatches by cause over drive runs (999.8; plan 07.2-04) ----


def _cmd_causes(args: argparse.Namespace) -> int:
    """Exit 0 done, 2 when a named run does not exist."""
    try:
        report = causes.collect(args.repo, args.run)
    except causes.CausesError as exc:
        print(f"reverseapoc causes: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(json.dumps(report.to_json(), indent=2, sort_keys=True) if args.json
          else report.format())  # fmt: skip
    return 0


def _add_causes_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "causes",
        help="failed builds and mismatches counted by cause over drive runs (999.8): per-try "
        "build-failure, mismatch and match rates over plain checks (sweeps apart), Watcom codes, "
        "mismatch classes and shared-header gaps ranked by the functions they block; reads saved "
        "evidence under build/driver/ only and never compiles (host, stdlib)",
        description="Reads checks.jsonl and checks/NNNN.json under build/driver/<RUN>/ and "
        "config/<exe>/functions.csv only: it never compiles and never reads orig/.",
    )
    p.add_argument("run", nargs="*", metavar="RUN",
                   help="a run under build/driver/ (repeatable); default: every run")  # fmt: skip
    p.add_argument("--json", action="store_true", help="print the report as JSON (sorted keys)")
    p.add_argument("--repo", type=Path, default=REPO_ROOT, metavar="PATH",
                   help="the checkout whose build/driver/ and config/ are read; "
                   "default: %(default)s")  # fmt: skip
    p.set_defaults(func=_cmd_causes)


# ---- requests: the tooling requests in attempt notes (todo agent-requests-collector) ----


def _cmd_requests(args: argparse.Namespace) -> int:
    """Exit 0 done, 2 when a named run does not exist or a notes file cannot be read."""
    try:
        report = requests.collect(args.repo, args.run)
    except requests.RequestsError as exc:
        print(f"reverseapoc requests: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(json.dumps(report.to_json(), indent=2, sort_keys=True) if args.json
          else report.format())  # fmt: skip
    return 0


def _add_requests_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "requests",
        help="the tooling requests agents wrote in their attempt notes, grouped with counts and "
        "example paths, most raised first; reads build/driver/<RUN>/**/notes.md only (host, "
        "stdlib)",
    )
    p.add_argument("run", nargs="*", metavar="RUN",
                   help="a run under build/driver/ (repeatable); default: every run")  # fmt: skip
    p.add_argument("--json", action="store_true", help="print the report as JSON (sorted keys)")
    p.add_argument("--repo", type=Path, default=REPO_ROOT, metavar="PATH",
                   help="the checkout whose build/driver/ is read; default: %(default)s")
    p.set_defaults(func=_cmd_requests)


# ---- compare-objects: one unit's base and head objects, names by address (D-23; plan 07.2-08) ----


def _cmd_compare_objects(args: argparse.Namespace) -> int:
    """Exit 0 same, 1 differ, 2 when an object or a config tree cannot be read or judged."""
    try:
        result = compare_objects.compare_files(
            args.base, args.head, base_config=args.base_config, head_config=args.head_config,
            exe=args.exe,
        )
    except compare_objects.CompareError as exc:
        print(f"reverseapoc compare-objects: error: {exc}", file=sys.stderr)
        return EXIT_TOOL
    print(json.dumps(result.to_json(), indent=2, sort_keys=True) if args.json
          else result.format())  # fmt: skip
    return 0 if result.ok else 1


def _add_compare_objects_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "compare-objects",
        help="compare two compiles of one unit (the match check's base and head): segment bytes, "
        "relocations and public offsets, with names resolved to addresses through each tree's "
        "functions.csv and symbols.csv, so a rename-only or comment-only change compares equal "
        "(D-23; host, stdlib)",
        description="Reads the two objects and <DIR>/<exe>/functions.csv and symbols.csv of each "
        "tree only. The report names the first difference by segment, offset and kind, never a "
        "byte value.",
    )
    p.add_argument("base", type=Path, help="the object compiled from the base tree")
    p.add_argument("head", type=Path, help="the object compiled from the head tree")
    p.add_argument("--base-config", type=Path, required=True, metavar="DIR",
                   help="the base tree's config/ directory")  # fmt: skip
    p.add_argument("--head-config", type=Path, required=True, metavar="DIR",
                   help="the head tree's config/ directory (only its names are read)")  # fmt: skip
    p.add_argument("--exe", choices=mechanics.EXES, required=True, help="the unit's EXE")
    p.add_argument("--json", action="store_true", help="print the result as JSON (sorted keys)")
    p.set_defaults(func=_cmd_compare_objects)


# ---- meters: the subscription and credit meters (todo usage-meters-per-subscription) ----


def _cmd_meters(args: argparse.Namespace) -> int:
    """Exit 0: a source that cannot be read is a reading with an `error`, not a failure."""
    seams = meters.default_seams()
    readings = meters.read_all(args.source or meters.SOURCES, seams)
    print(json.dumps([r.to_json() for r in readings], indent=2, sort_keys=True) if args.json
          else meters.format_readings(readings, seams.now()))  # fmt: skip
    return 0


def _add_meters_command(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser(
        "meters",
        help="read the subscription and credit meters (OpenRouter credits, the Codex 5-hour and "
        "weekly bars, Copilot CLI AI credits, agy /usage, the Claude Code usage panel cache) "
        "from the tools themselves; an unreadable source prints its reason",
        description="Reads ~/.codex/sessions, ~/.copilot/session-state and ~/.claude.json "
        "(read-only), calls the OpenRouter credits API when OPENROUTER_API_KEY is set and runs "
        "`agy -p /usage`. Never prints a key. See docs/model-routing.md \"Reading the meters\".",
    )
    p.add_argument("--json", action="store_true", help="print the readings as JSON (sorted keys)")
    p.add_argument("--source", action="append", choices=meters.SOURCES, default=None,
                   metavar="NAME", help="read only this source (repeatable; one of "
                   f"{', '.join(meters.SOURCES)}); default: every source")  # fmt: skip
    p.set_defaults(func=_cmd_meters)


# ---- twins and cd-map: relocation-masked bodies across the EXEs and builds ----


def _cmd_twins(args: argparse.Namespace) -> int:
    """Exit 0 when the plan (--dry-run) or every landing attempt ran; a failed lint or gate is
    reported, restored and not an error."""
    if args.dry_run:
        plan = twins.plan_twins(repo=args.repo, orig_dir=args.orig, manifest=args.manifest)
        print("\n".join(plan.lines()))
        return 0
    print(twins.land_twins(repo=args.repo, orig_dir=args.orig, manifest=args.manifest).format())
    return 0


def _cmd_cd_map(args: argparse.Namespace) -> int:
    cd_dir = args.cd if args.cd is not None else args.orig / CD_DIR
    name, mapped = twins.build_cd_map(args.exe, orig_dir=args.orig, manifest=args.manifest,
                                      config_root=args.config, cd_dir=cd_dir)  # fmt: skip
    if args.write:
        print(f"wrote {twins.write_cd_map(args.config, name, mapped)}")
    print(f"{name}: {twins.coverage(mapped)}")
    return 0


def _cmd_candidates_replay(args: argparse.Namespace) -> int:
    """Exit 1 when the candidate rule would have skipped a MATCHED attempt (the rule is wrong)."""
    report = candidates.replay(args.repo / "build" / "driver",
                               args.repo / "progress" / "attempts.jsonl")  # fmt: skip
    print(report.format())
    if report.matched_seen == 0:
        print("candidates-replay: no MATCHED attempt was evaluated, so the guard is vacuous",
              file=sys.stderr)
        return 1
    return 1 if report.matched_skipped else 0


def _add_twins_commands(sub: argparse._SubParsersAction) -> None:
    default = "default: %(default)s"
    p = sub.add_parser(
        "twins",
        help="find game and thunk rows whose relocation-masked bodies are identical, within and "
        "across the EXEs, and land each unmatched one that has a matched twin: its C renamed "
        f"into place, the container lint and gate, one commit with `{twins.MATCHED_BY}` (host); "
        "refused while a drive runs",
    )
    p.add_argument("--dry-run", action="store_true",
                   help="print the counts and the planned transfers; write nothing")
    p.add_argument("--repo", type=Path, default=REPO_ROOT, help=default)
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.set_defaults(func=_cmd_twins)
    p = sub.add_parser(
        "candidates-replay",
        help="replay the landing-lock candidate rule over the recorded attempts: how many it "
        "would have skipped; exit 1 when one of them was MATCHED (host, read-only)",
    )
    p.add_argument("--repo", type=Path, default=REPO_ROOT,
                   help=f"the checkout whose build/driver and progress/ are read; {default}")
    p.set_defaults(func=_cmd_candidates_replay)
    p = sub.add_parser(
        "cd-map",
        help="map every functions.csv row of the installed build to the CD v1.00 build by "
        "relocation-masked body (identical, moved or unmapped); --write commits it as "
        f"config/<exe>/{twins.CD_MAP_CSV}",
    )
    p.add_argument("exe", help="e.g. UFO2P.EXE or ufo2p")
    p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help=default)
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help=default)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=default)
    p.add_argument("--cd", type=Path, default=None, metavar="DIR",
                   help=f"where the CD build is; default: <orig>/{CD_DIR} (`ingest --cd`)")
    p.add_argument("--write", action="store_true", help=f"write config/<exe>/{twins.CD_MAP_CSV}")
    p.set_defaults(func=_cmd_cd_map)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="reverseapoc", description="ReverseApoc tooling for the X-COM Apocalypse executables."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def orig_and_manifest(p: argparse.ArgumentParser) -> None:
        p.add_argument("--orig", type=Path, default=DEFAULT_ORIG, help="default: %(default)s")
        p.add_argument(
            "--manifest", type=Path, default=DEFAULT_MANIFEST, help="default: %(default)s"
        )

    p = sub.add_parser(
        "ingest",
        help="copy the executables from your game folder into orig/ and verify them",
        description="Reads APOC_STEAM_FOLDER (then APOC_GOG_FOLDER) from the environment or "
        ".env; the game folder is only read.",
    )
    orig_and_manifest(p)
    p.add_argument("--env-file", type=Path, default=None, help="default: <repo>/.env")
    p.add_argument("--cd", type=Path, default=None, metavar="IMAGE",
                   help="read the 1997 disc image instead (ISO9660 .iso or MODE1/2352 .bin) and "
                   "extract its [[cd_builds]] executables into <orig>/cd/, verified")  # fmt: skip
    p.set_defaults(func=_cmd_ingest)

    p = sub.add_parser("check-orig", help="verify orig/ against config/targets.toml")
    orig_and_manifest(p)
    p.set_defaults(func=_cmd_check_orig)

    p = sub.add_parser("parse-le", help="print the LE layout of an executable")
    p.add_argument("file", type=Path)
    p.add_argument("--json", action="store_true", help="print the summary as JSON")
    p.set_defaults(func=_cmd_parse_le)

    p = sub.add_parser(
        "rebuild",
        help="rebuild every target (or only --exe NAME) from orig/ into build/ and check its "
        "SHA-1 against config/targets.toml",
    )
    orig_and_manifest(p)
    p.add_argument("--out", type=Path, default=DEFAULT_OUT, help="default: %(default)s")
    p.add_argument(
        "--exe",
        metavar="NAME",
        help="rebuild only this target from the manifest (case-insensitive)",
    )
    p.add_argument("--json", action="store_true", help="print the results as JSON")
    p.set_defaults(func=_cmd_rebuild)

    _add_cc_command(sub)
    _add_omf2elf_command(sub)
    _add_libmatch_command(sub)
    _add_cppscan_command(sub)
    _add_probe_command(sub)
    _add_asm_command(sub)
    _add_score_command(sub)
    _add_discover_command(sub)
    _add_functions_command(sub)
    _add_units_command(sub)
    _add_ghidra_export_command(sub)
    _add_lint_command(sub)
    _add_readlint_command(sub)
    _add_check_command(sub)
    _add_judge_command(sub)
    _add_batch_command(sub)
    _add_search_command(sub)
    _add_lift_command(sub)
    _add_target_command(sub)
    _add_land_command(sub)
    _add_build_lock_command(sub)
    _add_gate_command(sub)
    _add_context_command(sub)
    _add_signatures_command(sub)
    _add_attempt_command(sub)
    _add_drive_command(sub)
    _add_drive_control_commands(sub)
    _add_mechanics_command(sub)
    _add_flags_command(sub)
    _add_stats_command(sub)
    _add_handoff_command(sub)
    _add_leakage_command(sub)
    _add_causes_command(sub)
    _add_requests_command(sub)
    _add_compare_objects_command(sub)
    _add_meters_command(sub)
    _add_structs_command(sub)
    _add_twins_commands(sub)
    _add_watcom_commands(sub)
    return parser


_ERRORS = (
    IngestError,
    LEError,
    ManifestError,
    ISOError,
    WatcomError,
    CompilerError,
    CflagsError,
    LibMatchError,
    CppScanError,
    ProbeError,
    OMFError,
    Omf2ElfError,
    ElfError,
    FunctionsError,
    DiscoverError,
    UnitsError,
    SymbolError,
    AsmError,
    ScoreError,
    GhidraError,
    LintError,
    CheckError,
    TargetError,
    RelocError,
    LandError,
    SpliceError,
    StatusError,
    AttemptError,
    ContextPackError,
    signatures.SignatureError,
    MechanicsError,
    flags.FlagsError,
    twins.TwinsError,
    stats.StatsError,
    drivectl.DriveCtlError,
    buildlock.BuildLockHeld,
    OSError,
)


def attempt_main(argv: list[str] | None = None) -> int:
    """Spike 013: the `reverseapoc-attempt` console script, `reverseapoc attempt <argv>`: a
    Copilot session's wrapper, the one command its shell rule allows (an .exe on Windows, so
    its arguments reach Python with no cmd.exe parsing); the attempt command checks its form."""
    return main(["attempt", *(sys.argv[1:] if argv is None else argv)])


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    args = build_parser().parse_args(argv)
    args.raw_argv = tuple(argv)  # the attempt wrapper checks its own argv against the hook's forms
    try:
        return args.func(args)
    except _ERRORS as exc:
        print(f"reverseapoc {args.command}: error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
