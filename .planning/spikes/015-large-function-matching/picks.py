"""Spike 015: freeze the 20-pick sample of Tier 1 must-match rows of 256 B and up.

Strata (seeded, so the sample is reproducible): 10 near-miss rows of 256-1023 B (best >= 80%),
5 rows of 256-1023 B below 80%, 5 rows of 1024 B and up. Only rows with a partial status.csv row
(attempted, not matched) qualify, so every pick has an earlier best to compare against.

Usage: uv run python .planning/spikes/015-large-function-matching/picks.py
Writes picks.txt (the drive's --picks format) and picks.csv (size, best, stratum) beside itself.
Prints counts only: addresses, sizes and percents, never game bytes.
"""

import csv
import random
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SEED = 15
MUST_MATCH_ROLES = {"member", "hub"}
LARGE = 256
ONE_K = 1024
NEAR_MISS = 80.0
STRATA = (("near-miss-256", 10), ("below-80-256", 5), ("1k-plus", 5))
# Rows the 2026-12-15 dry run left out: context pack over the 24,576-byte cap (required sections
# are never cut). Redrawn from the same strata; the 1 KB+ stratum is biased to packs that fit.
OVER_CAP = {
    ("tacp", 0x000BC770), ("ufo2p", 0x00066780), ("tacp", 0x0004EC30), ("ufo2p", 0x00082160),
}
REDRAW_SEED = 1015
# The second dry run left 4 of the 5 redrawn rows out too (7 of 8 drawn 1 KB+ rows are over the
# cap). They are dropped, not redrawn: the spike runs the 16 picks whose packs fit, and the cap is
# itself a finding (README, Results).
DROPPED = {
    ("tacp", 0x00033CD0), ("ufo2p", 0x00088210), ("tacp", 0x00093630), ("tacp", 0x0009CAC0),
}


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def tier1_must_match() -> set[tuple[str, int]]:
    out = set()
    for row in rows(REPO / "config" / "mechanics-members.csv"):
        if row["role"] in MUST_MATCH_ROLES and "1" in row["tiers"].split(";"):
            out.add((row["exe"], int(row["address"], 16)))
    return out


def candidates() -> dict[str, list[tuple[str, int, int, float]]]:
    wanted = tier1_must_match()
    strata: dict[str, list[tuple[str, int, int, float]]] = {name: [] for name, _ in STRATA}
    for exe in ("ufo2p", "tacp"):
        sizes = {int(r["start"], 16): int(r["end"], 16) - int(r["start"], 16)
                 for r in rows(REPO / "config" / exe / "functions.csv")}
        for st in rows(REPO / "config" / exe / "status.csv"):
            start = int(st["start"], 16)
            if st["status"] != "partial" or (exe, start) not in wanted:
                continue
            size, best = sizes[start], float(st["best_percent"] or 0)
            if size < LARGE:
                continue
            if size >= ONE_K:
                strata["1k-plus"].append((exe, start, size, best))
            elif best >= NEAR_MISS:
                strata["near-miss-256"].append((exe, start, size, best))
            else:
                strata["below-80-256"].append((exe, start, size, best))
    return strata


def main() -> None:
    rng = random.Random(SEED)
    pool = candidates()
    picks = []
    for name, count in STRATA:
        found = sorted(pool[name])
        print(f"{name}: {len(found)} candidates, taking {count}")
        drawn = rng.sample(found, count)
        spare = [row for row in found if row not in drawn and row[:2] not in OVER_CAP]
        redraw = random.Random(REDRAW_SEED + len(picks))
        for i, row in enumerate(drawn):
            if row[:2] in OVER_CAP:
                drawn[i] = spare.pop(redraw.randrange(len(spare)))
        picks += [(name, *row) for row in drawn if row[:2] not in DROPPED]
    (HERE / "picks.txt").write_text(
        "".join(f"{exe} 0x{start:08X}\n" for _, exe, start, _, _ in picks), encoding="utf-8")
    with (HERE / "picks.csv").open("w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(["stratum", "exe", "start", "size", "best_percent"])
        for name, exe, start, size, best in picks:
            out.writerow([name, exe, f"0x{start:08X}", size, f"{best:.2f}"])
    print(f"{len(picks)} picks, {sum(p[3] for p in picks)} bytes")


if __name__ == "__main__":
    main()
