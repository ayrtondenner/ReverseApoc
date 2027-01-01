"""Per-unit cflags proposals: the owner-approval queue of D-12 (plan 07-17).

A sweep hit of a driver attempt (`attempt check --sweep`, D-17/D-15) is a 100% cell under flags
other than its unit's rule. It is never a match and never evidence for the `*` default (D-28, D-33):
`flags propose` turns it into a proposed per-unit rule in the committed review queue
config/cflags-proposals.toml, with the C that hit copied to build/flags/<id>/<unit>.c (gitignored).
`flags regate` re-proves it over the whole unit on a copy, and `flags list` shows the queue.
`flags rebuild` makes a queued sweep candidate again from its evidence with today's merge.
Nothing here writes config/cflags.txt or src/; only the owner's approve step (plan 07-24) does.

The queue holds no game bytes: names, flag strings, repo-relative paths under build/, percents,
SHA-256 hex and dates, all printable ASCII. It is written only by `write_queue`, in a fixed key
order, through write_atomic, and read back with tomllib. Its format, `version = 1` then one
`[[proposal]]` table per proposal with the keys of `Proposal` in field order:

- id, exe, unit, glob, rule, base: what is proposed (glob is always src/<exe>/<unit>.c).
- functions, keeps: the functions that hit under `rule`; the unit's matched functions. A passing
  re-gate refreshes both, and siblings, to what the landing's gate matches: every function the
  candidate defines that status.csv has not matched (review 2026-11-20).
- siblings (D-32, fix round 1): every other game and thunk row of the unit, each
  `<name> <status> <percent>` from status.csv (`matched`/`partial`) or `<name> unattempted`.
  The rule binds them all, so the owner's approval covers them knowingly.
- alternatives, source, candidate, candidate_sha256, evidence: the other rules every function hit
  under, sweep | sweep2 | owner | batch, the C that hit (build/flags/<id>/<unit>.c) and its LF
  sha256, the hits' checks/NNNN.json paths. An owner proposal (owner ruling 2026-12-09,
  `flags propose --owner`, propose_owner) carries a rule the owner found by hand; its evidence
  is the driver attempts whose C its candidate holds, which approve credits.
- status, regate_exit, regate_variant, regate_cflags_sha256, regate_log: the review state and the
  last re-gate (exit -1 and variant `empty` before one).
- approved_by, approved_date, reason: the owner's approval (07-24) and why a proposal failed.
- variant_sha256, reverted (fix round 1): set only when a re-gate passed on D-28's reduced
  variant. `reverted` names the co-defined functions turned back into INCLUDE_ASM, and
  `variant_sha256` is the LF sha256 of that C, written to build/flags/<id>/<unit>.reduced.c
  (`variant_path`). Approve lands that file, not the candidate. Both are empty when the full
  candidate passed or no re-gate passed.
- author (07-48c, optional): who wrote a batch proposal's C, one of AUTHORS. It is written only
  when set, after the required keys, so an entry without it keeps its exact text; it is set
  exactly when `source` is batch.
- rewrites (owner ruling 2026-12-08, optional): the matched functions of the unit whose
  committed C the candidate deliberately replaces (`flags adopt --rewrites`). The re-gate does
  not splice their committed C back (R2) and proves their new C under the unit's old rule too;
  approve permits changing exactly these and names each in the commit (docs/matching.md
  "Sibling C in a flags landing"). Written only when set; any new candidate clears it.
- old_rule_waived, old_rule_ruling (owner ruling 2026-12-09, optional, set together): the
  rewrites whose old-rule proof the owner waived as a named one-off (`flags adopt
  --waive-old-rule NAME --ruling TEXT`, F-0124), and that ruling's text. The re-gate skips the
  old-rule proof for exactly these names; approve's commit quotes the ruling for each.

A batch proposal (07-48c, `flags propose --from-batch`, `propose_batch`) comes from a
`reverseapoc batch` results file (JSON lines under build/) and one of its cells, not from a
driver attempt. Its evidence is that results file; its candidate is the whole unit (the
committed src/<exe>/<unit>.c, or the INCLUDE_ASM scaffold when there is none) with each exact
row's C, the file the record names, at the row's marker, copied to build/flags/<id>/<unit>.c.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import re
import shutil
import tomllib
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from functools import partial
from pathlib import Path
from typing import Any

from . import batch, check, contextpack, driver, gate, streamjson, unitdefs, x86
from .cflags import DEFAULT_CFLAGS, CflagsError, load_cflags, parse_cflags, select_rule
from .check import unit_rule_path
from .fileio import write_atomic
from .functions import (
    KIND_GAME,
    KIND_THUNK,
    FunctionRow,
    read_functions_csv,
    read_symbols_csv,
    read_units_csv,
)
from .hooks import CLAIM_ENV
from .locks import DRIVE_LOCK, ProcessLock
from .status import MATCHED, format_percent, lf_sha256, read_status, status_path
from .targets import load_manifest
from .units import UnitsError, scaffold_unit
from .watcom import DEFAULT_WATCOM_MANIFEST, load_watcom_manifest

QUEUE = Path("config/cflags-proposals.toml")
QUEUE_VERSION = 1
QUEUE_HEADER = (
    "# config/cflags-proposals.toml: proposed per-unit cflags rules (D-12). Written only by\n"
    "# `reverseapoc flags`; config/cflags.txt changes only through the owner's `flags approve`.\n"
)
PROPOSED, REGATED, FAILED = "proposed", "regated", "failed"
APPROVED, LANDED, REJECTED, SUPERSEDED = "approved", "landed", "rejected", "superseded"
STATUSES = (PROPOSED, REGATED, FAILED, APPROVED, LANDED, REJECTED, SUPERSEDED)
OPEN_STATUSES = (PROPOSED, REGATED, FAILED)  # a unit has at most one; a new hit merges into it
SWEEP, SWEEP2, OWNER, BATCH = "sweep", "sweep2", "owner", "batch"
SOURCES = (SWEEP, SWEEP2, OWNER, BATCH)
# 07-48c: who wrote a batch proposal's C (the design's two names, the search of D-12, and twins'
# transfer under its source's rule, diagnosis 2026-11-28); a batch landing names it.
AUTHORS = ("reverseapoc lift", "claude subagent (spike 011)", "reverseapoc search",
           "reverseapoc twins")  # fmt: skip
# key -> default; written only when set. rewrites: owner ruling 2026-12-08 (flags adopt).
# old_rule_waived, old_rule_ruling: owner ruling 2026-12-09 (flags adopt --waive-old-rule).
OPTIONAL_FIELDS: dict[str, Any] = {"author": "", "rewrites": (), "old_rule_waived": (),
                                   "old_rule_ruling": ""}  # fmt: skip
AS_WRITTEN, REDUCED, EMPTY = "as-written", "reduced", "empty"
VARIANTS = (AS_WRITTEN, REDUCED, EMPTY)  # EMPTY: no re-gate has run
# Owner ruling 2026-12-08: the check of a proposal's rewritten functions under the unit's old
# rule (the committed cflags.txt). It is logged beside the variants, never a regate_variant.
OLD_RULE = "old-rule"
RULING_2026_12_08 = "owner ruling 2026-12-08, docs/matching.md \"Sibling C in a flags landing\""
NOT_RUN = -1  # regate_exit before a re-gate
EXES = ("ufo2p", "tacp")
FLAGS_DIR = Path("build") / "flags"
DRIVER_DIR = Path("build") / "driver"
CHECKS_LOG = "checks.jsonl"  # attempt.CHECK_LOG
MEASURED = "measured"  # a sweep cell's status once compiled and diffed
PERFECT = 100.0
_ID = re.compile(r"F-([0-9]{4})")
_UNIT = re.compile(r"[a-z0-9_]+")
_C_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_FUNC = re.compile(r"func_([0-9A-F]{8})")
_SPEC = re.compile(r"wcc386@[0-9][0-9.]*( -[A-Za-z0-9_=.+]+)*")
UNATTEMPTED = "unattempted"  # a sibling with no status.csv row
_SIBLING = re.compile(r"[A-Za-z_][A-Za-z0-9_]* "
                      r"(unattempted|(matched|partial) (0|[1-9][0-9]{0,2})\.[0-9]{2})")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_RUN = re.compile(r"[A-Za-z0-9_.-]+")
_ATTEMPT = re.compile(r"attempt-([0-9]+)")
_SOURCE = re.compile(r"checks/[0-9]{4}\.c")  # attempt.CheckLogLine.source
_PRINTABLE = re.compile(r"[\x20-\x7e]*")
_HEX = 16


class FlagsError(ValueError):
    """The proposal queue or an attempt directory is malformed, or a flags verb is refused."""


@dataclass(frozen=True)
class Proposal:
    """One [[proposal]] of the queue (D-12), its fields in the file's fixed order."""

    id: str  # F-nnnn: sequential, never reused
    exe: str
    unit: str
    glob: str  # always the exact unit path src/<exe>/<unit>.c
    rule: str  # what follows the glob in cflags.txt: `wcc386@10.6 -4r -ot -s -fpi`
    base: str  # the unit's committed rule when proposed
    functions: tuple[str, ...]  # functions that hit under `rule`
    keeps: tuple[str, ...]  # matched functions of the unit the re-gate must keep matched
    siblings: tuple[str, ...]  # every other game/thunk row: `<name> <status> <pct>`|`unattempted`
    alternatives: tuple[str, ...]  # other rules every function hit under, best first
    source: str  # sweep | sweep2 | owner | batch
    candidate: str  # build/flags/<id>/<unit>.c, the C that hit (gitignored)
    candidate_sha256: str  # of the candidate's text with CRLF read as LF
    evidence: tuple[str, ...]  # the hits' checks/NNNN.json paths (batch: the results file)
    status: str
    regate_exit: int  # NOT_RUN, else the re-gate's exit code
    regate_variant: str  # as-written | reduced | empty
    regate_cflags_sha256: str  # sha of the committed cflags.txt the re-gate was built on
    regate_log: str  # build/flags/<id>/regate.json
    approved_by: str
    approved_date: str
    reason: str  # why it failed or was rejected
    variant_sha256: str  # the reduced variant that passed (variant_path), else ""
    reverted: tuple[str, ...]  # functions that variant returned to INCLUDE_ASM, else ()
    author: str = ""  # optional (07-48c): who wrote a batch proposal's C, one of AUTHORS
    # optional (owner ruling 2026-12-08): matched functions whose committed C the candidate
    # deliberately replaces (flags adopt --rewrites); the regate keeps their C and proves it
    # under the unit's old rule too, and approve permits exactly these
    rewrites: tuple[str, ...] = ()
    # optional (owner ruling 2026-12-09): rewrites whose old-rule proof the owner waived as a
    # named one-off, and the ruling's text; both set or both empty
    old_rule_waived: tuple[str, ...] = ()
    old_rule_ruling: str = ""

    def to_json(self) -> dict[str, Any]:
        return {key: list(value) if isinstance(value, tuple) else value
                for key, value in dataclasses.asdict(self).items()}  # fmt: skip

    def line(self) -> str:
        regate = "not re-gated" if self.regate_exit == NOT_RUN else (
            f"re-gate exit {self.regate_exit} ({self.regate_variant})")  # fmt: skip
        lines = [f"{self.id}  {self.status}  {self.exe}/{self.unit}  {', '.join(self.functions)}",
                 f"  rule {self.rule or '(none)'}  (base {self.base}; {regate}; {self.source})"]
        if self.author:
            lines.append(f"  author {self.author}")
        lines += [f"  alternative {rule}" for rule in self.alternatives]
        lines += [f"  keeps {name}" for name in self.keeps]
        lines += [f"  rewrites {name}" for name in self.rewrites]
        lines += [f"  waives the old-rule proof of {name}: {self.old_rule_ruling}"
                  for name in self.old_rule_waived]  # fmt: skip
        lines += [f"  sibling {text}" for text in self.siblings]
        lines += [f"  evidence {path}" for path in self.evidence]
        lines.append(f"  candidate {self.candidate}")
        if self.reverted:
            lines.append(f"  WARNING the re-gate passed only with {', '.join(self.reverted)} "
                         f"returned to INCLUDE_ASM: approving lands {variant_path(self)}, "
                         "not the candidate")  # fmt: skip
        if self.reason:
            lines.append(f"  reason {self.reason}")
        return "\n".join(lines)


FIELDS = tuple(f.name for f in dataclasses.fields(Proposal) if f.name not in OPTIONAL_FIELDS)
_ALL_FIELDS = (*FIELDS, *OPTIONAL_FIELDS)  # the required keys, then the optional ones
_LIST_FIELDS = ("functions", "keeps", "siblings", "alternatives", "evidence", "reverted",
                "rewrites", "old_rule_waived")
_INT_FIELDS = ("regate_exit",)


# ---- the queue file ----


def _printable(value: str, where: str) -> str:
    if not _PRINTABLE.fullmatch(value):
        raise FlagsError(f"{where}: {value!r} is not printable ASCII (the queue is ASCII only)")
    return value


def _build_path(value: str) -> bool:
    """A repo-relative POSIX path under build/ with no `.`/`..` part."""
    parts = value.split("/")
    return parts[0] == "build" and len(parts) > 1 and all(p not in ("", ".", "..") for p in parts)


def _field_problem(p: Proposal) -> str | None:
    """Why `p` cannot be in the queue, or None."""
    checks = {
        "id": _ID.fullmatch(p.id) is not None,
        "exe": p.exe in EXES,
        "unit": _UNIT.fullmatch(p.unit) is not None,
        "glob": p.glob == unit_rule_path(p.exe, p.unit),
        "rule": p.rule == "" or _SPEC.fullmatch(p.rule) is not None,
        "base": _SPEC.fullmatch(p.base) is not None,
        "functions": all(_C_NAME.fullmatch(name) for name in p.functions),
        "keeps": all(_C_NAME.fullmatch(name) for name in p.keeps),
        "siblings": all(_SIBLING.fullmatch(text) for text in p.siblings),
        "alternatives": all(_SPEC.fullmatch(rule) for rule in p.alternatives),
        "source": p.source in SOURCES,
        "candidate": p.candidate == (FLAGS_DIR / p.id / f"{p.unit}.c").as_posix(),
        "candidate_sha256": _SHA256.fullmatch(p.candidate_sha256) is not None,
        "evidence": all(_build_path(path) for path in p.evidence),
        "status": p.status in STATUSES,
        "regate_exit": p.regate_exit >= NOT_RUN,
        "regate_variant": p.regate_variant in VARIANTS,
        "regate_cflags_sha256": p.regate_cflags_sha256 == ""
        or _SHA256.fullmatch(p.regate_cflags_sha256) is not None,
        "regate_log": p.regate_log in ("", (FLAGS_DIR / p.id / "regate.json").as_posix()),
        "variant_sha256": p.variant_sha256 == ""
        or _SHA256.fullmatch(p.variant_sha256) is not None,
        "reverted": all(_C_NAME.fullmatch(name) for name in p.reverted)
        and (p.variant_sha256 == "") == (not p.reverted),
        "approved_date": p.approved_date == "" or _DATE.fullmatch(p.approved_date) is not None,
        "author": p.author in ("", *AUTHORS) and (p.source == BATCH) == (p.author != ""),
        "rewrites": all(_C_NAME.fullmatch(name) for name in p.rewrites)
        and len(set(p.rewrites)) == len(p.rewrites),
        "old_rule_waived": set(p.old_rule_waived) <= set(p.rewrites)
        and len(set(p.old_rule_waived)) == len(p.old_rule_waived),
        "old_rule_ruling": (p.old_rule_ruling.strip() != "") == bool(p.old_rule_waived),
    }
    bad = [key for key, ok in checks.items() if not ok]
    return f"{p.id}: bad value for {', '.join(bad)}" if bad else None


def _check_queue(proposals: Sequence[Proposal], where: str) -> None:
    seen: set[str] = set()
    open_units: dict[tuple[str, str], str] = {}
    for p in proposals:
        for key in _ALL_FIELDS:
            value = getattr(p, key)
            for text in value if isinstance(value, tuple) else (value,):
                if isinstance(text, str):
                    _printable(text, f"{where}: {p.id}.{key}")
        problem = _field_problem(p)
        if problem:
            raise FlagsError(f"{where}: {problem}")
        if p.id in seen:
            raise FlagsError(f"{where}: {p.id} appears twice")
        seen.add(p.id)
        if p.status in OPEN_STATUSES:
            other = open_units.setdefault((p.exe, p.unit), p.id)
            if other != p.id:
                raise FlagsError(f"{where}: {other} and {p.id} are both open for "
                                 f"{p.exe}/{p.unit}")  # fmt: skip


def _proposal(table: object, where: str) -> Proposal:
    keys = set(table) if isinstance(table, dict) else set()
    if not isinstance(table, dict) or not set(FIELDS) <= keys or keys - set(_ALL_FIELDS):
        got = sorted(table) if isinstance(table, dict) else type(table).__name__
        raise FlagsError(f"{where}: a [[proposal]] has exactly the keys {', '.join(FIELDS)} "
                         f"(and optionally {', '.join(OPTIONAL_FIELDS)}), got {got}")  # fmt: skip
    values: dict[str, Any] = {}
    for key in (*FIELDS, *(key for key in OPTIONAL_FIELDS if key in keys)):
        value = table[key]
        if key in _LIST_FIELDS:
            if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
                raise FlagsError(f"{where}: {key} is a list of strings")
            value = tuple(value)
        elif key in _INT_FIELDS:
            if type(value) is not int:
                raise FlagsError(f"{where}: {key} is an integer")
        elif not isinstance(value, str):
            raise FlagsError(f"{where}: {key} is a string")
        values[key] = value
    return Proposal(**values)


def read_queue(path: Path) -> list[Proposal]:
    """The queue's proposals in file order; [] when the file does not exist."""
    path = Path(path)
    if not path.is_file():
        return []
    try:
        doc = tomllib.loads(path.read_bytes().decode("ascii"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        raise FlagsError(f"{path}: {exc}") from None
    if set(doc) - {"version", "proposal"} or doc.get("version") != QUEUE_VERSION:
        raise FlagsError(f"{path}: expected `version = {QUEUE_VERSION}` and [[proposal]] "
                         "tables only")  # fmt: skip
    tables = doc.get("proposal", [])
    if not isinstance(tables, list):
        raise FlagsError(f"{path}: `proposal` is an array of tables")
    proposals = [_proposal(table, str(path)) for table in tables]
    _check_queue(proposals, str(path))
    return proposals


def _toml_value(value: str | int | tuple[str, ...]) -> str:
    """A TOML value: a string through json.dumps (valid TOML for printable ASCII), an int, or
    an inline array of strings."""
    if isinstance(value, tuple):
        return "[" + ", ".join(json.dumps(item) for item in value) + "]"
    if isinstance(value, int):
        return str(value)
    return json.dumps(value)


def format_queue(proposals: Sequence[Proposal]) -> str:
    """The queue's text: the header, `version`, then each proposal's keys in FIELDS order, then
    each optional key whose value is not its default (so an entry without one keeps its text)."""
    _check_queue(proposals, str(QUEUE))
    parts = [QUEUE_HEADER, f"version = {QUEUE_VERSION}\n"]
    for p in proposals:
        parts.append("\n[[proposal]]\n")
        keys = [*FIELDS, *(k for k, default in OPTIONAL_FIELDS.items() if getattr(p, k) != default)]
        parts += [f"{key} = {_toml_value(getattr(p, key))}\n" for key in keys]
    return "".join(parts)


def write_queue(path: Path, proposals: Sequence[Proposal]) -> None:
    """Write the queue whole (write_atomic); a proposal that fails validation writes nothing."""
    text = format_queue(proposals)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    write_atomic(Path(path), text.encode("ascii"))


# ---- the D-16 pilot list ----


def pilot_hits(log: Path) -> list[tuple[str, str]]:
    """(exe, function) of every function with an attempt record holding a sweep_hit and no
    MATCHED attempt or landing record, sorted by (exe, start). Read from attempts.jsonl alone
    (D-16, ruling F15): status.csv is not consulted, so the list does not change when the owner
    approves. Phase 07.2 (D-26): a MATCHED landing (`--land-held`) is a match like a MATCHED
    attempt record."""
    hits: dict[tuple[str, int], str] = {}
    matched: set[tuple[str, int]] = set()
    text = Path(log).read_text(encoding="utf-8")
    for number, raw in enumerate(text.splitlines(), start=1):
        try:
            record = json.loads(raw)
            driver.validate_record(record)
        except ValueError as exc:  # json and RecordError
            raise FlagsError(f"{log} line {number}: {exc}") from None
        if record["kind"] not in (driver.KIND_ATTEMPT, driver.KIND_LANDING):
            continue
        key = (record["exe"], int(record["start"], _HEX))
        if record["outcome"] == driver.MATCHED:
            matched.add(key)
        if record["kind"] == driver.KIND_LANDING:
            continue
        if record["check"]["sweep_hit"]:
            hits[key] = record["function"]
    return [(exe, hits[(exe, start)]) for exe, start in sorted(set(hits) - matched)]


# ---- reading attempts ----


@dataclass(frozen=True)
class Hit:
    """One sweep line whose cells hold a 100% cell under flags other than the unit's rule."""

    exe: str
    unit: str
    function: str
    start: int
    snapshot: Path  # the attempt's checks/NNNN.c: the C that hit (D-28)
    evidence: str  # its checks/NNNN.json, repo-relative POSIX
    cells: tuple[tuple[int, str], ...]  # (cell number, spec) at 100%, best first
    source: str  # sweep (a stage-1 cell hit) or sweep2 (only a stage-2 cell did)

    @property
    def specs(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(spec for _, spec in self.cells))


def _cell_spec(cell: Mapping[str, Any]) -> str:
    return " ".join([str(cell["compiler"]), *map(str, cell["flags"])])


def _perfect(cell: Mapping[str, Any], base: str) -> bool:
    """attempt._is_hit: objdiff 100, relocations ok, no differing byte, not the unit's rule."""
    measured = cell.get("status") == MEASURED and cell.get("objdiff_percent") == PERFECT
    ok = measured and cell.get("reloc_ok") is True and cell.get("differing") == 0
    return ok and _cell_spec(cell) != base


def _flag_count(spec: str) -> int:
    return len(spec.split()) - 1  # the fields after `wcc386@<version>`


def _cells_100(doc: Mapping[str, Any], base: str) -> tuple[tuple[tuple[int, str], ...], str]:
    """The 100% cells of a sweep's JSON over stage 1 and the D-15 stage 2 as (number, spec),
    ranked by the number of flags, then the cell number (DEC-03 ordering), and the hit's
    source: sweep when a stage-1 cell hit, else sweep2."""
    stage2 = doc.get("stage2")
    later = stage2["cells"] if isinstance(stage2, Mapping) else []
    first = [(int(c["cell"]), _cell_spec(c)) for c in doc["cells"] if _perfect(c, base)]
    second = [(int(c["cell"]), _cell_spec(c)) for c in later if _perfect(c, base)]
    ranked = sorted([*first, *second], key=lambda c: (_flag_count(c[1]), c[0]))
    return tuple(ranked), SWEEP if first else SWEEP2


def _sweep_lines(attempt_dir: Path) -> Iterator[str]:
    """The `source` of every sweep line of the attempt's checks.jsonl."""
    log = attempt_dir / CHECKS_LOG
    if not log.is_file():
        return
    for raw in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            line = json.loads(raw)
        except ValueError:
            continue
        source = line.get("source") if isinstance(line, dict) else None
        if line.get("sweep") is True and isinstance(source, str) and _SOURCE.fullmatch(source):
            yield source


def _attempt_dirs(run_dir: Path) -> Iterator[tuple[str, str, Path]]:
    """(exe, function, attempt dir) under a run directory, in a stable order."""
    for exe in EXES:
        exe_dir = run_dir / exe
        functions = sorted(exe_dir.iterdir()) if exe_dir.is_dir() else []
        for fdir in functions:
            if not fdir.is_dir() or not _C_NAME.fullmatch(fdir.name):
                continue
            attempts = [(int(m.group(1)), d) for d in fdir.iterdir()
                        if d.is_dir() and (m := _ATTEMPT.fullmatch(d.name))]  # fmt: skip
            for _, attempt_dir in sorted(attempts):
                yield exe, fdir.name, attempt_dir


def _run_dirs(repo: Path, runs: Sequence[str]) -> list[Path]:
    """build/driver/<RUN> for each RUN, or every run directory when none is named."""
    root = repo / DRIVER_DIR
    if not runs:
        return sorted(d for d in root.iterdir() if d.is_dir()) if root.is_dir() else []
    out = []
    for run in runs:
        path = root / run
        if not _RUN.fullmatch(run) or run in (".", "..") or not path.is_dir():
            raise FlagsError(f"no driver run {run!r} under {root}")
        out.append(path)
    return out


class _Context:
    """What propose reads once: the committed rules, the status tables, functions.csv names."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.config = repo / "config"
        watcom = self.config / "watcom.toml"
        versions_from = watcom if watcom.is_file() else DEFAULT_WATCOM_MANIFEST
        self.rules = load_cflags(self.config / "cflags.txt",
                                 versions=tuple(load_watcom_manifest(versions_from)))  # fmt: skip
        self.status = {exe: self._status(exe) for exe in EXES}
        self._rows: dict[str, list[FunctionRow]] = {}

    def _status(self, exe: str) -> list:
        path = status_path(self.config, exe)
        return read_status(path) if path.is_file() else []

    def rows(self, exe: str) -> list[FunctionRow]:
        """functions.csv's rows of `exe`, each named as symbols.csv names its start now (the
        name gate writes to status.csv); [] when the EXE has no functions.csv."""
        if exe not in self._rows:
            path = self.config / exe / "functions.csv"
            rows = read_functions_csv(path) if path.is_file() else []
            symbols = read_symbols_csv(self.config / exe / "symbols.csv")
            renames = {s.address: s.name for s in symbols if s.kind == gate.FUNC_SYMBOL}
            self._rows[exe] = [dataclasses.replace(row, name=renames.get(row.start, row.name))
                               for row in rows]  # fmt: skip
        return self._rows[exe]

    def base(self, exe: str, unit: str) -> str:
        rule = select_rule(self.rules, unit_rule_path(exe, unit))
        return " ".join([rule.spec, *rule.flags])

    def start(self, exe: str, function: str) -> int | None:
        found = _FUNC.fullmatch(function)
        if found:
            return int(found.group(1), _HEX)
        return next((row.start for row in self.rows(exe) if row.name == function), None)

    def c_start(self, exe: str, name: str) -> int | None:
        """The row start of a C name in a unit file: a placeholder's own address, else the row
        symbols.csv names `name_` (a renamed function); None for a helper."""
        found = _FUNC.fullmatch(name)
        if found:
            return int(found.group(1), _HEX)
        linker = name + unitdefs.FUNC_LINK_SUFFIX
        return next((row.start for row in self.rows(exe) if row.name == linker), None)

    def matched(self, exe: str, start: int, function: str) -> bool:
        return any(row.status == MATCHED and (row.start == start or row.name == function)
                   for row in self.status[exe])  # fmt: skip

    def keeps(self, exe: str, unit: str) -> tuple[str, ...]:
        return tuple(row.name for row in self.status[exe]
                     if row.unit == unit and row.status == MATCHED)  # fmt: skip

    def siblings(self, exe: str, unit: str, functions: Iterable[str]) -> tuple[str, ...]:
        """Every game and thunk row of the unit other than `functions`, by start (D-32, fix
        round 1): `<name> <status> <percent>` from status.csv, or `<name> unattempted`. The
        rule binds them all, so the owner's approval covers them knowingly. Without a
        functions.csv the unit's status.csv rows stand in."""
        skip = set(functions)
        status = {row.start: row for row in self.status[exe]}
        names = {row.start: row.name for row in self.rows(exe)
                 if row.unit == unit and row.kind in (KIND_GAME, KIND_THUNK)}  # fmt: skip
        if not self.rows(exe):
            names = {row.start: row.name for row in self.status[exe] if row.unit == unit}
        out = []
        for start, name in sorted(names.items()):
            row = status.get(start)
            if name in skip or (row is not None and row.name in skip):
                continue
            out.append(f"{name} {UNATTEMPTED}" if row is None
                       else f"{name} {row.status} {format_percent(row.best_percent)}")
        return tuple(out)


REDUCED_SUFFIX = ".reduced.c"  # the reduced variant a re-gate passed on, next to the candidate


def variant_path(p: Proposal) -> str:
    """build/flags/<id>/<unit>.reduced.c: where a re-gate that passed on the reduced variant
    leaves that C (variant_sha256 is its LF sha256); approve lands it instead of the
    candidate."""
    return (FLAGS_DIR / p.id / f"{p.unit}{REDUCED_SUFFIX}").as_posix()


def _relative(repo: Path, path: Path) -> str:
    return path.relative_to(repo).as_posix()


def _hit(ctx: _Context, exe: str, function: str, attempt_dir: Path, source: str,
         notes: list[str]) -> Hit | None:  # fmt: skip
    """The hit of one sweep line, or None (a line without a 100% cell, or a note why not)."""
    evidence = attempt_dir / Path(source).with_suffix(".json")
    where = _relative(ctx.repo, evidence)
    try:
        doc = json.loads(evidence.read_text(encoding="utf-8"))
        unit = doc["unit"]
        if doc["exe"] != exe or doc["function"] != function or not _UNIT.fullmatch(unit):
            notes.append(f"{where}: names {doc['exe']}/{unit} {doc['function']}, not its "
                         f"directory's {exe} {function}")  # fmt: skip
            return None
        cells, kind = _cells_100(doc, ctx.base(exe, unit))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        notes.append(f"{where}: unreadable sweep JSON ({type(exc).__name__}: {exc})")
        return None
    if not cells:
        return None
    start = ctx.start(exe, function)
    if start is None:
        notes.append(f"{where}: {function} is no functions.csv row of {exe}")
        return None
    snapshot = attempt_dir / source
    return Hit(exe, unit, function, start, snapshot, where, cells, kind)


def find_hits(repo: Path, runs: Sequence[str], ctx: _Context | None = None
              ) -> tuple[list[Hit], list[str]]:  # fmt: skip
    """Every sweep hit of the named runs' attempts (all runs when none is named), sorted by
    (exe, start) and then in the order found, and the notes on lines that could not be read."""
    repo = Path(repo)
    ctx = ctx or _Context(repo)
    hits: list[Hit] = []
    notes: list[str] = []
    for run_dir in _run_dirs(repo, runs):
        for exe, function, attempt_dir in _attempt_dirs(run_dir):
            for source in _sweep_lines(attempt_dir):
                hit = _hit(ctx, exe, function, attempt_dir, source, notes)
                if hit is not None:
                    hits.append(hit)
    order = {id(hit): n for n, hit in enumerate(hits)}
    return sorted(hits, key=lambda h: (h.exe, h.start, order[id(h)])), notes


# ---- propose ----


@dataclass(frozen=True)
class ProposeReport:
    added: tuple[str, ...] = ()
    merged: tuple[str, ...] = ()
    skipped: tuple[str, ...] = ()
    proposals: tuple[Proposal, ...] = ()

    def to_json(self) -> dict[str, Any]:
        return {"added": list(self.added), "merged": list(self.merged),
                "skipped": list(self.skipped),
                "proposals": [p.to_json() for p in self.proposals]}  # fmt: skip

    def format(self) -> str:
        lines = [f"added {pid}" for pid in self.added]
        lines += [f"merged into {pid}" for pid in self.merged]
        lines += [f"skipped {text}" for text in self.skipped]
        return "\n".join(lines or ["no new sweep hit: the queue is unchanged"])


def _next_id(proposals: Iterable[Proposal]) -> str:
    numbers = [int(m.group(1)) for p in proposals if (m := _ID.fullmatch(p.id))]
    return f"F-{max(numbers, default=0) + 1:04d}"


def _hit_text(repo: Path, snapshot: Path) -> str:
    """The C that hit; a FlagsError naming its file when it is not UTF-8."""
    try:
        return snapshot.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise FlagsError(f"{_relative(repo, snapshot)}: not UTF-8 ({exc})") from None


def _candidate(ctx: _Context, pid: str, hit: Hit) -> tuple[str, str, str]:
    """Copy the C that hit to build/flags/<id>/<unit>.c, its functions in address order
    (_ordered): (its path, its LF sha256, ""), or, when it is not UTF-8 or they cannot be put
    in that order, the C as it hit and why."""
    data, why = hit.snapshot.read_bytes(), ""
    try:
        text = _hit_text(ctx.repo, hit.snapshot)
        ordered = _ordered(ctx, hit.exe, text, _relative(ctx.repo, hit.snapshot))
        data = data if ordered == text else ordered.encode("utf-8")
    except FlagsError as exc:
        why = str(exc)
    rel = FLAGS_DIR / pid / f"{hit.unit}.c"
    (ctx.repo / rel).parent.mkdir(parents=True, exist_ok=True)
    write_atomic(ctx.repo / rel, data)
    sha = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()  # lf_sha256, of any bytes
    return rel.as_posix(), sha, why


def _new_proposal(repo: Path, ctx: _Context, pid: str, hit: Hit) -> Proposal:
    """The proposal `pid` of one hit; FAILED with the reason when its C is not UTF-8 or cannot be
    put in address order, so one bad hit never aborts a propose or a rebuild (owner,
    2026-12-30)."""
    candidate, sha, why = _candidate(ctx, pid, hit)
    rule, *alternatives = hit.specs
    made = Proposal(
        id=pid, exe=hit.exe, unit=hit.unit, glob=unit_rule_path(hit.exe, hit.unit), rule=rule,
        base=ctx.base(hit.exe, hit.unit), functions=(hit.function,),
        keeps=ctx.keeps(hit.exe, hit.unit),
        siblings=ctx.siblings(hit.exe, hit.unit, (hit.function,)), alternatives=tuple(alternatives),
        source=hit.source, candidate=candidate, candidate_sha256=sha, evidence=(hit.evidence,),
        status=PROPOSED, regate_exit=NOT_RUN, regate_variant=EMPTY, regate_cflags_sha256="",
        regate_log="", approved_by="", approved_date="", reason="", variant_sha256="",
        reverted=(),
    )  # fmt: skip
    return _failed(made, why) if why else made


def _ordered(ctx: _Context, exe: str, text: str, where: str) -> str:
    """`text` with every function defined at its address position (spike 014 E2, owner ruling
    2026-12-08: F-0021's hit, appended after its sibling, made -oneatx pad the sibling). A name
    it declares two ways where a function moves is a FlagsError naming it and `where`, and so is
    a function that cannot be moved."""
    try:
        return contextpack.in_address_order(text, lambda name: ctx.c_start(exe, name))
    except contextpack.SpliceConflict as exc:
        raise FlagsError(f"{where} declares {exc} differently in two places, so its functions "
                         "cannot be put in address order; merge them by hand") from None
    except contextpack.ContextPackError as exc:
        raise FlagsError(f"{where}: {exc}") from None


_MARKER = contextpack.INCLUDE_ASM_MARKER
# `candidate` with `function` defined as `hitting` (the C that hit for it) defines it, or None
_spliced = contextpack.splice_definition


def _failed(p: Proposal, reason: str) -> Proposal:
    return dataclasses.replace(p, status=FAILED, rule="", alternatives=(), reason=reason)


def _committed(repo: Path, exe: str, unit: str) -> str | None:
    """The committed unit file's text, or None when there is none."""
    path = repo / unit_rule_path(exe, unit)
    return path.read_bytes().decode("utf-8") if path.is_file() else None


def _declares_as_committed(committed: str | None, function: str, text: str) -> bool:
    """Whether `function`'s definition in `text` declares what it uses as the committed unit
    does: it splices into that unit with no ContextPackError. A prototype of a function the unit
    defines is compared with that definition's head (F-0013's E1062). No committed unit,
    nothing to disagree with."""
    if committed is None:
        return True
    try:
        _spliced(committed, function, text)
    except contextpack.ContextPackError:
        return False
    return True


def _taken(repo: Path, hits: Sequence[Hit]) -> list[Hit]:
    """One hit per function, in the order each function first hit (owner ruling 2026-11-24,
    F-0013): its first hit whose C agrees with the committed unit (_declares_as_committed; C
    that is not UTF-8 never does), else its latest."""
    groups: dict[str, list[Hit]] = {}
    for hit in hits:
        groups.setdefault(hit.function, []).append(hit)
    committed = _committed(repo, hits[0].exe, hits[0].unit)

    def agrees(name: str, hit: Hit) -> bool:
        try:
            return _declares_as_committed(committed, name, _hit_text(repo, hit.snapshot))
        except FlagsError:
            return False

    return [next((h for h in group if agrees(name, h)), group[-1])
            for name, group in groups.items()]  # fmt: skip


def _built(repo: Path, ctx: _Context, pid: str, hits: Sequence[Hit]) -> Proposal:
    """The proposal `pid` made from `hits` (in evidence order): the taken hit of the first
    function copied (its whole file), each other function's taken hit merged, every hit kept
    as evidence in its order."""
    first, *later = _taken(repo, hits)
    built = _new_proposal(repo, ctx, pid, first)
    for hit in later:
        built = _merge(repo, ctx, built, hit)
    return dataclasses.replace(built, evidence=tuple(hit.evidence for hit in hits))


def _merge(repo: Path, ctx: _Context, existing: Proposal, hit: Hit) -> Proposal:
    """A later hit of a unit with an open proposal. Its evidence is recorded and any re-gate
    result is void. Another hit of a function the proposal holds changes nothing else while
    the candidate's C of that function agrees with the committed unit
    (_declares_as_committed); otherwise a sweep proposal is built again from all its hits
    (_built: each function's first agreeing hit, else its latest; owner ruling 2026-11-24).
    A new function narrows the rules to those
    every function hit under (its order stays the DEC-03 ranking); none left is FAILED with a
    reason naming the functions. Its definition from the C that hit is spliced into the
    candidate with the file-scope declarations it uses there (contextpack.splice_definition);
    a name the two files declare differently is FAILED with a reason naming both files."""
    merged = dataclasses.replace(
        existing, evidence=(*existing.evidence, hit.evidence), status=PROPOSED,
        regate_exit=NOT_RUN, regate_variant=EMPTY, regate_cflags_sha256="", regate_log="",
        reason="", variant_sha256="", reverted=(), rewrites=(),
    )  # fmt: skip
    if hit.function in existing.functions:
        if not existing.rule:
            return dataclasses.replace(merged, status=FAILED, reason=existing.reason)
        current = (repo / existing.candidate).read_bytes().decode("utf-8")
        committed = _committed(repo, hit.exe, hit.unit)
        if (existing.source not in (SWEEP, SWEEP2)
                or _declares_as_committed(committed, hit.function, current)):
            return merged
        return _built(repo, ctx, existing.id,
                      [_evidence_hit(ctx, merged, path) for path in merged.evidence])
    functions = (*existing.functions, hit.function)
    merged = dataclasses.replace(merged, functions=functions,
                                 keeps=ctx.keeps(hit.exe, hit.unit),
                                 siblings=ctx.siblings(hit.exe, hit.unit, functions))  # fmt: skip
    if not existing.rule:  # it failed before: the reason stays the first one
        return _failed(merged, existing.reason)
    held = (existing.rule, *existing.alternatives)
    common = [rule for rule in held if rule in hit.specs]
    if not common:
        before = ", ".join(held)
        return _failed(merged, f"no rule gives 100% for every function: "
                               f"{', '.join(existing.functions)} under {before}; "
                               f"{hit.function} under {', '.join(hit.specs)}")  # fmt: skip
    path = repo / existing.candidate
    hitting = f"{hit.evidence.removesuffix('.json')}.c"
    try:
        text = _spliced(path.read_bytes().decode("utf-8"), hit.function,
                        _hit_text(repo, hit.snapshot))  # fmt: skip
    except FlagsError as exc:
        return _failed(merged, str(exc))
    except contextpack.SpliceConflict as exc:
        return _failed(merged, f"{hitting} (for {hit.function}) and {existing.candidate} "
                               f"declare {exc} differently; merge them by hand")  # fmt: skip
    except contextpack.ContextPackError as exc:
        return _failed(merged, f"{hitting} (for {hit.function}): {exc}")
    if text is None:
        return _failed(merged, f"{hit.function}'s definition in {hitting} cannot "
                               f"be put into {existing.candidate}")  # fmt: skip
    write_atomic(path, text.encode("utf-8"))
    return dataclasses.replace(merged, rule=common[0], alternatives=tuple(common[1:]),
                               candidate_sha256=lf_sha256(text))  # fmt: skip


def propose(runs: Sequence[str], *, repo: Path, queue: Path | None = None) -> ProposeReport:
    """Add or merge a proposal for every sweep hit of the named runs (D-12, D-13, D-28). A hit
    whose evidence the queue already holds adds nothing, so a re-run is idempotent; a function
    status.csv has matched is skipped (ruling F15)."""
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    proposals = read_queue(queue)
    ctx = _Context(repo)
    hits, notes = find_hits(repo, runs, ctx)
    added: list[str] = []
    merged: list[str] = []
    skipped = list(notes)
    for hit in hits:
        if any(hit.evidence in p.evidence for p in proposals):
            continue
        if ctx.matched(hit.exe, hit.start, hit.function):
            skipped.append(f"{hit.exe} {hit.function}: matched in status.csv ({hit.evidence})")
            continue
        unit = [p for p in proposals if (p.exe, p.unit) == (hit.exe, hit.unit)]
        held = next((p for p in unit if p.status == APPROVED), None)
        if held is not None:
            skipped.append(f"{hit.exe} {hit.function}: {held.id} for {hit.unit} is approved "
                           f"and awaits landing ({hit.evidence})")  # fmt: skip
            continue
        current = next((p for p in unit if p.status in OPEN_STATUSES), None)
        if current is not None and current.source == BATCH:
            # A batch proposal lands under its author alone, with no attempt co-authors and
            # attempts 0, so a driver hit is never merged into it (07-48c review).
            skipped.append(f"{hit.exe} {hit.function}: {current.id} for {hit.unit} is an open "
                           f"batch proposal ({hit.evidence})")  # fmt: skip
            continue
        if current is None:
            proposal = _new_proposal(repo, ctx, _next_id(proposals), hit)
            proposals.append(proposal)
            added.append(proposal.id)
            continue
        proposals[proposals.index(current)] = _merge(repo, ctx, current, hit)
        merged.append(current.id)
    if added or merged:
        write_queue(queue, proposals)
    return ProposeReport(tuple(added), tuple(dict.fromkeys(merged)), tuple(skipped),
                         tuple(proposals))  # fmt: skip


# ---- rebuild: a queued candidate made again from its evidence ----


def _evidence_hit(ctx: _Context, p: Proposal, path: str) -> Hit:
    """The hit one evidence path of `p` records, read again from its attempt directory."""
    found = _EVIDENCE.fullmatch(path)
    if found is None:
        raise FlagsError(f"{p.id}: evidence {path} is not a driver attempt's checks/NNNN.json; "
                         "only a sweep proposal is rebuilt")  # fmt: skip
    _, exe, function, _ = found.groups()
    evidence = ctx.repo / path
    notes: list[str] = []
    hit = _hit(ctx, exe, function, evidence.parent.parent, f"checks/{evidence.stem}.c", notes)
    if hit is None or (hit.exe, hit.unit) != (p.exe, p.unit) or not hit.snapshot.is_file():
        why = "; ".join(notes) or f"no 100% cell for {p.exe}/{p.unit}, or its C is missing"
        raise FlagsError(f"{p.id}: {path} is no hit to rebuild from ({why})")
    return hit


def rebuild(ids: Sequence[str], *, repo: Path, queue: Path | None = None) -> tuple[Proposal, ...]:
    """Make each named open sweep proposal again from its evidence, in order, as `propose` made
    it (`_built`: each function's first hit that agrees with the committed unit, else its
    latest; the first function's file copied, the others merged with the declarations they
    use, todo flags-merge-keeps-declarations). The candidate and its
    sha256 are rewritten and any re-gate is void, so `flags regate` measures the rebuilt C.
    Every evidence path is read before anything is written."""
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    proposals = read_queue(queue)
    by_id = {p.id: p for p in proposals}
    if len(set(ids)) != len(ids) or not ids:
        raise FlagsError(f"name each proposal once: {' '.join(ids) or '(none)'}")
    ctx = _Context(repo)
    plans = []
    for pid in ids:
        p = by_id.get(pid)
        if p is None:
            raise FlagsError(f"{pid} is not in the queue")
        if p.status not in OPEN_STATUSES or p.source not in (SWEEP, SWEEP2) or not p.evidence:
            raise FlagsError(f"{pid} is a {p.status} {p.source} proposal; only an open "
                             f"({', '.join(OPEN_STATUSES)}) sweep proposal is rebuilt")  # fmt: skip
        plans.append((p, [_evidence_hit(ctx, p, path) for path in p.evidence]))
    done = []
    for p, hits in plans:
        new = _built(repo, ctx, p.id, hits)
        proposals[proposals.index(p)] = new
        write_queue(queue, proposals)
        done.append(new)
    return tuple(done)


ADOPTED = "candidate adopted by hand (flags adopt)"


def _checked_rewrites(repo: Path, ctx: _Context, p: Proposal, text: str,
                      names: Sequence[str]) -> tuple[str, ...]:  # fmt: skip
    """Owner ruling 2026-12-08: `names` as `rewrites`, each refused unless it is a matched
    function of the unit (status.csv) that both the committed unit and the candidate `text`
    define, with different text."""
    if len(set(names)) != len(names):
        raise FlagsError(f"{p.id}: name each rewritten function once: {' '.join(names)}")
    if not names:
        return ()
    committed = contextpack.definitions(_committed(repo, p.exe, p.unit) or "",
                                        unitdefs.DEFINITION_ANY)  # fmt: skip
    mine = contextpack.definitions(text, unitdefs.DEFINITION_ANY)
    matched = ctx.keeps(p.exe, p.unit)
    for name in names:
        if name not in matched:
            raise FlagsError(f"{p.id}: {name} is not a matched function of {p.exe}/{p.unit}; "
                             "--rewrites names only matched C the candidate replaces")  # fmt: skip
        if name not in committed:
            raise FlagsError(f"{p.id}: {p.glob} does not define {name}")
        if name not in mine:
            raise FlagsError(f"{p.id}: the candidate {p.candidate} does not define {name}")
        if mine[name].source == committed[name].source:
            raise FlagsError(f"{p.id}: {name} is defined in the candidate as committed; "
                             "--rewrites names only C the candidate changes")  # fmt: skip
    return tuple(names)


def _landing_hits(ctx: _Context, p: Proposal, hits: Sequence[Hit],
                  leave_asm: Sequence[str]) -> list[Hit]:  # fmt: skip
    """Owner approval 2026-12-30 (F-0075): `hits` without those of the functions `leave_asm`
    names, which stay INCLUDE_ASM. Each must be a function of `hits` that status.csv has not
    matched, and one function must remain."""
    if len(set(leave_asm)) != len(leave_asm):
        raise FlagsError(f"{p.id}: name each function to leave once: {' '.join(leave_asm)}")
    starts = {hit.function: hit.start for hit in hits}
    for name in leave_asm:
        if name not in starts:
            raise FlagsError(f"{p.id}: {name} is not a function of its evidence; --leave-asm "
                             "names only those")  # fmt: skip
        if ctx.matched(p.exe, starts[name], name):
            raise FlagsError(f"{p.id}: {name} is matched in status.csv; it cannot be left as "
                             "assembly")  # fmt: skip
    landing = [hit for hit in hits if hit.function not in leave_asm]
    if leave_asm and not landing:
        raise FlagsError(f"{p.id}: --leave-asm {' '.join(leave_asm)} leaves no function to land")
    return landing


def _refuse_unmarked(p: Proposal, text: str, leave_asm: Sequence[str]) -> None:
    """Each function `leave_asm` names must be an INCLUDE_ASM stub of the candidate `text`: its
    marker there in live code, and no definition of it."""
    if not leave_asm:
        return
    marked = unitdefs.MARKER_ANY.findall(check._configure().code_text(text))
    defined = contextpack.definitions(text, unitdefs.DEFINITION_ANY)
    for name in leave_asm:
        if name not in marked or name in defined:
            raise FlagsError(f"{p.id}: the candidate {p.candidate} must hold "
                             f"INCLUDE_ASM({name}); and no definition of it to leave it as "
                             "assembly")  # fmt: skip


def _adopted(repo: Path, ctx: _Context, p: Proposal, hits: Sequence[Hit],
             rewrites: Sequence[str] = (), waived: Sequence[str] = (),
             ruling: str = "", leave_asm: Sequence[str] = ()) -> tuple[Proposal, str]:  # fmt: skip
    """`p` with the hand-edited candidate pinned in address order (_ordered), and that text:
    functions and rules from its evidence (the rules every hit shares, in the first hit's
    order), keeps and siblings read again, re-gate reset, `rewrites` checked
    (_checked_rewrites; none clears it), the old-rule waiver set to `waived` and `ruling`
    (checked by _checked_waiver; none clears it). An owner proposal (owner ruling 2026-12-09)
    keeps its own rule, alternatives and functions: no hit was under its rule, and `hits` is
    empty. The functions `leave_asm` names stay INCLUDE_ASM (_landing_hits, _refuse_unmarked):
    neither the functions nor the rules count their hits, and they are siblings; their evidence
    stays, so propose does not merge it again, and approve credits only C the landed text holds.
    Refused when no rule is shared or the candidate lacks a function's definition."""
    hits = _landing_hits(ctx, p, hits, leave_asm)
    if p.source == OWNER:
        functions, common = p.functions, [r for r in (p.rule, *p.alternatives) if r]
    else:
        functions = tuple(dict.fromkeys(hit.function for hit in hits))
        common = [spec for spec in hits[0].specs if all(spec in hit.specs for hit in hits)]
    if not common:
        raise FlagsError(f"{p.id}: no rule gives 100% for every function of its evidence")
    path = repo / p.candidate
    if not path.is_file():
        raise FlagsError(f"{p.id}: the candidate {p.candidate} is missing")
    text = path.read_bytes().decode("utf-8")
    defined = contextpack.definitions(text)
    missing = [name for name in functions if name not in defined]
    if missing:
        raise FlagsError(f"{p.id}: the candidate {p.candidate} does not define "
                         f"{', '.join(missing)}")  # fmt: skip
    _refuse_unmarked(p, text, leave_asm)
    text = _ordered(ctx, p.exe, text, f"{p.id}: the candidate {p.candidate}")
    return dataclasses.replace(
        p, rule=common[0], alternatives=tuple(common[1:]), functions=functions,
        base=ctx.base(p.exe, p.unit), keeps=ctx.keeps(p.exe, p.unit),
        siblings=ctx.siblings(p.exe, p.unit, functions), candidate_sha256=lf_sha256(text),
        status=PROPOSED, regate_exit=NOT_RUN, regate_variant=EMPTY, regate_cflags_sha256="",
        regate_log="", reason=ADOPTED, variant_sha256="", reverted=(),
        rewrites=_checked_rewrites(repo, ctx, p, text, rewrites),
        old_rule_waived=tuple(waived), old_rule_ruling=ruling,
    ), text  # fmt: skip


def _checked_waiver(rewrites: Sequence[str], waived: Sequence[str], ruling: str) -> str:
    """Owner ruling 2026-12-09 (F-0124), a named one-off: each waived name must be one of
    `rewrites`, a waiver needs the ruling's text and the text a waiver. The ruling, stripped."""
    ruling = ruling.strip()
    stray = [name for name in waived if name not in rewrites]
    if stray:
        raise FlagsError(f"--waive-old-rule names only functions of --rewrites: {' '.join(stray)}")
    if len(set(waived)) != len(waived):
        raise FlagsError(f"name each waived function once: {' '.join(waived)}")
    if waived and not ruling:
        raise FlagsError("--waive-old-rule needs --ruling TEXT, the owner ruling that allows it")
    if ruling and not waived:
        raise FlagsError("--ruling goes with --waive-old-rule")
    return ruling


def adopt(ids: Sequence[str], *, repo: Path, queue: Path | None = None,
          rewrites: Sequence[str] = (), waive_old_rule: Sequence[str] = (),
          ruling: str = "", leave_asm: Sequence[str] = ()) -> tuple[Proposal, ...]:  # fmt: skip
    """Pin each named open sweep (or owner) proposal's candidate as it is now, after a hand
    merge (the "merge them by hand" failures; owner ruling 2026-12-04), in order. Every proposal is
    checked before anything is written; `flags regate` then measures that C. `rewrites` (owner
    ruling 2026-12-08, one proposal only) records the matched functions whose committed C the
    candidate deliberately replaces; without it the proposal records none. `waive_old_rule`
    and `ruling` (owner ruling 2026-12-09) name those of them whose old-rule proof the owner
    waived as a named one-off, and the ruling that allows it. `leave_asm` (owner approval
    2026-12-30, one proposal only) names the functions of its evidence that stay INCLUDE_ASM
    while the others land."""
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    proposals = read_queue(queue)
    by_id = {p.id: p for p in proposals}
    if len(set(ids)) != len(ids) or not ids:
        raise FlagsError(f"name each proposal once: {' '.join(ids) or '(none)'}")
    ruling = _checked_waiver(rewrites, waive_old_rule, ruling)
    if rewrites and len(ids) != 1:
        raise FlagsError("--rewrites names the functions of one proposal; adopt one proposal")
    if leave_asm and len(ids) != 1:
        raise FlagsError("--leave-asm names the functions of one proposal; adopt one proposal")
    ctx = _Context(repo)
    adopted = []
    for pid in ids:
        p = by_id.get(pid)
        if p is None:
            raise FlagsError(f"{pid} is not in the queue")
        if (p.status not in OPEN_STATUSES or p.source not in (SWEEP, SWEEP2, OWNER)
                or not p.evidence):  # fmt: skip
            raise FlagsError(f"{pid} is a {p.status} {p.source} proposal; only an open "
                             f"({', '.join(OPEN_STATUSES)}) sweep or owner proposal is "
                             "adopted")  # fmt: skip
        hits = [] if p.source == OWNER else [_evidence_hit(ctx, p, path) for path in p.evidence]
        adopted.append((p, _adopted(repo, ctx, p, hits, rewrites, waive_old_rule, ruling,
                                    leave_asm)))  # fmt: skip
    for p, (new, text) in adopted:
        path = repo / new.candidate
        if path.read_bytes().decode("utf-8") != text:
            write_atomic(path, text.encode("utf-8"))
        proposals[proposals.index(p)] = new
    write_queue(queue, proposals)
    return tuple(new for _, (new, _) in adopted)


def reject(ids: Sequence[str], by: str, reason: str, *, repo: Path, today: str | None = None,
           queue: Path | None = None) -> tuple[Proposal, ...]:  # fmt: skip
    """The owner closes each named open proposal (owner ruling 2026-12-04): status rejected, the
    reason naming who, when and why. Every proposal is checked before anything is written."""
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    why = reason.strip()
    if not why:
        raise FlagsError("give a reason for the rejection")
    proposals = read_queue(queue)
    by_id = {p.id: p for p in proposals}
    if len(set(ids)) != len(ids) or not ids:
        raise FlagsError(f"name each proposal once: {' '.join(ids) or '(none)'}")
    for pid in ids:
        p = by_id.get(pid)
        if p is None:
            raise FlagsError(f"{pid} is not in the queue")
        if p.status not in OPEN_STATUSES:
            raise FlagsError(f"{pid} is {p.status}; only an open ({', '.join(OPEN_STATUSES)}) "
                             "proposal is rejected")  # fmt: skip
    stamp = f"rejected by {by} on {today or date.today().isoformat()}: {why}"
    rejected = []
    for pid in ids:
        new = dataclasses.replace(by_id[pid], status=REJECTED, reason=stamp)
        proposals[proposals.index(by_id[pid])] = new
        rejected.append(new)
    write_queue(queue, proposals)
    return tuple(rejected)


# ---- propose from a batch: `flags propose --from-batch` (07-48c) ----

_ADDRESS = re.compile(r"0x[0-9A-F]{8}")  # batch.cell_record's address form
_NOT_HELD = (REJECTED, SUPERSEDED)  # a queue entry that no longer holds its (exe, unit, rule)


@dataclass(frozen=True)
class _BatchRow:
    """One exact batch record of the cell: its functions.csv row and the C it judged."""

    exe: str
    unit: str
    start: int
    name: str
    rule: str  # the unit's committed spec plus the cell's flags
    source: str  # the record's repo-relative path under build/
    text: str  # the C the record judged, CRLF read as LF


def _batch_results(repo: Path, results: Path) -> tuple[str, list[dict[str, Any]]]:
    """The results file's repo-relative POSIX path (it must lie under build/) and its records."""
    path = Path(results)
    path = (path if path.is_absolute() else Path.cwd() / path).resolve()
    root = repo.resolve()
    rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else None
    if rel is None or not _build_path(rel):
        raise FlagsError(f"{results}: a batch results file must lie under build/ in {repo}")
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        raise FlagsError(f"{rel}: cannot read the batch results ({exc})") from None
    records = []
    for number, raw in enumerate(lines, start=1):
        if not raw.strip():
            continue
        try:
            record = json.loads(raw)
        except ValueError as exc:
            raise FlagsError(f"{rel} line {number}: {exc}") from None
        if not isinstance(record, dict):
            raise FlagsError(f"{rel} line {number}: a batch record is a JSON object")
        records.append(record)
    return rel, records


def _record_row(ctx: _Context, record: Mapping[str, Any], where: str) -> FunctionRow:
    """The functions.csv row a record names by exe and address; FlagsError when there is none."""
    exe, address = record.get("exe"), record.get("address")
    if exe not in EXES or not isinstance(address, str) or not _ADDRESS.fullmatch(address):
        raise FlagsError(f"{where}: expected an exe of {', '.join(EXES)} and a 0x%08X address, "
                         f"got {exe!r} {address!r}")  # fmt: skip
    start = int(address, _HEX)
    row = next((r for r in ctx.rows(exe) if r.start == start), None)
    if row is None:
        raise FlagsError(f"{where}: {exe} {address} is no functions.csv row")
    return row


def _cell_rule_text(ctx: _Context, exe: str, unit: str, cell: str) -> tuple[str, str]:
    """(the proposed rule as `spec flags`, the cell's flags as a record writes them): the unit's
    committed rule with the cell's flags (batch.cell_rule)."""
    committed = select_rule(ctx.rules, unit_rule_path(exe, unit))
    try:
        rule = batch.cell_rule(committed, cell)
    except (batch.BatchError, CflagsError) as exc:
        raise FlagsError(f"--cell {cell!r}: {exc}") from None
    return " ".join([rule.spec, *rule.flags]), " ".join(rule.flags)


def _source_text(repo: Path, record: Mapping[str, Any], where: str) -> tuple[str, str]:
    """(source, its text) of a record: under build/, and unchanged since the batch judged it."""
    source, sha = record.get("source"), record.get("source_sha256")
    if not isinstance(source, str) or not isinstance(sha, str):
        raise FlagsError(f"{where}: the record names no source C file; re-run reverseapoc batch "
                         "(07-48c records name their source and its sha256)")  # fmt: skip
    if not _build_path(source):
        raise FlagsError(f"{where}: source {source!r} is not a path under build/")
    try:
        text = (repo / source).read_bytes().decode("ascii")
    except (OSError, UnicodeDecodeError) as exc:
        raise FlagsError(f"{where}: cannot read source {source} ({exc})") from None
    if lf_sha256(text) != sha:
        raise FlagsError(f"{where}: {source} changed since the batch judged it; re-run "
                         "reverseapoc batch")  # fmt: skip
    return source, text.replace("\r\n", "\n")


def _batch_row(ctx: _Context, record: Mapping[str, Any], cell: str,
               where: str) -> _BatchRow | str:  # fmt: skip
    """The record as a _BatchRow, or why it is skipped (it is not exact). A record judged under
    other flags than the proposed rule, or with a missing, stray or changed source, is a
    FlagsError."""
    row = _record_row(ctx, record, where)
    exe, address = record["exe"], record["address"]
    rule, cell_flags = _cell_rule_text(ctx, exe, row.unit, cell)
    if record.get("flags") != cell_flags:
        raise FlagsError(f"{where}: {exe} {address} was judged under {record.get('flags')!r}, "
                         f"not the proposed rule's flags {cell_flags!r}")  # fmt: skip
    if record.get("exact") is not True:
        return f"{exe} {address}: not exact under {cell!r}"
    source, text = _source_text(ctx.repo, record, where)
    return _BatchRow(exe, row.unit, row.start, row.name, rule, source, text)


def _batch_groups(ctx: _Context, records: Sequence[Mapping[str, Any]], cell: str, rel: str,
                  skipped: list[str]) -> dict[tuple[str, str], list[_BatchRow]]:  # fmt: skip
    """The cell's exact records grouped by (exe, unit), each group in start order; the skip
    reasons of the others go to `skipped`. A cell with no record is a FlagsError."""
    mine = [(n, r) for n, r in enumerate(records, start=1) if r.get("cell") == cell]
    if not mine:
        raise FlagsError(f"{rel}: no record of the cell {cell!r}")
    groups: dict[tuple[str, str], dict[int, _BatchRow]] = {}
    for number, record in mine:
        found = _batch_row(ctx, record, cell, f"{rel} record {number}")
        if isinstance(found, str):
            skipped.append(found)
            continue
        groups.setdefault((found.exe, found.unit), {}).setdefault(found.start, found)
    return {key: [rows[s] for s in sorted(rows)] for key, rows in sorted(groups.items())}


def _group_skip(ctx: _Context, proposals: Sequence[Proposal],
                rows: Sequence[_BatchRow]) -> str | None:  # fmt: skip
    """Why a unit's rows add no proposal, or None: the cell is the committed rule, a function is
    matched, the queue already holds (exe, unit, rule), or the unit has a proposal in review."""
    exe, unit, rule = rows[0].exe, rows[0].unit, rows[0].rule
    where = f"{exe}/{unit} {', '.join(r.name for r in rows)}"
    if rule == ctx.base(exe, unit):
        return f"{where}: {rule} is the unit's committed rule"
    matched = [r.name for r in rows if ctx.matched(exe, r.start, r.name)]
    if matched:
        return f"{where}: {', '.join(matched)} matched in status.csv"
    unit_ps = [p for p in proposals if (p.exe, p.unit) == (exe, unit)]
    same = next((p for p in unit_ps if p.rule == rule and p.status not in _NOT_HELD), None)
    if same is not None:
        return f"{where}: duplicate of {same.id} ({exe}/{unit} under {rule}, {same.status})"
    held = next((p for p in unit_ps if p.status in (*OPEN_STATUSES, APPROVED)), None)
    if held is not None:
        state = "approved and awaits landing" if held.status == APPROVED else (
            f"open ({held.status})")  # fmt: skip
        return f"{where}: {held.id} for {unit} is {state}"
    return None


def _rejected_skip(proposals: Sequence[Proposal], rows: Sequence[_BatchRow],
                   evidence: Sequence[str], text: str) -> str | None:  # fmt: skip
    """Why the candidate `text` adds no proposal, or None: the owner rejected this same candidate
    on this same evidence (a results file; 07-48c review: only new evidence brings it back to
    the owner). The path alone is no evidence: search writes one fixed path per row."""
    exe, unit, rule = rows[0].exe, rows[0].unit, rows[0].rule
    sha = lf_sha256(text)
    rejected = next((p for p in proposals if (p.exe, p.unit, p.rule) == (exe, unit, rule)
                     and p.status == REJECTED and set(evidence) <= set(p.evidence)
                     and p.candidate_sha256 == sha), None)  # fmt: skip
    if rejected is None:
        return None
    where = f"{exe}/{unit} {', '.join(r.name for r in rows)}"
    return (f"{where}: {rejected.id} ({exe}/{unit} under {rule}) was rejected on "
            f"{', '.join(evidence)}")  # fmt: skip


def _unit_text(ctx: _Context, exe: str, unit: str) -> str:
    """The committed src/<exe>/<unit>.c, or its INCLUDE_ASM scaffold when there is none."""
    path = ctx.repo / unit_rule_path(exe, unit)
    if path.is_file():
        return path.read_bytes().decode("utf-8")
    units_csv = ctx.config / exe / "units.csv"
    try:
        unit_row = next((u for u in read_units_csv(units_csv) if u.unit == unit), None)
    except (OSError, ValueError) as exc:  # FunctionsError is a ValueError
        raise FlagsError(f"{exe}/{unit}: cannot read {units_csv.name} ({exc})") from None
    if unit_row is None:
        raise FlagsError(f"{exe}: no unit {unit} in {units_csv.name}")
    try:
        return scaffold_unit(_exe_name(exe), unit_row, ctx.rows(exe))
    except UnitsError as exc:
        raise FlagsError(f"{exe}/{unit}: cannot scaffold the unit ({exc})") from None


def _batch_candidate(ctx: _Context, rows: Sequence[_BatchRow]) -> tuple[str | None, str]:
    """(the unit's text with each row's C, verbatim, at its INCLUDE_ASM marker, "") or (None,
    why not): a row with no marker (the unit defines it already) or a row's file that defines
    another of the unit's placeholders, so only the row's own function is proposed."""
    exe, unit = rows[0].exe, rows[0].unit
    names = {r.name for r in ctx.rows(exe) if r.unit == unit and r.kind in (KIND_GAME, KIND_THUNK)}
    text = _unit_text(ctx, exe, unit)
    where = f"{exe}/{unit}"
    for row in rows:
        defined = set(contextpack.definitions(row.text))
        if row.name not in defined:  # a renamed row's marker keeps its name (07-48c review)
            return None, f"{where} {row.name}: {row.source} does not define {row.name}"
        others = sorted(defined & (names - {row.name}))
        if others:
            return None, f"{where} {row.name}: {row.source} also defines {', '.join(others)}"
        marker = re.search(_MARKER.format(name=re.escape(row.name)), text)
        if marker is None:
            return None, (f"{where} {row.name}: no INCLUDE_ASM({row.name}) marker in "
                          f"{unit_rule_path(exe, unit)} (the unit defines it already)")  # fmt: skip
        text = text[: marker.start()] + row.text + text[marker.end() :]
    return text, ""


def _batch_proposal(ctx: _Context, pid: str, rows: Sequence[_BatchRow], evidence: Sequence[str],
                    author: str, text: str, source: str = BATCH) -> Proposal:  # fmt: skip
    exe, unit = rows[0].exe, rows[0].unit
    functions = tuple(r.name for r in rows)
    return Proposal(
        id=pid, exe=exe, unit=unit, glob=unit_rule_path(exe, unit), rule=rows[0].rule,
        base=ctx.base(exe, unit), functions=functions, keeps=ctx.keeps(exe, unit),
        siblings=ctx.siblings(exe, unit, functions), alternatives=(), source=source,
        candidate=(FLAGS_DIR / pid / f"{unit}.c").as_posix(), candidate_sha256=lf_sha256(text),
        evidence=tuple(evidence), status=PROPOSED, regate_exit=NOT_RUN, regate_variant=EMPTY,
        regate_cflags_sha256="", regate_log="", approved_by="", approved_date="", reason="",
        variant_sha256="", reverted=(), author=author,
    )  # fmt: skip


def propose_batch(results: Path, cell: str, author: str, *, repo: Path,
                  queue: Path | None = None) -> ProposeReport:  # fmt: skip
    """Turn the exact records of one cell of a `reverseapoc batch` results file into proposals
    (D-12, D-32): one per (exe, unit), source batch, its `author` (one of AUTHORS), evidence the
    results file, rule the unit's committed spec plus the cell's flags. The candidate is the
    whole unit with each row's C at its marker, written to build/flags/<id>/<unit>.c. Every
    refusal comes before any write; a re-run adds nothing (the duplicate is skipped). The
    proposals still need `flags regate` and the owner's `flags approve`."""
    if author not in AUTHORS:
        raise FlagsError(f"--author {author!r}: one of {' | '.join(AUTHORS)}")
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    rel, records = _batch_results(repo, results)
    proposals = read_queue(queue)
    ctx = _Context(repo)
    skipped: list[str] = []
    planned: list[tuple[Proposal, str]] = []
    for rows in _batch_groups(ctx, records, cell, rel, skipped).values():
        why = _group_skip(ctx, proposals, rows)
        text, why = (None, why) if why else _batch_candidate(ctx, rows)
        why = why or _rejected_skip(proposals, rows, (rel,), text)
        if why:
            skipped.append(why)
            continue
        proposal = _batch_proposal(ctx, _next_id(proposals), rows, (rel,), author, text)
        proposals.append(proposal)
        planned.append((proposal, text))
    if planned:
        _write_planned(repo, queue, proposals, planned)
    return ProposeReport(tuple(p.id for p, _ in planned), (), tuple(skipped), tuple(proposals))


def _write_planned(repo: Path, queue: Path, proposals: Sequence[Proposal],
                   planned: Sequence[tuple[Proposal, str]]) -> None:  # fmt: skip
    """Each planned proposal's candidate written, then the queue; the whole queue is validated
    before any candidate is written."""
    format_queue(proposals)
    for proposal, text in planned:
        path = repo / proposal.candidate
        path.parent.mkdir(parents=True, exist_ok=True)
        write_atomic(path, text.encode("utf-8"))
    write_queue(queue, proposals)


def propose_candidate(exe: str, unit: str, functions: Sequence[tuple[int, str]], rule: str,
                      text: str, evidence: Sequence[str], author: str, *, repo: Path,
                      queue: Path | None = None, source: str = BATCH) -> ProposeReport:  # fmt: skip
    """One proposal for a whole-unit candidate made outside a `reverseapoc batch` results file:
    by default a batch proposal (07-48c), twins' transfer whose source matched under another
    rule (diagnosis 2026-11-28), its `author` one of AUTHORS; with `source` owner a rule the
    owner found by hand (propose_owner), no author. `functions` are the (start, name) rows it
    defines, `evidence` paths under build/ that say where the C came from. It is skipped
    exactly as propose_batch skips a unit (_group_skip, _rejected_skip), so a re-run adds
    nothing; the proposal still needs `flags regate` and the owner's `flags approve`, which
    lands a batch one as `Matched-By: <author>`."""
    if source not in (BATCH, OWNER):
        raise FlagsError(f"source {source!r}: {BATCH} or {OWNER}")
    if source == BATCH and author not in AUTHORS:
        raise FlagsError(f"author {author!r}: one of {' | '.join(AUTHORS)}")
    if source == OWNER and author:
        raise FlagsError(f"author {author!r}: an owner proposal names none; approve credits its "
                         "evidence attempts")  # fmt: skip
    if not evidence or not all(_build_path(path) for path in evidence):
        raise FlagsError(f"evidence {list(evidence)!r}: one or more paths under build/")
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    proposals = read_queue(queue)
    ctx = _Context(repo)
    rows = [_BatchRow(exe, unit, start, name, rule, evidence[0], text) for start, name in functions]
    why = _group_skip(ctx, proposals, rows) or _rejected_skip(proposals, rows, evidence, text)
    if why:
        return ProposeReport(skipped=(why,), proposals=tuple(proposals))
    proposal = _batch_proposal(ctx, _next_id(proposals), rows, evidence, author, text, source)
    proposals = [*proposals, proposal]
    _write_planned(repo, queue, proposals, [(proposal, text)])
    return ProposeReport(added=(proposal.id,), proposals=tuple(proposals))


def propose_owner(exe: str, unit: str, names: Sequence[str], rule: str, candidate: Path,
                  evidence: Sequence[str], *, repo: Path, queue: Path | None = None,
                  env: Mapping[str, str] | None = None) -> ProposeReport:  # fmt: skip
    """Owner ruling 2026-12-09 (F-0007): the owner files a rule found by hand (a spike's
    rematch) that no hit in the evidence was under, as an owner proposal (`flags propose
    --owner`): the whole-unit `candidate` file, copied to build/flags/<id>/; `names` the unit's
    functions it proposes, as functions.csv (and symbols.csv) name them, each defined there;
    `evidence` the driver attempts' checks/NNNN.json whose C it holds, so approve credits their
    models as it credits a sweep landing. Refused in a matching session (REVERSEAPOC_CLAIM, as
    approve is); skipped as propose_candidate skips. It still needs `flags regate` and the
    owner's `flags approve`."""
    _refuse_claim(os.environ if env is None else env, "files an owner proposal")
    repo = Path(repo)
    if not names:
        raise FlagsError("name the functions the rule is proposed for (--function NAME)")
    if not evidence:
        raise FlagsError("give the evidence: the driver attempts' checks/NNNN.json whose C the "
                         "candidate holds")  # fmt: skip
    for path in evidence:
        if _EVIDENCE.fullmatch(path) is None:
            raise FlagsError(f"evidence {path} is not a driver attempt's checks/NNNN.json; "
                             "approve credits the models of those attempts")  # fmt: skip
        if not (repo / path).is_file():
            raise FlagsError(f"evidence {path} is missing")
    try:
        text = Path(candidate).read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise FlagsError(f"cannot read the candidate {candidate} ({exc})") from None
    starts = {row.name: row.start for row in _Context(repo).rows(exe) if row.unit == unit}
    defined = contextpack.definitions(text)
    for name in names:
        if name not in starts:
            raise FlagsError(f"{name} is not a function of {exe}/{unit} in functions.csv")
        if name not in defined:
            raise FlagsError(f"the candidate {candidate} does not define {name}")
    return propose_candidate(exe, unit, [(starts[name], name) for name in names], rule, text,
                             evidence, "", repo=repo, queue=queue, source=OWNER)  # fmt: skip


# ---- regate: the whole-unit re-proof on a copy (D-12, D-28) ----

REGATE_LOG = "regate.json"
TEMP_CFLAGS = "cflags.txt"
SRC_COPY = "src"
BUILD_COPY = "build"
EXIT_OK, EXIT_MISMATCH, EXIT_TOOL = 0, 1, 2  # check's exit codes
_REASON_CAP = 600  # characters of problems kept in a proposal's reason
_NOT_PRINTABLE = re.compile(r"[^\x20-\x7e]")


def _ascii(text: str) -> str:
    return _NOT_PRINTABLE.sub("?", text)


def cflags_sha256(path: Path) -> str:
    """lf_sha256 of a cflags file: what regate_cflags_sha256 records and approve compares."""
    try:
        return lf_sha256(Path(path).read_bytes().decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise FlagsError(f"{path}: not UTF-8 ({exc})") from None


def _versions(config: Path) -> tuple[str, ...]:
    watcom = config / "watcom.toml"
    return tuple(load_watcom_manifest(watcom if watcom.is_file() else DEFAULT_WATCOM_MANIFEST))


def temp_cflags(dest: Path, committed: Path, proposal: Proposal, *,
                versions: Sequence[str] | None = None) -> str:  # fmt: skip
    """Write `dest`: the committed cflags text plus one rule line for the proposal's exact unit
    path, validated with parse_cflags. Refused when `dest` resolves to the committed file or to
    config/cflags.txt (T-07-49, the T-05-38 guard): a re-gate never edits them."""
    dest, committed = Path(dest), Path(committed)
    if dest.resolve() in {committed.resolve(), DEFAULT_CFLAGS.resolve()}:
        raise FlagsError(f"{dest} is the committed cflags file; a re-gate writes only "
                         f"{FLAGS_DIR.as_posix()}/<id>/{TEMP_CFLAGS}")  # fmt: skip
    text = committed.read_bytes().decode("utf-8").replace("\r\n", "\n")
    if text and not text.endswith("\n"):
        text += "\n"
    text += f"{proposal.glob}  {proposal.rule}  # {proposal.id} (proposed)\n"
    try:
        rules = parse_cflags(text, versions=versions or _versions(committed.parent),
                             where=str(dest))  # fmt: skip
        rule = select_rule(rules, proposal.glob)
    except CflagsError as exc:
        raise FlagsError(str(exc)) from None
    if " ".join([rule.spec, *rule.flags]) != proposal.rule:
        raise FlagsError(f"{proposal.id}: {proposal.rule!r} is not the rule {proposal.glob} "
                         f"takes in {dest}")  # fmt: skip
    dest.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(dest, text.encode("utf-8"))
    return text


def _reduced(text: str, neighbour: str) -> str:
    """`text` with the neighbour's definition slice (contextpack.definitions) turned back into
    its INCLUDE_ASM marker (D-28's reduced variant)."""
    found = contextpack.definitions(text).get(neighbour)
    if found is None:
        raise FlagsError(f"{neighbour} has no definition to turn back into INCLUDE_ASM")
    return text.replace(found.source, f"INCLUDE_ASM({neighbour});", 1)


@dataclass(frozen=True)
class Variant:
    """One check of the unit with one candidate text."""

    name: str  # AS_WRITTEN or REDUCED
    exit: int
    problems: tuple[str, ...]
    check: Mapping[str, Any] | None = None  # check's JSON; None when it raised
    rule: str = ""  # the rule the check ran under (the proposal's, or an alternative tried)

    def to_json(self) -> dict[str, Any]:
        return {"variant": self.name, "rule": self.rule, "exit": self.exit,
                "problems": list(self.problems), "check": self.check}  # fmt: skip


@dataclass(frozen=True)
class RegateReport:
    proposals: tuple[Proposal, ...]  # each re-gated proposal as the queue now holds it
    variants: tuple[tuple[Variant, ...], ...]  # the checks run for each, in order

    @property
    def exit_code(self) -> int:
        return EXIT_OK if all(p.regate_exit == EXIT_OK for p in self.proposals) else EXIT_MISMATCH

    def to_json(self) -> dict[str, Any]:
        return {"ok": self.exit_code == EXIT_OK,
                "proposals": [{**p.to_json(), "variants": [v.to_json() for v in runs]}
                              for p, runs in zip(self.proposals, self.variants, strict=True)]}

    def format(self) -> str:
        lines = []
        for p, runs in zip(self.proposals, self.variants, strict=True):
            lines.append(f"{p.id}  {p.exe}/{p.unit} under {p.rule}: {p.status} (exit "
                         f"{p.regate_exit}, {p.regate_variant}); log {p.regate_log}")  # fmt: skip
            for run in runs:
                lines.append(f"  {run.name} under {run.rule}: exit {run.exit}")
                lines += [f"    {problem}" for problem in run.problems]
        lines.append("a re-gate is evidence for the owner's approval; it never edits "
                     "config/cflags.txt or src/")  # fmt: skip
        return "\n".join(lines)


@dataclass(frozen=True)
class _Regate:
    """The roots and tools of one regate call."""

    repo: Path
    orig_dir: Path
    build_dir: Path | None
    watcom_dir: Path | None
    check_fn: Callable[..., check.CheckResult]
    cross_check_fn: Callable[..., list[str]]

    @property
    def config(self) -> Path:
        return self.repo / "config"

    @property
    def manifest(self) -> Path:
        return self.config / "targets.toml"

    def work(self, p: Proposal) -> Path:
        return self.repo / FLAGS_DIR / p.id


def _function_problem(fn: check.FunctionCheck) -> str:
    reloc = "reloc ok" if fn.reloc.ok else "reloc FAILED"
    same = "bytes ok" if fn.bytes_ok else f"{fn.differing} bytes differ"
    return f"{fn.name} at 0x{fn.va:08X}: objdiff {fn.objdiff_percent:g}%, {reloc}, {same}"


def _src_copy(env: _Regate, p: Proposal, text: str) -> Path:
    """build/flags/<id>/src: a fresh copy of src/ with the candidate text as the unit file."""
    copy = env.work(p) / SRC_COPY
    if not copy.resolve().is_relative_to((env.repo / FLAGS_DIR).resolve()):
        raise FlagsError(f"{copy} is not under {env.repo / FLAGS_DIR}")
    if copy.exists():
        shutil.rmtree(copy)
    src = env.repo / "src"
    if src.is_dir():
        shutil.copytree(src, copy)
    unit_file = copy / p.exe / f"{p.unit}.c"
    unit_file.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(unit_file, text.encode("utf-8"))
    return copy


def _cross(env: _Regate, p: Proposal, result: check.CheckResult) -> list[str]:
    """gate's D-24 cross-check of the copy's land, as gate_units runs it for one unit."""
    known = load_manifest(env.manifest)
    name = check.select_exe(known, p.exe, env.manifest).name
    tables = gate._tables(env.config, known)
    defined = {name: {fn.va: p.unit for fn in result.functions}}
    return list(env.cross_check_fn(result.splices, gate._matched(tables), defined,
                                   owners=gate._owners(env.config, known)))  # fmt: skip


def _run_check(env: _Regate, p: Proposal, text: str, cflags: Path) -> check.CheckResult:
    """check_unit of the unit with `text` on a copy of src/ under `cflags`."""
    work = env.work(p)
    watcom = env.config / "watcom.toml"
    return env.check_fn(
        p.exe, p.unit, orig_dir=env.orig_dir, manifest=env.manifest, config_root=env.config,
        src_root=_src_copy(env, p, text), build_dir=env.build_dir or work / BUILD_COPY,
        watcom_dir=env.watcom_dir, cflags=cflags,
        watcom_manifest=watcom if watcom.is_file() else None, log=work / "cc.log",
    )  # fmt: skip


def _variant(env: _Regate, p: Proposal, name: str, text: str, cflags: Path
             ) -> tuple[Variant, check.CheckResult | None]:  # fmt: skip
    """check_unit of the unit with `text` on a copy of src/ under the temporary cflags, then the
    cross-check. A tool error (the compile, the land, the manifest) is exit 2."""
    try:
        result = _run_check(env, p, text, cflags)
        problems = [_function_problem(fn) for fn in result.functions if not fn.ok]
        problems += [item.format() for item in result.problems]
        problems += [f"{s.exe}: the landed EXE is not SHA-1 identical"
                     for s in result.splices if not s.ok]  # fmt: skip
        problems += _cross(env, p, result)
    except (ValueError, OSError, RuntimeError) as exc:
        return Variant(name, EXIT_TOOL, (_ascii(f"{type(exc).__name__}: {exc}"),)), None
    failed = result.exit_code != EXIT_OK or bool(problems)
    return Variant(name, EXIT_MISMATCH if failed else EXIT_OK, tuple(problems),
                   result.to_json()), result  # fmt: skip


def _committed_with_rewrites(repo: Path, p: Proposal, text: str) -> str:
    """The committed unit file with only the definitions `p` rewrites taken from `text` (the
    candidate), each with the declarations it uses there (contextpack.splice_definition). A
    name the two files declare differently, or one the committed unit cannot take, is a
    FlagsError naming it."""
    committed = repo / p.glob
    if not committed.is_file():
        raise FlagsError(f"{p.glob} is missing: the old rule is proven on the committed unit")
    unit = committed.read_bytes().decode("utf-8")
    for name in p.rewrites:
        try:
            new = _spliced(unit, name, text, unitdefs.DEFINITION_ANY)
        except contextpack.SpliceConflict as exc:
            raise FlagsError(f"cannot put the rewritten C of {name} into {p.glob}: the two "
                             f"declare {exc} differently") from None  # fmt: skip
        if new is None:
            raise FlagsError(f"cannot put the rewritten C of {name} into {p.glob}: one of "
                             "them does not define it")  # fmt: skip
        unit = new
    return unit


def _old_rule_variant(env: _Regate, p: Proposal, text: str) -> Variant:
    """Owner ruling 2026-12-08, condition 1: each function `p` rewrites must be exact with its
    new C under the unit's old rule as well, so the C stays right whichever rule builds it. The
    committed unit with only the rewritten definitions put in (_committed_with_rewrites) is
    checked under the committed cflags.txt (read, never written): each rewritten function must
    be exact and both EXEs SHA-1 identical. Not the whole candidate: its hit needs the new rule,
    and beside the hit's C the compiler may cross-jump a sibling's epilogue into the hit
    (F-0119, 2026-12-08). A splice failure is exit 1, a tool error exit 2."""
    try:
        unit = _committed_with_rewrites(env.repo, p, text)
    except FlagsError as exc:
        return Variant(OLD_RULE, EXIT_MISMATCH, (_ascii(f"{exc} ({RULING_2026_12_08})"),))
    try:
        result = _run_check(env, p, unit, env.config / "cflags.txt")
    except (ValueError, OSError, RuntimeError) as exc:
        return Variant(OLD_RULE, EXIT_TOOL, (_ascii(f"{type(exc).__name__}: {exc}"),))
    by_name = {fn.name: fn for fn in result.functions}
    problems = []
    for name in p.rewrites:
        fn = by_name.get(name)
        why = "it is not in the unit's check" if fn is None else _function_problem(fn)
        if fn is None or not fn.ok:
            problems.append(f"{name} is not exact under the unit's old rule {p.base} with its "
                            f"rewritten C ({RULING_2026_12_08}): {why}")  # fmt: skip
    problems += [f"{s.exe}: the committed unit with the rewritten C is not SHA-1 identical under "
                 f"the old rule {p.base}" for s in result.splices if not s.ok]  # fmt: skip
    return Variant(OLD_RULE, EXIT_MISMATCH if problems else EXIT_OK, tuple(problems),
                   result.to_json())  # fmt: skip


def _neighbours(p: Proposal, result: check.CheckResult) -> list[str]:
    """The co-defined functions that alone kept the check from passing (D-28): every function
    of the proposal and every kept one defined and passing, and only others failing."""
    wanted = {*p.functions, *p.keeps}
    by_name = {fn.name: fn for fn in result.functions}
    if result.problems or not all(n in by_name and by_name[n].ok for n in wanted):
        return []
    return [fn.name for fn in result.functions if not fn.ok]


def _reduce_all(text: str, neighbours: Sequence[str]) -> str | None:
    try:
        for name in neighbours:
            text = _reduced(text, name)
    except FlagsError:
        return None
    return text


def _with_matched(repo: Path, p: Proposal, text: str) -> tuple[str, tuple[str, ...]]:
    """Owner ruling R2 (2026-11-21): `text` with the committed definition of each function the
    committed unit defines (by any name: gate commits only matched C) in place of its own
    (contextpack.splice_definition), and the names spliced. A definition the candidate
    already holds byte for byte is left, and so is each function the proposal rewrites (owner
    ruling 2026-12-08: its new C is the point). A name the two files declare differently, or a
    function the candidate neither defines nor marks INCLUDE_ASM, is a FlagsError naming it."""
    committed = repo / p.glob
    if not committed.is_file():
        return text, ()
    source = committed.read_bytes().decode("utf-8")
    spliced = []
    for name, old in contextpack.definitions(source, unitdefs.DEFINITION_ANY).items():
        mine = contextpack.definitions(text, unitdefs.DEFINITION_ANY).get(name)
        if (mine is not None and mine.source == old.source) or name in p.rewrites:
            continue
        try:
            new = _spliced(text, name, source, unitdefs.DEFINITION_ANY)
        except contextpack.SpliceConflict as exc:
            raise FlagsError(f"cannot splice the committed C of {name} ({p.glob}) into "
                             f"{p.candidate}: the two declare {exc} differently; merge them by "
                             "hand") from None  # fmt: skip
        if new is None:
            raise FlagsError(f"cannot splice the committed C of {name} ({p.glob}) into "
                             f"{p.candidate}: it neither defines {name} nor marks it "
                             "INCLUDE_ASM")  # fmt: skip
        text = new
        spliced.append(name)
    return text, tuple(spliced)


def _under_rule(env: _Regate, ctx: _Context, p: Proposal, text: str, refused: Variant | None
                ) -> tuple[Proposal, list[Variant]]:  # fmt: skip
    """The checks of `text` under `p.rule` (build/flags/<id>/cflags.txt): as written, then the
    reduced variant when only co-defined neighbours miss (D-28); `p` with the variant pinned,
    refreshed on a pass, its status, exit and reason set. `refused` is the R2 splice's
    failure, which no rule changes. When the rule passes and `p` rewrites matched functions,
    their new C is checked under the unit's old rule too (_old_rule_variant, owner ruling
    2026-12-08), and its failure fails the rule; a name the owner waived (old_rule_waived,
    owner ruling 2026-12-09) is left out of that proof."""
    work = env.work(p)
    temp_cflags(work / TEMP_CFLAGS, env.config / "cflags.txt", p, versions=_versions(env.config))
    if refused is not None:
        first, result = refused, None
    else:
        first, result = _variant(env, p, AS_WRITTEN, text, work / TEMP_CFLAGS)
    runs = [first]
    neighbours = _neighbours(p, result) if result is not None and first.exit else []
    reduced = _reduce_all(text, neighbours) if neighbours else None
    if reduced is not None:
        variant, result = _variant(env, p, REDUCED, reduced, work / TEMP_CFLAGS)
        runs.append(variant)
    final = runs[-1]
    failed = final
    proven = tuple(name for name in p.rewrites if name not in p.old_rule_waived)
    if proven and final.exit == EXIT_OK:
        old = _old_rule_variant(env, dataclasses.replace(p, rewrites=proven),
                                reduced if final.name == REDUCED and reduced else text)  # fmt: skip
        runs.append(old)
        failed = old
    passed = failed.exit == EXIT_OK
    pinned = _pin_variant(env, p, final, reduced, neighbours)
    if passed and result is not None:
        pinned = _refreshed(ctx, pinned, result)
    reason = "" if passed else _ascii(
        f"re-gate exit {failed.exit} ({failed.name}): {'; '.join(failed.problems)}")[:_REASON_CAP]
    return dataclasses.replace(
        pinned, status=REGATED if passed else FAILED, regate_exit=failed.exit,
        regate_variant=final.name, reason=reason,
    ), [dataclasses.replace(run, rule=p.rule) for run in runs]  # fmt: skip


def _regate_one(env: _Regate, p: Proposal) -> tuple[Proposal, tuple[Variant, ...]]:
    """The candidate with the committed C of the unit's matched functions (R2) and in address
    order (spike 014 E2), then checked under the proposal's rule and, while it fails, under
    each alternative in order (spike 014 E3, owner ruling 2026-12-08). The first rule that
    passes becomes the rule, every other one an alternative; when none passes the proposal
    keeps its rule and the first rule's failure. A candidate that cannot be put together or in
    order fails unchecked. The log names every rule tried."""
    committed = env.config / "cflags.txt"
    sha = cflags_sha256(committed)
    work = env.work(p)
    ctx = _Context(env.repo)
    queued = (env.repo / p.candidate).read_bytes().decode("utf-8")
    refused, spliced, text = None, (), queued
    try:
        merged, names = _with_matched(env.repo, p, queued)
        text = _ordered(ctx, p.exe, merged, f"{p.id}: the candidate {p.candidate}")
        spliced = names
    except FlagsError as exc:
        refused = Variant(AS_WRITTEN, EXIT_MISMATCH, (_ascii(str(exc)),))
    else:
        if text != queued:  # approve lands this text, pinned by the queue's candidate_sha256
            write_atomic(env.repo / p.candidate, text.encode("utf-8"))
            p = dataclasses.replace(p, candidate_sha256=lf_sha256(text))
    rules = (p.rule, *p.alternatives)
    tried: list[Proposal] = []
    runs: list[Variant] = []
    for rule in rules:
        others = tuple(other for other in rules if other != rule)
        done, variants = _under_rule(env, ctx, dataclasses.replace(p, rule=rule,
                                                                   alternatives=others),
                                     text, refused)  # fmt: skip
        tried.append(done)
        runs += variants
        if done.status == REGATED or refused is not None:
            break
    chosen = tried[-1] if tried[-1].status == REGATED else tried[0]
    if chosen is not tried[-1]:  # the temporary cflags file holds the queue's rule
        temp_cflags(work / TEMP_CFLAGS, committed, chosen, versions=_versions(env.config))
    log = work / REGATE_LOG
    record = {"id": p.id, "exe": p.exe, "unit": p.unit, "rule": chosen.rule,
              "cflags": _relative(env.repo, work / TEMP_CFLAGS), "cflags_sha256": sha,
              "candidate_sha256": p.candidate_sha256, "variant_sha256": chosen.variant_sha256,
              "reverted": list(chosen.reverted), "spliced": list(spliced),
              "rewrites": list(p.rewrites), "old_rule_waived": list(p.old_rule_waived),
              "variants": [run.to_json() for run in runs]}
    write_atomic(log, (json.dumps(record, indent=2) + "\n").encode("ascii"))
    return dataclasses.replace(chosen, regate_cflags_sha256=sha,
                               regate_log=_relative(env.repo, log)), tuple(runs)  # fmt: skip


def _refreshed(ctx: _Context, p: Proposal, result: check.CheckResult) -> Proposal:
    """Review 2026-11-20 (F-0035): the landing's gate writes a matched row for every function
    the unit defines, so after a passing re-gate `functions` is each defined function
    status.csv has not matched (named as gate names it; the hit ones first, then by start),
    `keeps` the unit's matched ones and `siblings` every other row. The owner then approves,
    and the commit names, exactly what the landing matches."""
    names = {row.start: row.name for row in ctx.rows(p.exe)}
    new = [(names.get(fn.va, fn.name), fn.va) for fn in result.functions]
    new = [(name, va) for name, va in new if not ctx.matched(p.exe, va, name)]
    hit = set(p.functions)
    functions = tuple(name for name, _ in sorted(new, key=lambda item: (item[0] not in hit,
                                                                        item[1])))  # fmt: skip
    return dataclasses.replace(p, functions=functions, keeps=ctx.keeps(p.exe, p.unit),
                               siblings=ctx.siblings(p.exe, p.unit, functions))  # fmt: skip


def _pin_variant(env: _Regate, p: Proposal, final: Variant, reduced: str | None,
                 neighbours: Sequence[str]) -> Proposal:  # fmt: skip
    """Fix round 1: a pass on the reduced variant writes that C to variant_path and records
    its sha and the functions it returned to INCLUDE_ASM, so approve (07-24) lands exactly the C
    that passed; any other outcome clears both fields and removes a stale variant file."""
    path = env.repo / variant_path(p)
    if final.name == REDUCED and final.exit == EXIT_OK and reduced is not None:
        write_atomic(path, reduced.encode("utf-8"))
        return dataclasses.replace(p, variant_sha256=lf_sha256(reduced),
                                   reverted=tuple(neighbours))  # fmt: skip
    path.unlink(missing_ok=True)
    return dataclasses.replace(p, variant_sha256="", reverted=())


def _check_unit(exe: str, unit: str, **roots: Any) -> check.CheckResult:
    """check.check_unit, looked up when called (so the verb's tests can stand a fake in)."""
    return check.check_unit(exe, unit, **roots)


def _cross_check(splices: Any, matched: Any, defined: Any, **kwargs: Any) -> list[str]:
    """gate.cross_check, looked up when called."""
    return gate.cross_check(splices, matched, defined, **kwargs)


def _regatable(proposals: Sequence[Proposal], ids: Sequence[str], repo: Path) -> list[Proposal]:
    """The proposals `ids` names, each refused unless open, with a rule and its candidate as
    queued (the C that hit, by its sha256)."""
    by_id = {p.id: p for p in proposals}
    if len(set(ids)) != len(ids) or not ids:
        raise FlagsError(f"name each proposal once: {' '.join(ids) or '(none)'}")
    out = []
    for pid in ids:
        p = by_id.get(pid)
        if p is None:
            raise FlagsError(f"{pid} is not in the queue")
        if p.status not in OPEN_STATUSES:
            raise FlagsError(f"{pid} is {p.status}; only {', '.join(OPEN_STATUSES)} proposals "
                             "are re-gated")  # fmt: skip
        if not p.rule:
            raise FlagsError(f"{pid} has no rule to re-gate ({p.reason})")
        path = repo / p.candidate
        if not path.is_file() or cflags_sha256(path) != p.candidate_sha256:
            raise FlagsError(f"{pid}: the candidate {p.candidate} is missing or changed since it "
                             "was proposed; run `flags propose` again")  # fmt: skip
        out.append(p)
    return out


def regate(
    ids: Sequence[str],
    *,
    repo: Path,
    queue: Path | None = None,
    orig_dir: Path | None = None,
    build_dir: Path | None = None,
    watcom_dir: Path | None = None,
    check_fn: Callable[..., check.CheckResult] | None = None,
    cross_check_fn: Callable[..., list[str]] | None = None,
) -> RegateReport:
    """Re-prove each proposal over its whole unit and both EXEs (D-12): check_unit of a copy of
    src/ with the candidate in place (build/flags/<id>/src) under the committed cflags plus the
    proposal's one rule line (build/flags/<id>/cflags.txt), then gate's cross-check. When only
    co-defined neighbours miss, the reduced variant retries with them as INCLUDE_ASM (D-28).
    When the rule fails, each alternative is tried in order and the first that passes becomes
    the rule (_regate_one, spike 014). Writes regate_exit, regate_variant,
    regate_cflags_sha256, regate_log and the status to the queue after each proposal, and on a
    pass functions, keeps and siblings (_refreshed); never writes src/ or config/cflags.txt."""
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    proposals = read_queue(queue)
    env = _Regate(repo, Path(orig_dir) if orig_dir is not None else repo / "orig", build_dir,
                  watcom_dir, check_fn or _check_unit, cross_check_fn or _cross_check)  # fmt: skip
    done: list[Proposal] = []
    runs: list[tuple[Variant, ...]] = []
    for p in _regatable(proposals, ids, repo):
        updated, variants = _regate_one(env, p)
        proposals[proposals.index(p)] = updated
        write_queue(queue, proposals)
        done.append(updated)
        runs.append(variants)
    return RegateReport(tuple(done), tuple(runs))


# ---- approve: the owner lands an approved per-unit rule (D-12, D-13, D-32; plan 07-24) ----


CFLAGS = Path("config") / "cflags.txt"
MATCHING_DOC = Path("docs") / "matching.md"
MATCHING_SECTION = "## Compiler and flags per module"
# Ruling F33 (07-30): the co-author of a flag-approved landing is driver.coauthor of each model
# that wrote the candidate (session.MODEL_NAMES); a model that table does not name is refused.
# An attempt with no record takes its model from its transcript (owner ruling, 2026-11-07).
_PLACEHOLDER = re.compile(r"func_([0-9A-Fa-f]{8})")  # driver._Claim's attempt directory name
COMMIT_MSG = "commit-msg.txt"  # build/flags/<id>/commit-msg.txt
APPROVED_TRAILER = "Flags-Approved-By:"
_OWNER = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9 ._'-]{0,62}[A-Za-z0-9.])?")
_EVIDENCE = re.compile(r"build/driver/([A-Za-z0-9_.-]+)/(ufo2p|tacp)/([A-Za-z_][A-Za-z0-9_]*)/"
                       r"attempt-([0-9]+)/checks/[0-9]{4}\.json")  # fmt: skip
_OUTPUT_CAP = 300  # characters of the gate's output kept in a failed proposal's reason
# 07-48c: a batch landing's trailer is `<MATCHED_BY_KEY> <author>`, the key of the driver's own
# trailer (stats classes by it), so it can never read as `Matched-By: reverseapoc drive`.
MATCHED_BY_KEY = driver.MATCHED_BY.split(":", 1)[0] + ":"
BY_HAND_ATTEMPTS = 0  # gate's --attempts for a landing no driver attempt wrote ("by hand")

Git = Callable[[Sequence[str]], Any]  # driver.git_runner: argv after `git` -> CompletedProcess
Runner = Callable[[Sequence[str]], Any]  # driver.command_runner: argv -> CompletedProcess


@dataclass(frozen=True)
class ApproveReport:
    landed: tuple[str, ...] = ()
    failed: tuple[str, ...] = ()
    lines: tuple[str, ...] = ()

    @property
    def exit_code(self) -> int:
        return EXIT_MISMATCH if self.failed else EXIT_OK

    def format(self) -> str:
        return "\n".join(self.lines)


class LandingFailed(Exception):
    """The container lint or gate of a landing (land_unit) did not pass, or the gate left no
    matched row; the landing is undone."""


def _check_owner(by: str, today: str) -> None:
    if not _OWNER.fullmatch(by):
        raise FlagsError(f"--by {by!r}: give the approving owner's name (letters, digits, "
                         "space and . _ ' -; no #)")  # fmt: skip
    if not _DATE.fullmatch(today):
        raise FlagsError(f"today {today!r} is not YYYY-MM-DD")


Attempt = tuple[str, str, str, int]  # (run, exe, function, attempt) of an evidence path


@dataclass(frozen=True)
class _Credit:
    """One evidence path that can credit a function no hitting attempt wrote (_uncredited)."""

    function: str  # as the proposal names it
    path: str
    attempt: Attempt
    held: bool  # the path's file held the function's landed C byte for byte

    def line(self, by: str) -> str:
        why = ("this file held its landed C byte for byte" if self.held
               else "its landed C is not proven this hit's")  # fmt: skip
        return f"credit {self.function}: {self.path} given by {by} ({why})"


def _options(choices: Mapping[str, Sequence[_Credit]]) -> str:
    """What to write for each function of `choices`: `NAME: --credit PATH or --credit PATH`."""
    return "; ".join(f"{name}: " + " or ".join(f"--credit {c.path}" for c in ways)
                     for name, ways in choices.items())  # fmt: skip


def _hitting_attempts(repo: Path, p: Proposal, landed: str, credits: Sequence[str]
                      ) -> tuple[list[Attempt], list[_Credit], str]:  # fmt: skip
    """Every attempt whose C the candidate holds: its hit's checks/NNNN.c defines its function
    as the landed text `landed` does. A later hit of a function the candidate already held only
    adds evidence (_merge), so its attempt wrote none of the landed C (review 2026-11-20,
    F-0077); C that is not UTF-8 never is the landed C, as in _taken. Then the credits that
    `credits` names for the functions left without an attempt (_uncredited), and the line that
    says which rewrites have none ("" for no such rewrite): one may come from the committed C,
    so it is told, not refused."""
    if not p.evidence:
        raise FlagsError(f"{p.id} has no evidence; the model that wrote its C is unknown")
    held = contextpack.definitions(landed)
    attempts: dict[str, Attempt] = {}
    wrote: dict[str, set[str]] = {}  # the landed definitions each path's C holds as they landed
    unread: dict[str, str] = {}
    for path in p.evidence:
        found = _EVIDENCE.fullmatch(path)
        if found is None:
            raise FlagsError(f"{p.id}: evidence {path} is not a driver attempt's checks/NNNN.json; "
                             "its model (the co-author) is unknown")  # fmt: skip
        run, exe, function, n = found.groups()
        snapshot = path.removesuffix(".json") + ".c"
        if not (repo / snapshot).is_file():
            raise FlagsError(f"{p.id}: {snapshot}, the C that hit, is missing; whether that "
                             "attempt wrote the landed C is unknown")  # fmt: skip
        attempts[path] = (run, exe, function, int(n))
        try:
            mine = contextpack.definitions(_hit_text(repo, repo / snapshot))
        except FlagsError as exc:
            mine, unread[path] = {}, str(exc)
        wrote[path] = {name for name, new in mine.items()
                       if name in held and held[name].source == new.source}  # fmt: skip
    hits = [path for path, (_, _, function, _) in attempts.items() if function in wrote[path]]
    choices = _uncredited(repo, p, attempts, wrote, hits)
    given = [c for ways in choices.values() for c in ways if c.path in credits]
    lacking = {name: ways for name, ways in choices.items()
               if name not in {c.function for c in given}}  # fmt: skip
    _refuse_uncredited(p, {name: ways for name, ways in lacking.items() if name in p.functions},
                       unread)  # fmt: skip
    if not hits and not given:
        raise FlagsError(f"{p.id}: no evidence attempt's C is in the landed text; the model that "
                         "wrote it is unknown")  # fmt: skip
    told = (f"{p.id}: no credited attempt wrote the rewritten C of {', '.join(lacking)} byte for "
            "byte, so it lands with no co-author of its own; if it comes from a hit, the option "
            f"that credits it is {_options(lacking)}") if lacking else ""  # fmt: skip
    return [attempts[path] for path in hits], given, told


def _uncredited(repo: Path, p: Proposal, attempts: Mapping[str, Attempt],
                wrote: Mapping[str, set[str]], hits: Sequence[str]
                ) -> dict[str, list[_Credit]]:  # fmt: skip
    """Each function the proposal matches or rewrites that has evidence, but whose landed C no
    attempt of `hits` (the credited paths) wrote: a hand merge edited it (F-0075's cast dropped
    its model from the commit without a word). With it, the credits it can take: its own hits,
    then any path whose file held its landed C. Functions compare by start, since a re-gate
    names a renamed one by its symbols.csv name and its evidence by the placeholder."""
    ctx = _Context(repo)

    def key(name: str) -> int | str:
        return ctx.start(p.exe, name) or name

    held = {path: {key(name) for name in names} for path, names in wrote.items()}
    credited = {start for path in hits for start in held[path]}
    own = {path: key(attempt[2]) for path, attempt in attempts.items()}
    choices = {}
    for name in (*p.functions, *p.rewrites):
        start = key(name)
        if start in credited or start not in own.values():
            continue
        paths = [path for path in attempts if own[path] == start]
        paths += [path for path in attempts if own[path] != start and start in held[path]]
        choices[name] = [_Credit(name, path, attempts[path], start in held[path])
                         for path in paths]  # fmt: skip
    return choices


def _refuse_uncredited(p: Proposal, missing: Mapping[str, Sequence[_Credit]],
                       unread: Mapping[str, str]) -> None:  # fmt: skip
    """Refused while a function the proposal matches lacks a credit (`missing`, of _uncredited):
    the message names every such function, with the options to write. `unread`: why a path's C
    could not be read."""
    if missing:
        notes = "".join(f" ({unread[c.path]})" for ways in missing.values() for c in ways
                        if c.path in unread)  # fmt: skip
        raise FlagsError(f"{p.id}: no credited attempt wrote the landed C of {', '.join(missing)} "
                         "byte for byte (as after a hand merge), so its co-author is unknown; "
                         "run `flags approve` again with the option of each attempt that C comes "
                         "from, at least one per function: "
                         f"{_options(missing)}{notes}")  # fmt: skip


AttemptKey = tuple[str, str, int | str, int]  # (run, exe, start or function name, attempt)
AttemptModel = tuple[int, str | None]  # (pass, the model that wrote the attempt)


def _evidence_key(run: str, exe: str, function: str, n: int) -> AttemptKey:
    """An attempt directory names its function by the func_ placeholder (driver._Claim), while
    a v2 record names the C name (07-23): both are matched by the start when it is known."""
    found = _PLACEHOLDER.fullmatch(function)
    return run, exe, int(found[1], 16) if found else function, n


def _attempt_models(log: Path) -> dict[AttemptKey, AttemptModel]:
    """(run, exe, start, attempt) and (run, exe, function, attempt) -> (pass, model) of every
    attempt record of attempts.jsonl. Ruling F33 (07-30): the model is a v2 or v3 record's
    `model_requested` (the session's, which its init check matched), else v1's `model`; a v1
    record is pass 1 (the Phase 6 pilot). Phase 07.2: a v3 record is read as v2 is, never as
    v1 (RESEARCH Pitfall 4)."""
    models: dict[AttemptKey, AttemptModel] = {}
    if not log.is_file():
        return models
    for number, raw in enumerate(log.read_text(encoding="utf-8").splitlines(), start=1):
        try:
            record = json.loads(raw)
            driver.validate_record(record)
        except ValueError as exc:
            raise FlagsError(f"{log} line {number}: {exc}") from None
        if record["kind"] != driver.KIND_ATTEMPT:
            continue
        versioned = record.get("schema") in (driver.SCHEMA_V2, driver.SCHEMA_V3)
        entry = (record["pass"] if versioned else 1,
                 record["model_requested"] if versioned else record["model"])  # fmt: skip
        run, exe, n = record["run"], record["exe"], int(record["attempt"])
        models[(run, exe, int(record["start"], 16), n)] = entry
        models.setdefault((run, exe, record["function"], n), entry)
    return models


def _transcript_model(repo: Path, run: str, exe: str, function: str, n: int) -> str | None:
    """The model the init event of an attempt's saved stream names, else None. A session cut
    off when its night stopped never gets a record, but its stream is already on disk."""
    path = repo / DRIVER_DIR / run / exe / function / f"attempt-{n}" / driver.TRANSCRIPT
    if not path.is_file():
        return None
    init = streamjson.init_event(streamjson.parse(path.read_bytes().splitlines()).events)
    model = init.get("model") if init else None
    return model if isinstance(model, str) else None


def _coauthors(repo: Path, p: Proposal, models: Mapping[AttemptKey, AttemptModel],
               hitting: Sequence[Attempt]) -> tuple[str, ...]:  # fmt: skip
    """Ruling F33 (07-30): the Co-Authored-By line of each model that wrote the candidate (the
    `hitting` attempts and those the owner credits, _hitting_attempts), through
    driver.coauthor, one per distinct model in pass order (then evidence order). An attempt
    with no record is a cut-off session: its transcript names the model (owner ruling,
    2026-11-07) and, its pass unknown, it sorts first. With neither, or with a model the
    co-author table does not name, it is refused."""
    found: list[tuple[int, int, str]] = []
    for index, (run, exe, function, n) in enumerate(hitting):
        key = _evidence_key(run, exe, function, n)
        pass_n, model = models.get(key, (0, None))
        if key not in models:
            model = _transcript_model(repo, run, exe, function, n)
        try:
            _coauthor_line(model)
        except driver.DriverError as exc:
            raise FlagsError(f"{p.id}: attempt {n} of {exe} {function} (run {run}) has model "
                             f"{model or 'unknown'}; {exc}") from None  # fmt: skip
        found.append((pass_n, index, model))
    ordered = dict.fromkeys(model for *_, model in sorted(found))
    return tuple(_coauthor_line(model) for model in ordered)


def _coauthor_line(model: str | None) -> str:
    """The Co-Authored-By line of `model`: driver.coauthor for a Claude model, else the
    backends.toml `coauthor` of the arm whose model id (or accepted init id) it is, as the
    driver's own landing credits a non-Claude arm (2026-11-13). Any other model raises
    driver.coauthor's DriverError, so nothing lands under an unknown model."""
    try:
        return driver.coauthor(model)
    except driver.DriverError:
        arms = [arm for arm in driver.backends.load_arms().values()
                if model is not None and (model == arm.model or model in arm.accepted_init)]
        if not arms:
            raise
        return f"Co-Authored-By: {arms[0].coauthor}"


def _landing_source(repo: Path, p: Proposal) -> Path:
    """The C a landing copies: the reduced variant the re-gate passed on when it reverted
    functions (07-17 fix round 1), else the candidate; refused when its LF sha256 is not the
    one the queue pinned."""
    if p.reverted:
        path, want, what = repo / variant_path(p), p.variant_sha256, "reduced variant"
    else:
        path, want, what = repo / p.candidate, p.candidate_sha256, "candidate"
    if not path.is_file() or cflags_sha256(path) != want:
        raise FlagsError(f"{p.id}: the {what} {_relative(repo, path)} is missing or changed since "
                         "it was re-gated; run `flags regate` again")  # fmt: skip
    return path


@dataclass(frozen=True)
class _Landing:
    """One approved proposal, checked and ready to land."""

    proposal: Proposal
    source: Path
    coauthors: tuple[str, ...]  # one Co-Authored-By line per model (ruling F33)
    attempts: int  # gate's --attempts N for a function with no hitting attempt of its own
    own: Mapping[int, int] = dataclasses.field(default_factory=dict)  # start -> its own (R1)
    credits: tuple[_Credit, ...] = ()  # what the owner's --credit gave (_uncredited)
    told: str = ""  # the rewrites that land with no credit, said before anything is written

    @property
    def unit_rel(self) -> str:
        return self.proposal.glob


def _approvable(repo: Path, proposals: Sequence[Proposal], ids: Sequence[str],
                sha_now: str, credits: Sequence[str] = ()) -> list[_Landing]:  # fmt: skip
    """D-12: every refusal before anything is written. Each ID must be regated with exit 0 on
    today's cflags.txt (a batch's own appends do not count: each rule names one exact unit),
    its C as re-gated, no two on one unit, every committed definition of the unit kept byte for
    byte (_refuse_matched_rewrite), no row its gate could match reserved (_refuse_reserved),
    and the model of its attempts known, a hand-edited function's through `credits`, each of
    which must be one a named proposal can take (_uncredited). A batch
    proposal (07-48c) has no attempt: its C was written by its author, so it has no co-author
    and lands with gate's attempts 0 (BY_HAND_ATTEMPTS); attempts.jsonl is not read for it."""
    by_id = {p.id: p for p in proposals}
    if not ids or len(set(ids)) != len(ids):
        raise FlagsError(f"name each proposal once: {' '.join(ids) or '(none)'}")
    models: dict[AttemptKey, AttemptModel] | None = None
    units: dict[tuple[str, str], str] = {}
    reserved = _reserved_reasons(repo)
    out = []
    for pid in ids:
        p = by_id.get(pid)
        if p is None:
            raise FlagsError(f"{pid} is not in the queue")
        if p.status != REGATED or p.regate_exit != EXIT_OK:
            raise FlagsError(f"{pid} is {p.status} (re-gate exit {p.regate_exit}); only a "
                             "regated proposal with re-gate exit 0 is approved")  # fmt: skip
        if p.regate_cflags_sha256 != sha_now:
            raise FlagsError(f"{pid} was re-gated on an older {CFLAGS.as_posix()}; run "
                             f"`flags regate {pid}` again")  # fmt: skip
        other = units.setdefault((p.exe, p.unit), pid)
        if other != pid:
            raise FlagsError(f"{other} and {pid} are both for {p.exe}/{p.unit}; approve one")
        source = _landing_source(repo, p)
        landed = source.read_bytes().decode("utf-8")
        _refuse_matched_rewrite(repo, p, source, landed)
        _refuse_reserved(repo, p, landed, reserved)
        if p.source == BATCH:
            out.append(_Landing(p, source, (), BY_HAND_ATTEMPTS))
            continue
        if models is None:
            models = _attempt_models(repo / driver.ATTEMPT_LOG)
        hitting, given, told = _hitting_attempts(repo, p, landed, credits)
        out.append(_Landing(p, source,
                            _coauthors(repo, p, models, [*hitting, *(c.attempt for c in given)]),
                            BY_HAND_ATTEMPTS, _own_attempts(repo, p, hitting),
                            tuple(given), told))  # fmt: skip
    taken = {c.path for land in out for c in land.credits}
    stray = [path for path in credits if path not in taken]
    if stray:
        raise FlagsError(f"--credit {' --credit '.join(stray)}: not evidence of a function of "
                         f"{' '.join(ids)} that can take a credit (one can only when no "
                         "credited attempt wrote its landed C byte for byte)")  # fmt: skip
    return out


def _own_attempts(repo: Path, p: Proposal, hitting: Sequence[Attempt]) -> dict[int, int]:
    """Owner ruling R1 (2026-11-21): start -> the attempt number of each function's own hitting
    attempt (the larger when byte-identical C hit more than once, R3). A function whose C rode
    along with a sibling's attempt, or was edited by hand after its own (_uncredited), has none,
    so gate gives it BY_HAND_ATTEMPTS, as a hand-matched row."""
    ctx: _Context | None = None
    own: dict[int, int] = {}
    for _, _, function, n in hitting:
        found = _FUNC.fullmatch(function)
        if found is None:
            ctx = ctx or _Context(repo)
        start = int(found.group(1), _HEX) if found else ctx.start(p.exe, function)
        if start is None:
            raise FlagsError(f"{p.id}: the start of {function}, whose attempt {n} hit, is unknown")
        own[start] = max(own.get(start, 0), n)
    return own


def _refuse_matched_rewrite(repo: Path, p: Proposal, source: Path, landed: str) -> None:
    """Review 2026-11-20 (F-0035), .claude/rules/src.md: a landing never restructures a function
    that already matches. Every definition of the committed unit (by any name: gate commits only
    matched C) must be in the landed text byte for byte, or the landing is refused before any
    write. Whether a candidate may replace a matched text is the owner's call, not the tool's:
    the one exception is a function the proposal lists in `rewrites` (owner ruling 2026-12-08),
    which `flags adopt --rewrites` recorded and the re-gate proved under both rules. It may
    change, never be dropped."""
    committed = repo / p.glob
    if not committed.is_file():
        return
    kept = contextpack.definitions(committed.read_bytes().decode("utf-8"),
                                   unitdefs.DEFINITION_ANY)  # fmt: skip
    new = contextpack.definitions(landed, unitdefs.DEFINITION_ANY)
    changed = [name for name, old in kept.items()
               if name not in new or (new[name].source != old.source
                                      and name not in p.rewrites)]  # fmt: skip
    if changed:
        raise FlagsError(f"{p.id}: {_relative(repo, source)} changes or drops the committed C of "
                         f"{', '.join(changed)} in {p.glob}, which already matches "
                         "(.claude/rules/src.md: never restructure a matched function); the "
                         "candidate must hold the committed definition byte for byte")  # fmt: skip


def _reserved_reasons(repo: Path) -> dict[tuple[str, int], str]:
    """driver.reserved_reasons of the repo's config/; a reserved list it cannot read refuses."""
    try:
        return driver.reserved_reasons(repo / "config")
    except driver.DriverError as exc:
        raise FlagsError(str(exc)) from exc


def _refuse_reserved(repo: Path, p: Proposal, landed: str,
                     reserved: Mapping[tuple[str, int], str]) -> None:  # fmt: skip
    """Owner ruling 2026-12-09 (todo reserved-rows-in-landings): the landing's gate matches
    every function the landed C defines, so neither one of those not matched yet nor one the
    proposal names may be a row of a reserved benchmark set; the refusal names the set."""
    if not reserved:
        return
    ctx = _Context(repo)
    starts = {ctx.start(p.exe, name) for name in p.functions}
    starts |= {ctx.c_start(p.exe, name)
               for name in contextpack.definitions(landed, unitdefs.DEFINITION_ANY)}  # fmt: skip
    why = [reserved[(p.exe, start)] for start in sorted(starts - {None} - _matched_starts(repo, p))
           if (p.exe, start) in reserved]  # fmt: skip
    if why:
        raise FlagsError(f"{p.id}: landing {p.glob} would match a reserved row: {'; '.join(why)}")


def _git_ok(git: Git, args: Sequence[str]) -> str:
    """`git --literal-pathspecs <args>`; a non-zero exit is a FlagsError naming git's stderr."""
    done = git([driver.LITERAL, *args])
    if done.returncode != 0:
        why = (done.stderr or b"").decode("utf-8", "replace").strip()
        raise FlagsError(f"git {' '.join(args[:2])} failed: {why}")
    return (done.stdout or b"").decode("utf-8", "replace")


def _status_paths() -> tuple[str, ...]:
    """config/<exe>/status.csv of both EXEs: what the gates, the D-33 bar and the pins read."""
    return tuple(status_path(Path("config"), exe).as_posix() for exe in EXES)


def refuse_dirty(git: Git, paths: Sequence[str]) -> None:
    """The owner verbs commit or read these paths as committed truth (fix round 1: both
    status.csv files too), so none may hold an uncommitted change or a new untracked file."""
    paths = list(dict.fromkeys([*paths, *_status_paths()]))
    dirty = _git_ok(git, ["status", "--porcelain", "--untracked-files=all", "--", *paths])
    if dirty.strip():
        listed = ", ".join(line[3:] for line in dirty.splitlines())
        raise FlagsError(f"uncommitted changes in {listed}; commit or restore them first")


def hold_drive_lock(repo: Path) -> ProcessLock:
    """D-06: no drive may run while the owner lands or flips rules."""
    lock = ProcessLock(repo / DRIVE_LOCK)
    try:
        got = lock.try_acquire()
    except OSError as exc:
        raise FlagsError(f"cannot lock {DRIVE_LOCK.as_posix()}: {exc}") from None
    if not got:
        raise FlagsError(f"a reverseapoc drive is running ({DRIVE_LOCK.as_posix()} is held); "
                         "run this when no drive runs")  # fmt: skip
    return lock


def _refuse_claim(env: Mapping[str, str], what: str = "approves flags") -> None:
    if env.get(CLAIM_ENV):
        raise FlagsError(f"{CLAIM_ENV} is set: a matching session never {what}; only "
                         "the owner does, outside the driver")  # fmt: skip


def _snapshot_files(repo: Path, rels: Iterable[str]) -> dict[str, bytes | None]:
    return {rel: ((repo / rel).read_bytes() if (repo / rel).is_file() else None) for rel in rels}


def _restore_files(repo: Path, snap: Mapping[str, bytes | None]) -> None:
    """Every file back byte for byte; one that did not exist is removed."""
    for rel, data in snap.items():
        path = repo / rel
        if data is None:
            path.unlink(missing_ok=True)
        else:
            write_atomic(path, data)


def _with_rule(repo: Path, text: str, glob: str, rule: str, comment: str) -> str:
    """`text` (a cflags file) with `<glob>  <rule>  # <comment>` appended, checked to give
    `glob` exactly `rule`."""
    text = text.replace("\r\n", "\n")
    if text and not text.endswith("\n"):
        text += "\n"
    text += f"{glob}  {rule}  # {comment}\n"
    try:
        found = select_rule(parse_cflags(text, versions=_versions(repo / "config"),
                                         where=CFLAGS.as_posix()), glob)  # fmt: skip
    except CflagsError as exc:
        raise FlagsError(str(exc)) from None
    if " ".join([found.spec, *found.flags]) != rule:
        raise FlagsError(f"{rule!r} is not the rule {glob} takes after the append")
    return text


def _table_rows_end(lines: Sequence[str]) -> int:
    """The index just past the last row of matching.md's "Compiler and flags per module"
    table; FlagsError when the section or its table is missing."""
    heads = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == MATCHING_SECTION]
    if len(heads) != 1:
        raise FlagsError(f"{MATCHING_DOC.as_posix()} has {len(heads)} '{MATCHING_SECTION}' "
                         "headings, not one")  # fmt: skip
    i = heads[0] + 1
    while i < len(lines) and not lines[i].startswith("|"):
        if lines[i].startswith("#"):
            break
        i += 1
    if i >= len(lines) or not lines[i].startswith("|"):
        raise FlagsError(f"{MATCHING_DOC.as_posix()}: no table under '{MATCHING_SECTION}'")
    while i < len(lines) and lines[i].startswith("|"):
        i += 1
    return i


def _with_doc_rows(text: str, rows: Sequence[str]) -> str:
    """matching.md with `rows` appended under the "Compiler and flags per module" table."""
    lines = text.splitlines(keepends=True)
    end = _table_rows_end(lines)
    newline = "\r\n" if lines[end - 1].endswith("\r\n") else "\n"
    return "".join([*lines[:end], *(row + newline for row in rows), *lines[end:]])


def _exe_name(exe: str) -> str:
    return f"{exe.upper()}.EXE"


def doc_row(glob: str, exe: str, rule: str, evidence: str, day: str) -> str:
    """One "Compiler and flags per module" row: glob, EXE, compiler@version, flags, evidence,
    date."""
    compiler, *rule_flags = rule.split()
    cells = (glob, _exe_name(exe), compiler, " ".join(rule_flags), evidence, day)
    return "| " + " | ".join(cells) + " |"


def _approve_message(land: _Landing, by: str, today: str) -> str:
    """D-25's match message with the approval: subject, what the rule binds, trailers. A sweep
    landing's trailers are the attempts' co-authors and `Matched-By: reverseapoc drive`; a batch
    landing's (07-48c) is `Matched-By: <author>` alone, because the converter or a spike
    subagent wrote that C, not a driver attempt, so no attempt co-authors it and stats never
    classes the landing unattended (AGT-11): `tool` for `reverseapoc lift`, human-written for
    the other authors (todo stats-tool-class)."""
    p = land.proposal
    lines = [f"feat({p.exe}): match {', '.join(p.functions)} in {p.unit} under approved flags "
             f"{p.id} (C89)", "",
             f"rule {p.glob}  {p.rule} (was {p.base})",
             f"re-gate exit {p.regate_exit} ({p.regate_variant}), log {p.regate_log}"]
    if p.reverted:
        lines.append(f"landed the reduced variant: {', '.join(p.reverted)} back to INCLUDE_ASM")
    lines += [f"keeps {name}" for name in p.keeps]
    lines += [_rewrite_line(p, name) for name in p.rewrites]
    lines += [f"sibling {text}" for text in p.siblings]
    lines += [f"evidence {path}" for path in p.evidence]
    lines += [credit.line(by) for credit in land.credits]
    by_whom = ([f"{MATCHED_BY_KEY} {p.author}"] if p.source == BATCH
               else [*land.coauthors, driver.MATCHED_BY])  # fmt: skip
    lines += ["", *by_whom, f"{APPROVED_TRAILER} {by} ({p.id}, {today})"]
    return "\n".join(lines) + "\n"


def _rewrite_line(p: Proposal, name: str) -> str:
    """Condition 3 of the owner ruling 2026-12-08: the commit names each matched function whose
    C changed, and why; a waived name (owner ruling 2026-12-09) says it had no old-rule proof
    and quotes the ruling."""
    if name in p.old_rule_waived:
        return (f"rewrites {name}: its matched C changes so it stays exact under {p.rule}; "
                f"accepted without the old-rule proof under {p.base} by owner ruling: "
                f"{json.dumps(p.old_rule_ruling)}")  # fmt: skip
    return (f"rewrites {name}: its matched C changes so it stays exact under {p.rule}; the new "
            f"C was re-proven exact under the old rule {p.base} too ({RULING_2026_12_08})")


def _confirmation(p: Proposal) -> list[str]:
    """What the owner approves for one proposal: the rule and every sibling it binds (D-32)."""
    lines = [f"{p.id}  {p.exe}/{p.unit}  {', '.join(p.functions)} under {p.rule} (was {p.base})"]
    if p.author:
        lines.append(f"  the C was written by {p.author}; the commit says "
                     f"{MATCHED_BY_KEY} {p.author}")  # fmt: skip
    if p.reverted:
        lines.append(f"  lands {variant_path(p)}: {', '.join(p.reverted)} back to INCLUDE_ASM")
    lines += [f"  {_rewrite_line(p, name)}" for name in p.rewrites]
    if p.siblings:
        lines.append("  the rule binds every sibling of the unit (D-32):")
    lines += [f"  sibling {text}" for text in p.siblings]
    return lines


def _gate_output(done: Any) -> str:
    text = f"{done.stderr or ''} {done.stdout or ''}".strip()
    return _ascii(" ".join(text.split()))[:_OUTPUT_CAP]


def _matched_starts(repo: Path, p: Proposal) -> frozenset[int]:
    path = status_path(repo / "config", p.exe)
    rows = read_status(path) if path.is_file() else []
    return frozenset(r.start for r in rows if r.status == MATCHED)


def _check_matched(repo: Path, p: Proposal, before: frozenset[int]) -> None:
    """The gate passed: each function of the proposal now has a matched status.csv row, and
    no other row of the unit turned matched (`before`: the matched starts before the landing).
    Gate matches every function the unit defines, so a proposal re-gated before _refreshed
    could name fewer (review 2026-11-20, F-0035)."""
    rows = read_status(status_path(repo / "config", p.exe))
    starts = set(before)
    for name in p.functions:
        found = _FUNC.fullmatch(name)
        start = int(found.group(1), _HEX) if found else None
        if not any(r.status == MATCHED and (r.name == name or r.start == start) for r in rows):
            raise LandingFailed(f"the gate passed without a matched row for {name}")
        starts.add(start)
    extra = [r.name for r in rows if r.status == MATCHED and r.unit == p.unit
             and r.start not in starts and r.name not in p.functions]  # fmt: skip
    if extra:
        raise LandingFailed(f"the gate also matched {', '.join(extra)}, which {p.id} does not "
                            f"name; run `flags regate {p.id}` again so the queue and the commit "
                            "name every function the landing matches")  # fmt: skip


def land_unit(repo: Path, runner: Runner, git: Git, *, paths: Sequence[str], unit: str,
              gate_unit: str, attempts: int, write: Callable[[], None],
              passed: Callable[[], None], message: str, message_file: Path,
              own: Mapping[int, int] | None = None) -> str:  # fmt: skip
    """One landing, shared by `flags approve` and `twins`: write() the files, the container C89
    lint of `unit` (src/<exe>/<unit>.c), the container `gate EXE/UNIT --attempts N` (plus one
    `--attempts START=N` per entry of `own`, owner ruling R1), passed()
    (it checks the matched status.csv row), then one commit of every path that exists, its
    message written to `message_file`; the short commit is returned. A LandingFailed (a failed
    lint, gate or check) or any other error restores every path byte for byte, and the index
    for what was staged, then propagates."""
    snap = _snapshot_files(repo, paths)
    staged: list[str] = []
    try:
        write()
        # The C89 lint of the landed unit, in the container where clang is, as the driver lints
        # before its gate. Any non-zero exit refuses: a lint error, a lint that cannot run (no
        # clang) or no container; it is never skipped.
        done = runner([*driver.CONTAINER_CLI, "lint", unit])
        if done.returncode != 0:
            raise LandingFailed(f"lint exit {done.returncode}: {_gate_output(done)}")
        per_start = [arg for start, n in sorted((own or {}).items())
                     for arg in ("--attempts", f"0x{start:08X}={n}")]  # fmt: skip
        done = runner([*driver.CONTAINER_CLI, "gate", gate_unit, "--attempts", str(attempts),
                       *per_start, "--json"])  # fmt: skip
        if done.returncode != 0:
            raise LandingFailed(f"gate exit {done.returncode}: {_gate_output(done)}")
        passed()
        staged = [rel for rel in paths if (repo / rel).is_file()]
        message_file.parent.mkdir(parents=True, exist_ok=True)
        write_atomic(message_file, message.encode("utf-8"))
        _git_ok(git, ["add", "--", *staged])
        _git_ok(git, ["commit", "-q", "-F", str(message_file), "--", *staged])
        return _git_ok(git, ["rev-parse", "--short", "HEAD"]).strip()
    except BaseException:
        if staged:  # best effort: the index back to HEAD for what this landing staged
            git([driver.LITERAL, "reset", "-q", "--", *staged])
        _restore_files(repo, snap)
        raise


class _Approver:
    """One approve call: the repo, its tools and the queue as it is being rewritten."""

    def __init__(self, repo: Path, queue: Path, by: str, today: str, runner: Runner,
                 git: Git, proposals: list[Proposal]) -> None:  # fmt: skip
        self.repo, self.queue, self.by, self.today = repo, queue, by, today
        self.runner, self.git, self.proposals = runner, git, proposals

    def paths(self, p: Proposal) -> list[str]:
        """The files one landing writes and commits, repo-relative POSIX."""
        status = status_path(Path("config"), p.exe).as_posix()
        return [CFLAGS.as_posix(), p.glob, status, driver.FEED, _relative(self.repo, self.queue),
                MATCHING_DOC.as_posix()]  # fmt: skip

    def _put(self, p: Proposal) -> None:
        self.proposals[[q.id for q in self.proposals].index(p.id)] = p
        write_queue(self.queue, self.proposals)

    def land(self, land: _Landing) -> tuple[bool, str]:
        """Land one proposal: (True, commit) or (False, why) after a failed lint or gate, with
        every file restored and the proposal failed. Any other error restores too, then
        raises."""
        p = land.proposal
        before = _matched_starts(self.repo, p)
        try:
            commit = land_unit(self.repo, self.runner, self.git, paths=self.paths(p),
                               unit=p.glob, gate_unit=f"{p.exe}/{p.unit}",
                               attempts=land.attempts, own=land.own,
                               write=lambda: self._write(land),
                               passed=lambda: self._passed(p, before),
                               message=_approve_message(land, self.by, self.today),
                               message_file=self.repo / FLAGS_DIR / p.id / COMMIT_MSG)  # fmt: skip
            return True, commit
        except LandingFailed as exc:
            why = _ascii(str(exc))[:_REASON_CAP]
            self._put(dataclasses.replace(p, status=FAILED, reason=why))
            return False, why
        except BaseException as exc:
            self._put(dataclasses.replace(p, status=FAILED, reason=_ascii(
                f"approve stopped: {type(exc).__name__}: {exc}")[:_REASON_CAP]))  # fmt: skip
            raise

    def _passed(self, p: Proposal, before: frozenset[int]) -> None:
        """The gate passed: its matched rows checked, the proposal is recorded landed (the
        queue is one of the committed paths)."""
        _check_matched(self.repo, p, before)
        self._put(dataclasses.replace(p, status=LANDED, approved_by=self.by,
                                      approved_date=self.today, reason=""))  # fmt: skip

    def _write(self, land: _Landing) -> None:
        p = land.proposal
        cflags = self.repo / CFLAGS
        text = _with_rule(self.repo, cflags.read_bytes().decode("utf-8"), p.glob, p.rule,
                          f"{p.id} approved {self.by} {self.today}")  # fmt: skip
        write_atomic(cflags, text.encode("utf-8"))
        unit = self.repo / p.glob
        unit.parent.mkdir(parents=True, exist_ok=True)
        write_atomic(unit, land.source.read_bytes())
        doc = self.repo / MATCHING_DOC
        row = doc_row(p.glob, p.exe, p.rule, f"{p.id} approved by {self.by} (re-gate log under "
                                             f"{FLAGS_DIR.as_posix()}/)", self.today)  # fmt: skip
        write_atomic(doc, _with_doc_rows(doc.read_bytes().decode("utf-8"), [row]).encode("utf-8"))


_print_now = partial(print, flush=True)  # a landing takes minutes: a line must not wait for it


def approve(ids: Sequence[str], by: str, *, repo: Path, today: str | None = None,
            runner: Runner | None = None, git: Git | None = None, queue: Path | None = None,
            env: Mapping[str, str] | None = None, credits: Sequence[str] = (),
            say: Callable[[str], None] = _print_now) -> ApproveReport:  # fmt: skip
    """The owner's approval (D-12, D-13, D-32): for each ID in the given order, append its rule
    to config/cflags.txt, copy its C (the reduced variant when the re-gate reverted functions)
    to src/<exe>/<unit>.c, add its docs/matching.md row, run the container C89 `lint` of the
    unit and then the container `gate EXE/UNIT`, and commit exactly cflags.txt, the unit,
    status.csv, the feed, the queue and matching.md with the Flags-Approved-By trailer (a
    batch proposal, 07-48c: `Matched-By: <author>` in place of the attempts' co-authors and the
    driver's Matched-By, and the gate's attempts 0, since no driver attempt wrote its C). A
    failed lint (or one that cannot run) or a failed gate restores every file byte for byte,
    fails the proposal and stops the batch (exit 1). Everything is refused before any write
    unless each ID is regated with exit 0 on today's cflags.txt, its C is as re-gated, its
    landing would match no row of a reserved benchmark set, no two IDs share a unit, each
    function with evidence has an attempt that wrote its landed C byte for byte or one that
    `credits` names (evidence paths; the owner's word after a hand merge, _uncredited),
    REVERSEAPOC_CLAIM is unset and build/driver/drive.lock is free (held
    throughout). A rewrite with evidence that lacks such a credit is not refused: `say` gets
    one line per proposal naming each and its options, before the first landing."""
    repo = Path(repo)
    queue = Path(queue) if queue is not None else repo / QUEUE
    today = today or date.today().isoformat()
    _check_owner(by, today)
    _refuse_claim(os.environ if env is None else env)
    lock = hold_drive_lock(repo)
    try:
        proposals = read_queue(queue)
        landings = _approvable(repo, proposals, ids, cflags_sha256(repo / CFLAGS), credits)
        approver = _Approver(repo, queue, by, today, runner or driver.command_runner(repo),
                             git or driver.git_runner(repo), proposals)  # fmt: skip
        _table_rows_end((repo / MATCHING_DOC).read_text(encoding="utf-8").splitlines())
        for land in landings:
            refuse_dirty(approver.git, [r for r in approver.paths(land.proposal)
                                        if r != _relative(repo, queue)])  # fmt: skip
        for told in filter(None, (land.told for land in landings)):
            say(told)
        return _approve_all(approver, landings)
    finally:
        lock.release()


def _approve_all(approver: _Approver, landings: Sequence[_Landing]) -> ApproveReport:
    landed: list[str] = []
    lines: list[str] = []
    for n, land in enumerate(landings):
        p = land.proposal
        lines += _confirmation(p)
        ok, detail = approver.land(land)
        if not ok:
            lines.append(f"{p.id} failed: {detail}; every file is restored, nothing committed")
            lines += [f"{q.proposal.id} not attempted" for q in landings[n + 1 :]]
            return ApproveReport(tuple(landed), (p.id,), tuple(lines))
        landed.append(p.id)
        lines.append(f"{p.id} landed in commit {detail}")
    return ApproveReport(tuple(landed), (), tuple(lines))


# ---- default: the owner changes the `*` default on D-33's evidence (D-14; plan 07-24) ----

D33_MIN_FUNCTIONS = 3  # D-14/D-33: agreeing functions a default flip needs
D33_MIN_BYTES = 64  # D-33's minimum size (the planner's value) for a function without a branch
REGION_SIZE = 0x10000  # D-33: agreeing functions sit pairwise in different regions this large
TOOLCHAIN_DOC = Path("docs") / "toolchain.md"
DEFAULT_PATHS = (CFLAGS.as_posix(), MATCHING_DOC.as_posix(), TOOLCHAIN_DOC.as_posix())
PINNED_CFLAGS, UNPINNED_CFLAGS = "cflags.txt", "cflags-unpinned.txt"  # build/flags/default-<day>/
# Ruling F16: the one canonical sentence a flip rewrites; the historical quotes stay.
_TOOLCHAIN_SENTENCE = re.compile(r"The default rule in `config/cflags\.txt` is `([^`]*)`")


@dataclass(frozen=True)
class Agreeing:
    """One function matched under a per-unit rule equal to the proposed default (D-33)."""

    exe: str
    name: str
    unit: str
    start: int
    size: int  # functions.csv end - start
    branch: bool  # has_branch_or_loop

    @property
    def region(self) -> int:
        return self.start // REGION_SIZE * REGION_SIZE

    @property
    def counts(self) -> bool:
        """D-33: a tiny function without a branch or loop counts toward per-unit rules only."""
        return self.branch or self.size >= D33_MIN_BYTES

    def line(self) -> str:
        return (f"{self.exe} {self.name} at 0x{self.start:08X} in {self.unit}: {self.size} bytes, "
                f"branch/loop {'yes' if self.branch else 'no'}, region 0x{self.region:08X}")


@dataclass(frozen=True)
class Evidence:
    """D-33's bar for a proposed `*` default: its inputs and what fails (empty = met)."""

    rule: str
    functions: tuple[Agreeing, ...]
    problems: tuple[str, ...]

    @property
    def met(self) -> bool:
        return not self.problems

    def lines(self) -> list[str]:
        out = [f"D-33 evidence for the `*` default {self.rule}: {len(self.functions)} function(s) "
               "matched under per-unit rules equal to it"]  # fmt: skip
        out += [f"  {f.line()}" for f in self.functions]
        out.append("D-33 bar met" if self.met else f"D-33 bar not met: {'; '.join(self.problems)}")
        return out


@dataclass(frozen=True)
class DefaultReport:
    lines: tuple[str, ...] = ()
    exit_code: int = EXIT_OK

    def format(self) -> str:
        return "\n".join(self.lines)


_LOOPS = ("loop", "loope", "loopne")  # capstone 5 leaves these out of its jump group


def has_branch_or_loop(row: FunctionRow, exe: Any) -> bool:
    """D-33: any conditional jump (jcc, jecxz, loop*) or any jump back to a place inside the
    row, decoded with reverseapoc.x86 from `exe.flat` (check.ExeInputs or alike) over
    [start, end)."""
    code = bytes(exe.flat[row.start : row.end])
    for insn in x86.decode(code, row.start):
        if insn.is_conditional or insn.mnemonic in _LOOPS:
            return True
        target = insn.branch_target
        if insn.is_jump and target is not None and row.start <= target <= insn.va:
            return True
    return False


def _load_exe(repo: Path, exe: str) -> check.ExeInputs:
    """The EXE as check loads it (verified against the manifest) from <repo>/orig."""
    manifest = repo / "config" / "targets.toml"
    target = check.select_exe(load_manifest(manifest), exe, manifest)
    return check.load_exe(target, orig_dir=repo / "orig", manifest=manifest,
                          config_root=repo / "config")  # fmt: skip


def _rule_text(rule: Any) -> str:
    return " ".join([rule.spec, *rule.flags])


def _same_rule(a: Any, b: Any) -> bool:
    return a.spec == b.spec and frozenset(a.flags) == frozenset(b.flags)


def _star_line(rule: Any) -> str:
    """The `*` rule as cflags.txt and the docs write it: `*  <compiler@version>  <flags>`."""
    return f"*  {rule.spec}  {' '.join(rule.flags)}"


def _spec_rule(rule: str, versions: Sequence[str]) -> Any:
    """`--rule SPEC` parsed as a `*` rule (compiler, version and flags checked by cflags.py)."""
    if "\n" in rule or "#" in rule:
        raise FlagsError(f"--rule {rule!r}: one `<compiler>@<version> <flags...>` spec")
    try:
        (parsed,) = parse_cflags(f"*  {rule}\n", versions=versions, where="--rule")
    except (CflagsError, ValueError) as exc:
        raise FlagsError(str(exc)) from None
    return parsed


def _committed_rules(repo: Path, versions: Sequence[str]) -> list:
    try:
        return load_cflags(repo / CFLAGS, versions=versions)
    except CflagsError as exc:
        raise FlagsError(str(exc)) from None


def _bar_problems(functions: Sequence[Agreeing]) -> list[str]:
    """What of D-33's bar the functions miss: at least D33_MIN_FUNCTIONS that each have a
    branch or loop or D33_MIN_BYTES, from both EXEs, pairwise in different REGION_SIZE
    regions (one function per region of an EXE suffices to pick such a set)."""
    if len(functions) < D33_MIN_FUNCTIONS:
        return [f"only {len(functions)} function(s) matched under per-unit rules equal to it; "
                f"D-33 needs {D33_MIN_FUNCTIONS}"]  # fmt: skip
    counted = [f for f in functions if f.counts]
    if len(counted) < D33_MIN_FUNCTIONS:
        return [f"only {len(counted)} of them have a branch or loop or at least {D33_MIN_BYTES} "
                f"bytes; D-33 needs {D33_MIN_FUNCTIONS} (tiny-function hits count toward "
                "per-unit rules only)"]  # fmt: skip
    problems = []
    exes = sorted({f.exe for f in counted})
    if len(exes) < len(EXES):
        problems.append(f"they all come from {', '.join(map(_exe_name, exes))}; D-33 needs "
                        "both EXEs")  # fmt: skip
    regions = {(f.exe, f.region) for f in counted}
    if len(regions) < D33_MIN_FUNCTIONS:
        problems.append(f"they sit in only {len(regions)} different 0x{REGION_SIZE:X} regions; "
                        f"D-33 needs {D33_MIN_FUNCTIONS} pairwise in different 0x{REGION_SIZE:X} "
                        "regions")  # fmt: skip
    return problems


def default_evidence(rule: str, *, repo: Path,
                     exe_loader: Callable[[str], Any] | None = None) -> Evidence:  # fmt: skip
    """D-33's bar for `rule` as the `*` default: every status.csv-matched function whose unit's
    committed rule is a per-unit rule equal to `rule` (spec and flag set), with its size and
    branch-or-loop flag from the EXE (`exe_loader(exe)`: rows and flat, default check.load_exe
    from <repo>/orig), and what of the bar fails. Reads only."""
    repo = Path(repo)
    config = repo / "config"
    versions = _versions(config)
    spec = _spec_rule(rule, versions)
    rules = _committed_rules(repo, versions)
    load = exe_loader or (lambda exe: _load_exe(repo, exe))
    functions: list[Agreeing] = []
    for exe in EXES:
        path = status_path(config, exe)
        rows = [r for r in (read_status(path) if path.is_file() else []) if r.status == MATCHED]
        ruled = [r for r in rows if _agrees(select_rule(rules, unit_rule_path(exe, r.unit)), spec)]
        if ruled:
            functions += _agreeing(exe, ruled, load(exe))
    return Evidence(_rule_text(spec), tuple(functions), tuple(_bar_problems(functions)))


def _agrees(committed: Any, spec: Any) -> bool:
    return committed.glob != "*" and _same_rule(committed, spec)


def _agreeing(exe: str, rows: Sequence[Any], image: Any) -> list[Agreeing]:
    by_start = {row.start: row for row in image.rows}
    out = []
    for r in rows:
        row = by_start.get(r.start)
        if row is None:
            raise FlagsError(f"{exe} {r.name} at 0x{r.start:08X} is matched but no functions.csv "
                             "row starts there")  # fmt: skip
        out.append(Agreeing(exe, r.name, r.unit, r.start, row.end - row.start,
                            has_branch_or_loop(row, image)))  # fmt: skip
    return out


def _pins(config: Path, rules: Sequence[Any]) -> list[tuple[str, str]]:
    """(exe, unit glob) of every unit with matched rows whose committed rule is the `*`
    default (D-14: pinned to it so a flip regresses nothing), in EXE then unit order."""
    out = []
    for exe in EXES:
        path = status_path(config, exe)
        rows = read_status(path) if path.is_file() else []
        units = sorted({r.unit for r in rows if r.status == MATCHED})
        out += [(exe, unit_rule_path(exe, unit)) for unit in units
                if select_rule(rules, unit_rule_path(exe, unit)).glob == "*"]  # fmt: skip
    return out


def _with_toolchain_default(text: str, old: Any, new: Any) -> str:
    """Ruling F16: docs/toolchain.md with its one canonical sentence quoting the new rule;
    refused unless the sentence is there exactly once and quotes the committed default."""
    found = list(_TOOLCHAIN_SENTENCE.finditer(text))
    where = TOOLCHAIN_DOC.as_posix()
    if len(found) != 1:
        raise FlagsError(f"{where} holds 'The default rule in `config/cflags.txt` is `...`' "
                         f"{len(found)} times, not once; nothing is written")  # fmt: skip
    quoted = found[0].group(1)
    if quoted.split() != _star_line(old).split():
        raise FlagsError(f"{where} quotes the default as `{quoted}`, not the committed "
                         f"`{_star_line(old)}`; nothing is written")  # fmt: skip
    return text[: found[0].start(1)] + _star_line(new) + text[found[0].end(1) :]


def _with_default_rows(text: str, new: Any, pins: Sequence[tuple[str, str]], old: Any,
                       evidence: str, pinned: str, today: str) -> str:  # fmt: skip
    """docs/matching.md with each EXE's `*` row naming the new rule and one row per pin."""
    lines = text.splitlines(keepends=True)
    for exe in EXES:
        prefix = f"| * | {_exe_name(exe)} |"
        at = [i for i, line in enumerate(lines) if line.startswith(prefix)]
        if len(at) != 1:
            raise FlagsError(f"{MATCHING_DOC.as_posix()} has {len(at)} `*` rows for "
                             f"{_exe_name(exe)}, not one; nothing is written")  # fmt: skip
        newline = "\r\n" if lines[at[0]].endswith("\r\n") else "\n"
        lines[at[0]] = doc_row("*", exe, _rule_text(new), evidence, today) + newline
    rows = [doc_row(glob, exe, _rule_text(old), pinned, today) for exe, glob in pins]
    return _with_doc_rows("".join(lines), rows) if rows else "".join(lines)


def _with_star(text: str, old: Any, new: Any, comment: str) -> str:
    """cflags text with the `*` rule's line (old.lineno) replaced by the new `*` rule."""
    lines = text.replace("\r\n", "\n").splitlines(keepends=True)
    lines[old.lineno - 1] = f"{_star_line(new)}  # {comment}\n"
    out = "".join(lines)
    return out if out.endswith("\n") else out + "\n"


def default(rule: str, by: str, *, repo: Path, today: str | None = None,
            runner: Runner | None = None, git: Git | None = None, evidence_only: bool = False,
            env: Mapping[str, str] | None = None,
            exe_loader: Callable[[str], Any] | None = None) -> DefaultReport:  # fmt: skip
    """The owner's `*` default change (D-14, D-33). With `evidence_only`, print D-33's inputs
    and verdict and change nothing. Otherwise refused unless REVERSEAPOC_CLAIM is unset,
    drive.lock is free (held throughout), `rule` differs from the committed `*`, D-33's bar is
    met and the docs hold exactly the text it rewrites. Then: the pinned candidate (new `*`,
    the per-unit rules, one pin to the old `*` per matched unit without a rule) is proven by
    `gate --all --cflags` (writes nothing), the unpinned candidate runs as a dry run (evidence
    only), cflags.txt and the docs are written, `gate --all` runs on them, and one commit
    carries `Flags-Approved-By: NAME (default, DATE)`. A failing gate restores every file."""
    repo = Path(repo)
    today = today or date.today().isoformat()
    _check_owner(by, today)
    evidence = default_evidence(rule, repo=repo, exe_loader=exe_loader)
    if evidence_only:
        return DefaultReport(tuple(evidence.lines()))
    _refuse_claim(os.environ if env is None else env)
    lock = hold_drive_lock(repo)
    try:
        flip = _Flip(repo, by, today, runner or driver.command_runner(repo),
                     git or driver.git_runner(repo))  # fmt: skip
        return flip.run(rule, evidence)
    finally:
        lock.release()


class _Flip:
    """One `flags default` change: the texts it writes, the three gates, the commit."""

    def __init__(self, repo: Path, by: str, today: str, runner: Runner, git: Git) -> None:
        self.repo, self.by, self.today, self.runner, self.git = repo, by, today, runner, git
        self.work = repo / FLAGS_DIR / f"default-{today}"

    def _gate_all(self, *cflags: str) -> Any:
        extra = ["--cflags", *cflags] if cflags else []
        return self.runner([*driver.CONTAINER_CLI, "gate", "--all", *extra, "--json"])

    def run(self, rule: str, evidence: Evidence) -> DefaultReport:
        versions = _versions(self.repo / "config")
        new = _spec_rule(rule, versions)
        rules = _committed_rules(self.repo, versions)
        old = rules[0]
        if _same_rule(old, new):
            raise FlagsError(f"the `*` default is already {_rule_text(old)}")
        if not evidence.met:
            raise FlagsError(f"D-33's evidence bar is not met for {evidence.rule}: "
                             f"{'; '.join(evidence.problems)} (see `flags default --evidence`)")
        pins = _pins(self.repo / "config", rules)
        docs = self._docs(old, new, pins, evidence)
        refuse_dirty(self.git, DEFAULT_PATHS)
        cflags = (self.repo / CFLAGS).read_bytes().decode("utf-8")
        unpinned = _with_star(cflags, old, new,
                              f"default changed by {self.by} {self.today} (D-14, D-33)")
        pinned = unpinned + "".join(
            f"{glob}  {old.spec}  {' '.join(old.flags)}  # pinned by D-14 (default changed by "
            f"{self.by} {self.today})\n" for _, glob in pins)  # fmt: skip
        for text in (unpinned, pinned):
            parse_cflags(text, versions=versions, where=CFLAGS.as_posix())
        return self._prove_and_commit(old, new, pins, evidence, docs, pinned, unpinned)

    def _docs(self, old: Any, new: Any, pins: Sequence[tuple[str, str]],
              evidence: Evidence) -> dict[str, str]:  # fmt: skip
        toolchain = (self.repo / TOOLCHAIN_DOC).read_text(encoding="utf-8")
        matching = (self.repo / MATCHING_DOC).read_text(encoding="utf-8")
        shown = (f"D-33: {len(evidence.functions)} agreeing functions under approved per-unit "
                 f"rules (flags default, approved by {self.by})")  # fmt: skip
        pinned = f"pinned by D-14 when the default changed (approved by {self.by})"
        return {
            TOOLCHAIN_DOC.as_posix(): _with_toolchain_default(toolchain, old, new),
            MATCHING_DOC.as_posix(): _with_default_rows(matching, new, pins, old, shown, pinned,
                                                        self.today),
        }  # fmt: skip

    def _prove_and_commit(self, old: Any, new: Any, pins: Sequence[tuple[str, str]],
                          evidence: Evidence, docs: Mapping[str, str], pinned: str,
                          unpinned: str) -> DefaultReport:  # fmt: skip
        candidate, dry = self.work / PINNED_CFLAGS, self.work / UNPINNED_CFLAGS
        self.work.mkdir(parents=True, exist_ok=True)
        write_atomic(candidate, pinned.encode("utf-8"))
        write_atomic(dry, unpinned.encode("utf-8"))
        shown = _relative(self.repo, candidate)
        first = self._gate_all(shown)
        if first.returncode != 0:
            raise FlagsError(f"gate --all with the pinned candidate {shown} failed (exit "
                             f"{first.returncode}): {_gate_output(first)}; nothing is "
                             "written")  # fmt: skip
        dry_exit = self._gate_all(_relative(self.repo, dry)).returncode
        results = [f"gate --all with the pinned candidate: exit {first.returncode}",
                   f"gate --all with the new default and no pins: exit {dry_exit}"]
        snap = _snapshot_files(self.repo, DEFAULT_PATHS)
        staged = False
        try:
            write_atomic(self.repo / CFLAGS, pinned.encode("utf-8"))
            for rel, text in docs.items():
                write_atomic(self.repo / rel, text.encode("utf-8"))
            final = self._gate_all()
            if final.returncode != 0:
                raise FlagsError(f"gate --all on the written {CFLAGS.as_posix()} failed (exit "
                                 f"{final.returncode}): {_gate_output(final)}; every file is "
                                 "restored")  # fmt: skip
            results.append(f"gate --all with the committed file: exit {final.returncode}")
            lines = [f"feat(cflags): change the * default to {_rule_text(new)} (D-14, D-33)", "",
                     f"was {_rule_text(old)}", *evidence.lines(),
                     *(f"pinned {glob} to the old default" for _, glob in pins), *results, "",
                     f"{APPROVED_TRAILER} {self.by} (default, {self.today})"]
            message = self.work / COMMIT_MSG
            write_atomic(message, ("\n".join(lines) + "\n").encode("utf-8"))
            staged = True
            _git_ok(self.git, ["add", "--", *DEFAULT_PATHS])
            _git_ok(self.git, ["commit", "-q", "-F", str(message), "--", *DEFAULT_PATHS])
        except BaseException:
            if staged:
                self.git([driver.LITERAL, "reset", "-q", "--", *DEFAULT_PATHS])
            _restore_files(self.repo, snap)
            raise
        sha = _git_ok(self.git, ["rev-parse", "--short", "HEAD"]).strip()
        return DefaultReport((*lines[2:-2], f"committed {sha}"))


