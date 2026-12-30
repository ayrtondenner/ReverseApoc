"""Paired best percents of two held runs (docs/benchmarks/held-v4-models-55-vs-56.md), fixed
before the first session of held-v4.

- A run's score on a row is the best `check.best_percent` of its finished records of the row
  (stats' rule: not cut short by a tool fault or a guardrail), and 100 when one of them is exact.
  A finished session with no measured check has no score.
- Analysed: the rows where both runs have a score. A row where only one has, or neither, is
  listed and never imputed; so is a row a tool fault left without a finished record.
- Test: Wilcoxon signed-rank on second minus first, two-sided. Zero differences are dropped, tied
  sizes take their mean rank, and p is exact: the share of all sign assignments whose rank sum
  lies at least as far from its mean as the observed one.
- The pairs of one call are one family, Holm-adjusted, at ALPHA.

Run once: `uv run --frozen python -m reverseapoc.pairedpct --pair OLD NEW --pair OLD NEW`; it
prints one JSON document and writes nothing.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

from reverseapoc import driver, stats
from reverseapoc.attempt import ATTEMPT_LOG

Key = tuple[str, int]
ALPHA = 0.05
_EXACT_SCORE = 100.0


@dataclass(frozen=True)
class SignedRank:
    p: float
    plus: float  # rank sum of the positive differences
    minus: float
    used: int  # non-zero differences
    zeros: int


def _doubled_ranks(sizes: Sequence[float]) -> dict[float, int]:
    """Twice the mean rank of each distinct size: a whole number, also for ties."""
    ranks, below = {}, 0
    for size, same in groupby(sorted(sizes)):
        count = len(list(same))
        ranks[size] = 2 * below + count + 1
        below += count
    return ranks


def _ways(ranks: Iterable[int]) -> list[int]:
    """How many sign assignments give each sum of the ranks taken as positive."""
    ways = [1]
    for rank in ranks:
        grown = ways + [0] * rank
        for total, count in enumerate(ways):
            grown[total + rank] += count
        ways = grown
    return ways


def wilcoxon(diffs: Sequence[float]) -> SignedRank:
    moved = [d for d in diffs if d]
    of = _doubled_ranks([abs(d) for d in moved])
    ranks = [of[abs(d)] for d in moved]
    full = sum(ranks)
    plus = sum(r for r, d in zip(ranks, moved, strict=True) if d > 0)
    far = abs(2 * plus - full)
    ways = _ways(ranks)
    extreme = sum(count for total, count in enumerate(ways) if abs(2 * total - full) >= far)
    return SignedRank(extreme / 2 ** len(moved), plus / 2, (full - plus) / 2, len(moved),
                      len(diffs) - len(moved))  # fmt: skip


def _scores(records: Sequence[Mapping], run: str) -> tuple[dict[Key, float | None], set[Key]]:
    """(each finished row's score, None without a measured check; the rows with none finished)."""
    outcomes = stats._run_outcomes(records, run)
    scores: dict[Key, float | None] = {
        key: _EXACT_SCORE if exact else None for key, exact in outcomes.exact.items()}  # fmt: skip
    for r in records:
        if r["kind"] != driver.KIND_ATTEMPT or r["run"] != run or driver._cut_short(r):
            continue
        key, percent = stats._key(r), (r.get("check") or {}).get("best_percent")
        if percent is not None and key in scores:
            scores[key] = max(scores[key] or 0.0, float(percent))
    return scores, set(outcomes.cut_short)


def _names(keys: Iterable[Key]) -> list[str]:
    return [f"{exe} 0x{start:08X}" for exe, start in sorted(keys)]


def compare(records: Sequence[Mapping], old: str, new: str) -> dict:
    (a, cut_a), (b, cut_b) = _scores(records, old), _scores(records, new)
    has_a = {k for k, score in a.items() if score is not None}
    has_b = {k for k, score in b.items() if score is not None}
    keys = sorted(has_a & has_b)
    diffs = [b[k] - a[k] for k in keys]
    found = wilcoxon(diffs)
    return {
        "old": old, "new": new, "paired": len(keys),
        "median_difference": statistics.median(diffs) if diffs else None,
        "mean_difference": statistics.fmean(diffs) if diffs else None,
        "higher": {new: sum(d > 0 for d in diffs), old: sum(d < 0 for d in diffs),
                   "equal": found.zeros},
        "rank_sums": {new: found.plus, old: found.minus}, "p": found.p,
        "left_out": {
            f"only {old} has a score": _names(has_a - has_b),
            f"only {new} has a score": _names(has_b - has_a),
            "neither has a score": _names((a.keys() | b.keys()) - has_a - has_b),
            f"tool fault {old}": _names(cut_a), f"tool fault {new}": _names(cut_b)},
    }  # fmt: skip


def _decision(pair: Mapping) -> str:
    if pair["holm_p"] >= ALPHA:
        return "no difference shown"
    sums = pair["rank_sums"]
    return f"{max(sums, key=sums.get)} closer"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m reverseapoc.pairedpct")
    parser.add_argument("--pair", nargs=2, action="append", required=True, metavar=("OLD", "NEW"))
    parser.add_argument("--log", type=Path, default=Path(ATTEMPT_LOG))
    args = parser.parse_args(argv)
    try:
        errata = stats.read_errata(args.log.parent / stats.ERRATA)
        records, _ = stats.apply_errata(stats.read_attempts(args.log), errata)
        pairs = [compare(records, old, new) for old, new in args.pair]
    except (OSError, ValueError, KeyError) as exc:  # StatsError included
        print(f"pairedpct: {exc}", file=sys.stderr)
        return 2
    for pair, adjusted in zip(pairs, stats.holm([p["p"] for p in pairs]), strict=True):
        pair["holm_p"] = adjusted
        pair["decision"] = _decision(pair)
    print(json.dumps({"alpha": ALPHA, "pairs": pairs}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
