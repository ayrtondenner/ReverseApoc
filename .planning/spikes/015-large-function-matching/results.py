"""Spike 015: per-pick and per-arm results from the committed attempt log.

Usage: uv run python .planning/spikes/015-large-function-matching/results.py
Reads progress/attempts.jsonl (records of the three spike runs) and picks.csv beside this script.
Prints addresses, outcomes, percents, checks, minutes and tokens only, never game bytes.
"""

import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RUNS = {
    "sol": "20261215-s015-sol", "sonnet": "20261215-s015-sonnet", "terra": "20261215-s015-terra",
    # round 2: the same picks with the earlier best C kept (2d4802ca), minus the landed 0x0005CA80
    "sol2": "20261215-s015r-sol", "sonnet2": "20261215-s015r-sonnet",
    "terra2": "20261215-s015r-terra",
}
COLUMNS = ("sol", "sol2", "terra", "terra2")
EXACT = {"HOLD_EXACT", "MATCHED", "LANDED"}
BEST_C = "earlier best C"


def attempts() -> dict[str, dict[tuple[str, str], dict]]:
    by_run: dict[str, dict[tuple[str, str], dict]] = {arm: {} for arm in RUNS}
    wanted = {run: arm for arm, run in RUNS.items()}
    for line in (REPO / "progress" / "attempts.jsonl").read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        if rec.get("kind") == "attempt" and rec.get("run") in wanted:
            by_run[wanted[rec["run"]]][(rec["exe"], rec["start"])] = rec
    return by_run


def cell(rec: dict | None) -> str:
    if rec is None:
        return "-"
    best = (rec.get("check") or {}).get("best_percent")
    if rec["outcome"] in EXACT:
        mark = "EXACT"
    else:
        mark = f"{best:.2f}" if best is not None else rec["outcome"]
    return f"{mark} ({(rec.get('check') or {}).get('runs')} ch)"


def main() -> None:
    picks = list(csv.DictReader((HERE / "picks.csv").open(encoding="utf-8")))
    runs = attempts()
    print("| Pick | Stratum | Size | Earlier best | Sol r1 | Sol r2 | Terra r1 | Terra r2 |")
    print("|---|---|---|---|---|---|---|---|")
    for p in picks:
        key = (p["exe"], p["start"])
        cells = [cell(runs[arm].get(key)) for arm in COLUMNS]
        print(f"| {p['exe']} {p['start']} | {p['stratum']} | {p['size']} | {p['best_percent']} | "
              + " | ".join(cells) + " |")
    print()
    for arm, recs in runs.items():
        done = list(recs.values())
        exact = [r for r in done if r["outcome"] in EXACT]
        sizes = {(p["exe"], p["start"]): int(p["size"]) for p in picks}
        earlier = {(p["exe"], p["start"]): float(p["best_percent"]) for p in picks}
        # picks.csv holds the earlier best to 2 decimals, so compare at 2 decimals
        moves = [round(((r.get("check") or {}).get("best_percent") or 0) - earlier[k], 2)
                 for k, r in recs.items() if r["outcome"] not in EXACT]
        up = sum(1 for m in moves if m > 0)
        down = sum(1 for m in moves if m < 0)
        same = sum(1 for m in moves if m == 0)
        cut = sum(1 for r in done if BEST_C in (r.get("truncated") or []))
        exact_bytes = sum(sizes[k] for k, r in recs.items() if r["outcome"] in EXACT)
        print(f"{arm}: sessions {len(done)}, exact {len(exact)} ({exact_bytes} B), "
              f"best up {up}, down {down} (equal to 2 decimals: {same}), "
              f"earlier best C cut {cut}/{len(done)}, "
              f"checks {sum((r.get('check') or {}).get('runs') or 0 for r in done)}, "
              f"minutes {sum(r.get('seconds') or 0 for r in done) / 60:.0f}, "
              f"input tokens {sum(r['tokens']['input'] for r in done)}, "
              f"output tokens {sum(r['tokens']['output'] for r in done)}")


if __name__ == "__main__":
    main()
