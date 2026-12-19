"""Spike 016: one line per `reverseapoc check --json` file for one function.

Usage (from the clone): uv run --no-project python -I \
    .planning/spikes/016-near-miss-region-stitching/summarize_check.py FUNC FILE...
Prints exit-relevant verdicts, objdiff percent, differing bytes, regions and length only.
"""

import json
import sys
from pathlib import Path


def main() -> None:
    func = sys.argv[1]
    for name in sys.argv[2:]:
        path = Path(name)
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"{path.name}: unreadable ({exc.__class__.__name__})")
            continue
        for fn in doc.get("functions") or []:
            if fn.get("name") != func:
                continue
            b, r = fn.get("bytes") or {}, fn.get("reloc") or {}
            print(f"{path.name}: objdiff {fn.get('objdiff_percent')} size {fn.get('size')} "
                  f"bytes_ok {b.get('ok')} differing {b.get('differing')} "
                  f"regions {b.get('regions')} first {b.get('first_va')} reloc_ok {r.get('ok')}")


if __name__ == "__main__":
    main()
