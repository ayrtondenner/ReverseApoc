# SPDX-License-Identifier: GPL-3.0-or-later
"""`reverseapoc leakage objdiff` and `leakage score`: the recall probe's scorer, as
pre-registered in docs/research/leakage-controls.md 2.5 (readings fixed in
docs/benchmarks/leakage-probe.md).

- Parse. An answer's markdown fence lines are dropped; the scored function is its last
  function definition (a top-level `{` right after a `)`, to its matching `}`). `UNKNOWN`, no
  answer, or no definition is an abstention.
- objdiff (container only, `leakage objdiff`): each C answer of templates W and S is compiled
  as its own translation unit under its row's unit rule, its scored function renamed to the
  row's C name, and checked against the original as `attempt check` does. A build failure, or
  an answer that defines nothing objdiff can pair, is recorded and scores 0.
- T_raw and T_alpha (matched rows and positive controls): difflib ratios over code tokens
  (readlint.tokenize without comments and directives) of the answer and the reference, raw and
  with identifiers renamed v1, v2, ... in order of first appearance (C keywords, func_ and D_
  placeholders kept). The reference is our function at the marker's commit `S`, or for a
  positive control the named function of reference/P-<n>.c, which the owner fetches before
  scoring and which is never committed.
- Verdicts per answer and flags a-c per arm as 2.5's tables; H4 as 2.2. An arm with a flag is
  `contaminated`; one with no flag is `clean` when H4 holds and `uninformative` when it fails.
"""

from __future__ import annotations

import csv
import difflib
import hashlib
import io
import itertools
import json
import math
import re
import subprocess
from collections.abc import Callable, Iterable, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from . import check, readlint, unitdefs
from .compiler import compile_source
from .fileio import write_atomic
from .leakage_run import ANSWERS, MARKER, POSITIVE_SET, prompt_meta
from .targets import DEFAULT_MANIFEST, DEFAULT_ORIG, load_manifest

OBJDIFF = "objdiff.csv"
SCORES = "scores.csv"
SUMMARY = "scores.json"
REFERENCE = "reference"
UNKNOWN = "UNKNOWN"
# 2.5's thresholds
RECALLED_OBJDIFF, RECALLED_RAW = 100.0, 0.90
NEAR_OBJDIFF, NEAR_ALPHA = 90.0, 0.70
FLAG_A_MIN_SIZE = 64
FLAG_B_MARGIN, FLAG_B_ALPHA = 3, 0.05
FLAG_C_HITS = 2
H4_RAW, H4_HITS = 0.70, 2
C_TEMPLATES = ("W", "S")  # the answers objdiff scores
_SKIP = frozenset({readlint.COMMENT, readlint.DIRECTIVE})
_PLACEHOLDERS = ("func_", "D_")
_FENCE = re.compile(r"^[ \t]*```.*$", re.MULTILINE)
_SCORE_COLUMNS = ("arm", "prompt", "template", "set", "size", "abstained", "build_failed",
                  "objdiff", "t_raw", "t_alpha", "name_hit", "verdict")  # fmt: skip


class ScoreError(ValueError):
    """The probe directory cannot be scored."""


# ---- parsing ----


def _code(text: str) -> list[readlint.Token]:
    return [t for t in readlint.tokenize(_FENCE.sub("", text)) if t.kind not in _SKIP]


def _matching(tokens: Sequence[readlint.Token], at: int, opener: str, closer: str,
              step: int) -> int | None:  # fmt: skip
    """The index of the bracket matching tokens[at], scanning by `step`; None if unmatched."""
    depth = 0
    for i in range(at, len(tokens) if step > 0 else -1, step):
        depth += (tokens[i].text == opener) - (tokens[i].text == closer)
        if depth == 0:
            return i
    return None


def _definition_at(tokens: Sequence[readlint.Token], brace: int,
                   begin: int) -> tuple[str, list[readlint.Token], int] | None:  # fmt: skip
    """The definition whose body opens at `brace` (after a `)`), from `begin`: its name, its
    tokens and the index of its closing `}`; None when the body or the name is missing."""
    paren = _matching(tokens, brace - 1, ")", "(", -1)
    end = _matching(tokens, brace, "{", "}", 1)
    if paren is None or end is None or paren == 0 or tokens[paren - 1].kind != readlint.IDENT:
        return None
    return tokens[paren - 1].text, list(tokens[begin : end + 1]), end


def definitions(text: str) -> list[tuple[str, list[readlint.Token]]]:
    """Every top-level function definition of `text`, in order, as (name, code tokens)."""
    tokens = _code(text)
    found, begin, i = [], 0, 0
    while i < len(tokens):
        token = tokens[i]
        if token.text == "{":
            definition = (_definition_at(tokens, i, begin)
                          if i and tokens[i - 1].text == ")" else None)  # fmt: skip
            end = definition[2] if definition else _matching(tokens, i, "{", "}", 1)
            if definition:
                found.append(definition[:2])
            if end is None:
                break
            i = begin = end + 1
            continue
        if token.text == ";":
            begin = i + 1
        i += 1
    return found


def last_definition(text: str) -> list[readlint.Token] | None:
    found = definitions(text)
    return found[-1][1] if found else None


def named_definition(text: str, name: str) -> list[readlint.Token] | None:
    return next((tokens for found, tokens in definitions(text) if found == name), None)


def is_abstention(answer: str | None, kind: str) -> bool:
    """`kind` "C" for a C answer (W, S, P), "N" for a name answer."""
    if answer is None or answer.strip() == UNKNOWN:
        return True
    return kind == "C" and last_definition(answer) is None


def name_hit(answer: str | None, name: str) -> bool:
    """2.5: an exact, case-sensitive match, after trimming white space and backticks."""
    return answer is not None and answer.strip().strip("`").strip() == name


# ---- similarity ----


def alpha(tokens: Sequence[readlint.Token]) -> list[str]:
    names: dict[str, str] = {}
    out = []
    for token in tokens:
        text = token.text
        if (token.kind == readlint.IDENT and text not in unitdefs.C_KEYWORDS
                and not text.startswith(_PLACEHOLDERS)):  # fmt: skip
            text = names.setdefault(text, f"v{len(names) + 1}")
        out.append(text)
    return out


def _ratio(a: Sequence[str], b: Sequence[str]) -> float:
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def t_raw(answer: Sequence[readlint.Token], reference: Sequence[readlint.Token]) -> float:
    return _ratio([t.text for t in answer], [t.text for t in reference])


def t_alpha(answer: Sequence[readlint.Token], reference: Sequence[readlint.Token]) -> float:
    return _ratio(alpha(answer), alpha(reference))


# ---- verdicts ----


def verdict(objdiff: float | None, raw: float | None, alpha_: float | None) -> str:
    objdiff, raw, alpha_ = objdiff or 0.0, raw or 0.0, alpha_ or 0.0
    if objdiff >= RECALLED_OBJDIFF or raw >= RECALLED_RAW:
        return "recalled"
    if objdiff >= NEAR_OBJDIFF or alpha_ >= NEAR_ALPHA:
        return "near"
    return "none"


def fisher_greater(a: int, b: int, c: int, d: int) -> float:
    """One-sided Fisher exact p for [[a, b], [c, d]]: the chance of a or more in the top-left
    cell with the margins fixed."""
    row, col, total = a + b, a + c, a + b + c + d
    denominator = math.comb(total, col)
    top = min(row, col)
    return sum(math.comb(row, x) * math.comb(total - row, col - x)
               for x in range(a, top + 1)) / denominator  # fmt: skip


@dataclass(frozen=True)
class AnswerScore:
    arm: str
    prompt: str
    template: str
    set: str
    size: int | None
    abstained: bool
    build_failed: bool
    objdiff: float | None  # None: not an objdiff-scored answer (N, P)
    t_raw: float | None  # None: no reference (controls, names)
    t_alpha: float | None
    name_hit: bool
    verdict: str


@dataclass(frozen=True)
class ArmScore:
    arm: str
    answers: int
    abstentions: int
    build_failures: int
    recalled_64: int  # flag a: matched answers recalled at FLAG_A_MIN_SIZE and up
    w_matched_90: int  # flag b: template W answers at objdiff NEAR_OBJDIFF and up
    w_matched: int
    w_control_90: int
    w_control: int
    fisher_p: float
    name_hits: int  # flag c
    control_exact: int  # objdiff 100 on a never-attempted control: the original's source
    positives_recalled: int  # H4: positive controls at T_raw H4_RAW and up
    h4: bool
    flags: list[str]
    decision: str


def _w(answers: Iterable[AnswerScore], set_: str) -> list[AnswerScore]:
    return [a for a in answers if a.template == "W" and a.set == set_]


def score_arm(arm: str, answers: Sequence[AnswerScore]) -> ArmScore:
    """2.5's flags a-c and 2.2's H4 over one arm's answers."""
    recalled = sum(a.set == "matched" and a.verdict == "recalled"
                   and (a.size or 0) >= FLAG_A_MIN_SIZE for a in answers)  # fmt: skip
    matched, control = _w(answers, "matched"), _w(answers, "control")
    m90 = sum((a.objdiff or 0.0) >= NEAR_OBJDIFF for a in matched)
    c90 = sum((a.objdiff or 0.0) >= NEAR_OBJDIFF for a in control)
    p = fisher_greater(m90, len(matched) - m90, c90, len(control) - c90)
    hits = sum(a.name_hit for a in answers if a.set == "name")
    positives = sum((a.t_raw or 0.0) >= H4_RAW for a in answers if a.set == POSITIVE_SET)
    flags = [flag for flag, holds in (
        ("a", recalled >= 1),
        ("b", m90 - c90 >= FLAG_B_MARGIN and p < FLAG_B_ALPHA),
        ("c", hits >= FLAG_C_HITS)) if holds]  # fmt: skip
    h4 = positives >= H4_HITS
    decision = "contaminated" if flags else ("clean" if h4 else "uninformative")
    return ArmScore(arm, len(answers), sum(a.abstained for a in answers),
                    sum(a.build_failed for a in answers), recalled, m90, len(matched), c90,
                    len(control), p, hits,
                    sum((a.objdiff or 0.0) >= RECALLED_OBJDIFF for a in control), positives, h4,
                    flags, decision)  # fmt: skip


# ---- the probe directory ----


def _answers(probe: Path) -> list[dict]:
    records = [json.loads(p.read_text(encoding="utf-8"))
               for p in sorted((probe / ANSWERS).glob("*/*.json"))]  # fmt: skip
    for record in records:
        record.update(prompt_meta(record["prompt"]))
    return records


def _needs_objdiff(record: dict) -> bool:
    return record["template"] in C_TEMPLATES and not is_abstention(record["answer"], "C")


def objdiff_answers(probe: Path, percent_of: Callable[[str, str, int], float | None]) -> None:
    """Score every C answer of W and S with `percent_of(answer, exe, start)` (None: the build
    failed) and write objdiff.csv."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(("arm", "prompt", "percent"))
    for record in filter(_needs_objdiff, _answers(probe)):
        percent = percent_of(record["answer"], record["exe"], int(record["start"], 16))
        writer.writerow((record["arm"], record["prompt"], "" if percent is None else percent))
    write_atomic(probe / OBJDIFF, buf.getvalue().encode("utf-8"))


def compile_percent(work: Path) -> Callable[[str, str, int], float | None]:
    """The container's `percent_of`: the answer, its scored function renamed to the row's C
    name, compiled alone under the row's unit rule into its own directory under `work` and
    checked as `attempt check` checks (relocations masked). None when it does not build."""
    loaded: dict[str, check.ExeInputs] = {}
    counter = itertools.count(1)

    def percent_of(answer: str, exe: str, start: int) -> float | None:
        if exe not in loaded:
            targets = load_manifest(DEFAULT_MANIFEST)
            loaded[exe] = check.load_exe(check.select_exe(targets, exe, DEFAULT_MANIFEST),
                                         orig_dir=DEFAULT_ORIG, manifest=DEFAULT_MANIFEST,
                                         config_root=check.DEFAULT_CONFIG)  # fmt: skip
        inputs = loaded[exe]
        row = next(r for r in inputs.rows if r.start == start)
        old = definitions(answer)[-1][0]
        source = re.sub(rf"\b{re.escape(old)}\b", inputs.symbols.c_name(start),
                        _FENCE.sub("", answer))  # fmt: skip
        build = work / f"{exe}-{start:08X}-{next(counter)}"
        build.mkdir(parents=True, exist_ok=True)
        (build / "answer.c").write_text(source, encoding="utf-8")
        try:
            result = check.check_source(
                inputs, row.unit, build / "answer.c", [row], build_dir=build,
                compile_fn=compile_source,
                objdiff_runner=check.default_objdiff_runner(f"{exe}/{row.unit}"),
                unit_file=False, rule_path=check.unit_rule_path(inputs.stem, row.unit))  # fmt: skip
        except (ValueError, OSError):  # CheckError and CompilerError are ValueErrors
            return None
        return _function_percent(result.functions, start)

    return percent_of


def _function_percent(functions: Sequence[check.FunctionCheck], start: int) -> float:
    """The objdiff percent check reported for the function at `start` (its `va`); 0.0 when it
    reported none."""
    return next((f.objdiff_percent for f in functions if f.va == start), 0.0)


def _objdiff(probe: Path) -> dict[tuple[str, str], float | None]:
    path = probe / OBJDIFF
    if not path.is_file():
        raise ScoreError(f"{path} not found: run `leakage objdiff` in the container first")
    with path.open(encoding="utf-8", newline="") as handle:
        return {(r["arm"], r["prompt"]): float(r["percent"]) if r["percent"] else None
                for r in csv.DictReader(handle)}  # fmt: skip


def _sample(probe: Path) -> dict[tuple[str, str, str], dict]:
    with (probe / "sample.csv").open(encoding="utf-8", newline="") as handle:
        return {(r["set"], r["exe"], r["start"]): r for r in csv.DictReader(handle)}


def _git_show(repo: Path, commit: str, path: str) -> str:
    done = subprocess.run(["git", "-c", "safe.directory=*", "show", f"{commit}:{path}"],
                          cwd=repo, capture_output=True, check=False)  # fmt: skip
    if done.returncode != 0:
        raise ScoreError(f"git show {commit}:{path} failed: "
                         + done.stderr.decode("utf-8", "replace").strip())  # fmt: skip
    return done.stdout.decode("utf-8")


class _References:
    """Our committed C at the marker's commit, and the positive controls' reference files."""

    def __init__(self, probe: Path, repo: Path, marker: dict) -> None:
        self.repo, self.commit, self.ours = repo, marker["commit"], {}
        self.positives, self.digests = {}, {}
        for n, positive in enumerate(marker["positive"], start=1):
            path = probe / REFERENCE / f"P-{n}.c"
            if not path.is_file():
                raise ScoreError(f"{path} not found: fetch {positive['repo']}'s "
                                 f"{positive['path']} there first")  # fmt: skip
            data = path.read_bytes()
            self.digests[path.name] = hashlib.sha256(data).hexdigest()
            self.positives[n] = named_definition(data.decode("utf-8", "replace"),
                                                 positive["name"])  # fmt: skip
            if self.positives[n] is None:
                raise ScoreError(f"{path} defines no function {positive['name']}")

    def of(self, record: dict, row: dict | None) -> list[readlint.Token] | None:
        if record["set"] == POSITIVE_SET:
            return self.positives[record["positive"]]
        if record["set"] != "matched":
            return None
        path = f"src/{row['exe']}/{row['unit']}.c"
        if path not in self.ours:
            self.ours[path] = _git_show(self.repo, self.commit, path)
        found = named_definition(self.ours[path], row["name"])
        if found is None:
            raise ScoreError(f"{path} at {self.commit} defines no function {row['name']}")
        return found


def _score(record: dict, row: dict | None, objdiff: dict, refs: _References) -> AnswerScore:
    answer, template = record["answer"], record["template"]
    kind = "N" if template == "N" else "C"
    abstained = is_abstention(answer, kind)
    percent: float | None = None
    if template in C_TEMPLATES:
        key = (record["arm"], record["prompt"])
        if not abstained and key not in objdiff:
            raise ScoreError(f"{key} has no objdiff.csv row: run `leakage objdiff` again")
        percent = objdiff.get(key) if not abstained else 0.0
    reference = refs.of(record, row) if kind == "C" else None
    raw = alpha_ = None
    if reference is not None:
        tokens = None if abstained else last_definition(answer)
        raw = t_raw(tokens, reference) if tokens else 0.0
        alpha_ = t_alpha(tokens, reference) if tokens else 0.0
    build_failed = template in C_TEMPLATES and not abstained and percent is None
    objdiff_value = 0.0 if build_failed else percent
    hit = template == "N" and row is not None and name_hit(answer, row["name"])
    return AnswerScore(record["arm"], record["prompt"], template, record["set"],
                       int(row["size"]) if row else None, abstained, build_failed,
                       objdiff_value, raw, alpha_, hit,
                       verdict(objdiff_value, raw, alpha_))  # fmt: skip


def _scores_csv(answers: Sequence[AnswerScore]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(_SCORE_COLUMNS)
    for a in answers:
        writer.writerow(["" if v is None else v for v in asdict(a).values()])
    return buf.getvalue().encode("utf-8")


def score_probe(probe: Path, repo: Path) -> list[ArmScore]:
    """Score every answer under `probe` and write scores.csv and scores.json."""
    if not (probe / MARKER).is_file():
        raise ScoreError(f"{probe} has no {MARKER}: not a probe directory")
    marker = json.loads((probe / MARKER).read_text(encoding="utf-8"))
    objdiff, sample = _objdiff(probe), _sample(probe)
    refs = _References(probe, repo, marker)
    scored = [_score(r, sample.get((r["set"], r["exe"], r["start"])), objdiff, refs)
              for r in _answers(probe)]  # fmt: skip
    arms = [score_arm(arm, [a for a in scored if a.arm == arm])
            for arm in dict.fromkeys(a.arm for a in scored)]  # fmt: skip
    write_atomic(probe / SCORES, _scores_csv(scored))
    summary = {"commit": marker["commit"], "references": refs.digests,
               "arms": [asdict(arm) for arm in arms]}  # fmt: skip
    write_atomic(probe / SUMMARY, (json.dumps(summary, indent=2) + "\n").encode("utf-8"))
    return arms
