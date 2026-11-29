# SPDX-License-Identifier: GPL-3.0-or-later
"""Which finished attempts are candidates for the landing lock (spec
docs/superpowers/specs/2026-11-29-landing-lock-candidates-design.md, "The candidate rule").

`proven_non_exact` is rules 1-3: the session's own `attempt check` log proves that the exact bytes
which would land are not exact. Only a plain check of those bytes counts; a sweep line, a tool
error, an unreadable log or source and a link are no evidence, so the attempt stays a candidate.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from . import attempt
from .fileio import is_link


def _checked(attempt_dir: Path) -> Iterator[tuple[int, bytes]]:
    """Each plain check line of the log as (exit, bytes of its source), skipping lines whose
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
            yield line["exit"], data


def proven_non_exact(attempt_dir: Path, landing: bytes) -> bool:
    """True when some plain line with exit 1 has the `landing` bytes and no plain line with
    exit 0 has them."""
    from .driver import EXIT_MISMATCH, EXIT_OK

    exits = {code for code, data in _checked(Path(attempt_dir)) if data == landing}
    return EXIT_MISMATCH in exits and EXIT_OK not in exits
