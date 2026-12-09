"""The similarity-order replication on a held base run (owner ruling 2026-12-09,
docs/benchmarks/held-v2-order-replication.md).

Inputs: two order captures, the JSON documents of `drive --dry-run --json --order score` and
`--order similarity` over the run's picks file at the run commit, and the run's attempt records.

- A pick's group is its (pass, tier) in the captures (both must agree). Its position under an
  order is its 0-based index within its group in that capture's list, over (group size - 1); a
  group of one gives 0. A pick over the cap has no tier and no position.
- Analysed: the run's finished picks (stats' rule, `stats._run_outcomes`) that both captures
  list. Exact: a finished exact record (HOLD_EXACT in a hold run).
- T = the sum over the exact picks of (position under score - position under similarity).
- p: two-sided, the share of label sets with |T*| >= |T| when each group's exact picks are a
  uniformly random subset of the group of the same size. Exact enumeration when the product of
  the groups' subset counts is LIMIT or fewer, else LIMIT draws from random.Random(SEED).
- Description only: exact picks in the first half of their group (position under 0.5) under
  each order, and the Mann-Whitney U of the best look-alike ratio (the similarity capture's),
  exact picks against the others.

Run once, as the pre-registration says: `uv run --frozen python -m reverseapoc.orderperm --score
FILE --similarity FILE --run RUN [--log progress/attempts.jsonl]`; it prints one JSON document.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import sys
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

from reverseapoc import stats
from reverseapoc.attempt import ATTEMPT_LOG

Key = tuple[str, int]
Group = tuple[int, int]  # (pass, tier)
LIMIT = 100_000
SEED = 20261209
ALPHA = 0.05
_TOLERANCE = 1e-9  # |T*| >= |T| on sums of float positions


class OrderPermError(ValueError):
    """A capture or log that cannot be analysed."""


def positions(doc: Mapping) -> dict[Key, tuple[Group, float]]:
    """Each tiered pick of a capture: its (pass, tier) group and its position within it."""
    groups: dict[Group, list[Key]] = {}
    for pick in doc["picks"]:
        if "tier" not in pick:
            continue
        key = (pick["exe"], int(pick["start"], 16))
        groups.setdefault((pick["pass"], pick["tier"]), []).append(key)
    return {key: (group, index / (len(keys) - 1) if len(keys) > 1 else 0.0)
            for group, keys in groups.items() for index, key in enumerate(keys)}  # fmt: skip


def statistic(exact: Iterable[Key], score: Mapping, similarity: Mapping) -> float:
    return sum(score[key][1] - similarity[key][1] for key in exact)


def _sets(groups: Mapping[Group, Sequence[Key]], exact: set[Key]) -> list[tuple[list[Key], int]]:
    return [(list(keys), sum(key in exact for key in keys)) for keys in groups.values()]


def permutation_p(groups: Mapping[Group, Sequence[Key]], diffs: Mapping[Key, float],
                  exact: set[Key]) -> tuple[float, str]:  # fmt: skip
    """(p, "exact" or "sampled") for T over `exact`, permuting within each group."""
    observed = abs(sum(diffs[key] for key in exact))
    sets = _sets(groups, exact)
    total = math.prod(math.comb(len(keys), k) for keys, k in sets)
    if total <= LIMIT:
        choices = [itertools.combinations(keys, k) for keys, k in sets]
        hits = sum(_extreme(chosen, diffs, observed) for chosen in itertools.product(*choices))
        return hits / total, "exact"
    rng = random.Random(SEED)
    hits = sum(_extreme([rng.sample(keys, k) for keys, k in sets], diffs, observed)
               for _ in range(LIMIT))  # fmt: skip
    return hits / LIMIT, "sampled"


def _extreme(chosen: Iterable[Iterable[Key]], diffs: Mapping[Key, float], observed: float) -> bool:
    return abs(sum(diffs[key] for part in chosen for key in part)) >= observed - _TOLERANCE


def decision(t: float, p: float) -> str:
    if p >= ALPHA:
        return "no difference shown"
    return "support for similarity order" if t > 0 else "against similarity order"


def mann_whitney_u(exact: Sequence[float], other: Sequence[float]) -> float:
    """Pairs (exact, other) where the exact pick's value is higher, a tie counting half."""
    return sum(1.0 if a > b else 0.5 if a == b else 0.0 for a in exact for b in other)


def _ratios(doc: Mapping) -> dict[Key, float]:
    return {(pick["exe"], int(pick["start"], 16)): pick["similarity"]
            for pick in doc["picks"] if pick.get("similarity") is not None}  # fmt: skip


def analyse(score_doc: Mapping, similarity_doc: Mapping, finished: Mapping[Key, bool]) -> dict:
    score, similarity = positions(score_doc), positions(similarity_doc)
    both = score.keys() & similarity.keys()
    moved = sorted(key for key in both if score[key][0] != similarity[key][0])
    if moved:
        raise OrderPermError(f"the captures put {len(moved)} picks in another (pass, tier) group, "
                             f"first {moved[0][0]} 0x{moved[0][1]:08X}: not one state")
    keys = sorted(key for key in finished if key in both)
    exact = {key for key in keys if finished[key]}
    groups: dict[Group, list[Key]] = {}
    for key in keys:
        groups.setdefault(score[key][0], []).append(key)
    diffs = {key: score[key][1] - similarity[key][1] for key in keys}
    t = statistic(exact, score, similarity)
    p, method = permutation_p(groups, diffs, exact)
    ratios = _ratios(similarity_doc)
    return {
        "analysed": len(keys), "exact": len(exact), "groups": len(groups),
        "left_out": {"not_in_both_captures": sum(key not in both for key in finished),
                     "unfinished": len(both - finished.keys())},
        "T": t, "p": p, "method": method, "seed": SEED, "draws_or_sets": LIMIT,
        "decision": decision(t, p),
        "first_half": {"score": sum(score[key][1] < 0.5 for key in exact),
                       "similarity": sum(similarity[key][1] < 0.5 for key in exact)},
        "mann_whitney": {
            "u": mann_whitney_u([ratios[k] for k in keys if k in exact and k in ratios],
                                [ratios[k] for k in keys if k not in exact and k in ratios]),
            "exact_with_ratio": sum(k in ratios for k in exact),
            "other_with_ratio": sum(k in ratios for k in keys if k not in exact)},
    }  # fmt: skip


def _finished(log: Path, run: str) -> dict[Key, bool]:
    records, _ = stats.apply_errata(stats.read_attempts(log),
                                    stats.read_errata(log.parent / stats.ERRATA))  # fmt: skip
    return stats._run_outcomes(records, run).exact


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m reverseapoc.orderperm")
    parser.add_argument("--score", type=Path, required=True)
    parser.add_argument("--similarity", type=Path, required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--log", type=Path, default=Path(ATTEMPT_LOG))
    args = parser.parse_args(argv)
    try:
        score = json.loads(args.score.read_text(encoding="utf-8"))
        similarity = json.loads(args.similarity.read_text(encoding="utf-8"))
        doc = analyse(score, similarity, _finished(args.log, args.run))
    except (OSError, ValueError, KeyError) as exc:  # StatsError and OrderPermError included
        print(f"orderperm: {exc}", file=sys.stderr)
        return 2
    doc = {"run": args.run, "captures": {"score": str(args.score),
                                         "similarity": str(args.similarity)}, **doc}  # fmt: skip
    print(json.dumps(doc, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
