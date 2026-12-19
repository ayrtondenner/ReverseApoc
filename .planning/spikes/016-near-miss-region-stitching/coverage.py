"""Spike 016: region-board coverage of Tier 1 near-miss rows of 256 B and up, over every check.

Row set A: spike 015's picks-r2.txt, checks of runs 20261215-s015* and 20261216-s015r*.
Row set B: Tier 1 must-match rows of 256-1023 B, partial, status.csv best >= 80% (spike 015's
picks.py near-miss stratum), checks of every run under build/driver.

For each row and each saved check (checks/NNNN.json with bytes.regions, as attempt.py's board
reads them): the regions (one per 0x100 bytes from the row start), which are exact in at least one
check, whether every region is ("coverable"), the best single check, and length evidence: our
length against the row's, and where a check's code first shifts against the original (from its
NNNN.diff.json run addresses), to test whether a region can be exact past a shift.

Usage (from the clone): uv run --no-project python -I \
    .planning/spikes/016-near-miss-region-stitching/coverage.py <main checkout>
Writes coverage.csv beside itself. Addresses, sizes, counts and percents only, never game bytes.
"""

import csv
import json
import sys
from fnmatch import fnmatch
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
S015 = REPO / ".planning" / "spikes" / "015-large-function-matching"
REGION = 0x100
SET_A_RUNS = ("20261215-s015*", "20261216-s015r*")


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def set_b() -> list[tuple[str, int, int, float]]:
    sys.path.insert(0, str(S015))
    import picks  # noqa: PLC0415  (spike 015's selection, reused as is)

    return sorted(picks.candidates()["near-miss-256"])


def set_a() -> list[tuple[str, int]]:
    out = []
    for line in (S015 / "picks-r2.txt").read_text(encoding="utf-8").splitlines():
        if line.strip():
            exe, start = line.split()
            out.append((exe, int(start, 16)))
    return out


def sizes_and_best() -> dict[tuple[str, int], tuple[int, float]]:
    out = {}
    for exe in ("ufo2p", "tacp"):
        best = {int(r["start"], 16): float(r["best_percent"] or 0)
                for r in rows(REPO / "config" / exe / "status.csv")}
        for r in rows(REPO / "config" / exe / "functions.csv"):
            start = int(r["start"], 16)
            out[(exe, start)] = (int(r["end"], 16) - start, best.get(start, 0.0))
    return out


def first_shift(diff_path: Path, start: int) -> int | None:
    """Original offset of the first differing run after which our addresses no longer line up
    with the original's (a run with both sides non-empty whose first addresses differ gives the
    shift before it; between runs the bytes are equal, so the shift holds). None: no shift seen."""
    if not diff_path.is_file():
        return None
    try:
        doc = json.loads(diff_path.read_text(encoding="utf-8", errors="replace"))
    except ValueError:
        return None
    last_orig = None
    for run in doc.get("runs", []):
        ours, orig = run.get("ours") or [], run.get("original") or []
        if ours and orig:
            o, t = int(ours[0]["va"], 16), int(orig[0]["va"], 16)
            if o != t:
                return (last_orig if last_orig is not None else t) - start
        if orig:
            last_orig = int(orig[0]["va"], 16)
        elif ours:
            last_orig = int(ours[0]["va"], 16)
    return None


def aligned_dirty(diff_path: Path, start: int, n_regions: int) -> set[int] | None:
    """The regions (by original offset) that a differing run of NNNN.diff.json touches, with the
    runs aligned by instruction (difflib, as classify.diff_runs saved them), so a length change
    early does not dirty every later region. An ours-only run is placed at its address minus the
    last known shift. None: no diff saved, or not a whole diff."""
    if not diff_path.is_file():
        return None
    try:
        doc = json.loads(diff_path.read_text(encoding="utf-8", errors="replace"))
    except ValueError:
        return None
    if not doc.get("whole"):
        return None
    dirty: set[int] = set()
    shift = 0
    for run in doc.get("runs", []):
        ours, orig = run.get("ours") or [], run.get("original") or []
        if ours and orig:
            shift = int(ours[0]["va"], 16) - int(orig[0]["va"], 16)
        points = [int(i["va"], 16) - start for i in orig]
        points += [int(i["va"], 16) - start - shift for i in ours] if not orig else []
        dirty.update(min(max(p, 0) // REGION, n_regions - 1) for p in points)
    return dirty


def checks_for(driver: Path, runs: list[str], exe: str, start: int):
    name = f"func_{start:08X}"
    for run in runs:
        fdir = driver / run / exe / name
        if not fdir.is_dir():
            continue
        for adir in sorted(fdir.glob("attempt-*")):
            cdir = adir / "checks"
            if not cdir.is_dir():
                continue
            for path in sorted(cdir.glob("[0-9][0-9][0-9][0-9].json")):
                try:
                    doc = json.loads(path.read_text(encoding="utf-8", errors="replace"))
                except ValueError:
                    continue
                for fn in doc.get("functions") or []:
                    if fn.get("name") == name:
                        yield f"{run}/{adir.name}/{path.stem}", path, fn


def analyse(driver: Path, runs: list[str], exe: str, start: int, size: int, best: float,
            label: str) -> dict:
    n_regions = -(-size // REGION)
    owners: list[list[str]] = [[] for _ in range(n_regions)]
    closest = [None] * n_regions
    checks = no_regions = same_len = 0
    best_single = (-1, 0.0, "")
    best_pct = 0.0
    exact_after_shift = exact_regions_total = 0
    aligned = [False] * n_regions
    no_diff = hidden = with_shape = 0
    for key, path, fn in checks_for(driver, runs, exe, start):
        checks += 1
        regions = (fn.get("bytes") or {}).get("regions")
        pct = fn.get("objdiff_percent") or 0.0
        best_pct = max(best_pct, pct)
        if not isinstance(regions, list):
            no_regions += 1
            continue
        # shape (newer checks) gives both code lengths without filler; else check's size field
        shape = fn.get("shape") or {}
        if shape:
            with_shape += 1
            same_len += shape["ours"]["length"] == shape["original"]["length"]
        else:
            same_len += fn.get("size") == size
        diff_path = path.with_name(path.stem + ".diff.json")
        shift = first_shift(diff_path, start)
        if (fn.get("bytes") or {}).get("ok") is True:
            dirty: set[int] | None = set()
        else:
            dirty = aligned_dirty(diff_path, start, n_regions)
        if dirty is None:
            no_diff += 1
        else:
            for i in range(n_regions):
                if i not in dirty:
                    aligned[i] = True
                    hidden += regions[i] != 0 if i < len(regions) else 0
        exact = 0
        for i in range(n_regions):
            count = regions[i] if i < len(regions) else 0
            if closest[i] is None or count < closest[i]:
                closest[i] = count
            if count == 0:
                exact += 1
                owners[i].append(key)
                exact_regions_total += 1
                if shift is not None and i * REGION >= shift:
                    exact_after_shift += 1
        if (exact, pct) > best_single[:2]:
            best_single = (exact, pct, key)
    covered = sum(1 for o in owners if o)
    return {
        "set": label, "exe": exe, "start": f"0x{start:08X}", "size": size,
        "status_best": f"{best:.2f}", "runs_with_checks": len({o.split('/')[0]
                                                               for ow in owners for o in ow}),
        "checks": checks, "checks_without_regions": no_regions,
        "checks_same_length": same_len, "regions": n_regions, "regions_exact_somewhere": covered,
        "coverable": covered == n_regions and checks > no_regions,
        "missing": " ".join(str(i) for i, o in enumerate(owners) if not o),
        "closest_missing": " ".join(f"{i}:{closest[i]}" for i, o in enumerate(owners)
                                    if not o and closest[i] is not None),
        "best_single_exact_regions": max(best_single[0], 0),
        "best_single_exact_pct": f"{100 * max(best_single[0], 0) / n_regions:.0f}",
        "best_single_objdiff": f"{best_single[1]:.2f}", "best_single_check": best_single[2],
        "best_objdiff_any": f"{best_pct:.2f}",
        "exact_region_hits": exact_regions_total, "exact_hits_past_shift": exact_after_shift,
        "checks_with_shape": with_shape, "checks_without_diff": no_diff,
        "aligned_clean_regions": sum(aligned),
        "aligned_coverable": all(aligned), "clean_but_not_exact_hits": hidden,
        "owners": " | ".join(f"{i}:{','.join(o[:3])}{'+' if len(o) > 3 else ''}"
                             for i, o in enumerate(owners) if o),
    }


def main() -> None:
    driver = Path(sys.argv[1]) / "build" / "driver"
    all_runs = sorted(p.name for p in driver.iterdir() if p.is_dir())
    a_runs = [r for r in all_runs if any(fnmatch(r, pat) for pat in SET_A_RUNS)]
    info = sizes_and_best()
    out = []
    for exe, start in set_a():
        size, best = info[(exe, start)]
        out.append(analyse(driver, a_runs, exe, start, size, best, "A"))
    for exe, start, size, best in set_b():
        out.append(analyse(driver, all_runs, exe, start, size, best, "B"))
    with (HERE / "coverage.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print("set exe   start       size best  chk noR sameL reg cov  bestS  bestS%  missing")
    for r in out:
        print(f"{r['set']}   {r['exe']:<5} {r['start']} {r['size']:>4} {r['status_best']:>6} "
              f"{r['checks']:>4} {r['checks_without_regions']:>3} {r['checks_same_length']:>4} "
              f"{r['regions']:>3} {r['regions_exact_somewhere']:>3} "
              f"{'Y' if r['coverable'] else '-'}  {r['best_single_exact_regions']:>2} "
              f"{r['best_single_objdiff']:>6}  {r['missing']} ({r['closest_missing']})  "
              f"aligned {r['aligned_clean_regions']}/{r['regions']} "
              f"hidden {r['clean_but_not_exact_hits']} noDiff {r['checks_without_diff']}")
    for label in ("A", "B"):
        sel = [r for r in out if r["set"] == label]
        dist: dict[str, int] = {}
        for r in sel:
            k = f"{r['regions_exact_somewhere']}/{r['regions']}"
            dist[k] = dist.get(k, 0) + 1
        print(f"set {label}: {len(sel)} rows, coverable {sum(r['coverable'] for r in sel)}, "
              f"missing one region {sum(1 for r in sel if r['regions'] - r['regions_exact_somewhere'] == 1)}, "  # noqa: E501
              f"no checks {sum(1 for r in sel if r['checks'] == 0)}, "
              f"exact hits {sum(r['exact_region_hits'] for r in sel)} "
              f"(past a shift {sum(r['exact_hits_past_shift'] for r in sel)}); "
              f"aligned-coverable {sum(r['aligned_coverable'] for r in sel)}, "
              f"regions clean by instruction alignment but not exact on the 0x100 grid "
              f"{sum(r['clean_but_not_exact_hits'] for r in sel)}, "
              f"checks {sum(r['checks'] for r in sel)} "
              f"(without a whole diff {sum(r['checks_without_diff'] for r in sel)}, "
              f"with shape {sum(r['checks_with_shape'] for r in sel)}, "
              f"same code length as the original {sum(r['checks_same_length'] for r in sel)}); "
              f"coverage {dict(sorted(dist.items()))}")


if __name__ == "__main__":
    main()
