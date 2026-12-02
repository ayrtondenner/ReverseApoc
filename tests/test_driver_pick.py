"""The driver's picker (AGT-07, D-07, D-09, D-10): status-aware, variety-ruled picks over score's
P16 survivors; and the tier queue (07-26; DEC-02, D-04, D-08, D-22, D-23): a signed tier's
must-match members callees first, unlimited passes, hubs after members. Synthetic candidates,
call graphs and mechanics data only: every address, name and unit below is made up."""

from __future__ import annotations

import datetime
import json
import random
from dataclasses import dataclass, replace
from pathlib import Path

import pytest

from reverseapoc import driver, mechanics, picker, status
from reverseapoc.callgraph import DIRECT, MIDROW, CallGraph, Edge
from reverseapoc.mechanics import ROLE_ASM, ROLE_CLOSURE, ROLE_HUB, ROLE_MEMBER, MemberRow
from reverseapoc.picker import (
    END_BLOCKED,
    END_EXHAUSTED,
    Pick,
    PickerError,
    matched_starts,
    pilot,
    queue,
    requeue,
)
from reverseapoc.score import Candidate

UFO2P = "ufo2p"
TACP = "tacp"
REGION = 0x10000
SPREAD_BASE = 0x00010000  # one candidate per 64 KiB region, so the variety rule never binds


def _candidate(start: int, score: int, *, size: int = 20, chk: bool = False) -> Candidate:
    return Candidate(start, f"func_{start:08X}", size, score, (f"size {size}",), chk=chk)


def _spread_pool(count: int, *, seed: int) -> tuple[list[Candidate], dict[int, str]]:
    """`count` candidates, each in its own unit and region, scores 100.. in a shuffled order."""
    pool = [_candidate(SPREAD_BASE + i * REGION, 100 + i) for i in range(count)]
    random.Random(seed).shuffle(pool)
    return pool, {c.address: f"u_{c.address:08x}" for c in pool}


def _two_pools(count: int = 20):
    ufo, ufo_units = _spread_pool(count, seed=1)
    tac, tac_units = _spread_pool(count, seed=2)
    return {UFO2P: ufo, TACP: tac}, {UFO2P: ufo_units, TACP: tac_units}


# ---- Task 1: interleave, exclusion, tie order ----


def test_pilot_interleaves_five_and_five():
    pools, units = _two_pools()
    picks = pilot(pools, units=units, excluded=frozenset(), difficult=frozenset())
    assert len(picks) == 10
    assert [p.exe for p in picks] == [UFO2P, TACP] * 5
    for exe in (UFO2P, TACP):
        mine = [p for p in picks if p.exe == exe]
        assert [p.score for p in mine] == [100, 101, 102, 103, 104]  # easiest first
        assert all(p.unit == units[exe][p.start] for p in mine)
    first = picks[0]
    assert first == Pick(UFO2P, SPREAD_BASE, f"func_{SPREAD_BASE:08X}", f"u_{SPREAD_BASE:08x}",
                         20, 100)  # fmt: skip


def test_queue_skips_excluded_and_difficult():
    pools, units = _two_pools(6)
    easiest = SPREAD_BASE  # score 100 in both pools
    second = SPREAD_BASE + REGION  # score 101
    excluded = {(UFO2P, easiest), (TACP, second)}
    difficult = {(UFO2P, second)}
    picks = list(queue(pools, units=units, excluded=excluded, difficult=difficult))
    keys = {(p.exe, p.start) for p in picks}
    assert keys.isdisjoint(excluded | difficult)
    assert len(picks) == 12 - 3
    assert [p.start for p in picks if p.exe == UFO2P][0] == SPREAD_BASE + 2 * REGION
    assert [p.start for p in picks if p.exe == TACP][0] == easiest


def test_equal_scores_order_by_start():
    high, low = SPREAD_BASE + 5 * REGION, SPREAD_BASE + REGION
    pools = {UFO2P: [_candidate(high, 50), _candidate(low, 50), _candidate(SPREAD_BASE, 60)]}
    units = {UFO2P: {high: "u_a", low: "u_b", SPREAD_BASE: "u_c"}}
    picks = list(queue(pools, units=units, excluded=(), difficult=()))
    assert [p.start for p in picks] == [low, high, SPREAD_BASE]
    again = list(queue({UFO2P: list(reversed(pools[UFO2P]))}, units=units, excluded=(),
                       difficult=()))  # fmt: skip
    assert again == picks  # stable across runs, whatever order the pool arrives in


def test_queue_continues_with_the_other_exe_when_one_runs_out():
    pools, units = _two_pools(3)
    pools[TACP] = pools[TACP][:1]
    picks = list(queue(pools, units=units, excluded=(), difficult=()))
    assert [p.exe for p in picks] == [UFO2P, TACP, UFO2P, UFO2P]


def test_pilot_refuses_a_short_exe():
    """Fix round 1 (I2): a pool that cannot give 5 picks is an error naming the EXE, its count
    and why its queue ended, never a silently short pilot."""
    pools, units = _two_pools()
    pools[TACP] = pools[TACP][:2]
    with pytest.raises(PickerError, match=rf"{TACP} 2 of 5 \({END_EXHAUSTED}\)") as err:
        pilot(pools, units=units, excluded=(), difficult=())
    assert UFO2P not in str(err.value)


def test_pilot_names_a_variety_shortfall():
    pool = [_candidate(SPREAD_BASE + i * REGION, 10 + i) for i in range(6)]
    pools, units = _two_pools()
    pools[UFO2P] = pool
    units[UFO2P] = dict.fromkeys((c.address for c in pool), "u_one")
    with pytest.raises(PickerError, match=rf"{UFO2P} 2 of 5 \({END_BLOCKED}\)"):
        pilot(pools, units=units, excluded=(), difficult=())


def test_pilot_refuses_per_exe_below_one():
    pools, units = _two_pools()
    with pytest.raises(PickerError, match="per_exe"):
        pilot(pools, units=units, excluded=(), difficult=(), per_exe=0)


def test_queue_says_why_each_exe_ended():
    """I2: `ended` tells an exhausted pool from one the variety rule blocks, which is what
    requeue's pool_empty needs."""
    blocked = [_candidate(SPREAD_BASE + i * REGION, 10 + i) for i in range(3)]
    pools = {UFO2P: blocked, TACP: [_candidate(SPREAD_BASE, 10)]}
    units = {UFO2P: dict.fromkeys((c.address for c in blocked), "u_one"),
             TACP: {SPREAD_BASE: "u_t"}}  # fmt: skip
    q = queue(pools, units=units, excluded=(), difficult=())
    assert q.ended == {}
    assert len(list(q)) == 3
    assert q.ended == {UFO2P: END_BLOCKED, TACP: END_EXHAUSTED}
    assert not q.pool_empty(UFO2P)
    assert q.pool_empty(TACP)


def test_skipped_candidates_do_not_count_as_blocked():
    pool = [_candidate(SPREAD_BASE, 10), _candidate(SPREAD_BASE + REGION, 11)]
    q = queue({UFO2P: pool}, units={UFO2P: _own_units(pool)},
              excluded={(UFO2P, SPREAD_BASE + REGION)}, difficult=())  # fmt: skip
    assert len(list(q)) == 1
    assert q.ended[UFO2P] == END_EXHAUSTED
    assert q.pool_empty(TACP)  # an EXE in `order` with no pool is an exhausted one


def test_queue_refuses_pool_keys_outside_order():
    """M2: a pool keyed by the manifest name instead of the EXE stem is refused, not ignored."""
    pools, units = _two_pools(2)
    pools["UFO2P.EXE"] = pools.pop(UFO2P)
    with pytest.raises(PickerError, match="UFO2P.EXE"):
        queue(pools, units=units, excluded=(), difficult=())


def test_chk_candidates_come_last():
    """Fix round 1 (I1): score's own easiest-first rank, (__CHK, score, start). A __CHK function
    needs owner-only cflags (D-18), so it goes after every candidate without one."""
    chk_low = _candidate(SPREAD_BASE, 10, chk=True)
    plain_high = _candidate(SPREAD_BASE + REGION, 90)
    plain_tie = _candidate(SPREAD_BASE + 2 * REGION, 10)
    pool = [chk_low, plain_high, plain_tie]
    picks = list(queue({UFO2P: pool}, units={UFO2P: _own_units(pool)}, excluded=(),
                       difficult=()))  # fmt: skip
    assert [p.start for p in picks] == [plain_tie.address, plain_high.address, chk_low.address]


@dataclass(frozen=True)
class _Row:
    start: int
    status: str


def _status_path(root):
    return lambda exe: root / exe / "status.csv"


def test_matched_starts_reads_status_through_the_seam(tmp_path):
    tables = {UFO2P: [_Row(0x1000, "matched"), _Row(0x2000, "partial")],
              TACP: [_Row(0x3000, "matched")]}  # fmt: skip
    for exe in tables:
        (tmp_path / exe).mkdir()
        (tmp_path / exe / "status.csv").write_text("", encoding="utf-8")
    matched = matched_starts((UFO2P, TACP), path_of=_status_path(tmp_path),
                             read=lambda path: tables[path.parent.name])  # fmt: skip
    assert matched == {(UFO2P, 0x1000), (TACP, 0x3000)}


def test_missing_status_means_nothing_matched(tmp_path):
    (tmp_path / UFO2P).mkdir()
    (tmp_path / TACP).mkdir()

    def read(path):
        raise AssertionError(f"{path} does not exist and must not be read")

    assert matched_starts((UFO2P, TACP), path_of=_status_path(tmp_path), read=read) == frozenset()


def test_matched_starts_refuses_an_exe_without_a_config_dir(tmp_path):
    """M1: a wrong EXE key (no config/<exe>/) is not "nothing matched"."""
    (tmp_path / UFO2P).mkdir()
    with pytest.raises(PickerError, match="UFO2P.EXE"):
        matched_starts((UFO2P, "UFO2P.EXE"), path_of=_status_path(tmp_path), read=lambda p: [])


@pytest.mark.parametrize("error", [ValueError("line 3: unknown status"),
                                   FileNotFoundError("some/other/file")])  # fmt: skip
def test_matched_starts_lets_reader_errors_through(tmp_path, error):
    """M1: a malformed table, or a missing file other than status.csv itself, propagates."""
    (tmp_path / UFO2P).mkdir()
    (tmp_path / UFO2P / "status.csv").write_text("", encoding="utf-8")

    def read(path):
        raise error

    with pytest.raises(type(error)):
        matched_starts((UFO2P,), path_of=_status_path(tmp_path), read=read)


def test_queue_refuses_a_candidate_without_a_unit():
    """M3: refused when the queue is built, before any pick is handed out."""
    pools = {UFO2P: [_candidate(SPREAD_BASE, 10)], TACP: [_candidate(SPREAD_BASE, 5)]}
    with pytest.raises(PickerError, match="0x00010000"):
        queue(pools, units={UFO2P: {}, TACP: {SPREAD_BASE: "u_t"}}, excluded=(), difficult=())


def test_a_skipped_candidate_needs_no_unit():
    pool = [_candidate(SPREAD_BASE, 10), _candidate(SPREAD_BASE + REGION, 11)]
    units = {UFO2P: {SPREAD_BASE + REGION: "u_b"}}
    picks = list(queue({UFO2P: pool}, units=units, excluded={(UFO2P, SPREAD_BASE)}, difficult=()))
    assert [p.start for p in picks] == [SPREAD_BASE + REGION]


# ---- Task 2: the variety rule (D-10) and the difficult-list re-queue (D-07) ----

LOOKALIKE_FIRST = 0x0008A0E0  # UFO2P's eight look-alike 27-byte functions, 0x0008A0E0..0x0008A1C0
LOOKALIKE_STEP = 0x20


def _own_units(pool: list[Candidate]) -> dict[int, str]:
    return {c.address: f"u_{c.address:08x}" for c in pool}


def test_at_most_two_per_unit():
    same = [_candidate(SPREAD_BASE + i * REGION, 10 + i) for i in range(6)]
    others = [_candidate(SPREAD_BASE + (6 + i) * REGION, 50 + i) for i in range(3)]
    units = {UFO2P: dict.fromkeys((c.address for c in same), "u_same") | _own_units(others)}
    picks = list(queue({UFO2P: same + others}, units=units, excluded=(), difficult=()))
    assert [p.score for p in picks] == [10, 11, 50, 51, 52]
    assert sum(p.unit == "u_same" for p in picks) == 2


def test_at_most_three_per_region():
    lookalikes = [_candidate(LOOKALIKE_FIRST + i * LOOKALIKE_STEP, 27, size=27) for i in range(8)]
    assert lookalikes[-1].address == 0x0008A1C0
    elsewhere = _candidate(0x00120000, 90)
    pool = lookalikes + [elsewhere]
    picks = list(queue({UFO2P: pool}, units={UFO2P: _own_units(pool)}, excluded=(),
                       difficult=()))  # fmt: skip
    assert [p.start for p in picks] == [0x0008A0E0, 0x0008A100, 0x0008A120, 0x00120000]
    in_lookalike_region = [p for p in picks if p.start // REGION == LOOKALIKE_FIRST // REGION]
    assert len(in_lookalike_region) == 3


def test_region_boundary_is_start_floor_64k():
    """M5: 0x0008FFFF is still region 8, 0x00090000 opens region 9."""
    region8 = [_candidate(start, 10) for start in (0x0008FFC0, 0x0008FFD0, 0x0008FFE0, 0x0008FFFF)]
    region9 = _candidate(0x00090000, 11)
    pool = region8 + [region9]
    picks = list(queue({UFO2P: pool}, units={UFO2P: _own_units(pool)}, excluded=(),
                       difficult=()))  # fmt: skip
    assert [p.start for p in picks] == [0x0008FFC0, 0x0008FFD0, 0x0008FFE0, 0x00090000]


def test_variety_counts_per_exe():
    pools = {exe: [_candidate(LOOKALIKE_FIRST + i * LOOKALIKE_STEP, 27) for i in range(4)]
             for exe in (UFO2P, TACP)}  # fmt: skip
    units = {exe: _own_units(pool) for exe, pool in pools.items()}
    picks = list(queue(pools, units=units, excluded=(), difficult=()))
    assert [p.exe for p in picks] == [UFO2P, TACP] * 3  # TACP's region is not UFO2P's


def test_variety_exhaustion_ends_the_queue():
    pool = [_candidate(SPREAD_BASE + i * REGION, 10 + i) for i in range(5)]
    units = {UFO2P: dict.fromkeys((c.address for c in pool), "u_one")}
    picks = list(queue({UFO2P: pool}, units=units, excluded=(), difficult=()))
    assert [p.score for p in picks] == [10, 11]  # the rest is blocked: the queue ends


def test_variety_limits_are_parameters():
    pool = [_candidate(LOOKALIKE_FIRST + i * LOOKALIKE_STEP, 27) for i in range(8)]
    units = {UFO2P: dict.fromkeys((c.address for c in pool), "u_one")}
    picks = list(queue({UFO2P: pool}, units=units, excluded=(), difficult=(), max_per_unit=8,
                       max_per_region=5))  # fmt: skip
    assert len(picks) == 5
    wide = list(queue({UFO2P: pool}, units=units, excluded=(), difficult=(), max_per_unit=8,
                      region_size=LOOKALIKE_STEP))  # fmt: skip
    assert len(wide) == 8  # every look-alike in its own 32-byte region


@pytest.mark.parametrize("limit", ["max_per_unit", "max_per_region", "region_size"])
def test_variety_limits_below_one_are_refused(limit):
    pool = [_candidate(SPREAD_BASE, 10)]
    with pytest.raises(PickerError, match=limit):
        list(queue({UFO2P: pool}, units={UFO2P: _own_units(pool)}, excluded=(), difficult=(),
                   **{limit: 0}))  # fmt: skip


def test_requeue_on_exhausted_pool():
    difficult = {(UFO2P, 0x1000): frozenset(), (TACP, 0x2000): frozenset()}
    everything = requeue(difficult, matched=frozenset(), callees={}, pool_empty=True)
    assert everything == ((UFO2P, 0x1000), (TACP, 0x2000))
    assert requeue(difficult, matched=frozenset(), callees={}, pool_empty=False) == ()


def test_requeue_on_matched_callee():
    newly, known, never = (UFO2P, 0x1000), (UFO2P, 0x2000), (TACP, 0x3000)
    callee_new, callee_old, callee_open = (UFO2P, 0x9000), (UFO2P, 0x9100), (TACP, 0x9200)
    difficult = {
        newly: frozenset(),  # its callee was matched after it was capped
        known: frozenset({callee_old}),  # its only matched callee was matched before the cap
        never: frozenset(),
    }
    callees = {newly: (callee_new,), known: (callee_old,), never: (callee_open,)}
    matched = frozenset({callee_new, callee_old})
    assert requeue(difficult, matched=matched, callees=callees, pool_empty=False) == (newly,)


# ---- 07-26: the tier queue (DEC-02, D-04, D-08, D-22, D-23) ----

T1_ITEM, T2_ITEM = "997", "263-2"  # item ids of tiers 1 and 2
URLS = {T1_ITEM: "https://github.com/OpenApoc/OpenApoc/issues/997",
        T2_ITEM: "https://github.com/OpenApoc/OpenApoc/issues/263"}  # fmt: skip
SIGNED_ON = datetime.date(2026, 11, 2)
TA, TB, TC, TD, TE, TH, TS = (0x00020000 + 0x100 * i for i in range(7))
EXES = (UFO2P, TACP)


def _member(address: int, *, role: str = ROLE_MEMBER, items: tuple[str, ...] = (T1_ITEM,),
            exe: str = UFO2P) -> MemberRow:  # fmt: skip
    """A members-file row reached by `items`; a member row has them as its member items."""
    tiers = tuple(sorted({1 if i == T1_ITEM else 2 for i in items}))
    return MemberRow(exe, address, items, tiers, items if role == ROLE_MEMBER else (), "direct",
                     role)  # fmt: skip


def _mech(rows, *, tiers=(1,), signed=(1,)) -> mechanics.Mechanics:
    """Tiers `tiers` (item 997 is tier 1, item 263-2 tier 2); each tier in `signed` carries a
    sign-off with the digest of `rows`, as the owner's `mechanics digest` gives it."""
    items = tuple(mechanics.Item(i, int(i.split("-")[0]), f"Item {i}", URLS[i], t, "in",
                                 exes=(UFO2P,))
                  for i, t in ((T1_ITEM, 1), (T2_ITEM, 2)) if t in tiers)  # fmt: skip
    base = mechanics.Mechanics(tiers=tuple(mechanics.Tier(t, f"Tier {t}") for t in tiers),
                               items=items)  # fmt: skip
    signed_tiers = tuple(
        replace(t, signed_off_by="owner", signed_off_date=SIGNED_ON,
                members_sha256=mechanics.tier_digest(base, rows, t.id))
        if t.id in signed else t for t in base.tiers)  # fmt: skip
    return replace(base, tiers=signed_tiers)


def _graph(*edges) -> CallGraph:
    """Edges (src, dst) are direct calls; (src, dst, kind) names the kind."""
    found: dict[int, set[Edge]] = {}
    for edge in edges:
        src, dst, kind = (*edge, DIRECT) if len(edge) == 2 else edge
        found.setdefault(src, set()).add(Edge(src, dst, kind))
        found.setdefault(dst, set())
    return CallGraph(edges={start: tuple(sorted(e)) for start, e in sorted(found.items())})


def _ranked(starts, *, scores=None, chk=()) -> dict[int, Candidate]:
    scores = scores or {}
    return {s: Candidate(s, f"func_{s:08X}", 20, scores.get(s, 50), (), chk=s in chk)
            for s in starts}  # fmt: skip


def _tq(rows, edges=(), *, mech=None, matched=(), passes=None, scores=None, units=None,
        chk=(), held=None, **more):  # fmt: skip
    """The tier queue of UFO2P `rows` over the graph of `edges`, each row in its own unit;
    `held` (07-44), when given, is the signed asm list's held keys; `more` goes to tier_queue
    as it is (`retired`, `similarity`)."""
    starts = [r.address for r in rows]
    units = units or {s: f"u_{s:08x}" for s in starts}
    hold = {} if held is None else {"held": held}
    return picker.tier_queue(mech or _mech(rows), rows, {UFO2P: _graph(*edges)},
                             {UFO2P: _ranked(starts, scores=scores, chk=chk)}, {UFO2P: units},
                             matched=frozenset((UFO2P, m) for m in matched),
                             passes={} if passes is None else passes, **hold,
                             **more)  # fmt: skip


def _serve(q, passes: dict, *, match=(), limit=50) -> list[int]:
    """One worker's night: take the next item, then finish it: matched when its start is in
    `match` (True: every one), else capped (its finished passes + 1, as the night counts
    them). The starts, in the order they were taken."""
    order: list[int] = []
    for _ in range(limit):
        item = q.next_item()
        if item is None:
            break
        key = (item.pick.exe, item.pick.start)
        q.take(key)
        order.append(item.pick.start)
        if match is True or item.pick.start in match:
            q.finish(key, matched=True)
        else:
            passes[key] = passes.get(key, 0) + 1
            q.finish(key, matched=False)
    return order


def test_tier_queue_leaves_first():
    """DEC-02: members A -> B -> C come out C, B, A, each once its callee is done."""
    rows = [_member(a) for a in (TA, TB, TC)]
    q = _tq(rows, [(TA, TB), (TB, TC)])
    assert _serve(q, {}, match=True) == [TC, TB, TA]
    assert q.next_eligible() is None


def test_tier_queue_waits_for_an_in_flight_callee():
    """A caller is not eligible while its callee is in flight and has never been capped."""
    rows = [_member(a) for a in (TA, TB)]
    q = _tq(rows, [(TA, TB)])
    first = q.next_item()
    assert (first.pick.start, first.level, first.tier) == (TB, 0, 1)
    q.take((UFO2P, TB))
    assert q.next_eligible() is None
    q.finish((UFO2P, TB), matched=True)
    second = q.next_item()
    assert (second.pick.start, second.level) == (TA, 1)


def test_scc_members_do_not_block_each_other():
    """A <-> B recursion plus B -> C: C first; the SCC {A, B} waits for C as one node, then A
    and B are both eligible (one in flight does not block the other)."""
    rows = [_member(a) for a in (TA, TB, TC)]
    q = _tq(rows, [(TA, TB), (TB, TA), (TB, TC)])
    assert q.next_eligible().start == TC
    q.take((UFO2P, TC))
    assert q.next_eligible() is None
    q.finish((UFO2P, TC), matched=True)
    a = q.next_item()
    assert (a.pick.start, a.level) == (TA, 1)
    q.take((UFO2P, TA))
    b = q.next_item()
    assert (b.pick.start, b.level) == (TB, 1)


def test_hub_and_asm_never_block():
    """D-22, D-23: member A calls hub H and asm S, both unmatched: A is eligible at once; the asm
    row is never queued, and a closure row neither."""
    rows = [_member(TA), _member(TH, role=ROLE_HUB), _member(TS, role=ROLE_ASM),
            _member(TC, role=ROLE_CLOSURE)]  # fmt: skip
    q = _tq(rows, [(TA, TH), (TA, TS), (TA, TC)])
    assert q.next_eligible().start == TA
    order = _serve(q, {}, match=True)
    assert order == [TA, TH]


def test_midrow_edges_do_not_order_members():
    """Owner ruling Q1 (07-22): a switch-table midrow edge is no call; it neither orders nor
    blocks members."""
    rows = [_member(a) for a in (TA, TB)]
    q = _tq(rows, [(TA, TB, MIDROW)], scores={TA: 10, TB: 90})
    item = q.next_item()
    assert (item.pick.start, item.level) == (TA, 0)


def test_tier_queue_picks_carry_unit_name_size_and_score():
    q = _tq([_member(TA)], scores={TA: 77}, units={TA: "u_made_up"})
    assert q.next_eligible() == Pick(UFO2P, TA, f"func_{TA:08X}", "u_made_up", 20, 77)


def test_tier_queue_refuses_a_member_without_a_unit():
    with pytest.raises(PickerError, match=f"0x{TA:08X}"):
        _tq([_member(TA)], units={TB: "u_other"})


# ---- the driver with a signed tier (07-26 Task 1) ----


def _signed_files(rows, scratch: Path, *, sign: bool = True, asm=None) -> dict[str, str]:
    """config/mechanics.toml (tier 1, item 997, one entry; signed when `sign`) and the members
    file of `rows`, as text for a commit. `scratch` holds the unsigned draft the digest reads.
    `asm` (07-44): AsmRows of config/asm-functions.csv, signed off in [asm_list]."""
    from test_mechanics import entry, item, tier, toml_text  # 07-10's TOML writer

    top, files = None, {}
    if asm is not None:
        listed = mechanics.format_asm_csv(asm)
        draft_list = scratch / "draft-asm.csv"
        draft_list.write_bytes(listed.encode("utf-8"))
        top = {"schema": 1, "asm_list": {"signed_off_by": "owner", "signed_off_date": SIGNED_ON,
                                         "list_sha256": mechanics.asm_list_sha256(draft_list)}}
        files["config/asm-functions.csv"] = listed
    tables = {"item": [item()], "entry": [entry(address=rows[0].address)]}
    text = toml_text(top, tier=[tier(1)], **tables)
    if sign:
        draft = scratch / "draft-mechanics.toml"
        draft.write_text(text, encoding="utf-8")
        mech = mechanics.load(draft)
        signed = tier(1, signed_off_by="owner", signed_off_date=SIGNED_ON,
                      members_sha256=mechanics.tier_digest(mech, rows, 1))  # fmt: skip
        text = toml_text(top, tier=[signed], **tables)
    return {"config/mechanics.toml": text,
            "config/mechanics-members.csv": mechanics.format_members_csv(rows), **files}


def _empty_status(*matched: int) -> dict[str, str]:
    """Both EXEs' status tables as gate writes them (the night harness's own are made up), with
    UFO2P's `matched` starts matched."""
    rows = [status.StatusRow(s, f"func_{s:08X}", "u_x", "matched", 100.0, 1, "0" * 64,
                             "2026-11-01") for s in matched]  # fmt: skip
    return {"config/ufo2p/status.csv": status.format_status(rows),
            "config/tacp/status.csv": status.format_status([])}  # fmt: skip


def _never(*args, **kwargs):
    raise AssertionError("a real_deps effect ran where the night's fake should have")


def _world(starts, edges=(), *, pool=(), unit=None) -> dict[str, driver.ExeWorld]:
    """Both EXEs' worlds for real_deps: `pool` (UFO2P's Phase 6 survivors), and for each UFO2P
    start of `starts` its unit (`unit`, else its own), its rank and the call graph of `edges`."""
    out = {}
    for exe in EXES:
        mine = tuple(starts) if exe == UFO2P else ()
        units = {s: unit or f"u_{s:08x}" for s in (*mine, *(c.address for c in pool))}
        graph = _graph(*edges) if exe == UFO2P else _graph()
        out[exe] = driver.ExeWorld(pool=list(pool) if exe == UFO2P else [], units=units,
                                   callees={}, pack=_never, scaffold=_never,
                                   ranks=_ranked(mine), graph=lambda g=graph: g)  # fmt: skip
    return out


def _seams(night, worlds) -> driver.Seams:
    return driver.Seams(run=_never, git=night._recorded_git, world=lambda: worlds,
                        session=_never, argv=_never)  # fmt: skip


def test_driver_uses_tier_queue_when_signed(tmp_path):
    """DEC-02: with Tier 1 signed in config/mechanics.toml the night's first launch is the
    tier's leaf; without a signed tier the Phase 6 pool is used."""
    from test_driver import RUN, START, UNIT, Night
    from test_driver_records import _commit

    leaf, mid, top = START, START + 0x10, START + 0x20
    rows = [_member(a) for a in (leaf, mid, top)]
    pool = [Candidate(top, f"func_{top:08X}", 20, 10, ())]
    for case, sign, first in (("signed", True, leaf), ("unsigned", False, top)):
        night = Night(tmp_path / case)
        _commit(night, {**_signed_files(rows, tmp_path, sign=sign), **_empty_status()})
        worlds = _world((leaf, mid, top), [(top, mid), (mid, leaf)], pool=pool, unit=UNIT)
        options = driver.DriveOptions(repo=night.repo, run_id=RUN)
        deps = driver.real_deps(options, _seams(night, worlds), worlds)
        night.run(config={"max_sessions": 1}, queue=deps.queue, requeue=deps.requeue)
        assert [p.start for p, _, _ in night.packed][:1] == [first], case


# ---- passes, claimed units, hubs after members, tier order, empty queue (07-26 Task 2) ----


def test_pass_ordering():
    """D-08: A has one finished pass, B none: B's pass 1 comes before A's pass 2, although A
    ranks first; A returns after, and so does B for its own pass 2."""
    rows = [_member(TA), _member(TB)]
    passes = {(UFO2P, TA): 1}
    q = _tq(rows, passes=passes, scores={TA: 10, TB: 90})
    first = q.next_item()
    assert (first.pick.start, first.pass_n) == (TB, 1)
    assert _serve(q, passes, limit=4) == [TB, TA, TB, TA]
    assert passes == {(UFO2P, TA): 3, (UFO2P, TB): 2}


def test_pass_ordering_lets_a_capped_callee_free_its_caller():
    """A capped callee counts as done once: its caller runs its first pass before the callee's
    second."""
    rows = [_member(TA), _member(TB)]
    passes: dict = {}
    q = _tq(rows, [(TA, TB)], passes=passes)
    assert _serve(q, passes, limit=3) == [TB, TA, TB]


def test_claimed_unit_skipped_not_dropped():
    """DEC-02 adjacency: a member whose unit another worker holds is skipped now and offered
    again once the claim is released."""
    rows = [_member(TA), _member(TB)]
    q = _tq(rows, scores={TA: 10, TB: 90})
    held = frozenset({(UFO2P, f"u_{TA:08x}")})
    assert q.next_eligible(held).start == TB
    q.take((UFO2P, TB))
    assert q.next_eligible(held) is None
    assert q.next_eligible().start == TA


def _two_tiers(*, signed=(1, 2)):
    """Tier 1: members M1, M2 and hubs H1 -> H2; tier 2: member N. Units are their own."""
    m1, m2, h1, h2, n = TA, TB, TC, TD, TE
    rows = [_member(m1), _member(m2), _member(h1, role=ROLE_HUB), _member(h2, role=ROLE_HUB),
            _member(n, items=(T2_ITEM,))]  # fmt: skip
    return rows, _mech(rows, tiers=(1, 2), signed=signed), [(h1, h2)]


def test_hubs_after_members():
    """D-22: once every Tier 1 member is matched or claimed, Tier 1's hubs come callees first,
    then Tier 2's members."""
    rows, mech, edges = _two_tiers()
    q = _tq(rows, edges, mech=mech, matched=(TA,), scores={TC: 1, TD: 1, TE: 1})  # hubs rank first
    first = q.next_item()
    assert (first.pick.start, first.tier, first.hub) == (TB, 1, False)
    q.take((UFO2P, TB))
    order = _serve(q, {}, match=True)
    assert order == [TD, TC, TE]
    items = {i.pick.start: i for i in q.items}
    assert (items[TD].hub, items[TD].level, items[TC].level) == (True, 0, 1)
    assert (items[TE].tier, items[TE].hub) == (2, False)


def test_a_row_of_two_tiers_is_queued_once_in_the_first():
    rows = [_member(TA, items=(T1_ITEM, T2_ITEM)), _member(TB, items=(T2_ITEM,))]
    q = _tq(rows, mech=_mech(rows, tiers=(1, 2), signed=(1, 2)))
    assert [(i.pick.start, i.tier) for i in q.items] == [(TA, 1), (TB, 2)]


def test_a_later_tier_entry_keeps_an_earlier_tier_queued():
    """Owner ruling 2026-10-30 (plan 07-43): Tier 1's closure row TB, reached through its hub TH,
    becomes a Tier 2 entry member; Tier 1's signature still holds, so it stays queued first."""
    before = [_member(TA), _member(TH, role=ROLE_HUB), _member(TB, role=ROLE_CLOSURE)]
    signed_one = _mech(before, tiers=(1, 2), signed=(1,))
    entry = replace(before[2], items=(T1_ITEM, T2_ITEM), tiers=(1, 2), member_items=(T2_ITEM,),
                    via="entry", role=ROLE_MEMBER)  # fmt: skip
    after = [*before[:2], entry]
    digest = mechanics.tier_digest(signed_one, after, 2)
    mech = replace(signed_one, tiers=tuple(
        replace(t, signed_off_by="owner", signed_off_date=SIGNED_ON, members_sha256=digest)
        if t.id == 2 else t for t in signed_one.tiers))  # fmt: skip
    assert mechanics.signed_tiers(mech, after) == (1, 2)
    assert getattr(entry, "hub", None) is False
    q = _tq(after, [(TH, TB)], mech=mech)
    first = q.next_item()
    assert (first.pick.start, first.tier, first.hub) == (TA, 1, False)


def test_unsigned_tier_not_queued():
    """D-04, T-07-76: a tier without a sign-off, or whose digest no longer matches the members,
    contributes nothing."""
    rows, mech, edges = _two_tiers(signed=(1,))
    q = _tq(rows, edges, mech=mech)
    assert {i.tier for i in q.items} == {1}
    assert TE not in _serve(q, {}, match=True)
    changed = [*rows, _member(TH)]  # a member added after the owner signed Tier 1
    stale = _tq(changed, edges, mech=mech)
    assert stale.items == ()
    assert stale.next_eligible() is None


def test_empty_queue():
    """DEC-02 empty: all members matched and no hubs: next_eligible returns None."""
    rows = [_member(TA), _member(TB)]
    q = _tq(rows, [(TA, TB)], matched=(TA, TB))
    assert q.next_eligible() is None


def test_empty_queue_ends_the_night_with_nothing_to_do(tmp_path):
    """DEC-02 empty: a signed tier whose members are all matched and that has no hubs: no
    session, ENDED "nothing to do", exit 0."""
    from test_driver import RUN, START, UNIT, Night
    from test_driver_records import _commit

    rows = [_member(START)]
    night = Night(tmp_path / "night")
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status(START)})
    worlds = _world((START,), unit=UNIT)
    deps = driver.real_deps(driver.DriveOptions(repo=night.repo, run_id=RUN),
                            _seams(night, worlds), worlds)  # fmt: skip
    report = night.run(queue=deps.queue, requeue=deps.requeue)
    assert (report.event, report.reason, report.exit_code) == ("ENDED", "nothing to do", 0)
    assert night.launched == []


def test_ordering_deterministic():
    """DEC-02 ordering: equal chk and score at one level run in address order; a __CHK member
    goes after; two builds from rows in another order give the same queue."""
    rows = [_member(a) for a in (TD, TB, TA, TC)]
    q = _tq(rows, scores={TC: 10}, chk=(TA,))
    order = _serve(q, {}, match=True)
    assert order == [TC, TB, TD, TA]
    again = _tq(list(reversed(rows)), scores={TC: 10}, chk=(TA,))
    assert _serve(again, {}, match=True) == order


def test_tier_queue_reads_passes_from_the_log_not_difficult_json(tmp_path):
    """Orchestrator note (07-23 as built): the tier queue takes each function's passes from the
    committed attempts log (the night's pass_index), never from build/driver/difficult.json, so
    the two cannot disagree. The log says the leaf has one finished pass and difficult.json
    lists the other member: the other member runs first, on pass 1."""
    from test_driver import RUN, START, UNIT, Night
    from test_driver_records import LOG, _commit, _lines, _v2

    leaf, other = START, START + 0x10
    rows = [_member(leaf), _member(other)]
    night = Night(tmp_path / "night")
    log = [_v2("night0", 1, n, start=leaf) for n in (1, 2, 3)]
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status(), LOG: _lines(log)})
    (night.repo / driver.DIFFICULT).parent.mkdir(parents=True, exist_ok=True)
    driver.save_difficult(night.repo / driver.DIFFICULT, {(UFO2P, other): ()})
    worlds = _world((leaf, other), unit=UNIT)
    deps = driver.real_deps(driver.DriveOptions(repo=night.repo, run_id=RUN),
                            _seams(night, worlds), worlds)  # fmt: skip
    night.run(config={"max_sessions": 1}, queue=deps.queue, requeue=deps.requeue)
    attempts = [r for r in night.kinds("attempt") if r["run"] == RUN]
    assert [(r["start"], r["pass"]) for r in attempts] == [(f"0x{other:08X}", 1)]


def test_a_capped_function_returns_for_its_next_pass_the_same_night(tmp_path):
    """D-08: unlimited passes: a function capped tonight goes back into the queue and runs its
    next pass the same night, numbered on; the night cap still ends the run."""
    from test_driver import RUN, START, UNIT, Night
    from test_driver_records import _commit

    rows = [_member(START)]
    night = Night(tmp_path / "night")
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status()})
    worlds = _world((START,), unit=UNIT)
    deps = driver.real_deps(driver.DriveOptions(repo=night.repo, run_id=RUN),
                            _seams(night, worlds), worlds)  # fmt: skip
    report = night.run(config={"max_sessions": 4}, queue=deps.queue, requeue=deps.requeue)
    attempts = [r for r in night.kinds("attempt") if r["run"] == RUN]
    assert [(r["pass"], r["attempt"]) for r in attempts] == [(1, 1), (1, 2), (1, 3), (2, 1)]
    assert (report.event, report.reason) == ("ENDED", "max sessions")


def test_the_coordinator_tells_the_tier_queue_a_pass_finished_capped(tmp_path):
    """Orchestrator ruling (07-30, deferred minors): the coordinator reports a capped pass to
    the queue (which clears its abort count); the pass the night cap cut short is not one."""
    from test_driver import RUN, START, UNIT, Night
    from test_driver_records import _commit

    rows = [_member(START)]
    night = Night(tmp_path / "night")
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status()})
    worlds = _world((START,), unit=UNIT)
    deps = driver.real_deps(driver.DriveOptions(repo=night.repo, run_id=RUN),
                            _seams(night, worlds), worlds)  # fmt: skip
    finished: list[dict] = []

    def queue(difficult):
        tiers = deps.queue(difficult)
        real = tiers.finish

        def finish(key, **kw):
            finished.append(kw)
            real(key, **kw)

        tiers.finish = finish
        return tiers

    night.run(config={"max_sessions": 4}, queue=queue, requeue=deps.requeue)
    assert [(kw["matched"], kw["aborted"], kw["capped"]) for kw in finished] == [
        (False, False, True), (False, False, False)]  # fmt: skip


# ---- the dry run's tier picks (07-26 Task 3; ruling F8) ----


def test_tier_preview_is_distinct_and_callees_first():
    """The first picks one worker would take if every pass ended capped: each function once, at
    its next pass, a caller after its callee. C has 2 finished passes, so it frees B at once and
    runs its pass 3 after B's and A's pass 1 (D-08)."""
    rows = [_member(a) for a in (TA, TB, TC)]
    passes = {(UFO2P, TC): 2}
    q = _tq(rows, [(TA, TB), (TB, TC)], passes=passes)
    got = [(i.pick.start, i.level, i.pass_n) for i in q.preview(10)]
    assert got == [(TB, 1, 1), (TA, 2, 1), (TC, 0, 3)]
    assert [(i.pick.start, i.pass_n) for i in q.preview(1)] == [(TB, 1)]
    assert passes == {(UFO2P, TC): 2}  # a preview counts nothing
    assert q.next_item().pick.start == TB  # and takes nothing
    fresh = _tq(rows, [(TA, TB), (TB, TC)])
    assert [i.pick.start for i in fresh.preview(10)] == [TC, TB, TA]


def _rig_world(packs, starts, edges):
    """`_world` with the drive rig's pack builder, every start in its own unit."""
    worlds = _world(starts, edges)
    return {exe: replace(world, pack=packs.for_exe(exe)) for exe, world in worlds.items()}


def _signed_rig(tmp_path, rows, *, asm=None):
    from test_drive import Rig, _git

    rig = Rig(tmp_path / "rig")
    files = {**_signed_files(rows, tmp_path, asm=asm), **_empty_status()}
    for rel, text in files.items():
        (rig.repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (rig.repo / rel).write_text(text, encoding="utf-8", newline="\n")
    _git(rig.repo, rig.env, "add", "--", *files)
    _git(rig.repo, rig.env, "commit", "-q", "-m", "tier 1 signed (made up)")
    return rig


def test_dry_run_tier_picks(tmp_path, capsys):
    """Ruling F8: with a signed tier `drive --dry-run --json` lists the tier queue's first picks
    with tier, level and pass, builds their packs and launches no claude."""
    rows = [_member(a) for a in (TA, TB, TC)]
    rig = _signed_rig(tmp_path, rows)
    worlds = _rig_world(rig.packs, (TA, TB, TC), [(TA, TB), (TB, TC)])
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, seams={"world": lambda: worlds})
    assert code == 0, out
    picks = json.loads(out)["picks"]
    assert [(p["start"], p["tier"], p["level"], p["pass"]) for p in picks] == [
        (f"0x{TC:08X}", 1, 0, 1), (f"0x{TB:08X}", 1, 1, 1), (f"0x{TA:08X}", 1, 2, 1)]
    assert set(picks[0]) == {"exe", "start", "name", "unit", "size", "score", "pack",
                             "pack_bytes", "tier", "level", "pass"}  # fmt: skip
    assert [start for _, start, _ in rig.packs.built] == [TC, TB, TA]
    assert not [c for c in rig.runner.calls if c[:1] == ["claude"]]
    assert not rig.commands("gate")


def test_dry_run_text_names_tier_level_and_pass(tmp_path, capsys):
    rows = [_member(TA)]
    rig = _signed_rig(tmp_path, rows)
    worlds = _rig_world(rig.packs, (TA,), ())
    code, out, _ = rig.drive(capsys, dry_run=True, seams={"world": lambda: worlds})
    assert code == 0
    line = next(line for line in out.splitlines() if line.startswith(UFO2P))
    assert line.endswith("tier 1 level 0 pass 1")


def test_night_top_picks_draw_from_the_tier_queue(tmp_path):
    """Ruling F8: the night's draft picks are the tier queue's first `max_sessions` functions."""
    rows = [_member(a) for a in (TA, TB, TC)]
    rig = _signed_rig(tmp_path, rows)
    worlds = _world((TA, TB, TC), [(TA, TB), (TB, TC)])
    picks = driver.night_top_picks(rig.options(max_sessions=2), worlds, today="2026-11-02")
    assert [p.start for p in picks] == [TC, TB]
    assert all(isinstance(p, Pick) for p in picks)


# ---- 07-44: the tier queue holds signed `unclear` data rows (owner ruling 2026-10-31, D-23) ----


def _asm_row(address: int, evidence: str, verdict: str = "unclear") -> mechanics.AsmRow:
    return mechanics.AsmRow(UFO2P, address, evidence, verdict)


def _signed_list(root: Path, mech: mechanics.Mechanics, asm_rows) -> mechanics.Mechanics:
    """config/asm-functions.csv of `asm_rows` under `root`, and `mech` with its [asm_list]
    sign-off, as the owner gives it."""
    path = root / mechanics.ASM_CSV
    path.write_bytes(mechanics.format_asm_csv(asm_rows).encode("utf-8"))
    signoff = mechanics.AsmSignoff("owner", SIGNED_ON, mechanics.asm_list_sha256(path))
    return replace(mech, asm_list=signoff)


def test_tier_queue_holds_unclear_data_rows():
    """Owner ruling 2026-10-31 (07-44): Tier 1 members A -> B and A -> D, D held. D is never
    served and nothing waits on it: A waits only for B; `held` lists D. Without the held set the
    queue serves D too."""
    rows = [_member(a) for a in (TA, TB, TD)]
    edges = [(TA, TB), (TA, TD)]
    assert _serve(_tq(rows, edges), {}, match=True) == [TB, TD, TA]
    q = _tq(rows, edges, held=frozenset({(UFO2P, TD)}))
    assert _serve(q, {}, match=True) == [TB, TA]
    assert q.held == ((UFO2P, TD),)


@pytest.mark.parametrize(("evidence", "verdict", "held"), [
    ("no-terminator", "unclear", True),
    ("unaligned;zero-fill", "unclear", True),
    ("unaligned;text-run;bad-decode", "unclear", True),
    ("unaligned", "unclear", False),
    ("unaligned;no-terminatorx", "unclear", False),  # only exact tokens count
    ("no-terminator", "c", False),
    ("no-terminator", "asm", False),
])  # fmt: skip
def test_held_pairs(evidence, verdict, held):
    got = mechanics.held_pairs([_asm_row(TA, evidence, verdict)])
    assert got == (frozenset({(UFO2P, TA)}) if held else frozenset())


def test_a_row_ruled_c_is_queued():
    """D-23: an owner `c` always queues the row, whatever its evidence; a held hub of the tier is
    left out of the hub group too, and listed once."""
    rows = [_member(TA), _member(TB), _member(TH, role=ROLE_HUB)]
    held = mechanics.held_pairs([_asm_row(TA, "no-terminator", "c"),
                                 _asm_row(TH, "no-terminator")])  # fmt: skip
    q = _tq(rows, [(TA, TB), (TB, TH)], held=held)
    assert _serve(q, {}, match=True) == [TB, TA]
    assert q.held == ((UFO2P, TH),)


def test_signed_held_refuses_an_unsigned_or_changed_list(tmp_path):
    """The hold reads the list only through its [asm_list] sign-off, as signed_asm does."""
    rows = [_member(TA)]
    mech = _mech(rows)
    assert mechanics.signed_held(tmp_path, mech) == frozenset()  # no list: nothing held
    signed = _signed_list(tmp_path, mech, [_asm_row(TA, "no-terminator")])
    assert mechanics.signed_held(tmp_path, signed) == frozenset({(UFO2P, TA)})
    with pytest.raises(mechanics.MechanicsError, match="D-23"):
        mechanics.signed_held(tmp_path, mech)  # a list, but no [asm_list]
    path = tmp_path / mechanics.ASM_CSV
    path.write_bytes(mechanics.format_asm_csv([_asm_row(TA, "unaligned")]).encode("utf-8"))
    with pytest.raises(mechanics.MechanicsError, match="changed since"):
        mechanics.signed_held(tmp_path, signed)


def test_hold_keeps_the_tier_signed(tmp_path):
    """The hold is a queue filter: Tier 1 stays signed, the members rows are as they were, and
    the queue still holds Tier 1's other members first."""
    rows = [_member(a) for a in (TA, TB, TC)]
    before = mechanics.format_members_csv(rows)
    mech = _signed_list(tmp_path, _mech(rows), [_asm_row(TB, "unaligned;zero-fill")])
    held = mechanics.signed_held(tmp_path, mech)
    assert mechanics.signed_tiers(mech, rows) == (1,)
    assert mechanics.format_members_csv(rows) == before
    q = _tq(rows, [(TA, TB), (TB, TC)], mech=mech, held=held)
    assert [i.pick.start for i in q.preview(10)] == [TA, TC]
    assert q.held == ((UFO2P, TB),)


def test_dry_run_counts_held_rows(tmp_path, capsys):
    """07-44: with Tier 1 signed and a signed asm list marking TB `unclear`, `no-terminator`, the
    dry run never picks TB and reports it as held (JSON and text); nothing waits on it."""
    rows = [_member(a) for a in (TA, TB, TC)]
    rigs = []
    for name in ("json", "text"):
        (tmp_path / name).mkdir()
        rig = _signed_rig(tmp_path / name, rows, asm=[_asm_row(TB, "no-terminator")])
        rigs.append((rig, _rig_world(rig.packs, (TA, TB, TC), [(TA, TB), (TB, TC)])))
    (rig, worlds), (text_rig, text_worlds) = rigs
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, seams={"world": lambda: worlds})
    assert code == 0, out
    doc = json.loads(out)
    assert [(p["start"], p["level"]) for p in doc["picks"]] == [
        (f"0x{TA:08X}", 0), (f"0x{TC:08X}", 0)]
    assert (doc["held"], doc["held_starts"]) == (1, [[UFO2P, f"0x{TB:08X}"]])
    code, out, _ = text_rig.drive(capsys, dry_run=True, seams={"world": lambda: text_worlds})
    assert code == 0, out
    lines = out.splitlines()
    picked = max(i for i, line in enumerate(lines) if line.startswith(UFO2P))
    held = [i for i, line in enumerate(lines) if line.startswith("held: ")]
    assert held == [picked + 1]
    assert lines[held[0]].startswith("held: 1 (verdict unclear with data-in-code evidence")


def test_dry_run_without_a_signed_tier_holds_nothing(tmp_path, capsys):
    from test_drive import Rig

    code, out, _ = Rig(tmp_path / "json").drive(capsys, dry_run=True, json=True)
    assert code == 0
    doc = json.loads(out)
    assert (doc["held"], doc["held_starts"]) == (0, [])
    code, out, _ = Rig(tmp_path / "text").drive(capsys, dry_run=True)
    assert code == 0
    assert not [line for line in out.splitlines() if "held:" in line]


def test_dry_run_refuses_a_changed_asm_list(tmp_path, capsys):
    """An asm list changed after its sign-off refuses the dry run in its picks phase (exit 2),
    before any pack is built (D-23, T-07-129)."""
    from test_drive import _git

    rows = [_member(a) for a in (TA, TB, TC)]
    rig = _signed_rig(tmp_path, rows, asm=[_asm_row(TB, "no-terminator")])
    path = rig.repo / "config" / mechanics.ASM_CSV
    path.write_bytes(mechanics.format_asm_csv([_asm_row(TB, "unaligned")]).encode("utf-8"))
    _git(rig.repo, rig.env, "commit", "-q", "-am", "asm list edited after its sign-off")
    worlds = _rig_world(rig.packs, (TA, TB, TC), [(TA, TB), (TB, TC)])
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, seams={"world": lambda: worlds})
    assert code == 2, out
    doc = json.loads(out)
    assert doc["reason"] == "picks"
    assert "changed since" in doc["detail"]
    assert not rig.packs.built


# ---- fix round 1 (07-26 review I1, I2) ----


def test_an_eligible_member_on_pass_2_comes_before_fresh_hubs_and_the_next_tier():
    """Orchestrator ruling (review I1): the key is (tier, member before hub, passes, level,
    rank). Tier 1 member A has one finished pass, Tier 1 hub H and Tier 2 member N are fresh,
    nothing is in flight: A first, then H, then N."""
    rows = [_member(TA), _member(TH, role=ROLE_HUB), _member(TE, items=(T2_ITEM,))]
    passes = {(UFO2P, TA): 1}
    q = _tq(rows, mech=_mech(rows, tiers=(1, 2), signed=(1, 2)), passes=passes)
    first = q.next_item()
    assert (first.pick.start, first.pass_n) == (TA, 2)
    assert _serve(q, passes, match=True) == [TA, TH, TE]


def test_a_restricted_queue_gives_every_pick_its_pass_before_any_pick_a_second():
    """Owner ruling 2026-12-02 (run 20261201-terra-256: capped members came back while 48 hubs
    and later-tier picks never started): on a fixed-list night (`only`, a --picks night) the
    key is the passes finished since the queue's first pick, then (tier, member before hub).
    Member A has five finished passes from earlier nights (run 20261202-terra-256b: counted
    over every night, such rows never started), hub H and Tier 2 member N are fresh: A, H, N
    get a pass each, then A, H, N again."""
    rows = [_member(TA), _member(TH, role=ROLE_HUB), _member(TE, items=(T2_ITEM,))]
    passes = {(UFO2P, TA): 5}
    full = _tq(rows, mech=_mech(rows, tiers=(1, 2), signed=(1, 2)), passes=passes)
    q = full.only({(UFO2P, TA), (UFO2P, TH), (UFO2P, TE)})
    assert _serve(full, dict(passes), limit=2) == [TA, TA]  # an open night keeps review I1's
    first = q.next_item()
    assert (first.pick.start, first.pass_n) == (TA, 6)
    assert [i.pick.start for i in q.preview(10)] == [TA, TH, TE]
    assert _serve(q, passes, limit=6) == [TA, TH, TE, TA, TH, TE]


def test_an_aborted_function_goes_behind_the_other_eligible_work_of_its_group():
    """Orchestrator ruling (review I2): a pass that ended in a transient abort is not offered
    again at once; the group's other eligible work comes first, then the aborted function."""
    rows = [_member(TA), _member(TB)]
    q = _tq(rows, scores={TA: 10, TB: 90})
    assert q.next_eligible().start == TA
    q.take((UFO2P, TA))
    q.finish((UFO2P, TA), matched=False, aborted=True)
    assert q.next_eligible().start == TB
    q.take((UFO2P, TB))
    q.finish((UFO2P, TB), matched=True)
    assert q.next_eligible().start == TA


def test_a_finished_pass_clears_the_abort_count():
    """Orchestrator ruling (07-30, deferred minors of 07-26): an abort sends a function behind
    its group only until it finishes a pass; once TA's next pass ends capped, TA and TB are both
    on one finished pass and TA's better rank orders it first again."""
    passes: dict = {}
    q = _tq([_member(TA), _member(TB)], scores={TA: 10, TB: 90}, passes=passes)
    q.take((UFO2P, TA))
    q.finish((UFO2P, TA), matched=False, aborted=True)
    for start in (TB, TA):  # each finishes a pass, capped (the night counts it)
        q.take((UFO2P, start))
        passes[(UFO2P, start)] = 1
        q.finish((UFO2P, start), matched=False, capped=True)
    assert q.next_eligible().start == TA


def test_a_pass_cut_short_keeps_the_abort_count():
    """A pass the night cap or a stop cut short (no outcome) is no finished pass."""
    passes: dict = {}
    q = _tq([_member(TA), _member(TB)], scores={TA: 10, TB: 90}, passes=passes)
    q.take((UFO2P, TA))
    q.finish((UFO2P, TA), matched=False, aborted=True)
    q.take((UFO2P, TA))
    q.finish((UFO2P, TA), matched=False)
    assert q.next_eligible().start == TB


def test_transient_aborts_are_bounded_by_the_night_cap(tmp_path):
    """Orchestrator ruling (review I2; D-07): every launched session counts toward the night
    cap, aborted ones included. One signed member and nothing but transient sessions with
    max_sessions 2: at most 2 launches, then ENDED "max sessions"."""
    from test_driver import RUN, START, UNIT, Night, Sess
    from test_driver_records import _commit

    rows = [_member(START)]
    transient = [Sess("overloaded", write=None), Sess("no_result", write=None)] * 4
    night = Night(tmp_path / "night", sessions=transient)
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status()})
    worlds = _world((START,), unit=UNIT)
    deps = driver.real_deps(driver.DriveOptions(repo=night.repo, run_id=RUN),
                            _seams(night, worlds), worlds)  # fmt: skip
    report = night.run(config={"max_sessions": 2}, queue=deps.queue, requeue=deps.requeue)
    assert len(night.launched) <= 2
    assert (report.event, report.reason) == ("ENDED", "max sessions")
    aborts = night.kinds("abort")
    assert [(a["attempt"], a["retries"]) for a in aborts] == [(1, 1)]


# ---- parking (quick 261109-gzu) ----


def _tier_night(tmp_path, starts, *, sessions=(), edges=(), unit=None, night_cls=None, **kw):
    """A night over a signed tier of UFO2P members `starts` (in `unit`, else each in its own),
    with the call `edges`, and the deps whose queue is that tier's."""
    from test_driver import RUN, Night
    from test_driver_records import _commit

    rows = [_member(a) for a in starts]
    night = (night_cls or Night)(tmp_path / "night", sessions=list(sessions), **kw)
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status()})
    worlds = _world(starts, edges, unit=unit)
    deps = driver.real_deps(driver.DriveOptions(repo=night.repo, run_id=RUN),
                            _seams(night, worlds), worlds)  # fmt: skip
    return night, deps


def _attempts_of(night) -> list[tuple[int, int, int]]:
    """Tonight's attempt records as (start, pass, attempt)."""
    from test_driver import RUN

    return [(int(r["start"], 16), r["pass"], r["attempt"]) for r in night.kinds("attempt")
            if r["run"] == RUN]  # fmt: skip


def _hit() -> dict:
    """A checks.jsonl sweep line with a hit under the made-up SPEC_A."""
    from test_driver import check_line
    from test_driver_records import SPEC_A

    return check_line(1, 80.0, sweep=True, exit_code=0, sweep_hit=SPEC_A)


def test_a_tier_night_parks_a_function_after_its_first_sweep_hit(tmp_path):
    """RULINGS gzu: A's first counted session records a sweep hit without matching, so A gets
    no further session tonight (not its pass's attempts 2 and 3, not a later pass); B goes on,
    pass 1 then pass 2, and the console names the park once."""
    from test_driver import START, UNIT, Sess
    from test_driver_records import SPEC_A

    a, b = START, START + 0x10
    lines: list[str] = []
    night, deps = _tier_night(tmp_path, (a, b), sessions=[Sess(checks=(_hit(),))], unit=UNIT)
    report = night.run(config={"attempts_per_function": 3, "max_sessions": 5},
                       queue=deps.queue, requeue=deps.requeue, say=lines.append)  # fmt: skip
    assert _attempts_of(night) == [(a, 1, 1), (b, 1, 1), (b, 1, 2), (b, 1, 3), (b, 2, 1)]
    assert (report.event, report.reason) == ("ENDED", "max sessions")
    parked = driver.PARKED_LINE.format(label="ufo2p func_00010010 attempt 1/3", spec=SPEC_A)
    assert lines.count(parked) == 1


def test_the_coordinator_tells_the_tier_queue_a_pass_parked(tmp_path):
    """The parked pass reaches TierQueue.finish as parked (not capped); every other pass is not
    parked."""
    from test_driver import START, UNIT, Sess

    a, b = START, START + 0x10
    night, deps = _tier_night(tmp_path, (a, b), sessions=[Sess(checks=(_hit(),))], unit=UNIT)
    finished: list[tuple[int, dict]] = []

    def queue(difficult):
        tiers = deps.queue(difficult)
        real = tiers.finish

        def finish(key, **kw):
            finished.append((key[1], kw))
            real(key, **kw)

        tiers.finish = finish
        return tiers

    night.run(config={"attempts_per_function": 3, "max_sessions": 5}, queue=queue,
              requeue=deps.requeue)  # fmt: skip
    assert [(start, kw["parked"], kw["capped"]) for start, kw in finished] == [
        (a, True, False), (b, False, True), (b, False, False)]  # fmt: skip


def test_tier_queue_never_offers_a_parked_key_again():
    """`finish(..., parked=True)` keeps TA out of next_item and preview for the queue's life,
    while TB keeps coming back for its next pass; finish without `parked` is as before."""
    passes: dict = {}
    q = _tq([_member(TA), _member(TB)], scores={TA: 10, TB: 90}, passes=passes)
    assert q.next_eligible().start == TA
    q.take((UFO2P, TA))
    q.finish((UFO2P, TA), matched=False, parked=True)
    assert q.next_eligible().start == TB
    for n in (1, 2):
        q.take((UFO2P, TB))
        passes[(UFO2P, TB)] = n
        q.finish((UFO2P, TB), matched=False, capped=True)
        item = q.next_item()
        assert (item.pick.start, item.pass_n) == (TB, n + 1)
    assert [i.pick.start for i in q.preview(10)] == [TB]
    plain = _tq([_member(TA), _member(TB)], scores={TA: 10, TB: 90})
    plain.take((UFO2P, TA))
    plain.finish((UFO2P, TA), matched=False)
    assert plain.next_eligible().start == TA


def test_the_phase_6_list_path_parks_a_function_and_keeps_it_off_the_difficult_list(tmp_path):
    """No signed tier: PICK's first session hits, so its pass ends there; PICK_B runs its three
    attempts and is capped. Only PICK_B goes to build/driver/difficult.json."""
    from test_driver import EXE, PICK, START, UNIT, Night, Sess

    pick_b = Pick(EXE, START + 0x10, "func_00010020", UNIT, 20, 100)
    night = Night(tmp_path, sessions=[Sess(checks=(_hit(),))], picks=(PICK, pick_b))
    report = night.run()
    assert _attempts_of(night) == [(START, 1, 1), *((pick_b.start, 1, n) for n in (1, 2, 3))]
    assert (report.event, report.reason) == ("ENDED", "queue exhausted")
    difficult = driver.load_difficult(night.repo / driver.DIFFICULT)
    assert (EXE, pick_b.start) in difficult and (EXE, START) not in difficult


def test_a_hit_at_the_last_attempt_parks_instead_of_a_next_pass(tmp_path):
    """The hit comes at attempt 3 of pass 1: the pass ends parked, so the tier queue offers no
    pass 2 tonight (without parking a capped pass 2 would follow), and nothing goes to the
    difficult list."""
    from test_driver import EXE, START, UNIT, Sess

    sessions = [Sess(), Sess(), Sess(checks=(_hit(),))]
    night, deps = _tier_night(tmp_path, (START,), sessions=sessions, unit=UNIT)
    report = night.run(config={"max_sessions": 6}, queue=deps.queue, requeue=deps.requeue)
    assert [(p, n) for _, p, n in _attempts_of(night)] == [(1, 1), (1, 2), (1, 3)]
    assert (report.event, report.reason) == ("ENDED", "queue exhausted")
    assert (EXE, START) not in driver.load_difficult(night.repo / driver.DIFFICULT)


def test_two_workers_park_one_function_and_the_other_goes_on(tmp_path):
    """Two workers, two members in their own units: A's first session hits and A never runs
    again, on either worker; B runs pass 1 and starts pass 2; no unit ever runs twice at once."""
    from test_driver import START, Sess
    from test_driver_workers import WNight

    a, b = START, START + 0x10000
    night, deps = _tier_night(tmp_path, (a, b), night_cls=WNight,
                              by_unit={f"u_{a:08x}": [Sess(checks=(_hit(),))]})  # fmt: skip
    report = night.run(config={"workers": 2, "attempts_per_function": 3, "max_sessions": 5},
                       queue=deps.queue, requeue=deps.requeue)  # fmt: skip
    got = _attempts_of(night)
    assert [(p, n) for s, p, n in got if s == a] == [(1, 1)]
    assert [(p, n) for s, p, n in got if s == b] == [(1, 1), (1, 2), (1, 3), (2, 1)]
    assert (report.event, report.reason) == ("ENDED", "max sessions"), report.detail
    assert night.overlaps == []


def test_a_parked_callee_frees_its_caller(tmp_path):
    """The caller waits on its callee; the callee parks on its first session, which counts as a
    finished pass, so the caller runs its pass the same night."""
    from test_driver import START, UNIT, Sess

    callee, caller = START, START + 0x10
    night, deps = _tier_night(tmp_path, (callee, caller), sessions=[Sess(checks=(_hit(),))],
                              edges=[(caller, callee)], unit=UNIT)  # fmt: skip
    night.run(config={"max_sessions": 4}, queue=deps.queue, requeue=deps.requeue)
    assert _attempts_of(night) == [(callee, 1, 1), *((caller, 1, n) for n in (1, 2, 3))]


def _earlier_hit_log() -> str:
    """An earlier night's committed record of PICK (pass 1, attempt 1) with a sweep hit."""
    from test_driver_records import SPEC_A, _lines, _v2

    record = _v2("night0", 1, 1)
    record["check"] = {**record["check"], "sweep_hit": SPEC_A, "needs": f"needs flags {SPEC_A}"}
    return _lines([record])


@pytest.mark.parametrize("case", ["no hit", "limit launch", "matched", "earlier night"])
def test_what_does_not_park(tmp_path, case):
    """A sweep line without a hit, a hit only in a LIMIT (uncounted) launch, a MATCHED session
    that also logged a hit, and a hit in an earlier night's committed record park nothing: the
    function gets its attempts (MATCHED ends the pass at once) and no parked line is printed."""
    from test_driver import LOG, START, Night, Sess, check_line
    from test_driver_records import _commit

    no_hit = check_line(1, 80.0, sweep=True, exit_code=0)
    sessions = {"no hit": [Sess(checks=(no_hit,))] * 2,
                "limit launch": [Sess("rate_limit", write=None, checks=(_hit(),)), Sess(),
                                 Sess()],
                "matched": [Sess(checks=(_hit(),))], "earlier night": [Sess(checks=(no_hit,))]}
    night = Night(tmp_path, sessions=sessions[case], gate_exits=[0] if case == "matched" else [])
    if case == "earlier night":
        _commit(night, {LOG: _earlier_hit_log()})
    lines: list[str] = []
    night.run(config={"attempts_per_function": 2}, say=lines.append)
    pass_n = 2 if case == "earlier night" else 1
    attempts = (1,) if case == "matched" else (1, 2)
    assert _attempts_of(night) == [(START, pass_n, n) for n in attempts]
    assert not [line for line in lines if "parked for the night" in line]
    if case == "limit launch":
        assert len(night.launched) == 3


# ---- 07.2-06 (D-17): the picks file, a restricted night, the hold run's one pass ----

PICKS_TEXT = "# spike 012 (made up)\nufo2p 0x0008A0E0\n\n  # an indented comment\ntacp 0x00055080\n"


def test_read_picks(tmp_path):
    """RULINGS: one `<exe> 0x<8 hex digits>` per line, `#` comments and blank lines ignored."""
    path = tmp_path / "picks.txt"
    path.write_text(PICKS_TEXT, encoding="utf-8")
    assert driver.read_picks(path) == frozenset({(UFO2P, 0x0008A0E0), (TACP, 0x00055080)})


@pytest.mark.parametrize(("text", "line"), [
    ("ufo2p 0x0008A0E0\nufo2p 8A0E0\n", 2),
    ("ufo3 0x00000000\n", 1),
    ("ufo2p 0x0008A0E0\n# again\nufo2p 0x0008A0E0\n", 3),
    ("ufo2p 0x0008A0E\n", 1),
    ("ufo2p 0x0008A0E0 extra\n", 1),
])  # fmt: skip
def test_read_picks_refuses_a_bad_line(tmp_path, text, line):
    path = tmp_path / "picks.txt"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(driver.DriverError, match=f"line {line}"):
        driver.read_picks(path)


def _picks_file(tmp_path: Path, keys) -> Path:
    path = tmp_path / "picks.txt"
    path.write_text("".join(f"{exe} 0x{start:08X}\n" for exe, start in keys), encoding="utf-8")
    return path


def test_picks_refuse_non_members_and_matched(tmp_path, capsys):
    """A pick outside the built queue and a pick already matched are refused before any session
    (exit 2), both named."""
    from test_drive import BASE, Rig, _git

    rig = Rig(tmp_path / "rig")
    matched, free = BASE[UFO2P], BASE[UFO2P] + 0x10000
    files = _empty_status(matched)
    for rel, text in files.items():
        (rig.repo / rel).write_text(text, encoding="utf-8", newline="\n")
    _git(rig.repo, rig.env, "add", "--", *files)
    _git(rig.repo, rig.env, "commit", "-q", "-m", "a matched row (made up)")
    outside = 0x00999000
    picks = _picks_file(tmp_path, [(UFO2P, matched), (UFO2P, free), (TACP, outside)])
    code, out, _ = rig.drive(capsys, json=True, picks=picks)
    assert code == 2
    doc = json.loads(out)
    assert (doc["event"], doc["reason"]) == ("REFUSED", "picks")
    assert f"tacp 0x{outside:08X}" in doc["detail"] and f"ufo2p 0x{matched:08X}" in doc["detail"]
    assert f"0x{free:08X}" not in doc["detail"]


def test_picks_restrict_the_pools_queue(tmp_path):
    """Without a signed tier, `--picks` keeps only the listed pool candidates."""
    from test_drive import BASE, Rig
    from test_drive import _world as _pools_world

    rig = Rig(tmp_path / "rig")
    keys = [(UFO2P, BASE[UFO2P] + 0x20000), (TACP, BASE[TACP])]
    options = rig.options(picks=_picks_file(tmp_path, keys))
    deps = driver.real_deps(options, rig.seams(), _pools_world(rig.packs))
    assert sorted((p.exe, p.start) for p in deps.queue(frozenset())) == sorted(keys)


def test_picks_restrict_the_tier_queue_through_only(tmp_path):
    """With a signed tier the picks become `only=` (TierQueue.only): the queue holds the picks
    alone, in the queue's own order, with no wait on a key outside them."""
    from test_driver import Night
    from test_driver_records import _commit

    rows = [_member(a) for a in (TA, TB, TC)]
    night = Night(tmp_path / "night")
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status()})
    worlds = _world((TA, TB, TC), [(TA, TB), (TB, TC)])
    options = driver.DriveOptions(repo=night.repo, run_id="r1",
                                  picks=_picks_file(tmp_path, [(UFO2P, TA), (UFO2P, TB)]))
    deps = driver.real_deps(options, _seams(night, worlds), worlds)
    queue = deps.queue(frozenset())
    assert isinstance(queue, picker.TierQueue)
    assert [item.pick.start for item in queue.preview(10)] == [TB, TA]


def test_hold_tier_queue_offers_each_pick_once(tmp_path):
    """D-17, D-22: under --hold a tier night attempts each pick once, although a pass without a
    match would come back for its next pass; a caller still follows its callee."""
    from test_driver import START, UNIT, Night, Sess
    from test_driver_records import _commit

    leaf, mid, top = START, START + 0x10, START + 0x20
    rows = [_member(a) for a in (leaf, mid, top)]
    night = Night(tmp_path / "night", sessions=[Sess() for _ in range(9)])
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status()})
    worlds = _world((leaf, mid, top), [(top, mid), (mid, leaf)], unit=UNIT)
    picks = _picks_file(tmp_path, [(UFO2P, s) for s in (leaf, mid, top)])
    options = driver.DriveOptions(repo=night.repo, run_id="night1", picks=picks, hold=True)
    deps = driver.real_deps(options, _seams(night, worlds), worlds)
    report = night.run(config={"max_sessions": 9, "hold": True}, queue=deps.queue,
                       requeue=deps.requeue)  # fmt: skip
    assert report.event == "ENDED", report.detail
    assert [p.start for p, _, _ in night.packed] == [leaf, mid, top]
    assert [r["hold_run"] for r in night.kinds("attempt")] == [True, True, True]


def test_a_hold_tier_night_resumes(tmp_path):
    """Owner approval 2026-11-10: a hold tier night cut short by its cap, run again, attempts
    only what its committed records did not count; the caller still follows its callee, whose
    counted attempt was last night's."""
    from test_driver import START, UNIT, Night, Sess
    from test_driver_records import _commit

    leaf, mid, top = START, START + 0x10, START + 0x20
    rows = [_member(a) for a in (leaf, mid, top)]
    night = Night(tmp_path / "night", sessions=[Sess() for _ in range(9)])
    _commit(night, {**_signed_files(rows, tmp_path), **_empty_status()})
    worlds = _world((leaf, mid, top), [(top, mid), (mid, leaf)], unit=UNIT)
    picks = _picks_file(tmp_path, [(UFO2P, s) for s in (leaf, mid, top)])
    options = driver.DriveOptions(repo=night.repo, run_id="night1", picks=picks, hold=True)
    deps = driver.real_deps(options, _seams(night, worlds), worlds)
    first = night.run(config={"max_sessions": 2, "hold": True}, queue=deps.queue,
                      requeue=deps.requeue)  # fmt: skip
    assert (first.event, first.reason) == ("ENDED", driver.MAX_SESSIONS), first.detail
    report = night.run(config={"max_sessions": 9, "hold": True}, queue=deps.queue,
                       requeue=deps.requeue)  # fmt: skip
    assert report.event == "ENDED", report.detail
    assert [p.start for p, _, _ in night.packed] == [leaf, mid, top]
    assert [r["start"] for r in night.kinds("attempt")] == [f"0x{s:08X}" for s in (leaf, mid, top)]


# ---- 07.2-06 Task 2: hold runs count no pass; the stratified pick list (D-17) ----


def _hold_record(run: str, start: int, *, pass_n: int = 1) -> dict:
    """A schema-3 hold-run attempt record of the UFO2P function at `start`."""
    from test_attempts_schema import _attempt_v3

    record = _attempt_v3()
    record.update(run=run, start=f"0x{start:08X}", function=f"func_{start:08X}", hold_run=True,
                  outcome="PARTIAL", **{"pass": pass_n})  # fmt: skip
    return record


def test_pass_index_skips_hold_runs(tmp_path):
    """D-17: a hold-run record finishes no pass; a v2 or an ordinary v3 record still does."""
    from test_driver_records import _log, _v2

    one, two, held = 0x00010010, 0x00010020, 0x00010030
    ordinary = {**_hold_record("night2", two, pass_n=2), "hold_run": False}
    log = _log(tmp_path, [_v2("night0", 1, 1, start=one), ordinary,
                          _hold_record("spike012-haiku", held, pass_n=4),
                          _hold_record("spike012-haiku", one, pass_n=5)])  # fmt: skip
    assert driver.pass_index(log) == {(UFO2P, one): 1, (UFO2P, two): 2}


STRATA_BASE = 0x00030000
STRATA_SIZES = (20, 100, 300)  # row i is STRATA_SIZES[i % 3] bytes: under 64, 64-255, 256 and up


def _strata_rig(tmp_path: Path, log_records: list[dict], count: int = 30):
    """A signed-tier drive rig of `count` leaf members in address order (the queue's order),
    their functions.csv sizes cycling through STRATA_SIZES, and `log_records` committed."""
    from reverseapoc.functions import FunctionRow, write_functions_csv
    from test_drive import _git
    from test_driver_records import _lines

    starts = [STRATA_BASE + 0x400 * i for i in range(count)]
    rig = _signed_rig(tmp_path, [_member(s) for s in starts])
    rows = [FunctionRow(s, s + STRATA_SIZES[i % 3], f"func_{s:08X}", "game", f"u_{s:08x}", "call")
            for i, s in enumerate(starts)]  # fmt: skip
    write_functions_csv(rig.repo / "config/ufo2p/functions.csv", rows, "UFO2P.EXE")
    (rig.repo / "progress/attempts.jsonl").write_text(_lines(log_records), encoding="ascii",
                                                      newline="\n")  # fmt: skip
    _git(rig.repo, rig.env, "add", "--", "config/ufo2p/functions.csv", "progress/attempts.jsonl")
    _git(rig.repo, rig.env, "commit", "-q", "-m", "sizes and an attempt log (made up)")
    return rig, starts, _rig_world(rig.packs, starts, ())


def test_stratify_takes_unattempted_rows_by_size(tmp_path, capsys):
    """`--dry-run --stratify 2,2,1 --write-picks FILE`: the first two unattempted rows under
    64 B, the first two of 64-255 B and the first of 256 B and up, each in queue order (an
    earlier pass and an earlier hold run's attempt: attempted, not attempted); the dry run
    lists them in queue order and FILE reads back as those picks."""
    from test_driver_records import _v2

    starts = [STRATA_BASE + 0x400 * i for i in range(30)]
    records = [_v2("night0", 1, 1, start=starts[0]), _v2("night0", 1, 1, start=starts[2]),
               _hold_record("spike012-haiku", starts[1])]  # fmt: skip
    rig, starts, worlds = _strata_rig(tmp_path, records)
    path = tmp_path / "out" / "picks.txt"
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, stratify=(2, 2, 1),
                             write_picks=path, seams={"world": lambda: worlds})  # fmt: skip
    assert code == 0, out
    wanted = [starts[i] for i in (1, 3, 4, 5, 6)]
    assert [int(p["start"], 16) for p in json.loads(out)["picks"]] == wanted
    assert driver.read_picks(path) == frozenset((UFO2P, s) for s in wanted)
    header = [line for line in path.read_text(encoding="utf-8").splitlines() if line[:1] == "#"]
    assert any("2,2,1" in line for line in header) and any("night1" in line for line in header)


def test_stratify_refuses_a_short_group(tmp_path, capsys, monkeypatch):
    """No unattempted 256 B+ row in the first STRATIFY_PREVIEW picks: exit 2 naming the group
    and how many it found; no picks file."""
    monkeypatch.setattr(driver, "STRATIFY_PREVIEW", 6)
    from test_driver_records import _v2

    starts = [STRATA_BASE + 0x400 * i for i in range(30)]
    records = [_v2("night0", 1, 1, start=starts[i]) for i in (2, 5)]
    rig, _, worlds = _strata_rig(tmp_path, records)
    path = tmp_path / "picks.txt"
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, stratify=(1, 1, 1),
                             write_picks=path, seams={"world": lambda: worlds})  # fmt: skip
    assert code == 2
    doc = json.loads(out)
    assert (doc["event"], doc["reason"]) == ("REFUSED", "stratify")
    assert "256 B and up" in doc["detail"] and "0 of 1" in doc["detail"]
    assert "first 6 picks" in doc["detail"]
    assert not path.exists()
    assert driver.STRATIFY_PREVIEW == 6
    monkeypatch.undo()
    assert driver.STRATIFY_PREVIEW == 400  # past the 256 B todo's first 1 KB row (pick 289)


def test_stratify_sizes_match_stats(tmp_path, capsys):
    """The stratifier's sizes are stats.read_sizes' (functions.csv end - start), not the pick's
    score size (20 bytes for every row of this world)."""
    from reverseapoc import stats

    rig, starts, worlds = _strata_rig(tmp_path, [])
    assert {p.size for w in worlds.values() for p in w.ranks.values()} <= {20}
    path = tmp_path / "picks.txt"
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, stratify=(1, 1, 1),
                             write_picks=path, seams={"world": lambda: worlds})  # fmt: skip
    assert code == 0, out
    sizes = stats.read_sizes(rig.repo / "config")
    picked = sorted(driver.read_picks(path))
    assert [sizes[key] for key in picked] == list(STRATA_SIZES)
    assert picked == [(UFO2P, s) for s in starts[:3]]


# ---- todo near-miss-lane (2026-11-13): partial rows ranked by bytes left ----

NA, NB, NC, ND, NE, NF = (0x00040000 + 0x100 * i for i in range(6))


def _nm_ranks(sizes: dict[int, int]) -> dict[str, dict[int, Candidate]]:
    return {UFO2P: {s: Candidate(s, f"func_{s:08X}", size, 50, ()) for s, size in sizes.items()}}


def _nmq(percents: dict[int, float], sizes: dict[int, int], **kwargs) -> picker.NearMissQueue:
    """The near-miss queue of UFO2P partial rows (start -> best_percent), each in its own unit."""
    units = {UFO2P: {s: f"u_{s:08x}" for s in sizes}}
    return picker.near_miss_queue({(UFO2P, s): p for s, p in percents.items()},
                                  _nm_ranks(sizes), units, **kwargs)  # fmt: skip


def test_near_miss_ranks_by_bytes_left():
    """Bytes left, size * (100 - best_percent) / 100, ascending; ties by size descending, then
    start. Rows below the minimum (default 80) are never queued."""
    percents = {NA: 95.0, NB: 80.0, NC: 90.0, ND: 99.0, NE: 79.99, NF: 90.0}
    sizes = {NA: 100, NB: 20, NC: 40, ND: 200, NE: 10, NF: 40}
    q = _nmq(percents, sizes)
    assert picker.NEAR_MISS_MIN == 80.0
    shown = [(i.pick.start, i.best_percent, round(i.bytes_left, 2)) for i in q.preview(10)]
    assert shown == [(ND, 99.0, 2.0), (NC, 90.0, 4.0), (NF, 90.0, 4.0), (NB, 80.0, 4.0),
                     (NA, 95.0, 5.0)]  # fmt: skip
    assert _serve(q, {}, match=True) == [ND, NC, NF, NB, NA]


def test_near_miss_minimum_and_excluded_rows():
    """`minimum` filters by best_percent (inclusive); an `excluded` row (the signed asm list's
    asm and held rows) is never queued."""
    q = _nmq({NA: 90.0, NB: 89.99, NC: 95.0}, {NA: 20, NB: 20, NC: 20}, minimum=90.0,
             excluded=frozenset({(UFO2P, NC)}))  # fmt: skip
    assert [i.pick.start for i in q.preview(10)] == [NA]


def test_near_miss_leaves_out_rows_already_at_100():
    """A partial row whose best is already 100.00 reached objdiff's 100% and still failed the
    gate: on the committed records each one waits on a flags ruling (`needs flags ...`), which
    another attempt cannot give, so the lane never queues it (coordinator, 2026-11-14)."""
    q = _nmq({NA: 100.0, NB: 99.99, NC: 90.0}, {NA: 20, NB: 20, NC: 20})
    assert [i.pick.start for i in q.preview(10)] == [NB, NC]


def test_near_miss_keeps_the_tier_queue_guards():
    """A claimed unit is skipped (not dropped), an in-flight row is not offered twice, a matched
    one leaves; no row waits on another (callee-first does not apply to this lane)."""
    q = _nmq({NA: 99.0, NB: 90.0}, {NA: 20, NB: 20})
    assert q.next_eligible(frozenset({(UFO2P, f"u_{NA:08x}")})).start == NB
    q.take((UFO2P, NA))
    assert q.next_eligible().start == NB
    q.finish((UFO2P, NA), matched=True)
    assert [i.pick.start for i in q.preview(10)] == [NB]


def test_near_miss_runs_each_row_once_a_night():
    """A finished pass (capped) leaves the lane for tonight, unlike the tier queue's next pass;
    a transient abort sends the row behind the others, still eligible; the pass number is the
    committed log's next one."""
    passes = {(UFO2P, NA): 3}
    q = _nmq({NA: 99.0, NB: 90.0}, {NA: 20, NB: 20})
    q.use_passes(passes)
    first = q.next_item()
    assert (first.pick.start, first.pass_n) == (NA, 4)
    q.take(first.key)
    q.finish(first.key, matched=False, aborted=True)
    assert q.next_eligible().start == NB
    q.take((UFO2P, NB))
    passes[(UFO2P, NB)] = 1
    q.finish((UFO2P, NB), matched=False, capped=True)
    assert q.next_eligible().start == NA
    q.take((UFO2P, NA))
    q.finish((UFO2P, NA), matched=False, capped=True)
    assert q.next_eligible() is None


def test_near_miss_refuses_a_row_without_a_rank():
    with pytest.raises(PickerError, match=f"partial row 0x{NB:08X}"):
        picker.near_miss_queue({(UFO2P, NB): 90.0}, _nm_ranks({NA: 20}),
                               {UFO2P: {NB: "u_x"}})  # fmt: skip


def _partial(start: int, percent: float) -> status.StatusRow:
    return status.StatusRow(start, f"func_{start:08X}", f"u_{start:08x}", status.PARTIAL,
                            percent, 3, "0" * 64, "2026-11-01")  # fmt: skip


def _nm_rig(tmp_path):
    """A signed rig: Tier 1 leaf members TA, TB, TC; UFO2P's status.csv holds TA matched and the
    partial rows TB 95%, TC 85%, TD 90% (the signed list's asm row), TE 99% (a held row), TS 90%
    and TH 60%. Every row is 20 bytes, so bytes left go TB 1.0, TS 2.0, TC 3.0."""
    from test_drive import _git

    asm = [_asm_row(TD, "no-terminator", "asm"), _asm_row(TE, "no-terminator")]
    rig = _signed_rig(tmp_path, [_member(a) for a in (TA, TB, TC)], asm=asm)
    matched = status.StatusRow(TA, f"func_{TA:08X}", f"u_{TA:08x}", status.MATCHED, 100.0, 1,
                               "0" * 64, "2026-11-01")  # fmt: skip
    rows = [matched, *(_partial(s, p) for s, p in ((TB, 95.0), (TC, 85.0), (TD, 90.0),
                                                   (TE, 99.0), (TS, 90.0), (TH, 60.0)))]
    status.write_status(rig.repo / "config/ufo2p/status.csv", sorted(rows, key=lambda r: r.start))
    _git(rig.repo, rig.env, "add", "--", "config/ufo2p/status.csv")
    _git(rig.repo, rig.env, "commit", "-q", "-m", "partial rows (made up)")
    return rig, _rig_world(rig.packs, (TA, TB, TC, TD, TE, TS, TH), ())


def test_near_miss_source_reads_the_committed_partial_rows(tmp_path):
    """status.csv's partial rows at or above the minimum, minus the signed asm list's asm and
    held rows, each a fresh queue per call."""
    rig, worlds = _nm_rig(tmp_path)
    build = driver.near_miss_source(rig.repo / "config", worlds, 80.0)
    assert [i.pick.start for i in build().preview(10)] == [TB, TS, TC]
    assert build() is not build()
    strict = driver.near_miss_source(rig.repo / "config", worlds, 90.0)
    assert [(i.pick.start, i.best_percent) for i in strict().preview(10)] == [(TB, 95.0),
                                                                              (TS, 90.0)]


def test_near_miss_dry_run_lists_the_lane_beside_the_tier_queue(tmp_path, capsys):
    """`--dry-run --near-miss 90` beside a tier lane: the tier lane's picks leave out the lane's
    rows (TC, at 85%, stays a tier pick); the lane's picks follow, best first by bytes left, each
    with best_percent, bytes left and pass; the document names the lane's minimum, rows and
    arms."""
    rig, worlds = _nm_rig(tmp_path)
    code, out, _ = rig.drive(capsys, dry_run=True, json=True, near_miss=90.0,
                             seams={"world": lambda: worlds})  # fmt: skip
    assert code == 0, out
    doc = json.loads(out)
    tier = [int(p["start"], 16) for p in doc["picks"] if "tier" in p]
    near = [p for p in doc["picks"] if "near_miss" in p]
    assert tier == [TC]
    assert [(int(p["start"], 16), p["near_miss"]) for p in near] == [
        (TB, {"best_percent": 95.0, "bytes_left": 1.0, "pass": 1}),
        (TS, {"best_percent": 90.0, "bytes_left": 2.0, "pass": 1})]  # fmt: skip
    assert doc["near_miss"] == {"min_percent": 90.0, "rows": 2, "arms": []}
    code, out, _ = rig.drive(capsys, dry_run=True, near_miss=90.0,
                             seams={"world": lambda: worlds})  # fmt: skip
    lines = out.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("near-miss lane:"))
    assert "90.00%" in lines[head] and "2 rows" in lines[head], lines[head]
    assert lines[head + 1].split()[:2] == [UFO2P, f"0x{TB:08X}"]
    assert lines[head + 1].endswith("near-miss best 95.00% bytes left 1.00 pass 1")


def test_near_miss_only_night_lists_no_tier_picks(tmp_path, capsys):
    """With only --near-miss-arm lanes the night has no tier lane: the dry run lists the lane's
    picks only; without --near-miss the lane's minimum is 80%."""
    rig, worlds = _nm_rig(tmp_path)
    code, out, _ = rig.drive(capsys, dry_run=True, json=True,
                             near_miss_arms=(("claude-haiku-5-5", 2),),
                             seams={"world": lambda: worlds})  # fmt: skip
    assert code == 0, out
    doc = json.loads(out)
    assert [int(p["start"], 16) for p in doc["picks"]] == [TB, TS, TC]
    assert doc["near_miss"] == {"min_percent": 80.0, "rows": 3,
                                "arms": [["claude-haiku-5-5", 2]]}  # fmt: skip


def test_near_miss_lane_reaches_the_night(tmp_path, capsys, monkeypatch):
    """run_drive: the night's lanes are the --arm ones, then the --near-miss-arm ones, named in
    DriveConfig.near_miss; an --arm-budget on the near-miss arm caps it; Deps.near_miss builds
    the lane's queue; the lane's picks get their Ghidra drafts; the console names the lane."""
    haiku, sonnet = "claude-haiku-5-5", "claude-sonnet-5-5"
    rig, worlds = _nm_rig(tmp_path)
    seen = []

    def fake_drive(config, deps, *, lock=None):
        seen.append((config, deps))
        return driver.DriveReport(driver.ENDED, driver.NOTHING_TO_DO, 0, 0)

    monkeypatch.setattr(driver, "drive", fake_drive)
    budget = driver.quota.parse_budget("5%week")
    code, _, err = rig.drive(capsys, arms=((sonnet, 2),), near_miss=90.0,
                             near_miss_arms=((haiku, 1),), arm_budgets=((haiku, budget),),
                             seams={"world": lambda: worlds})  # fmt: skip
    assert code == 0, err
    ((config, deps),) = seen
    assert (config.arms, config.near_miss, config.workers) == (((sonnet, 2), (haiku, 1)),
                                                              (haiku,), 3)  # fmt: skip
    assert config.arm_caps == ((haiku, 500),)  # 5%week at 0.01% (2026-11-14)
    assert [i.pick.start for i in deps.near_miss().preview(10)] == [TB, TS]
    drafts = [c for c in rig.runner.calls if "ghidra-export" in c]
    assert f"0x{TB:08X}" in drafts[0] and f"0x{TS:08X}" in drafts[0]
    line = next(line for line in err.splitlines() if "near-miss lane:" in line)
    assert haiku in line and "90.00%" in line, line


# ---- todo near-miss-write-picks: the lane's own ranking as a picks file ----


def _cli_rig(tmp_path, monkeypatch):
    """`_nm_rig` reached through the real `reverseapoc drive` parser: the checkout is the rig's
    repo and the seams are its fakes."""
    from reverseapoc import cli

    rig, worlds = _nm_rig(tmp_path)
    monkeypatch.setattr(cli, "REPO_ROOT", rig.repo)
    monkeypatch.setattr(driver, "default_seams",
                        lambda repo: rig.seams(world=lambda: worlds))  # fmt: skip
    return rig, worlds, cli


def test_near_miss_write_picks_feeds_a_hold_run(tmp_path, capsys, monkeypatch):
    """`drive --dry-run --near-miss --write-picks FILE` writes the lane's rows in its own order
    (bytes left), leaving out TS, a partial row outside the queue a `--picks` night builds;
    `drive --hold --picks FILE` then starts with no refusal, its queue the written picks."""
    rig, worlds, cli = _cli_rig(tmp_path, monkeypatch)
    path = tmp_path / "near.txt"
    assert cli.main(["drive", "--dry-run", "--near-miss", "--write-picks", str(path),
                     "--run", "nm1", "--json"]) == 0  # fmt: skip
    capsys.readouterr()
    lines = path.read_text(encoding="utf-8").splitlines()
    assert [line for line in lines if not line.startswith("#")] == [
        f"ufo2p 0x{TB:08X}", f"ufo2p 0x{TC:08X}"]  # fmt: skip
    assert any(f"ufo2p 0x{TS:08X}" in line for line in lines if line.startswith("#"))
    seen = []

    def fake_drive(config, deps, *, lock=None):
        seen.append(deps)
        return driver.DriveReport(driver.ENDED, driver.NOTHING_TO_DO, 0, 0)

    monkeypatch.setattr(driver, "drive", fake_drive)
    assert cli.main(["drive", "--hold", "--picks", str(path), "--night-model",
                     "claude-haiku-5-5", "--run", "hold1", "--json"]) == 0  # fmt: skip
    (deps,) = seen
    assert [i.pick.start for i in deps.queue(frozenset()).preview(10)] == [TB, TC]


def test_near_miss_write_picks_takes_the_first_max_picks(tmp_path, capsys, monkeypatch):
    _, _, cli = _cli_rig(tmp_path, monkeypatch)
    path = tmp_path / "near.txt"
    assert cli.main(["drive", "--dry-run", "--near-miss", "--write-picks", str(path),
                     "--max-picks", "1", "--run", "nm1", "--json"]) == 0  # fmt: skip
    assert driver.read_picks(path) == {(UFO2P, TB)}
