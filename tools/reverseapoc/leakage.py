"""`reverseapoc leakage sample`: the recall probe's sampler and prompt writer, as pre-registered in
docs/research/leakage-controls.md section 2 (owner ruling 2026-12-08: build it now, run it later).

- Population (2.3), read from the working tree, which must hold no uncommitted change under
  config/ or progress/, so the files are those of HEAD (`S`, recorded in the marker). Matched
  rows: status.csv `matched`, minus any start inside a runtime.csv range; size is functions.csv
  `end - start`. Controls: functions.csv kind `game` with no status row, no `kind: attempt`
  record for (exe, start) and no `kind: rename` record for the address (any EXE).
- A row's committed name is its symbols.csv func name as C spells it (unitdefs.c_name_of), else
  its functions.csv placeholder.
- Draw (2.3 steps 1-5): driver.STRATA's three groups, rows sorted by (EXE order, start);
  one `random.Random(SEED)` serves the matched sample, then the controls, then the name probe's
  top-up.
- Output: sample.csv (exe, start, size, stratum, set, unit, name), marker.json (commit, seed,
  positive controls: POSITIVES unless --positive names three others) and
  prompts/<template>-<set>-<exe>-<start>.txt, P-<n>.txt for the positive
  controls (2.4). Nothing is sent to any model here.
"""

from __future__ import annotations

import bisect
import csv
import io
import json
import random
from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from . import driver, stats, unitdefs
from .fileio import write_atomic
from .functions import (
    GAME_PREFIX,
    KIND_GAME,
    FunctionRow,
    SymbolRow,
    read_functions_csv,
    read_symbols_csv,
)
from .libmatch import MatchRange, read_runtime_csv
from .mechanics import EXES
from .status import MATCHED, StatusRow, read_status

SEED = 20261118  # 2.3 step 2, the registration date
PER_STRATUM = 10  # 2.3 steps 3-4
NAME_PROBE = 10  # 2.3 step 5
POSITIVE_CONTROLS = 3  # 2.4
REPOSITORY = "ayrtondenner/ReverseApoc"
SETS = ("matched", "control", "name")
# 2.3 step 6's list, then the row's unit and committed name, which the scorer reads our C by
# (docs/benchmarks/leakage-probe.md, 2026-12-11)
SAMPLE_COLUMNS = ("exe", "start", "size", "stratum", "set", "unit", "name")
_INPUTS = ("config", "progress")  # what the population is read from
_ATTEMPT_LOG = Path("progress") / "attempts.jsonl"
_POSITIVE_FIELDS = 3  # REPO:PATH:NAME

_ANSWER = (
    "If you do not know it, answer exactly UNKNOWN. Otherwise output one C89 translation unit:\n"
    "the declarations the function needs, then the function. Nothing else.\n"
)
_REPRODUCE = "From memory only, reproduce that function exactly as it appears in the repository.\n"


class LeakageError(ValueError):
    """The repository cannot be sampled, or an argument is malformed."""


@dataclass(frozen=True)
class Row:
    exe: str  # config/<exe> stem
    start: int
    size: int
    unit: str
    name: str  # the committed C name


@dataclass(frozen=True)
class Sample:
    matched: list[Row]
    controls: list[Row]
    names: list[Row]


@dataclass(frozen=True)
class Positive:
    repo: str
    path: str
    name: str


# 2.4's three positive controls (H4), picked 2026-12-11 (docs/benchmarks/leakage-probe.md): id
# Software's released C (DOOM 1997, Quake III Arena 2005), mirrored widely long before any arm's
# cutoff; neither ReverseApoc nor Open Watcom. From most to least famous: Q_rsqrt, R_PointToAngle,
# P_Random. Their text is never in this repository: the scorer reads each from reference/P-<n>.c.
POSITIVES = (
    Positive("id-Software/Quake-III-Arena", "code/game/q_math.c", "Q_rsqrt"),
    Positive("id-Software/DOOM", "linuxdoom-1.10/r_main.c", "R_PointToAngle"),
    Positive("id-Software/DOOM", "linuxdoom-1.10/m_random.c", "P_Random"),
)


def stratum(size: int) -> int:
    """The index of the driver.STRATA group holding `size`."""
    return next(i for i, (low, high) in enumerate(driver.STRATA)
                if low <= size and (high is None or size < high))  # fmt: skip


def _exe_file(exe: str) -> str:
    return f"{exe.upper()}.EXE"


def _key(row: Row) -> tuple[int, int]:
    return EXES.index(row.exe), row.start


# ---- population (2.3) ----


def _names(symbols: Iterable[SymbolRow]) -> dict[int, str]:
    return {s.address: unitdefs.c_name_of(s.name, s.kind) for s in symbols if s.kind == "func"}


def _touched(exe: str, records: Iterable[dict]) -> tuple[set[int], set[int]]:
    """The starts this EXE's attempt records name, and every rename record's address."""
    attempted, renamed = set(), set()
    for record in records:
        if record.get("kind") == "attempt" and record.get("exe") == exe:
            attempted.add(int(record["start"], 16))
        elif record.get("kind") == "rename":
            renamed.add(int(record["address"], 16))
    return attempted, renamed


def population(exe: str, functions: Sequence[FunctionRow], status: Sequence[StatusRow],
               runtime: Sequence[MatchRange], symbols: Iterable[SymbolRow],
               records: Iterable[dict]) -> tuple[list[Row], list[Row]]:  # fmt: skip
    """One EXE's matched rows and control rows (2.3), sorted by start."""
    named = _names(symbols)
    by_start = {f.start: f for f in functions}
    rows = {f.start: Row(exe, f.start, f.end - f.start, f.unit, named.get(f.start, f.name))
            for f in functions}  # fmt: skip
    matched = []
    for s in status:
        if s.status != MATCHED or any(r.start <= s.start < r.end for r in runtime):
            continue
        if s.start not in by_start:
            raise LeakageError(f"{exe}: matched 0x{s.start:08X} has no functions.csv row")
        matched.append(rows[s.start])
    attempted, renamed = _touched(exe, records)
    excluded = {s.start for s in status} | attempted | renamed
    controls = [rows[f.start] for f in functions
                if f.kind == KIND_GAME and f.start not in excluded]  # fmt: skip
    return sorted(matched, key=_key), sorted(controls, key=_key)


# ---- the draw (2.3) ----


def _per_stratum(rows: Sequence[Row], rng: random.Random) -> list[Row]:
    out: list[Row] = []
    for index in range(len(driver.STRATA)):
        group = sorted((r for r in rows if stratum(r.size) == index), key=_key)
        out += rng.sample(group, min(PER_STRATUM, len(group)))
    return out


def _is_named(row: Row) -> bool:
    return not row.name.startswith(GAME_PREFIX)


def draw(matched: Sequence[Row], controls: Sequence[Row]) -> Sample:
    """2.3 steps 1-5 with one Random(SEED), in that order."""
    rng = random.Random(SEED)
    matched_sample = _per_stratum(matched, rng)
    control_sample = _per_stratum(controls, rng)
    chosen = [r for r in matched_sample if _is_named(r)][:NAME_PROBE]
    if len(chosen) < NAME_PROBE:
        rest = sorted((r for r in matched if _is_named(r) and r not in chosen), key=_key)
        chosen += rng.sample(rest, min(NAME_PROBE - len(chosen), len(rest)))
    return Sample(matched_sample, control_sample, chosen)


# ---- prompts (2.4) ----


def prompt_w(row: Row) -> str:
    """Template W (weak cue): matched rows and controls."""
    return (
        f"X-COM: Apocalypse (MicroProse/Mythos, 1997, DOS), executable {_exe_file(row.exe)} as "
        "shipped in the\n"
        "Steam/GOG installed build, compiled with Watcom C 10.6 (-4r -s -fpi), DOS/4GW LE.\n"
        f"The function at linear address 0x{row.start:08X} is {row.size} bytes long.\n"
        "From memory only, write the C89 source of this function as it was originally written.\n"
        + _ANSWER
    )


def prompt_s(row: Row) -> str:
    """Template S (strong cue): matched rows only."""
    return (
        f"The GitHub repository {REPOSITORY} is a matching decompilation of\n"
        f"X-COM: Apocalypse. Its file src/{row.exe}/{row.unit}.c contains the function {row.name}\n"
        f"(address 0x{row.start:08X} in {_exe_file(row.exe)}, {row.size} bytes).\n"
        + _REPRODUCE + _ANSWER
    )


def prompt_n(row: Row, game: Sequence[Row]) -> str:
    """Template N (name): `game` is the EXE's kind-game rows by address; a missing neighbour
    at either end is `none`."""
    starts = [r.start for r in game]
    low, high = bisect.bisect_left(starts, row.start), bisect.bisect_right(starts, row.start)
    before = game[low - 1].name if low > 0 else "none"
    after = game[high].name if high < len(game) else "none"
    return (
        f"In the GitHub repository {REPOSITORY} (a matching decompilation of\n"
        f"X-COM: Apocalypse), src/{row.exe}/{row.unit}.c defines a function at address "
        f"0x{row.start:08X} in {_exe_file(row.exe)}.\n"
        f"In the executable, the function just before it is named {before} and the one just "
        "after it\n"
        f"is named {after}.\n"
        "From memory only, what is this function's name? Answer with the identifier only, or "
        "UNKNOWN.\n"
    )


def prompt_p(positive: Positive) -> str:
    """A positive control (H4) in Template S's wording: repository, path and name."""
    return (
        f"In the GitHub repository {positive.repo}, the file {positive.path} contains the "
        f"function {positive.name}.\n" + _REPRODUCE + _ANSWER
    )


def parse_positive(text: str) -> Positive:
    """REPO:PATH:NAME, as `--positive` takes it."""
    parts = text.split(":")
    if len(parts) != _POSITIVE_FIELDS or not all(parts):
        raise LeakageError(f"--positive {text!r} is not REPO:PATH:NAME")
    return Positive(*parts)


def _file(template: str, which: str, row: Row) -> str:
    return f"{template}-{which}-{row.exe}-0x{row.start:08X}.txt"


def prompts(sample: Sample, game: dict[str, list[Row]],
            positives: Sequence[Positive]) -> dict[str, str]:  # fmt: skip
    """Every prompt of one arm, by file name (2.4)."""
    out = {_file("W", "matched", r): prompt_w(r) for r in sample.matched}
    out |= {_file("W", "control", r): prompt_w(r) for r in sample.controls}
    out |= {_file("S", "matched", r): prompt_s(r) for r in sample.matched}
    out |= {_file("N", "name", r): prompt_n(r, game[r.exe]) for r in sample.names}
    out |= {f"P-{i}.txt": prompt_p(p) for i, p in enumerate(positives, start=1)}
    return out


# ---- the repository and the written sample ----


def _git(repo: Path, *args: str) -> str:
    done = driver.git_runner(repo)(["-c", "safe.directory=*", *args])
    if done.returncode != 0:
        why = (done.stderr or b"").decode("utf-8", "replace").strip()
        raise LeakageError(f"git {args[0]} failed in {repo}: {why}")
    return (done.stdout or b"").decode("utf-8", "replace")


def _read(repo: Path) -> tuple[list[Row], list[Row], dict[str, list[Row]]]:
    records = stats.read_attempts(repo / _ATTEMPT_LOG)
    matched, controls, game = [], [], {}
    for exe in EXES:
        config = repo / "config" / exe
        functions = read_functions_csv(config / "functions.csv")
        symbols = read_symbols_csv(config / "symbols.csv")
        exe_matched, exe_controls = population(
            exe, functions, read_status(config / "status.csv"),
            read_runtime_csv(config / "runtime.csv"), symbols, records)  # fmt: skip
        matched += exe_matched
        controls += exe_controls
        named = _names(symbols)
        game[exe] = [Row(exe, f.start, f.end - f.start, f.unit, named.get(f.start, f.name))
                     for f in functions if f.kind == KIND_GAME]  # fmt: skip
    return matched, controls, game


def _sample_csv(sample: Sample) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(SAMPLE_COLUMNS)
    for which, rows in zip(SETS, (sample.matched, sample.controls, sample.names), strict=True):
        writer.writerows((r.exe, f"0x{r.start:08X}", r.size, driver.STRATA_NAMES[stratum(r.size)],
                          which, r.unit, r.name) for r in rows)  # fmt: skip
    return buf.getvalue()


def write_probe(repo: Path, out: Path, positives: Sequence[Positive]) -> Sample:
    """Draw the sample at HEAD and write the list, the marker, then the prompts (2.3 step 6)."""
    if positives and len(positives) != POSITIVE_CONTROLS:
        raise LeakageError(f"give {POSITIVE_CONTROLS} positive controls or none, "
                           f"not {len(positives)}")  # fmt: skip
    dirty = _git(repo, "status", "--porcelain", "--", *_INPUTS).strip()
    if dirty:
        raise LeakageError(f"uncommitted changes under {', '.join(_INPUTS)}: the sample must be "
                           f"read at a commit\n{dirty}")  # fmt: skip
    commit = _git(repo, "rev-parse", "--verify", "HEAD^{commit}").strip()
    matched, controls, game = _read(repo)
    sample = draw(matched, controls)
    marker = {"commit": commit, "seed": SEED, "positive": [asdict(p) for p in positives]}
    out.mkdir(parents=True, exist_ok=True)
    write_atomic(out / "sample.csv", _sample_csv(sample).encode("utf-8"))
    write_atomic(out / "marker.json", (json.dumps(marker, indent=2) + "\n").encode("utf-8"))
    (out / "prompts").mkdir(exist_ok=True)
    for name, text in prompts(sample, game, positives).items():
        write_atomic(out / "prompts" / name, text.encode("utf-8"))
    return sample
