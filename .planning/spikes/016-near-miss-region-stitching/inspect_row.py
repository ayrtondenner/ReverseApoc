"""Spike 016: every check of one row, one line each (regions, length, verdicts, reloc problems).

Usage (from the clone): uv run --no-project python -I \
    .planning/spikes/016-near-miss-region-stitching/inspect_row.py <main checkout> <exe> <start>
Prints run/attempt/check ids, counts, percents and the check's own problem texts (addresses
and lengths), never game bytes.
"""

import json
import sys
from pathlib import Path


def main() -> None:
    driver = Path(sys.argv[1]) / "build" / "driver"
    exe, start = sys.argv[2], int(sys.argv[3], 16)
    name = f"func_{start:08X}"
    for fdir in sorted(driver.glob(f"*/{exe}/{name}")):
        for path in sorted(fdir.glob("attempt-*/checks/[0-9][0-9][0-9][0-9].json")):
            try:
                doc = json.loads(path.read_text(encoding="utf-8", errors="replace"))
            except ValueError:
                continue
            for fn in doc.get("functions") or []:
                if fn.get("name") != name:
                    continue
                b = fn.get("bytes") or {}
                regions = b.get("regions") or []
                if 0 not in regions and "--all" not in sys.argv:
                    continue
                reloc = fn.get("reloc") or {}
                shape = fn.get("shape") or {}
                lens = (shape.get("ours", {}).get("length"),
                        shape.get("original", {}).get("length"))
                print(f"{fdir.parts[-3]}/{path.parts[-3]}/{path.stem} size={fn.get('size')} "
                      f"shape_len={lens} objdiff={fn.get('objdiff_percent')} "
                      f"bytes_ok={b.get('ok')} differing={b.get('differing')} "
                      f"regions={regions} reloc_ok={reloc.get('ok')} "
                      f"problems={len(reloc.get('problems') or [])} "
                      f"first={(reloc.get('problems') or [''])[0][:140]}")


if __name__ == "__main__":
    main()
