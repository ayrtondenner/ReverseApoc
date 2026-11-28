"""Todo twin-aware-picking (owner approval 2026-11-28): within each pass the tier queue offers a
row with more unmatched twins (rows of either EXE with the same relocation-masked body,
twins.masked) first, since one match there lets `reverseapoc twins` land the others with no
session. Pass order (D-08) stays first; fixed pick lists keep their order. Made-up bodies,
mnemonic sequences and addresses only."""

from __future__ import annotations

import json
from dataclasses import replace

from reverseapoc import driver, picker
from test_driver_pick import (
    TA,
    TACP,
    TB,
    TC,
    UFO2P,
    _member,
    _picks_file,
    _rig_world,
    _signed_rig,
    _tq,
)
from test_picker_similarity import FAR, LEAF, NEAR, TM, TWIN, _sequences

X1, X2 = 0x00130000, 0x00130100  # TACP rows sharing TB's body (made up)
SCORES = {TA: 10, TB: 50, TC: 90}  # by score alone: TA, TB, TC


def _bodies(table):
    """picker.Twins over {key: body}, nothing matched."""
    return picker.Twins(table, matched=())


def test_twins_count_the_other_rows_of_a_body_until_one_is_matched():
    """A row counts the other rows of its body, across and inside the EXEs; a row with a body
    of its own counts 0. Once one row of the body is matched, every row of it counts 0: twins
    lands the rest."""
    table = {(UFO2P, TA): b"a", (UFO2P, TB): b"b", (TACP, X1): b"b", (TACP, X2): b"b"}
    twins = _bodies(table)
    assert [twins.count(k) for k in table] == [0, 2, 2, 2]
    assert twins.count((UFO2P, 0x777)) == 0  # no body: no game/thunk row
    twins.matched((TACP, X1))
    assert [twins.count(k) for k in table] == [0, 0, 0, 0]
    assert picker.Twins(table, matched=[(TACP, X2)]).count((UFO2P, TB)) == 0


def test_a_row_with_unmatched_twins_goes_first_within_its_pass():
    """TB has 2 unmatched twins in TACP and the worse score; it still goes before TA (0)."""
    rows = [_member(a) for a in (TA, TB, TC)]
    table = {(UFO2P, TB): b"b", (TACP, X1): b"b", (TACP, X2): b"b"}
    assert [i.pick.start for i in _tq(rows, scores=SCORES).preview(10)] == [TA, TB, TC]
    q = _tq(rows, scores=SCORES, twins=_bodies(table))
    assert [i.pick.start for i in q.preview(10)] == [TB, TA, TC]


def test_pass_order_comes_before_twins():
    """D-08 first: TA's pass 1 (no twins) runs before TB's pass 2 (2 twins)."""
    rows = [_member(a) for a in (TA, TB)]
    table = {(UFO2P, TB): b"b", (TACP, X1): b"b", (TACP, X2): b"b"}
    q = _tq(rows, scores=SCORES, passes={(UFO2P, TB): 1}, twins=_bodies(table))
    assert q.next_item().pick.start == TA


def test_a_matched_twin_ends_the_preference():
    """A body with a matched row buys nothing more: at the start (status.csv's matched set) and
    once the night lands one of its rows."""
    rows = [_member(a) for a in (TA, TB)]
    table = {(UFO2P, TB): b"b", (TACP, X1): b"b", (TACP, X2): b"b"}
    done = picker.Twins(table, matched=[(TACP, X1)])
    assert _tq(rows, scores=SCORES, twins=done).next_item().pick.start == TA
    q = _tq(rows, scores=SCORES, twins=_bodies(table))
    assert q.next_item().pick.start == TB
    q.finish((TACP, X2), matched=True)
    assert q.next_item().pick.start == TA


def test_twins_lead_then_similarity():
    """Under the similarity order a row with twins still leads its pass; similarity then ranks
    the rest (TB 1.0, TC 0.83)."""
    rows = [_member(a) for a in (TA, TB, TC)]
    sequences = {(UFO2P, TA): FAR, (UFO2P, TB): LEAF, (UFO2P, TC): NEAR, (TACP, TM): TWIN}
    similar = picker.Similarity(_sequences(sequences), matched=[(TACP, TM)])
    q = _tq(rows, similarity=similar, twins=_bodies({(UFO2P, TA): b"a", (TACP, X1): b"a"}))
    assert [i.pick.start for i in q.preview(10)] == [TA, TB, TC]
    assert [i.pick.start for i in q.only({(UFO2P, TA), (UFO2P, TC)}).preview(10)] == [TA, TC]


def _twin_rig(tmp_path):
    """A signed rig: leaves TA, TB, TC (scores alike, so TA, TB, TC by start); TC shares its
    masked body with TACP's X1 and X2, none matched."""
    rig = _signed_rig(tmp_path, [_member(a) for a in (TA, TB, TC)])
    worlds = _rig_world(rig.packs, (TA, TB, TC), ())
    bodies = {UFO2P: {TA: b"a", TB: b"b", TC: b"c"}, TACP: {X1: b"c", X2: b"c"}}
    worlds = {exe: replace(world, bodies=lambda exe=exe: bodies[exe])
              for exe, world in worlds.items()}  # fmt: skip
    return rig, worlds


def test_the_night_queue_prefers_twins_by_default(tmp_path):
    rig, worlds = _twin_rig(tmp_path)
    deps = driver.real_deps(rig.options(), rig.seams(world=lambda: worlds), worlds)
    assert [i.pick.start for i in deps.queue(frozenset()).preview(10)] == [TC, TA, TB]


def test_a_dry_run_shows_the_twin_order(tmp_path, capsys):
    rig, worlds = _twin_rig(tmp_path)
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, seams={"world": lambda: worlds})
    assert code == 0, out
    assert [int(p["start"], 16) for p in json.loads(out)["picks"]] == [TC, TA, TB]


def test_fixed_pick_lists_keep_their_order(tmp_path, capsys):
    """A `--picks` night (a hold run's too) and a `--stratify --write-picks` list keep the
    order they had before twins: the queue's own, by start here."""
    rig, worlds = _twin_rig(tmp_path)
    picks = _picks_file(tmp_path, [(UFO2P, TA), (UFO2P, TC)])
    for hold in (False, True):
        options = rig.options(picks=picks, hold=hold)
        deps = driver.real_deps(options, rig.seams(world=lambda: worlds), worlds)
        assert [i.pick.start for i in deps.queue(frozenset()).preview(10)] == [TA, TC]
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, picks=picks,
                             seams={"world": lambda: worlds})  # fmt: skip
    assert code == 0, out
    assert [int(p["start"], 16) for p in json.loads(out)["picks"]] == [TA, TC]
    assert [i.pick.start for i in driver.restricted_picks(rig.options(picks=picks), worlds,
                                                          10)] == [TA, TC]  # fmt: skip
    source = driver.tier_source(rig.repo / "config", worlds)  # stratify's and the held list's
    assert [i.pick.start for i in source(None).preview(10)] == [TA, TB, TC]


def test_a_stratified_list_keeps_the_queue_order(tmp_path, capsys):
    """`--stratify 2,2,1 --write-picks`: the 300-byte row with a TACP twin is not pulled ahead;
    the list is the queue's first rows per size group, as before twins."""
    from test_driver_pick import _strata_rig

    rig, starts, worlds = _strata_rig(tmp_path, [])
    worlds = {exe: replace(world, bodies=lambda exe=exe: {
        UFO2P: {starts[5]: b"t"}, TACP: {X1: b"t"}}[exe]) for exe, world in worlds.items()}
    path = tmp_path / "out" / "picks.txt"
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, stratify=(2, 2, 1),
                             write_picks=path, seams={"world": lambda: worlds})  # fmt: skip
    assert code == 0, out
    assert [int(p["start"], 16) for p in json.loads(out)["picks"]] == starts[:5]
