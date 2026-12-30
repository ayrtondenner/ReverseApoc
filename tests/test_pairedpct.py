"""The held-v4 analysis (docs/benchmarks/held-v4-models-55-vs-56.md): paired best percents."""

from __future__ import annotations

import itertools
import json

import pytest

from reverseapoc import pairedpct
from test_stats import _attempt_v3


def _brute(diffs: list[float]) -> float:
    """The definition itself: every sign assignment of the non-zero differences' mid-ranks."""
    diffs = [d for d in diffs if d]
    size = sorted(abs(d) for d in diffs)
    ranks = [sum(i + 1 for i, s in enumerate(size) if s == abs(d)) / size.count(abs(d))
             for d in diffs]  # fmt: skip
    mean = sum(ranks) / 2
    seen = abs(sum(r for r, d in zip(ranks, diffs, strict=True) if d > 0) - mean)
    sums = [sum(r for r, up in zip(ranks, signs, strict=True) if up)
            for signs in itertools.product((False, True), repeat=len(ranks))]  # fmt: skip
    return sum(abs(s - mean) >= seen - 1e-9 for s in sums) / len(sums)


@pytest.mark.parametrize("diffs", [
    [1.0, 2.0, 3.0, 4.0, 5.0],
    [1.0, -1.0, 2.0, 2.0, -3.0, 0.0],
    [0.5, 0.5, 0.5, -0.5],
    [-7.25, 3.5, 3.5, -3.5, 10.0, 0.0, 1.0, -2.0],
])  # fmt: skip
def test_the_p_value_is_the_exact_sign_flip_share(diffs):
    assert pairedpct.wilcoxon(diffs).p == pytest.approx(_brute(diffs), abs=1e-12)


def test_a_known_value_and_the_direction():
    found = pairedpct.wilcoxon([1.0, 2.0, 3.0, 4.0, 5.0])
    assert found.p == pytest.approx(2 / 32) and (found.plus, found.minus) == (15.0, 0.0)
    assert found.used == 5 and found.zeros == 0


def test_no_difference_at_all_is_p_one():
    found = pairedpct.wilcoxon([0.0, 0.0])
    assert (found.p, found.used, found.zeros) == (1.0, 0, 2)


def test_a_full_set_of_rows_is_exact_and_fast():
    assert 0.0 < pairedpct.wilcoxon([(-1) ** i * (i % 40) / 4 for i in range(120)]).p <= 1.0


def _record(run, start, percent, outcome="PARTIAL", abort=None):
    check = {"runs": 1, "best_percent": percent, "sweep_hit": None, "needs": None}
    return _attempt_v3(run=run, exe="tacp", start=f"0x{start:08X}", function=f"func_{start:08X}",
                       outcome=outcome, abort_reason=abort, check=check, hold_run=True)  # fmt: skip


def test_rows_pair_only_where_both_models_have_a_score():
    records = [
        _record("r-old", 1, 50.0), _record("r-new", 1, 60.0),
        _record("r-old", 2, 99.0), _record("r-new", 2, 98.0, outcome="HOLD_EXACT"),  # counts 100
        _record("r-old", 3, None, outcome="GAVE_UP"), _record("r-new", 3, 70.0),
        _record("r-old", 4, None, outcome="GAVE_UP"), _record("r-new", 4, None, outcome="GAVE_UP"),
        _record("r-old", 5, 40.0, abort="tool"), _record("r-new", 5, 41.0),
        _record("r-old", 6, 80.0),
        _record("r-old", 7, 30.0, abort="timeout"), _record("r-new", 7, 20.0),
        _record("other", 8, 1.0),
    ]  # fmt: skip
    pair = pairedpct.compare(records, "r-old", "r-new")
    assert pair["paired"] == 3 and pair["higher"] == {"r-new": 2, "r-old": 1, "equal": 0}
    assert pair["mean_difference"] == pytest.approx((10 + 1 - 10) / 3)
    assert pair["left_out"] == {
        "only r-old has a score": ["tacp 0x00000006"],
        "only r-new has a score": ["tacp 0x00000003", "tacp 0x00000005"],
        "neither has a score": ["tacp 0x00000004"],
        "tool fault r-old": ["tacp 0x00000005"],
        "tool fault r-new": [],
    }


def test_main_adjusts_over_both_pairs_and_writes_nothing(tmp_path, capsys):
    log = tmp_path / "attempts.jsonl"
    rows = [_record(run, i, base + i) for run, base in
            (("a", 10.0), ("b", 20.0), ("c", 10.0), ("d", 10.0)) for i in range(1, 9)]  # fmt: skip
    log.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    assert pairedpct.main(["--log", str(log), "--pair", "a", "b", "--pair", "c", "d"]) == 0
    first, second = json.loads(capsys.readouterr().out)["pairs"]
    assert first["p"] == pytest.approx(2 / 256) and first["holm_p"] == pytest.approx(4 / 256)
    assert first["decision"] == "b closer" and second["decision"] == "no difference shown"
    assert [p.name for p in tmp_path.iterdir()] == ["attempts.jsonl"]


def test_a_run_with_no_record_is_an_error(tmp_path, capsys):
    log = tmp_path / "attempts.jsonl"
    log.write_text(json.dumps(_record("a", 1, 10.0)) + "\n", encoding="utf-8")
    assert pairedpct.main(["--log", str(log), "--pair", "a", "zz"]) == 2
    assert "zz" in capsys.readouterr().err
