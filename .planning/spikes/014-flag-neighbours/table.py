"""Spike 014: one row per broken function for the 25 sibling-blocked flag proposals.

Reads config/cflags-proposals.toml, config/<exe>/functions.csv and status.csv from the clone,
and each proposal's regate log (build/flags/<id>/regate.json) from the checkout. Status is
looked up by start address, because readability renames change status.csv names. Prints a
markdown table, then one line per proposal on whether its hits are already matched. Reads only.

    uv run --no-project python -I table.py <checkout> <clone>
"""

import csv
import json
import sys
import tomllib
from pathlib import Path

SIBLING = [
    "F-0002", "F-0004", "F-0011", "F-0013", "F-0016", "F-0017", "F-0021", "F-0025",
    "F-0037", "F-0038", "F-0039", "F-0072", "F-0073", "F-0085", "F-0095", "F-0097",
    "F-0098", "F-0116", "F-0119", "F-0121", "F-0127", "F-0136",
]
NO_COMMON = ["F-0007", "F-0026", "F-0124"]
TINY = 32  # bytes: a row this short or shorter is "tiny"


def rows(path: Path) -> list[dict[str, str]]:
    lines = [ln for ln in path.read_text().splitlines() if not ln.startswith("#")]
    return list(csv.DictReader(lines))


def main() -> None:
    checkout, clone = Path(sys.argv[1]), Path(sys.argv[2])
    queue = tomllib.loads((clone / "config/cflags-proposals.toml").read_text())["proposal"]
    byid = {p["id"]: p for p in queue}
    start: dict[tuple[str, str], int] = {}
    size: dict[tuple[str, int], int] = {}
    status: dict[tuple[str, int], str] = {}
    for exe in ("ufo2p", "tacp"):
        for r in rows(clone / f"config/{exe}/functions.csv"):
            a = int(r["start"], 16)
            start[(exe, r["name"])] = a
            size[(exe, a)] = int(r["end"], 16) - a
        for r in rows(clone / f"config/{exe}/status.csv"):
            a = int(r["start"], 16)
            renamed = f" as {r['name']}" if r["name"][:5] != "func_" else ""
            status[(exe, a)] = r["status"] + renamed

    def desc(exe: str, name: str, va: str | None = None) -> tuple[int, str]:
        a = int(va, 16) if va else start.get((exe, name), -1)
        return size.get((exe, a), -1), status.get((exe, a), "unattempted")

    print("| ID | Unit | Base -> rule | Hit(s) (row B) | Variant | Broken function (row B, status)"
          " | objdiff % | B differ | Tiny | First problem |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    moot = []
    for pid in SIBLING + NO_COMMON:
        p = byid[pid]
        exe = p["exe"]
        hits = ", ".join(f"{f[5:]} ({desc(exe, f)[0]})" for f in p["functions"])
        hitstat = [desc(exe, f)[1] for f in p["functions"]]
        pairs = zip(p["functions"], hitstat, strict=True)
        moot.append(f"{pid} hits: " + ", ".join(f"{f} {s}" for f, s in pairs))
        rule = p["rule"].replace("wcc386@", "") or "(none in common)"
        base = p["base"].replace("wcc386@", "")
        log = checkout / (p.get("regate_log") or f"build/flags/{pid}/regate.json")
        head = f"| {pid} | {exe}/{p['unit']} | {base} -> {rule} | {hits} "
        if pid in NO_COMMON or not log.is_file():
            print(head + "| - | see reason | | | | |")
            continue
        data = json.loads(log.read_text())
        printed = False
        for v in data.get("variants", []):
            for fn in (v.get("check") or {}).get("functions", []):
                if fn["objdiff_percent"] == 100.0 and fn["reloc"]["ok"] and fn["bytes"]["ok"]:
                    continue
                b, st = desc(exe, fn["name"], fn["va"])
                tag = "HIT " if fn["name"] in p["functions"] else ""
                print(head + f"| {v['variant']} | {tag}{fn['name']} ({b}, {st}) | "
                      f"{fn['objdiff_percent']:.2f} | {fn['bytes']['differing']} | "
                      f"{'yes' if b <= TINY else 'no'} | "
                      f"{(fn['reloc']['problems'] or ['-'])[0][:90]} |")
                printed = True
        if not printed:
            print(head + "| - | no failing function in the log (see reason) | | | | |")
    print()
    for line in moot:
        print(line)


if __name__ == "__main__":
    main()
