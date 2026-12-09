"""docs/benchmarks/held-v2-order-replication.md: the similarity-order replication on a held base
run, from two order dry runs (`drive --dry-run --json --order score|similarity`) and the run's
attempt records. Synthetic captures and logs only."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from reverseapoc import orderperm
from test_stats import _log, _on_v3

A, B, C, D = (("ufo2p", 0x10000 + 16 * i) for i in range(4))


def _pick(key, tier=1, pass_n=1, similarity=None, **extra) -> dict:
    doc = {"exe": key[0], "start": f"0x{key[1]:08X}", "tier": tier, "level": 0,
           "pass": pass_n, **extra}  # fmt: skip
    if similarity is not None:
        doc["similarity"] = similarity
    return doc


def _capture(*picks: dict) -> dict:
    return {"picks": list(picks), "held": 0, "held_starts": []}


def test_positions_are_the_index_within_each_pass_and_tier_group():
    """0-based index in the capture's order within its (pass, tier) group, over (size - 1); a
    group of one gives 0; a pick over the cap has no tier and no position."""
    doc = _capture(_pick(A), _pick(B), _pick(C), _pick(D, tier=2),
                   {"exe": "tacp", "start": "0x00020000", "over_cap": {"size": 9, "cap": 8}})
    positions = orderperm.positions(doc)
    assert positions == {A: ((1, 1), 0.0), B: ((1, 1), 0.5), C: ((1, 1), 1.0),
                         D: ((1, 2), 0.0)}  # fmt: skip


def test_statistic_is_score_minus_similarity_over_the_exact_picks():
    """T > 0 when similarity puts the exact picks earlier."""
    score = {A: ((1, 1), 1.0), B: ((1, 1), 0.0)}
    similarity = {A: ((1, 1), 0.0), B: ((1, 1), 1.0)}
    assert orderperm.statistic({A}, score, similarity) == 1.0
    assert orderperm.statistic({B}, score, similarity) == -1.0


def test_exact_enumeration_when_the_label_sets_are_few():
    """One group of three with differences 1, 0, -1 and one exact pick at 1: T = 1, and two of
    the three label sets have |T*| >= 1, so p = 2/3, by enumeration."""
    diffs = {A: 1.0, B: 0.0, C: -1.0}
    result = orderperm.permutation_p({(1, 1): [A, B, C]}, diffs, {A})
    assert result == (pytest.approx(2 / 3), "exact")


def test_groups_permute_separately():
    """Exact picks are reshuffled only inside their own group: with one exact pick per group of
    two, the four label sets give T* in {2, 0, 0, -2}, so T = 2 has p = 2/4."""
    diffs = {A: 1.0, B: -1.0, C: 1.0, D: -1.0}
    groups = {(1, 1): [A, B], (1, 2): [C, D]}
    assert orderperm.permutation_p(groups, diffs, {A, C}) == (pytest.approx(0.5), "exact")


def test_sampling_past_the_limit_is_seeded_and_reproducible():
    """Over 100,000 label sets: 100,000 draws from random.Random(20261209), the same p each
    time; all-zero differences give p = 1."""
    keys = [("ufo2p", 0x10000 + 16 * i) for i in range(40)]
    diffs = {key: (i % 7 - 3) / 3 for i, key in enumerate(keys)}
    exact = set(keys[:10])
    first = orderperm.permutation_p({(1, 1): keys}, diffs, exact)
    assert first[1] == "sampled" and 0.0 <= first[0] <= 1.0
    assert orderperm.permutation_p({(1, 1): keys}, diffs, exact) == first
    zeros = dict.fromkeys(keys, 0.0)
    assert orderperm.permutation_p({(1, 1): keys}, zeros, exact) == (1.0, "sampled")


def _files(tmp_path: Path, score: dict, similarity: dict, *records: dict) -> list[str]:
    (tmp_path / "score.json").write_text(json.dumps(score), encoding="utf-8")
    (tmp_path / "similarity.json").write_text(json.dumps(similarity), encoding="utf-8")
    log = _log(tmp_path, *records)
    return ["--score", str(tmp_path / "score.json"), "--similarity",
            str(tmp_path / "similarity.json"), "--run", "held-a", "--log", str(log)]  # fmt: skip


def test_analyse_keeps_finished_picks_both_captures_list(tmp_path, capsys):
    """Analysed: finished in the run (stats' rule: a cut-short record does not count), listed
    by both captures, not over the cap. The run's exact picks are its HOLD_EXACT records."""
    score = _capture(_pick(A), _pick(B), _pick(C), _pick(D))
    similarity = _capture(_pick(C, similarity=0.9), _pick(A, similarity=0.8),
                          _pick(B, similarity=0.2))  # D missing from this capture
    records = [_on_v3(A[1], run="held-a", hold_run=True, outcome="PARTIAL"),
               _on_v3(B[1], run="held-a", hold_run=True, outcome="PARTIAL"),
               _on_v3(C[1], run="held-a", hold_run=True, outcome="HOLD_EXACT"),
               _on_v3(D[1], run="held-a", hold_run=True, outcome="HOLD_EXACT"),
               _on_v3(0x90000, run="other", outcome="MATCHED")]  # fmt: skip
    assert orderperm.main(_files(tmp_path, score, similarity, *records)) == 0
    doc = json.loads(capsys.readouterr().out)
    # positions come from each capture's whole list: score A 0, B 1/3, C 2/3 (D 1);
    # similarity C 0, A 1/2, B 1. Differences A -1/2, B -2/3, C 2/3; T = 2/3 (C exact), and
    # two of the three label sets (B, C) have |T*| >= 2/3
    assert doc["analysed"] == 3 and doc["exact"] == 1
    assert doc["left_out"] == {"not_in_both_captures": 1, "unfinished": 0}
    assert doc["T"] == pytest.approx(2 / 3)
    assert doc["method"] == "exact" and doc["p"] == pytest.approx(2 / 3)
    assert doc["decision"] == "no difference shown"
    # first half: position under 0.5; C is in it under similarity only
    assert doc["first_half"] == {"score": 0, "similarity": 1}
    assert doc["mann_whitney"]["u"] == 2.0  # C's 0.9 above A's 0.8 and B's 0.2
    assert doc["captures"] == {"score": str(tmp_path / "score.json"),
                               "similarity": str(tmp_path / "similarity.json")}  # fmt: skip


def test_groups_must_agree_between_the_captures(tmp_path, capsys):
    """A pick in another (pass, tier) under the other order means the captures did not come
    from one state: refused, exit 2."""
    score = _capture(_pick(A), _pick(B))
    similarity = _capture(_pick(A, tier=2), _pick(B))
    records = [_on_v3(A[1], run="held-a", hold_run=True), _on_v3(B[1], run="held-a",
                                                                 hold_run=True)]  # fmt: skip
    assert orderperm.main(_files(tmp_path, score, similarity, *records)) == 2
    assert "group" in capsys.readouterr().err


@pytest.mark.parametrize(("t", "p", "decision"), [
    (1.0, 0.01, "support for similarity order"),
    (-1.0, 0.01, "against similarity order"),
    (1.0, 0.05, "no difference shown"),
])  # fmt: skip
def test_decision_lines(t, p, decision):
    assert orderperm.decision(t, p) == decision


def test_mann_whitney_describes_the_ratio_of_exact_against_other_picks():
    """U counts the (exact, other) pairs where the exact pick's ratio is higher, ties half."""
    assert orderperm.mann_whitney_u([0.9, 0.5], [0.5, 0.1]) == 3.5
