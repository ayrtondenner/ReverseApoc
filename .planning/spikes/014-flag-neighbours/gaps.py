"""Spike 014: what lies between consecutive rows of the units the 25 proposals touch.

For each unit, every row pair (functions.csv order) gets a gap kind:
- `none`: the next row starts where this one ends;
- `filler`: the gap decodes exactly to Watcom alignment filler (`x86.is_alignment_filler`),
  which wcc386 emits inside one object when the next function is aligned;
- `zero`: the gap is all zero bytes, which wcc386 never emits between two functions of one
  object, so it reads as the linker's padding between two objects (an object boundary);
- `code+zero`: code no row covers, holding a run of 4+ zero bytes (a possible object end);
- `other`: anything else.
A new possible object starts after every `zero` and `code+zero` gap.
Counts only, then per proposal the gap kinds between the hit(s) and the broken sibling(s).
Reads only; prints no bytes.

    uv run --no-project python -I .planning/spikes/014-flag-neighbours/gaps.py
"""

import csv
import sys
import tomllib
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(_ROOT / "tools"), str(_ROOT / ".venv" / "Lib" / "site-packages")]
from reverseapoc import le, x86  # noqa: E402

# proposal -> (hit rows, broken matched sibling rows), from table.py's output
CASES = {
    "F-0013": (["func_00079FE0", "func_0007A0A0"], []),
    "F-0021": (["func_00012310"], ["func_000126E0"]),
    "F-0073": (["func_00041660"], ["func_00041720"]),
    "F-0085": (["func_00050C90"], ["func_00050D00"]),
    "F-0095": (["func_000B01D0"], ["func_000AFDD0", "func_000AFDE0"]),
    "F-0097": (["func_00010DB0"], ["func_00010D80"]),
    "F-0098": (["func_0001EC70", "func_0001EC20"], ["func_0001F1F0"]),
    "F-0116": (["func_000BAC50"], ["func_000B9F40", "func_000B9F60"]),
    "F-0119": (["func_000383F0"], ["func_00038510"]),
    "F-0121": (["func_0004E3B0"], ["func_0004E2F0"]),
    "F-0127": (["func_000AB5F0"], ["func_000AB6D0"]),
    "F-0136": (["func_0005D1B0"], ["func_0005C940"]),
    "F-0007": (["func_000213A0"], ["func_00021370"]),
    "F-0026": (["func_00050EA0", "func_00051110", "func_000510D0"], ["func_00050F50"]),
    "F-0124": (
        ["func_0005F110", "func_0005F3E0"],
        ["func_0005EDA0", "func_0005EDB0", "func_0005F3B0"],
    ),
}


def kind(flat: bytearray, a: int, b: int) -> str:
    if a == b:
        return "none"
    gap = bytes(flat[a:b])
    if not any(gap):
        return "zero"
    insns = list(x86.decode(gap, a))
    if sum(i.size for i in insns) == len(gap) and all(i.is_alignment_filler for i in insns):
        return "filler"
    if bytes(4) in gap:  # uncovered code with a zero run in it: a possible object end inside
        return "code+zero"
    return "other"


def main() -> None:
    queue = tomllib.loads((_ROOT / "config/cflags-proposals.toml").read_text())["proposal"]
    byid = {p["id"]: p for p in queue}
    for pid, (hits, sibs) in CASES.items():
        p = byid[pid]
        exe = p["exe"]
        image = le.LE((_ROOT / "orig" / f"{exe.upper()}.EXE").read_bytes())
        flat = image.load_flat()
        lines = (_ROOT / f"config/{exe}/functions.csv").read_text().splitlines()
        rows = sorted(
            (int(r["start"], 16), int(r["end"], 16), r["name"])
            for r in csv.DictReader(ln for ln in lines if not ln.startswith("#"))
            if r["unit"] == p["unit"]
        )
        kinds = [kind(flat, e, s2) for (_, e, _), (s2, _, _) in zip(rows, rows[1:], strict=False)]
        # object index of each row: a new object after every zero gap
        obj, idx = 0, {}
        for k, (_, _, name) in enumerate(rows):
            if k and kinds[k - 1] in ("zero", "code+zero"):
                obj += 1
            idx[name] = obj
        counts = {k: kinds.count(k) for k in ("none", "filler", "zero", "code+zero", "other")}
        hit_objs = sorted({idx[h] for h in hits if h in idx})
        sib_objs = sorted({idx[s] for s in sibs if s in idx})
        split = "SEPARATE" if sibs and not set(hit_objs) & set(sib_objs) else "shared"
        print(f"{pid} {exe}/{p['unit']} rows={len(rows)} gaps={counts} objects={obj + 1} "
              f"hit_obj={hit_objs} sibling_obj={sib_objs} -> {split}")
        for k, (_, e, name) in enumerate(rows[:-1]):
            if kinds[k] in ("other", "code+zero"):
                ins = [i.mnemonic for i in x86.decode(bytes(flat[e:rows[k + 1][0]]), e)]
                zeros = bytes(flat[e:rows[k + 1][0]]).count(0)
                print(f"    other gap after {name}: {rows[k + 1][0] - e} B, {zeros} zero B, "
                      f"insns {' '.join(ins[:8])}")


if __name__ == "__main__":
    main()
