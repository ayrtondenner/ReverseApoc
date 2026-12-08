"""Spike 014: is a sibling's "ours is longer than the row" only the original's own filler?

For each named public in one compiled unit, compares our extent (public offset to the next
public, or the segment end) with its functions.csv row in the original LE. Prints booleans and
lengths only, never bytes:

- code: our first row-length bytes equal the row outside every fixup field (ours and the LE's);
- surplus: how many bytes ours runs past the row, and whether they decode as alignment filler;
- gap: the original's bytes after the row, as many as our surplus, equal our surplus, hold no
  LE fixup, and end where the next row starts on a 16-byte boundary.

    uv run --no-project python -I .planning/spikes/014-flag-neighbours/filler_tail.py \
        EXE OBJ FUNCS NAME...

(`--no-project -I`: the only script form the drive hook allows while a drive runs, so tools/
and the clone's .venv site-packages, for capstone, are put on the path by hand.)
"""

import csv
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(_ROOT / "tools"), str(_ROOT / ".venv" / "Lib" / "site-packages")]
from reverseapoc import le, omf, x86  # noqa: E402


def main() -> int:
    exe, obj, funcs, names = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4:]
    image = le.LE(exe.read_bytes())
    flat = image.load_flat()
    fixed = {fx.src_va + i for fx in image.fixups() for i in range(fx.size)}
    lines = [ln for ln in funcs.read_text().splitlines() if not ln.startswith("#")]
    rows = sorted(
        (int(r["start"], 16), int(r["end"], 16), r["name"]) for r in csv.DictReader(lines)
    )
    module = omf.read_object(obj.read_bytes())
    code = next(s for s in module.segments if s.is_code)
    pubs = sorted(
        (p.offset, p.name.rstrip("_")) for p in module.publics if p.segment_index == code.index
    )
    bad = 0
    for arg in names:  # NAME, or PUBLIC=ROWNAME for a renamed function
        pub, _, name = arg.partition("=")
        name = name or pub
        i = next(k for k, (_, n) in enumerate(pubs) if n == pub)
        off = pubs[i][0]
        end = pubs[i + 1][0] if i + 1 < len(pubs) else code.length
        ours = code.data[off:end]
        start, rend = next((s, e) for s, e, n in rows if n == name)
        nxt = next(s for s, _, _ in rows if s > start)
        rlen = rend - start
        mask = {start + o - off for o in code.mask if off <= o < end}
        same = all(
            ours[k] == flat[start + k] for k in range(min(rlen, len(ours)))
            if start + k not in mask and start + k not in fixed
        )
        surplus = ours[rlen:]
        filler = all(ins.is_alignment_filler for ins in x86.decode(surplus, rend))
        filler = filler and sum(ins.size for ins in x86.decode(surplus, rend)) == len(surplus)
        gap = bytes(flat[rend:rend + len(surplus)])
        gins = list(x86.decode(gap, rend))
        gfill = all(g.is_alignment_filler for g in gins) and sum(g.size for g in gins) == len(gap)
        ok = (
            same and len(surplus) > 0 and filler and gap == surplus
            and not any(v in fixed for v in range(rend, rend + len(surplus)))
            and (start + len(ours)) % 16 == 0 and start + len(ours) == nxt
        )
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} {name} row={rlen} ours={len(ours)} code_equal={same} "
              f"surplus={len(surplus)} surplus_filler={filler} gap_filler={gfill} "
              f"gap_insns={len(gins)}/{len(list(x86.decode(surplus, rend)))} "
              f"gap_equal={gap == surplus} ends_at_next_row={start + len(ours) == nxt} "
              f"aligned={(start + len(ours)) % 16 == 0}")
        if not gfill:
            print("    gap mnemonics: " + "; ".join(g.mnemonic for g in gins))
    print("ALL PASS" if not bad else f"{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
