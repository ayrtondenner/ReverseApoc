# SPDX-License-Identifier: GPL-3.0-or-later
"""Which finished attempts are candidates for the landing lock (spec
docs/superpowers/specs/2026-11-29-landing-lock-candidates-design.md, "The candidate rule").

`proven_non_exact` is rules 1-3: the session's own `attempt check` log proves that the exact bytes
which would land are not exact. Only a plain check of those bytes counts; a sweep line, a tool
error, an unreadable log or source and a link are no evidence, so the attempt stays a candidate.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from . import attempt
from .check import PERFECT
from .fileio import is_link

_CLAIMED = ("best_percent", "reloc_ok", "bytes_ok")  # CheckLogLine's claimed-function fields


def _claimed_failed(line: dict) -> bool:
    """The claimed function itself failed: `attempt check` exits 1 also when it passed and a
    splice, another function or `problems` failed. A missing field is no proof."""
    if any(field not in line for field in _CLAIMED):
        return False
    percent = line["best_percent"]
    return (percent is None or percent < PERFECT or line["reloc_ok"] is not True
            or line["bytes_ok"] is not True)  # fmt: skip


def _checked(attempt_dir: Path) -> Iterator[tuple[dict, bytes]]:
    """Each plain check line of the log with the bytes of its source, skipping lines whose
    source cannot be read as a regular file."""
    from .driver import _check_line, _read  # driver imports this module

    log = attempt_dir / attempt.CHECK_LOG
    raw = _read(log)
    if raw is None or is_link(log):
        return
    for text in raw.decode("utf-8", errors="replace").splitlines():
        line = _check_line(text)
        if line is None or line["sweep"]:
            continue
        source = attempt_dir / line["source"]
        data = None if is_link(source) else _read(source)
        if data is not None:
            yield line, data


def proven_non_exact(attempt_dir: Path, landing: bytes) -> bool:
    """True when some plain line with exit 1 whose claimed function itself failed has the
    `landing` bytes and no plain line with exit 0 has them."""
    from .driver import EXIT_MISMATCH, EXIT_OK

    lines = [line for line, data in _checked(Path(attempt_dir)) if data == landing]
    failed = any(line["exit"] == EXIT_MISMATCH and _claimed_failed(line) for line in lines)
    return failed and not any(line["exit"] == EXIT_OK for line in lines)


@dataclass(frozen=True)
class ReplayReport:
    """`replay`'s counts. `unusable` is the attempt dirs with no record, no unit name or no
    readable view unit (skipped, never raised on); the others count the usable attempts.
    `matched_seen` is the MATCHED attempt records evaluated (0 makes `matched_skipped: 0` vacuous);
    `matched_unreadable` is the MATCHED attempt records whose key never reached evaluation (attempt
    dir or view gone)."""

    attempts: int
    with_checks: int
    skipped: int
    matched_skipped: tuple[str, ...]
    per_run: dict[str, tuple[int, int]]
    unusable: int = 0
    matched_seen: int = 0  # MATCHED records evaluated: 0 makes `matched_skipped: 0` vacuous
    matched_unreadable: int = 0  # MATCHED records whose key never reached evaluation

    def format(self) -> str:
        lines = [f"attempts: {self.attempts}", f"with_checks: {self.with_checks}",
                 f"skipped: {self.skipped}", f"unusable: {self.unusable}",
                 f"matched_seen: {self.matched_seen}",
                 f"matched_unreadable: {self.matched_unreadable}",
                 f"matched_skipped: {len(self.matched_skipped)}"]  # fmt: skip
        lines += [f"  {path}" for path in self.matched_skipped]
        lines += [f"run {run}: {count} attempts, {skip} skipped"
                  for run, (count, skip) in sorted(self.per_run.items())]  # fmt: skip
        return "\n".join(lines)


def _records(log: Path) -> dict[tuple[str, str, str, int], dict]:
    """The last attempt record per (run, exe, function, attempt); bad lines are skipped."""
    from .driver import KIND_ATTEMPT, _read

    raw = _read(log)
    found: dict[tuple[str, str, str, int], dict] = {}
    for text in (raw or b"").decode("utf-8", errors="replace").splitlines():
        try:
            rec = json.loads(text)
            key = (rec["run"], rec["exe"], rec["function"], rec["attempt"])
        except ValueError, KeyError, TypeError:
            continue
        if rec.get("kind") == KIND_ATTEMPT:
            found[key] = rec
    return found


def _attempt_dirs(build_driver: Path) -> Iterator[tuple[str, str, str, int, Path]]:
    """(run, exe, function, n, dir) for each build/driver/<run>/<exe>/<func>/attempt-<n>."""
    for path in sorted(Path(build_driver).glob("*/*/*/attempt-*")):
        number = path.name.removeprefix("attempt-")
        if number.isdecimal() and path.is_dir():
            func, exe, run = (p.name for p in path.parents[:3])
            yield run, exe, func, int(number), path


def replay(build_driver: Path, log: Path) -> ReplayReport:
    """Rules 1-3 over the recorded attempts: what the rule would have skipped, and which of those
    the record says MATCHED (there must be none). Reads files, writes nothing."""
    from .driver import MATCHED, _read

    records = _records(Path(log))
    attempts = with_checks = skipped = unusable = 0
    matched_skipped: list[str] = []
    seen: set[tuple[str, str, str, int]] = set()
    per_run: dict[str, tuple[int, int]] = {}
    for run, exe, func, number, path in _attempt_dirs(build_driver):
        rec = records.get((run, exe, func, number))
        unit = rec.get("unit") if rec else None
        view = path / attempt.VIEW_DIR / attempt.VIEW_SRC / exe / f"{unit}.c"
        landing = _read(view) if isinstance(unit, str) else None
        if landing is None:
            unusable += 1
            continue
        attempts += 1
        with_checks += (path / attempt.CHECK_LOG).is_file()
        proven = proven_non_exact(path, landing)
        skipped += proven
        if rec.get("outcome") == MATCHED:
            seen.add((run, exe, func, number))
            if proven:
                matched_skipped.append(str(path))
        count, skip = per_run.get(run, (0, 0))
        per_run[run] = (count + 1, skip + proven)
    matched = {key for key, rec in records.items() if rec.get("outcome") == MATCHED}
    return ReplayReport(attempts, with_checks, skipped, tuple(matched_skipped), per_run, unusable,
                        len(seen), len(matched - seen))  # fmt: skip
