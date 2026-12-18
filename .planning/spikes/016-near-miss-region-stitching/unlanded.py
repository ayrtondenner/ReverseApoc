"""Spike 016: functions some saved check got fully exact while status.csv says not matched.

Read-only over the main checkout given as argv[1]; writes unlanded.csv next to this script.
Never prints bytes, disassembly or check `window` fields.
"""

import csv
import json
import os
import re
import sys
from pathlib import Path

DEFAULT_FLAGS = ["-4r", "-s", "-fpi"]
LANDED = {"matched", "landed"}
FUNC_RE = re.compile(r"^func_([0-9A-Fa-f]{8})$")
CHECK_RE = re.compile(r"^\d+\.json$")
# view/ holds a copy of the source tree per attempt; checks never live under these.
PRUNE = {"view", ".git", "src", "include", "build", "asm", "orig", "third_party"}


def norm_va(v):
    if isinstance(v, int):
        return v
    return int(str(v), 16) if str(v).lower().startswith("0x") else int(str(v), 16)


def is_exact(fn):
    reloc = fn.get("reloc") or {}
    byts = fn.get("bytes") or {}
    pct = fn.get("objdiff_percent")
    return (
        pct is not None
        and float(pct) == 100.0
        and reloc.get("ok") is True
        and byts.get("ok") is True
        and byts.get("differing", 1) == 0
    )


def flags_of(check):
    f = check.get("flags")
    if isinstance(f, str):
        return f.split()
    return list(f or [])


def load_status(main):
    out = {}
    for exe in ("ufo2p", "tacp"):
        path = main / "config" / exe / "status.csv"
        with path.open(encoding="utf-8") as fh:
            rows = [ln for ln in fh if not ln.startswith("#")]
        for row in csv.DictReader(rows):
            out[(exe, norm_va(row["start"]))] = row
    return out


def load_attempts(main):
    recs = {}
    path = main / "progress" / "attempts.jsonl"
    with path.open(encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            try:
                r = json.loads(ln)
            except json.JSONDecodeError:
                continue
            run = r.get("run") or r.get("run_id")
            va = r.get("va") or r.get("start")
            exe = r.get("exe")
            if run is None or va is None:
                continue
            try:
                key = (str(run), str(exe).lower() if exe else None, norm_va(va))
            except ValueError:
                continue
            recs.setdefault(key, []).append(r)
    return recs


def main():
    main_dir = Path(sys.argv[1])
    driver = main_dir / "build" / "driver"
    status = load_status(main_dir)
    attempts = load_attempts(main_dir)
    scanned = 0
    bad = 0
    target_hits = {}
    sibling_hits = {}
    layouts = {}
    for root, dirs, files in os.walk(driver):
        dirs[:] = [d for d in dirs if d not in PRUNE]
        rp = Path(root)
        if rp.name != "checks":
            continue
        parts = rp.relative_to(driver).parts
        func_part = next((p for p in parts if FUNC_RE.match(p)), None)
        att_part = next((p for p in parts if p.startswith("attempt-")), None)
        layouts[len(parts)] = layouts.get(len(parts), 0) + 1
        run = parts[0]
        for name in files:
            if not CHECK_RE.match(name):
                continue
            scanned += 1
            if scanned % 2000 == 0:
                print(f"progress {scanned}", file=sys.stderr, flush=True)
            try:
                check = json.loads((rp / name).read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                bad += 1
                continue
            exe = str(check.get("exe", "")).lower()
            flags = flags_of(check)
            target_va = int(FUNC_RE.match(func_part).group(1), 16) if func_part else None
            for fn in check.get("functions") or []:
                if not is_exact(fn):
                    continue
                try:
                    va = norm_va(fn.get("va"))
                except (TypeError, ValueError):
                    continue
                row = status.get((exe, va))
                st = row["status"] if row else "(absent)"
                if st in LANDED:
                    continue
                hit = {
                    "run": run,
                    "attempt": att_part,
                    "check": name[:-5],
                    "flags": " ".join(flags),
                    "default": flags == DEFAULT_FLAGS,
                    "unit": check.get("unit"),
                    "size": fn.get("size"),
                    "name": fn.get("name"),
                }
                bucket = target_hits if va == target_va else sibling_hits
                bucket.setdefault((exe, va), []).append(hit)
    out_rows = []
    for kind, bucket in (("target", target_hits), ("sibling", sibling_hits)):
        for (exe, va), hits in sorted(bucket.items()):
            row = status.get((exe, va)) or {}
            for h in hits:
                recs = attempts.get((h["run"], exe, va)) or attempts.get((h["run"], None, va)) or []
                outc = ";".join(
                    f"a{r.get('attempt')}:{r.get('outcome')}/{r.get('abort_reason')}"
                    for r in recs
                )
                out_rows.append(
                    {
                        "kind": kind,
                        "exe": exe,
                        "va": f"0x{va:08X}",
                        "name": h["name"],
                        "size": h["size"],
                        "unit": h["unit"],
                        "status": row.get("status", "(absent)"),
                        "best": row.get("best_percent", ""),
                        "run": h["run"],
                        "attempt": h["attempt"],
                        "check": h["check"],
                        "flags": h["flags"],
                        "default_flags": h["default"],
                        "outcome": outc,
                    }
                )
    out = Path(__file__).with_name("unlanded.csv")
    with out.open("w", newline="", encoding="utf-8") as fh:
        cols = list(out_rows[0].keys()) if out_rows else ["kind"]
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(out_rows)
    print(f"checks scanned={scanned} unreadable={bad} layouts(depth:count)={layouts}")
    print(f"attempt records keyed={len(attempts)}")
    print(f"target functions={len(target_hits)} sibling functions={len(sibling_hits)}")
    for r in out_rows:
        print(",".join(str(r[c]) for c in r))


if __name__ == "__main__":
    main()
