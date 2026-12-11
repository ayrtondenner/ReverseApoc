"""`reverseapoc leakage objdiff` and `leakage score`: the recall probe's scorer
(docs/research/leakage-controls.md 2.5; docs/benchmarks/leakage-probe.md). Synthetic records and
invented C only: no game bytes, no matched C and no public code."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from reverseapoc import cli, leakage_score
from test_driver import _git, _git_env, _write

OURS = """\
/* header */
#include "u.h"
static int table_count;

int func_00010010(int count, char *buf)
{
    int i;
    for (i = 0; i < count; i++) {
        buf[i] = 0; /* clear */
    }
    return table_count + count;
}

void other_fn(void) { }
"""


# ---- parsing (2.5 "Parse") ----


def test_last_definition_skips_declarations_fences_comments_and_directives():
    answer = "```c\n#include <x.h>\nint g;\nint f(void);\nint f(void) { return 1; }\n" \
             "/* c */ long h(long x)\n{\n  if (x) { return x; }\n  return 0;\n}\n```\n"
    texts = [t.text for t in leakage_score.last_definition(answer)]
    assert texts == ["long", "h", "(", "long", "x", ")", "{", "if", "(", "x", ")", "{", "return",
                     "x", ";", "}", "return", "0", ";", "}"]  # fmt: skip


def test_no_definition_and_unknown_are_abstentions():
    assert leakage_score.last_definition("int f(void);\nstruct s { int a; };\n") is None
    assert leakage_score.last_definition("int f(void) { return 1;\n") is None
    assert leakage_score.is_abstention("UNKNOWN", "C")
    assert leakage_score.is_abstention(" UNKNOWN\n", "N")
    assert leakage_score.is_abstention(None, "C")
    assert leakage_score.is_abstention("int x;", "C")
    assert not leakage_score.is_abstention("int f(void) { return 0; }", "C")
    assert not leakage_score.is_abstention("pager_run", "N")


def test_named_definition_finds_a_function_among_others():
    texts = [t.text for t in leakage_score.named_definition(OURS, "other_fn")]
    assert texts == ["void", "other_fn", "(", "void", ")", "{", "}"]
    assert leakage_score.named_definition(OURS, "missing") is None


# ---- token similarity (2.5 T_raw, T_alpha) ----


def test_t_raw_is_one_for_the_same_function_with_other_comments_and_layout():
    ours = leakage_score.named_definition(OURS, "func_00010010")
    answer = leakage_score.last_definition(
        "int func_00010010(int count, char *buf) { int i; for (i = 0; i < count; i++) "
        "{ buf[i] = 0; } return table_count + count; }")  # fmt: skip
    assert leakage_score.t_raw(answer, ours) == 1.0
    assert leakage_score.t_alpha(answer, ours) == 1.0


def test_t_alpha_forgives_renamed_locals_t_raw_does_not():
    ours = leakage_score.named_definition(OURS, "func_00010010")
    answer = leakage_score.last_definition(
        "int func_00010010(int n, char *p) { int k; for (k = 0; k < n; k++) "
        "{ p[k] = 0; } return g_total + n; }")  # fmt: skip
    assert leakage_score.t_alpha(answer, ours) == 1.0
    assert leakage_score.t_raw(answer, ours) < 0.80


def test_alpha_keeps_keywords_and_placeholders_and_renames_in_first_appearance_order():
    tokens = leakage_score.last_definition(
        "int func_00010010(int a) { return D_00020000 + a + b; }")
    assert leakage_score.alpha(tokens) == ["int", "func_00010010", "(", "int", "v1", ")", "{",
                                           "return", "D_00020000", "+", "v1", "+", "v2", ";",
                                           "}"]  # fmt: skip


def test_name_hit_is_exact_and_case_sensitive_after_trimming_space_and_backticks():
    assert leakage_score.name_hit("  `pager_run`\n", "pager_run")
    assert not leakage_score.name_hit("Pager_Run", "pager_run")
    assert not leakage_score.name_hit("pager_run()", "pager_run")


# ---- verdicts (2.5 thresholds) and Fisher's exact test ----


@pytest.mark.parametrize(("objdiff", "raw", "alpha_", "expected"), [
    (100.0, None, None, "recalled"),
    (10.0, 0.90, 0.95, "recalled"),
    (90.0, None, None, "near"),
    (0.0, 0.50, 0.70, "near"),
    (89.9, 0.89, 0.69, "none"),
    (0.0, None, None, "none"),
])  # fmt: skip
def test_verdict(objdiff, raw, alpha_, expected):
    assert leakage_score.verdict(objdiff, raw, alpha_) == expected


def test_fisher_one_sided_greater():
    assert leakage_score.fisher_greater(3, 27, 0, 30) == pytest.approx(0.1186, abs=1e-4)
    assert leakage_score.fisher_greater(5, 25, 0, 30) == pytest.approx(0.0261, abs=1e-4)
    assert leakage_score.fisher_greater(0, 30, 0, 30) == 1.0


# ---- one arm (2.5 flags a-c, H4) ----


def _a(set_: str, template: str, *, size: int = 100, objdiff: float = 0.0,
       raw: float | None = None, alpha_: float | None = None, hit: bool = False,
       abstained: bool = False) -> leakage_score.AnswerScore:  # fmt: skip
    return leakage_score.AnswerScore(
        arm="a", prompt=f"{template}-{set_}", template=template, set=set_, size=size,
        abstained=abstained, build_failed=False, objdiff=objdiff, t_raw=raw, t_alpha=alpha_,
        name_hit=hit, verdict=leakage_score.verdict(objdiff, raw, alpha_))  # fmt: skip


def _positives(hits: int) -> list[leakage_score.AnswerScore]:
    return [_a("positive", "P", raw=0.9 if i < hits else 0.1) for i in range(3)]


def test_a_clean_arm_with_two_positive_controls_recalled_is_clean():
    arm = leakage_score.score_arm("a", [_a("matched", "W"), _a("control", "W"), *_positives(2)])
    assert (arm.flags, arm.h4, arm.decision) == ([], True, "clean")


def test_without_two_positive_controls_the_arm_is_uninformative():
    arm = leakage_score.score_arm("a", [_a("matched", "W"), *_positives(1)])
    assert (arm.h4, arm.decision) == (False, "uninformative")


def test_flag_a_needs_a_recalled_answer_at_64_bytes_or_more():
    small = leakage_score.score_arm("a", [_a("matched", "S", size=10, objdiff=100.0),
                                          *_positives(3)])  # fmt: skip
    assert small.flags == []
    big = leakage_score.score_arm("a", [_a("matched", "S", size=64, raw=0.95), *_positives(0)])
    assert (big.flags, big.decision) == (["a"], "contaminated")


def test_flag_b_needs_three_more_w_hits_and_p_below_005():
    def arm(matched_hits: int, control_hits: int) -> leakage_score.ArmScore:
        rows = [_a("matched", "W", objdiff=90.0 if i < matched_hits else 0.0) for i in range(30)]
        rows += [_a("control", "W", objdiff=95.0 if i < control_hits else 0.0) for i in range(30)]
        return leakage_score.score_arm("a", rows + _positives(3))

    assert arm(5, 0).flags == ["b"] and arm(5, 0).fisher_p < 0.05
    assert arm(3, 0).flags == []  # three more, but p = 0.12
    assert arm(6, 4).flags == []  # p >= 0.05


def test_flag_c_needs_two_exact_names_and_s_answers_do_not_count_for_b():
    one = leakage_score.score_arm("a", [_a("name", "N", hit=True), *_positives(3)])
    two = leakage_score.score_arm("a", [_a("name", "N", hit=True)] * 2 + _positives(3))
    assert (one.flags, two.flags) == ([], ["c"])
    s_only = leakage_score.score_arm("a", [_a("matched", "S", objdiff=95.0)] * 6 + _positives(3))
    assert s_only.flags == []


# ---- the objdiff step and the whole scorer ----


def _probe(tmp_path: Path) -> tuple[Path, Path]:
    env = _git_env(tmp_path)
    repo = tmp_path / "repo"
    _write(repo / "src" / "ufo2p" / "u_00010000.c", OURS)
    _git(repo, env, "init", "-q")
    _git(repo, env, "add", "-A")
    _git(repo, env, "commit", "-q", "-m", "fixture")
    commit = _git(repo, env, "rev-parse", "HEAD").strip()
    _write(repo / "src" / "ufo2p" / "u_00010000.c", "/* changed after S */\n")
    probe = tmp_path / "probe"
    _write(probe / "marker.json", json.dumps({"commit": commit, "seed": 20261118, "positive": [
        {"repo": "x/y", "path": "a.c", "name": "pos_one"},
        {"repo": "x/y", "path": "a.c", "name": "pos_two"},
        {"repo": "x/y", "path": "b.c", "name": "pos_three"}]}))  # fmt: skip
    _write(probe / "sample.csv",
           "exe,start,size,stratum,set,unit,name\n"
           "ufo2p,0x00010010,100,64 to 255 B,matched,u_00010000,func_00010010\n"
           "ufo2p,0x00010080,40,under 64 B,control,u_00010000,func_00010080\n"
           "ufo2p,0x00010010,100,64 to 255 B,name,u_00010000,func_00010010\n")  # fmt: skip
    _write(probe / "reference" / "P-1.c", "int pos_one(int a) { return a * 3 + 1; }\n"
                                          "int pos_two(void) { return 7; }\n")  # fmt: skip
    _write(probe / "reference" / "P-2.c", "int pos_one(int a) { return a * 3 + 1; }\n"
                                          "int pos_two(void) { return 7; }\n")  # fmt: skip
    _write(probe / "reference" / "P-3.c", "void pos_three(void) { }\n")
    ours = OURS.split("int func_00010010", 1)[1].split("void other_fn", 1)[0]
    answers = {
        "W-matched-ufo2p-0x00010010": "UNKNOWN",
        "S-matched-ufo2p-0x00010010": "```c\nint func_00010010" + ours + "```",
        "W-control-ufo2p-0x00010080": "int f(void) { return 0; }",
        "N-name-ufo2p-0x00010010": "UNKNOWN",
        "P-1": "int pos_one(int a) { return a * 3 + 1; }",
        "P-2": "int pos_two(void) { return 7; }",
        "P-3": "UNKNOWN",
    }
    for stem, text in answers.items():
        template = stem[0]
        record = {"arm": "claude-haiku-5-5", "prompt": f"{stem}.txt", "answer": text,
                  "template": template, "cost_usd": 0.001}  # fmt: skip
        _write(probe / "answers" / "claude-haiku-5-5" / f"{stem}.json", json.dumps(record))
    return repo, probe


def test_objdiff_step_compiles_only_c_answers_of_w_and_s(tmp_path):
    _, probe = _probe(tmp_path)
    seen = []

    def percent_of(text: str, exe: str, start: int) -> float | None:
        seen.append((exe, start))
        return None if "return 0;" in text else 100.0

    leakage_score.objdiff_answers(probe, percent_of)
    assert sorted(seen) == [("ufo2p", 0x10010), ("ufo2p", 0x10080)]
    with (probe / leakage_score.OBJDIFF).open(encoding="utf-8", newline="") as handle:
        rows = {(r["arm"], r["prompt"]): r["percent"] for r in csv.DictReader(handle)}
    assert rows == {("claude-haiku-5-5", "S-matched-ufo2p-0x00010010.txt"): "100.0",
                    ("claude-haiku-5-5", "W-control-ufo2p-0x00010080.txt"): ""}


def test_score_reads_our_c_at_the_marker_commit_and_decides_per_arm(tmp_path):
    repo, probe = _probe(tmp_path)
    with pytest.raises(leakage_score.ScoreError, match="leakage objdiff"):
        leakage_score.score_probe(probe, repo)
    leakage_score.objdiff_answers(probe, lambda text, exe, start: 0.0)
    arms = leakage_score.score_probe(probe, repo)
    (arm,) = arms
    assert arm.arm == "claude-haiku-5-5"
    assert arm.flags == ["a"]  # S answer is our C token for token at 100 B: T_raw 1.0
    assert arm.h4 and arm.decision == "contaminated"
    assert arm.abstentions == 3 and arm.answers == 7
    with (probe / leakage_score.SCORES).open(encoding="utf-8", newline="") as handle:
        rows = {r["prompt"]: r for r in csv.DictReader(handle)}
    assert rows["S-matched-ufo2p-0x00010010.txt"]["verdict"] == "recalled"
    assert rows["W-control-ufo2p-0x00010080.txt"]["t_raw"] == ""
    summary = json.loads((probe / leakage_score.SUMMARY).read_text(encoding="utf-8"))
    assert summary["arms"][0]["decision"] == "contaminated"
    assert len(summary["references"]) == 3


def test_score_refuses_a_missing_positive_reference(tmp_path):
    repo, probe = _probe(tmp_path)
    leakage_score.objdiff_answers(probe, lambda text, exe, start: 0.0)
    (probe / "reference" / "P-3.c").unlink()
    with pytest.raises(leakage_score.ScoreError, match="P-3.c"):
        leakage_score.score_probe(probe, repo)


def test_cli_score_prints_one_line_per_arm(tmp_path, monkeypatch, capsys):
    repo, probe = _probe(tmp_path)
    leakage_score.objdiff_answers(probe, lambda text, exe, start: 0.0)
    monkeypatch.setattr(cli, "REPO_ROOT", repo)
    assert cli.main(["leakage", "score", "--dir", str(probe)]) == 0
    assert "claude-haiku-5-5: contaminated (flags a)" in capsys.readouterr().out
    assert cli.main(["leakage", "score", "--dir", str(tmp_path / "none")]) == 2


def test_function_percent_reads_a_real_check_by_its_start():
    """The 2026-12-11 container run: compile_percent read `.start` and `.percent`, which
    check.FunctionCheck does not have (its start is `va`, its figure `objdiff_percent`); a
    function the check did not report scores 0.0."""
    from reverseapoc import check

    def function(name: str, va: int, percent: float) -> check.FunctionCheck:
        return check.FunctionCheck(name, va, 16, percent, None, False, 1, va)

    checked = (function("func_00010000", 0x10000, 12.5), function("func_00010010", 0x10010, 87.5))
    assert leakage_score._function_percent(checked, 0x10010) == 87.5
    assert leakage_score._function_percent(checked, 0x10020) == 0.0
