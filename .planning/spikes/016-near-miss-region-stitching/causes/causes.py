"""Spike 016: sort the remaining differences of near-miss rows of 256 B and up by cause.

Usage (from the clone; the checkout is read only, a drive may be running there), with the
script's absolute path:
  uv run --no-project python -I <clone>/.planning/spikes/016-.../causes/causes.py <main checkout>

Rows: spike 015's picks-r2.txt plus every Tier 1 must-match row of 256-1023 B with a partial
status.csv row at >= 80% (spike 015 picks.py's selection). For each row the best check across
every run's attempt dirs (highest objdiff percent, then fewest differing bytes) is classed from
its diff.json (classify.diff_runs' run classes), its reloc problems and its shape line; give-up
and note texts are counted by keyword. Writes rows.csv beside itself and prints counts only:
addresses, sizes, percents and class names, never game bytes, mnemonics or operands.
"""

import csv
import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICKS = HERE.parents[1] / "015-large-function-matching" / "picks-r2.txt"
MUST_MATCH_ROLES = {"member", "hub"}
LARGE, ONE_K, NEAR_MISS = 256, 1024, 80.0
SIZE_BANDS = ((256, 384), (384, 512), (512, 768), (768, 1024), (1024, 1 << 20))
CLASSES = ("register", "choice_order", "length_shift", "reloc", "frame", "flags", "wrong_c")
# classify.diff_runs' run classes -> this spike's classes (a frame run is overridden below)
RUN_CLASS = {
    "register": "register",
    "slot": "frame",
    "size": "length_shift",
    "tail": "length_shift",
    "branch": "choice_order",
    "mixed": "choice_order",
}
BYTES_PROBLEM = "differing bytes outside the relocated fields"  # relocs.check_function's words
EDGE = 12  # bytes from either end of the original within which a push or pop is frame code
FRAME_ALWAYS = {"leave", "ret", "retn", "retf"}
FRAME_EDGE = {"push", "pop"}
ESP = re.compile(r"^esp\b")
# give-up and note reasons by keyword; one count per text per reason
REASONS = {
    "register allocation": r"regist|allocat|spill",
    "scheduling/order": r"schedul|\border|hoist|interleav|sequenc",
    "stack/frame layout": r"stack|frame|\bslots?\b|prolog|epilog|local",
    "flags/sweep": r"\bflags?\b|sweep|cflags|-o[a-z]{1,8}\b",
    "loop/alignment": r"loop|align",
    "length/size": r"length|shorter|longer|\bsize\b|bytes? (long|short)",
    "branch/block layout": r"branch|jump|\bblock|layout|condition|fall.?through|tail",
    "instruction idiom": (
        r"idiom|\blea\b|imul|movzx|movsx|\bcdq\b|\bshift|\bsar\b|\bshl\b|instruction"
    ),
    "data/reloc reference": r"reloc|global|fixup|\btable\b|address|constant",
    "types/struct/cast": r"\btype|struct|\bcast|signed|\bchar\b|\bshort\b",
    "call/arguments": r"\bcall|argument|parameter|convention",
    "inline/CSE/optimizer": r"inlin|\bcse\b|common subexpr|optimi[sz]|reuse|redundan",
    "turn/check budget": r"\bturns?\b|budget|limit|ran out|no checks",
}


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(line for line in fh if not line.startswith("#")))


def selection(main: Path) -> dict[tuple[str, int], dict]:
    """Every row: picks-r2 and the near-miss stratum of picks.py, with size and status best."""
    tier1 = {
        (r["exe"], int(r["address"], 16))
        for r in rows(main / "config" / "mechanics-members.csv")
        if r["role"] in MUST_MATCH_ROLES and "1" in r["tiers"].split(";")
    }
    out: dict[tuple[str, int], dict] = {}
    picks = {
        (exe, int(addr, 16))
        for exe, addr in (
            line.split() for line in PICKS.read_text(encoding="utf-8").splitlines() if line.strip()
        )
    }
    for exe in ("ufo2p", "tacp"):
        sizes = {
            int(r["start"], 16): int(r["end"], 16) - int(r["start"], 16)
            for r in rows(main / "config" / exe / "functions.csv")
        }
        for st in rows(main / "config" / exe / "status.csv"):
            start = int(st["start"], 16)
            key = (exe, start)
            size, best = sizes[start], float(st["best_percent"] or 0)
            near = (
                st["status"] == "partial"
                and key in tier1
                and LARGE <= size < ONE_K
                and best >= NEAR_MISS
            )
            if not (near or key in picks):
                continue
            source = "both" if near and key in picks else ("near-miss" if near else "picks-r2")
            out[key] = {"size": size, "status": st["status"], "status_best": best, "source": source}
    return out


CHECK_NAME = re.compile(r"^\d{4}\.json$")


def check_index(main: Path, wanted: set[tuple[str, int]]) -> dict[tuple[str, int], list[Path]]:
    """Every check document of the wanted rows, over every run dir, in one walk."""
    names = {(exe, f"func_{start:08X}"): (exe, start) for exe, start in wanted}
    out: dict[tuple[str, int], list[Path]] = {key: [] for key in wanted}
    for run in (main / "build" / "driver").iterdir():
        for exe in ("ufo2p", "tacp"):
            for (want_exe, func), key in names.items():
                func_dir = run / exe / func
                if want_exe != exe or not func_dir.is_dir():
                    continue
                for checks in func_dir.glob("attempt-*/checks"):
                    out[key] += [p for p in checks.iterdir() if CHECK_NAME.match(p.name)]
    return {key: sorted(paths) for key, paths in out.items()}


def best_check(paths: list[Path], start: int, *, with_diff: bool) -> tuple[Path, dict] | None:
    """The best check of a row (highest objdiff percent, then fewest differing bytes), among
    those with a diff.json beside them when `with_diff` (older checks predate diff.json)."""
    best = None
    for path in paths:
        if with_diff and not path.with_suffix(".diff.json").is_file():
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"skip {path.parent.parent.parent.parent.name}/{path.name}: {type(exc).__name__}")
            continue
        fn = next(
            (f for f in doc.get("functions") or [] if int(f.get("va", "0"), 16) == start), None
        )
        if fn is None or fn.get("objdiff_percent") is None:
            continue
        rank = (fn["objdiff_percent"], -((fn.get("bytes") or {}).get("differing") or 0))
        if best is None or rank > best[0]:
            best = (rank, path, fn)
    return None if best is None else (best[1], best[2])


NUMBER = re.compile(r"\b(0x[0-9a-fA-F]+|\d+)\b")
REGISTER = re.compile(r"\b(?:e?[abcd]x|[abcd][lh]|e?[sd]i|e?bp)\b")
PAIR_KINDS: Counter = Counter()  # operand difference kinds of reloc-class runs, counted only


def count_pair_kinds(run: dict) -> None:
    """What differs in each instruction pair of a reloc/data run: numbers only (a displacement,
    immediate or address), numbers and registers, or more; calls and jumps apart. Counts only."""
    for mine, other in zip(run["ours"], run["original"], strict=True):
        if mine["operands"] == other["operands"]:
            continue
        a, b = NUMBER.sub("N", mine["operands"]), NUMBER.sub("N", other["operands"])
        kind = (
            "numbers"
            if a == b
            else "numbers+registers"
            if REGISTER.sub("R", a) == REGISTER.sub("R", b)
            else "other"
        )
        branch = (
            "call/jump"
            if mine["mnemonic"] == "call" or mine["mnemonic"].startswith("j")
            else "data"
        )
        PAIR_KINDS[f"{branch}:{kind}"] += 1


def is_frame_insn(insn: dict, start: int, end: int) -> bool:
    mnemonic, operands = insn["mnemonic"], insn["operands"]
    va = int(insn["va"], 16)
    if mnemonic in FRAME_ALWAYS:
        return True
    if mnemonic in ("sub", "add") and ESP.match(operands):
        return True
    return mnemonic in FRAME_EDGE and (va - start < EDGE or end - va <= EDGE)


def run_class(run: dict, start: int, end: int) -> str:
    """This spike's class of one diff run: frame when it holds prologue or epilogue code, a
    relocation/data-reference difference when no mask explains it (`mixed`), the mnemonics
    agree and an instruction holds a relocated field, else classify's run class by RUN_CLASS."""
    both = run["ours"] + run["original"]
    if any(is_frame_insn(insn, start, end) for insn in both):
        return "frame"
    same_mnemonics = [i["mnemonic"] for i in run["ours"]] == [
        i["mnemonic"] for i in run["original"]
    ]
    if run["class"] == "mixed" and same_mnemonics and any(i["relocated"] for i in both):
        count_pair_kinds(run)
        return "reloc"
    return RUN_CLASS[run["class"]]


def flags_evidence(props: dict, exe: str, start: int, records: list[dict]) -> str:
    """A sweep hit in a record (the C is exact under other flags) or a live flags proposal."""
    name = f"func_{start:08X}"
    hits = [
        r for r in records if (r.get("check") or {}).get("sweep_hit") or r.get("sweep_cells_100")
    ]
    live = [
        p["id"]
        for p in props.get("proposal", [])
        if p["exe"] == exe and name in p["functions"] and p["status"] != "rejected"
    ]
    parts = ([f"sweep_hit x{len(hits)}"] if hits else []) + live
    return ";".join(parts)


def text_reasons(texts: list[str]) -> Counter:
    counts: Counter = Counter()
    for text in texts:
        low = text.lower()
        counts.update(reason for reason, pat in REASONS.items() if re.search(pat, low))
    return counts


def attempt_texts(paths: list[Path]) -> tuple[list[str], list[str], Counter]:
    """Give-up texts, note texts and give-up categories of every attempt dir of a row."""
    giveups, notes, categories = [], [], Counter()
    for attempt in sorted({p.parent.parent for p in paths}):
        giveup = attempt / "giveup.json"
        if giveup.is_file():
            doc = json.loads(giveup.read_text(encoding="utf-8"))
            categories[doc.get("category", "?")] += 1
            giveups.append(
                " ".join(str(doc.get(k, "")) for k in ("tried", "still_differs", "suspected_cause"))
            )
        for note in sorted((attempt / "checks").glob("*.note.json")):
            doc = json.loads(note.read_text(encoding="utf-8"))
            notes.append(" ".join(str(doc.get(k, "")) for k in ("change", "why", "expect")))
    return giveups, notes, categories


def records_by_row(main: Path) -> dict[tuple[str, int], list[dict]]:
    out: dict[tuple[str, int], list[dict]] = {}
    for line in (main / "progress" / "attempts.jsonl").read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        if rec.get("kind") == "attempt":
            out.setdefault((rec["exe"], int(rec["start"], 16)), []).append(rec)
    return out


def problem_kind(problem: str) -> str:
    """A reloc problem's wording with every number and name masked, for counting kinds."""
    return re.sub(r"\b(0x[0-9A-Fa-f]+|\d+|\w+_[0-9A-Fa-f]{6,8})\b", "N", problem)[:60]


def classify_row(
    paths: list[Path], props: dict, key: tuple[str, int], info: dict, records: list[dict]
) -> dict:
    exe, start = key
    row = {
        "exe": exe,
        "start": f"0x{start:08X}",
        "size": info["size"],
        "source": info["source"],
        "status": info["status"],
        "status_best": f"{info['status_best']:.2f}",
        "checks_seen": len(paths),
        "sessions": len({p.parent.parent for p in paths}),
    }
    overall = best_check(paths, start, with_diff=False)
    found = best_check(paths, start, with_diff=True) or overall
    if overall is not None:
        row["overall_best_percent"] = f"{overall[1]['objdiff_percent']:.2f}"
    row["flags_evidence"] = flags_evidence(props, exe, start, records)
    giveups, notes, categories = attempt_texts(paths)
    row["giveups"] = len(giveups)
    row["giveup_top_category"] = categories.most_common(1)[0][0] if categories else ""
    row["_giveup_reasons"], row["_note_reasons"], row["_categories"] = (
        text_reasons(giveups),
        text_reasons(notes),
        categories,
    )
    if found is None:
        row["primary_cause"] = "no check"
        return row
    path, fn = found
    attempt = path.parent.parent
    row["best_check"] = f"{attempt.parent.parent.parent.name}/{attempt.name}/{path.stem}"
    row["best_percent"] = f"{fn['objdiff_percent']:.2f}"
    row["bytes_differing"] = (fn.get("bytes") or {}).get("differing")
    shape = fn.get("shape") or {}
    ours, orig = shape.get("ours") or {}, shape.get("original") or {}
    for side, name in ((ours, "ours"), (orig, "orig")):
        for field in ("length", "blocks", "branches"):
            row[f"{name}_{field}"] = side.get(field, "")
    wrong_c = bool(shape) and (ours["blocks"], ours["branches"]) != (
        orig["blocks"],
        orig["branches"],
    )
    reloc_problems = [
        p for p in (fn.get("reloc") or {}).get("problems") or [] if BYTES_PROBLEM not in p
    ]
    row["_problem_kinds"] = Counter(problem_kind(p) for p in reloc_problems)
    row["reloc_problems"] = len(reloc_problems)
    if shape:
        row["length_delta"] = ours["length"] - orig["length"]
    # Fixup problems are not counted as differences: most are a displaced fixup, the echo of an
    # instruction run the diff already holds (63 of 68 rows carry some, equal-length rows too).
    counts = Counter({c: 0 for c in CLASSES})
    diff_path = path.with_suffix(".diff.json")
    if diff_path.is_file():
        diff = json.loads(diff_path.read_text(encoding="utf-8"))
        row["diff_class"] = diff["class"]
        end = start + info["size"]
        run_classes = [run_class(run, start, end) for run in diff["runs"]]
        counts.update(run_classes)
        row["diff_runs"] = len(diff["runs"])
        row["runs_insert_delete"] = sum(
            1 for r in diff["runs"] if not r["ours"] or not r["original"]
        )
        row["runs_raw"] = ";".join(
            f"{k}={v}" for k, v in sorted(Counter(r["class"] for r in diff["runs"]).items())
        )
        row["run_insns_ours"] = sum(len(r["ours"]) for r in diff["runs"])
        row["run_insns_orig"] = sum(len(r["original"]) for r in diff["runs"])
    else:
        row["diff_class"] = "no diff.json"
        row["diff_runs"] = ""
    counts["flags"] = int(bool(row["flags_evidence"]))
    counts["wrong_c"] = int(wrong_c)
    for c in CLASSES:
        row[f"n_{c}"] = counts[c]
    differences = row["diff_runs"] or 0
    row["differences"] = differences if row["diff_runs"] != "" else ""
    row["last_mile"] = int(differences == 1) if row["diff_runs"] != "" else ""
    row["primary_cause"] = primary(row, counts, wrong_c)
    return row


def primary(row: dict, counts: Counter, wrong_c: bool) -> str:
    """One cause per row: wrong C (shape differs) first, then flags evidence, then a length
    shift (another code length), then the run class with the most runs (CLASSES order on ties)."""
    if wrong_c:
        return "wrong_c"
    if counts["flags"]:
        return "flags"
    if row.get("ours_length") != row.get("orig_length") and row.get("ours_length") != "":
        return "length_shift"
    run_counts = [(counts[c], -i, c) for i, c in enumerate(CLASSES[:5]) if counts[c]]
    return max(run_counts)[2] if run_counts else "unknown"


def band(size: int) -> str:
    low, high = next(b for b in SIZE_BANDS if b[0] <= size < b[1])
    return f"{low}-{high - 1}" if high < 1 << 20 else f"{low}+"


def summary(out: list[dict]) -> None:
    print(f"rows {len(out)}; by source {dict(Counter(r['source'] for r in out))}")
    classed = [r for r in out if r.get("diff_runs", "") != ""]
    print(f"with a diff.json on the best check: {len(classed)}")
    print("primary cause:", dict(Counter(r["primary_cause"] for r in out).most_common()))
    print(
        "rows with >= 1 run of class:", {c: sum(1 for r in out if r.get(f"n_{c}")) for c in CLASSES}
    )
    print("runs per class:", {c: sum(r.get(f"n_{c}") or 0 for r in classed) for c in CLASSES[:5]})
    print("diff_class (classify verdict):", dict(Counter(r.get("diff_class") for r in out)))
    print(
        "last-mile rows (1 difference):",
        sum(1 for r in classed if r["last_mile"] == 1),
        "| 2-3:",
        sum(1 for r in classed if 2 <= r["differences"] <= 3),
        "| 4+:",
        sum(1 for r in classed if r["differences"] >= 4),
    )
    for b in SIZE_BANDS:
        name = band(b[0])
        sub = [r for r in out if band(r["size"]) == name]
        if sub:
            causes = dict(Counter(r["primary_cause"] for r in sub))
            print(
                f"  size {name}: {len(sub)} rows, primary {causes}, "
                f"last-mile {sum(1 for r in sub if r.get('last_mile') == 1)}, runs "
                + str({c: sum(r.get(f"n_{c}") or 0 for r in sub) for c in CLASSES[:5]})
            )
    diffs = sorted(r["differences"] for r in classed)
    if diffs:
        print(
            f"differences per row: min {diffs[0]}, median {diffs[len(diffs) // 2]}, max {diffs[-1]}"
        )
    deltas = [r["length_delta"] for r in out if r.get("length_delta", "") != ""]
    print(
        "length delta (ours - original) |d|=0:",
        sum(1 for d in deltas if d == 0),
        "1-4:",
        sum(1 for d in deltas if 1 <= abs(d) <= 4),
        "5-16:",
        sum(1 for d in deltas if 5 <= abs(d) <= 16),
        "17+:",
        sum(1 for d in deltas if abs(d) > 16),
        "| no shape:",
        len(out) - len(deltas),
    )
    raw: Counter = Counter()
    for r in classed:
        raw.update(
            {kv.split("=")[0]: int(kv.split("=")[1]) for kv in r["runs_raw"].split(";") if kv}
        )
    print("raw run classes:", dict(raw))
    print("insert/delete runs:", sum(r.get("runs_insert_delete") or 0 for r in classed))
    alloc_only = [
        r for r in classed if r["n_length_shift"] + r["n_choice_order"] + r["n_reloc"] == 0
    ]
    print("rows whose runs are all register/frame:", len(alloc_only))
    few_len = [r for r in classed if r["n_length_shift"] <= 2]
    print(
        "rows with <= 2 length-shift runs:",
        len(few_len),
        "| equal code length:",
        sum(1 for r in classed if r.get("length_delta") == 0),
    )
    lagging = [r for r in classed if r.get("overall_best_percent") != r.get("best_percent")]
    print(
        "rows classed from a check below their overall best (that check has no diff.json):",
        len(lagging),
    )
    print("reloc-class run pairs by operand difference:", dict(PAIR_KINDS.most_common()))
    print("rows with a reloc problem:", sum(1 for r in out if r.get("reloc_problems")))
    for field in ("_problem_kinds", "_categories", "_giveup_reasons", "_note_reasons"):
        total: Counter = Counter()
        for r in out:
            total.update(r[field])
        print(f"{field.strip('_')}: {total.most_common()}")
    print("total give-ups:", sum(r["giveups"] for r in out))


def main() -> None:
    main_repo = Path(sys.argv[1])
    records = records_by_row(main_repo)
    props = tomllib.loads(
        (main_repo / "config" / "cflags-proposals.toml").read_text(encoding="utf-8")
    )
    chosen = selection(main_repo)
    index = check_index(main_repo, set(chosen))
    out = [
        classify_row(index[key], props, key, info, records.get(key, []))
        for key, info in sorted(chosen.items())
    ]
    fields = [k for k in out[0] if not k.startswith("_")]
    for r in out:
        fields += [k for k in r if not k.startswith("_") and k not in fields]
    with (HERE / "rows.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: v for k, v in r.items() if not k.startswith("_")} for r in out)
    summary(out)


if __name__ == "__main__":
    main()
