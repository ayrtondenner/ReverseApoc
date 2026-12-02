# SPDX-License-Identifier: GPL-3.0-or-later
"""The driver's picker (AGT-07, D-09, D-10): which function an agent attempts next.

The pools are score's P16 survivors (`ScoreReport.candidates`, from `score.assess` as it is,
D-09), one list per EXE, keyed by the EXE stem in `order` ("ufo2p", "tacp"). The picker adds
status awareness on top: a start in `excluded` (matched, capped or partial in this pass) or in
`difficult` is never picked.

Within an EXE the picks go easiest first by score's own rank, (__CHK, score, start): a function
without a __CHK prologue comes first, because the default `-s` applies to it and cflags are
owner-only (D-18), then the lower score, then the lower start. The queue is therefore the same
on every run whatever order a pool arrives in. The EXEs are interleaved in `order`; when one
ends the others go on.

The variety rule (D-10) counts the picks yielded so far, per EXE: at most 2 per unit and at most
3 per 64 KiB region (`start // 0x10000`), so look-alike neighbours such as UFO2P's eight 27-byte
functions at 0x0008A0E0..0x0008A1C0 cannot crowd the pilot. When the rule blocks every remaining
candidate the EXE's stream ends; it never breaks the rule. `PickQueue.ended` says why each EXE
ended (pool exhausted, or the rule blocks the rest), which is what `requeue`'s `pool_empty`
needs (D-07). `pilot` refuses to return fewer picks than asked.

The picking is pure: the caller reads functions.csv and the LE. `matched_starts` is the one seam
to the status table, and takes the path and the reader as arguments so tests can fake them.

The tier queue (07-26; DEC-02, D-04, D-08, D-22, D-23) replaces the pools once a tier of
config/mechanics.toml is signed with a digest that still matches (`mechanics.signed_tiers`).
It queues each signed tier's must-match members (role member with a member item of the tier;
never an asm or closure row), then the tier's hubs, every one whatever score's P16 filter says
of it, ranked by score's own (__CHK, score, start). Within a group the order is callees first:
the group's call graph (every edge kind but midrow, owner ruling Q1, plus the hand edges) is
condensed to SCCs, leaves at level 0. An item is eligible when it is not matched, not in flight,
its unit is not claimed, and every group callee of its SCC outside the SCC is matched or has
finished a pass (capped at least once); hubs, asm and closure rows never block a member. The
next pick is the eligible item with the least (tier, member before hub, aborted passes,
finished passes, level, rank): a hub or a later tier's row runs only while no member of an
earlier group is eligible (07-26 review I1), and inside a group every eligible function runs
pass N before any runs pass N+1 (D-08), a pass a transient abort ended going last (review I2)
until the function next finishes a pass (07-30).
No variety rule. A held row (07-44, owner ruling 2026-10-31: verdict `unclear` with data-in-code
evidence on the signed asm list, `mechanics.signed_held`) is left out of every group before the
levels are built, like an asm row: it is never queued and no item waits on it; `TierQueue.held`
lists it until the owner rules it.
`TierQueue.only` (quick 261101-b5f, the owner's Fable trial) keeps the items of a key set in
the queue's own order and drops every wait on a key outside it.

The near-miss queue (todo near-miss-lane, 2026-11-13; `NearMissQueue`) is a tier queue over the
partial rows at a minimum best_percent or more, ranked by bytes left, with no callee wait.

The similarity order (todo similarity-first-picking, `drive --order similarity`; docs/workflow.md
"Select") ranks the tier queue's eligible work inside its group and pass by each function's best
look-alike ratio (`Similarity`: contextpack.lookalikes over mnemonic sequences, the pack's
floor) against the matched functions of both EXEs, highest first, before level and rank; a
match the night lands raises its look-alikes' ratios at once. The group and pass rules stay.

The twin preference (todo twin-aware-picking, owner approval 2026-11-28; `Twins`) puts a row
with more unmatched twins (rows of either EXE with its relocation-masked body, none matched yet)
first inside its group and pass, before similarity, level and rank: one match there lets
`reverseapoc twins` land the others with no session. A match ends its body's preference.

The hand-off board (todo long-tail-handoff-board; config/handoff.csv, `read_handoff`) lists the
functions retired from every agent queue for the owner or a human contributor. No queue offers
a board row: the tier queue leaves it out of its group like a held row (nothing waits on it),
and the caller drops it from the pools, the near-miss lane and a restricted night. Nothing
retires a row by itself: the owner adds a row, and each row's `return_rule` says when it goes
back to the queues, which the owner does by deleting the row.
"""

from __future__ import annotations

import csv
import datetime
import re
from collections import Counter, defaultdict
from collections.abc import Callable, Container, Hashable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Protocol

from .callgraph import HAND, CallGraph, Edge, sccs, with_edges
from .contextpack import lookalikes
from .mechanics import HUB_KINDS, ROLE_HUB, ROLE_MEMBER, Mechanics, MemberRow, signed_tiers
from .score import Candidate
from .status import MATCHED

EXE_ORDER = ("ufo2p", "tacp")
PILOT_PER_EXE = 5  # D-10: 5 UFO2P + 5 TACP
MAX_PER_UNIT = 2  # D-10 variety rule
MAX_PER_REGION = 3
REGION_SIZE = 0x10000  # 64 KiB of linear address; D-10 fixes no alignment, so start // 0x10000
STATUS_MATCHED = MATCHED  # status.py's vocabulary (06-14 review M6, closed in 06-25)

END_EXHAUSTED = "pool exhausted"  # no eligible candidate left in the EXE's pool
END_BLOCKED = "variety rule blocks the rest"  # candidates are left, the rule blocks them all

Key = tuple[str, int]  # (EXE, row start): one functions.csv row, as in status.csv


class PickerError(ValueError):
    """The picker was given something it cannot pick from (a candidate with no unit, an
    unknown EXE key, a limit below 1), or a pilot that cannot be filled."""


@dataclass(frozen=True, slots=True)
class Pick:
    exe: str
    start: int
    name: str
    unit: str
    size: int
    score: int


class StatusRow(Protocol):
    start: int
    status: str


def matched_starts(
    exes: Iterable[str],
    *,
    path_of: Callable[[str], Path],
    read: Callable[[Path], Iterable[StatusRow]],
) -> frozenset[Key]:
    """The (EXE, start) of every matched row in each EXE's status table at `path_of(exe)`.

    A table that does not exist yet in an existing config directory means nothing is matched in
    that EXE (D-20). A missing config directory is a wrong EXE key and is refused. Everything
    `read(path)` raises (a malformed table, any other missing file) propagates."""
    out: set[Key] = set()
    for exe in exes:
        path = path_of(exe)
        if not path.parent.is_dir():
            raise PickerError(f"{exe}: no config directory {path.parent} (wrong EXE key?)")
        if not path.exists():
            continue
        out.update((exe, row.start) for row in read(path) if row.status == STATUS_MATCHED)
    return frozenset(out)


@dataclass(frozen=True, slots=True)
class _Rule:
    max_per_unit: int
    max_per_region: int
    region_size: int

    def __post_init__(self) -> None:
        for field in ("max_per_unit", "max_per_region", "region_size"):
            if getattr(self, field) < 1:
                raise PickerError(f"{field} must be at least 1, not {getattr(self, field)}")


class _Variety:
    """D-10's variety rule over one EXE's picks so far: at most `max_per_unit` per unit and
    `max_per_region` per region of `region_size` bytes (`start // region_size` of the linear
    address)."""

    def __init__(self, rule: _Rule) -> None:
        self._rule = rule
        self._units: Counter[str] = Counter()
        self._regions: Counter[int] = Counter()

    def allows(self, pick: Pick) -> bool:
        rule = self._rule
        region = pick.start // rule.region_size
        return self._units[pick.unit] < rule.max_per_unit and (
            self._regions[region] < rule.max_per_region
        )

    def take(self, pick: Pick) -> None:
        self._units[pick.unit] += 1
        self._regions[pick.start // self._rule.region_size] += 1


def _easiest_first(c: Candidate) -> tuple[bool, int, int]:
    """score.candidates' own rank: no __CHK prologue first, then score, then start."""
    return (c.chk, c.score, c.address)


class _ExeStream:
    """One EXE's picks, easiest first, under the variety rule. The counts only grow, so a
    candidate the rule blocks stays blocked: one pass in order is enough. `end` is None until
    the stream is used up, then END_EXHAUSTED or END_BLOCKED."""

    def __init__(self, picks: Sequence[Pick], rule: _Rule) -> None:
        self._picks = iter(picks)
        self._count = _Variety(rule)
        self._blocked = False
        self.end: str | None = None

    def next(self) -> Pick | None:
        for pick in self._picks:
            if not self._count.allows(pick):
                self._blocked = True
                continue
            self._count.take(pick)
            return pick
        self.end = END_BLOCKED if self._blocked else END_EXHAUSTED
        return None


class PickQueue(Iterator[Pick]):
    """The picks, one EXE after another in `order`; an EXE whose stream ends drops out.
    `ended` maps each EXE that has ended to why (END_EXHAUSTED or END_BLOCKED): a queue that
    stopped does not by itself mean the pool is empty."""

    def __init__(self, streams: Mapping[str, _ExeStream]) -> None:
        self._streams = dict(streams)
        self._live = list(self._streams.values())
        self._turn = 0

    def __next__(self) -> Pick:
        while self._live:
            turn = self._turn % len(self._live)
            pick = self._live[turn].next()
            if pick is None:
                del self._live[turn]  # the next stream moves into this turn
                continue
            self._turn = turn + 1
            return pick
        raise StopIteration

    @property
    def ended(self) -> dict[str, str]:
        return {exe: s.end for exe, s in self._streams.items() if s.end is not None}

    def pool_empty(self, exe: str) -> bool:
        """The EXE's stream ended because no eligible candidate is left (requeue's pool_empty)."""
        return self.ended.get(exe) == END_EXHAUSTED


def _exe_picks(
    exe: str, pool: Sequence[Candidate], *, units: Mapping[int, str],
    skip: Callable[[Key], bool],
) -> list[Pick]:  # fmt: skip
    """The EXE's eligible candidates as picks, easiest first. Every one needs a unit; that is
    checked here, before any pick is handed out."""
    picks = []
    for c in sorted(pool, key=_easiest_first):
        if skip((exe, c.address)):
            continue
        unit = units.get(c.address)
        if not unit:
            raise PickerError(f"{exe} candidate 0x{c.address:08X} has no unit")
        picks.append(Pick(exe, c.address, c.name, unit, c.size, c.score))
    return picks


def queue(
    pools: Mapping[str, Sequence[Candidate]],
    *,
    units: Mapping[str, Mapping[int, str]],
    excluded: Container[Key],
    difficult: Container[Key],
    max_per_unit: int = MAX_PER_UNIT,
    max_per_region: int = MAX_PER_REGION,
    region_size: int = REGION_SIZE,
    order: Sequence[str] = EXE_ORDER,
) -> PickQueue:
    """Every pick, the EXEs in `order` interleaved, each easiest first under the variety rule
    (D-10, counted per EXE). `units` maps each EXE's row starts to their unit; `excluded` and
    `difficult` hold (EXE, start) keys. A pool key outside `order` is refused."""
    rule = _Rule(max_per_unit, max_per_region, region_size)
    unknown = sorted(set(pools) - set(order))
    if unknown:
        raise PickerError(f"pool keys {unknown} are not in order {list(order)}")

    def skip(key: Key) -> bool:
        return key in excluded or key in difficult

    picks = {exe: _exe_picks(exe, pools.get(exe, ()), units=units.get(exe, {}), skip=skip)
             for exe in order}  # fmt: skip
    return PickQueue({exe: _ExeStream(p, rule) for exe, p in picks.items()})


def pilot(
    pools: Mapping[str, Sequence[Candidate]],
    *,
    units: Mapping[str, Mapping[int, str]],
    excluded: Container[Key],
    difficult: Container[Key],
    per_exe: int = PILOT_PER_EXE,
    max_per_unit: int = MAX_PER_UNIT,
    max_per_region: int = MAX_PER_REGION,
    region_size: int = REGION_SIZE,
    order: Sequence[str] = EXE_ORDER,
) -> list[Pick]:
    """The pilot's picks (D-10): the first `per_exe` of each EXE, interleaved. An EXE that
    cannot give `per_exe` picks is a PickerError naming it, its count and why it ended."""
    if per_exe < 1:
        raise PickerError(f"per_exe must be at least 1, not {per_exe}")
    taken: dict[str, int] = dict.fromkeys(order, 0)
    picks: list[Pick] = []
    stream = queue(pools, units=units, excluded=excluded, difficult=difficult,
                   max_per_unit=max_per_unit, max_per_region=max_per_region,
                   region_size=region_size, order=order)  # fmt: skip
    for pick in stream:
        if taken[pick.exe] < per_exe:
            taken[pick.exe] += 1
            picks.append(pick)
        if all(n >= per_exe for n in taken.values()):
            return picks
    short = [f"{exe} {taken[exe]} of {per_exe} ({stream.ended[exe]})"
             for exe in order if taken[exe] < per_exe]  # fmt: skip
    raise PickerError("pilot short: " + "; ".join(short))


def requeue(
    difficult: Mapping[Key, Container[Key]],
    *,
    matched: Container[Key],
    callees: Mapping[Key, Iterable[Key]],
    pool_empty: bool,
) -> tuple[Key, ...]:
    """The difficult functions that become eligible again (D-07), in `difficult`'s order.

    `difficult` maps each capped function to its callees that were already matched when it was
    capped; `matched` is every function matched now; `callees` maps a function to the functions
    it calls. When the easy pool is exhausted (`pool_empty`, e.g. `PickQueue.pool_empty`) every
    difficult function comes back; otherwise only those with a callee matched since the cap."""
    if pool_empty:
        return tuple(difficult)

    def newly_matched(key: Key) -> bool:
        before = difficult[key]
        return any(c in matched and c not in before for c in callees.get(key, ()))

    return tuple(key for key in difficult if newly_matched(key))


# ---- the tier queue (07-26) ----

Rank = tuple[bool, int, int]  # score's own: (__CHK prologue, score, start)
Passes = Mapping[Key, int]  # each function's finished passes (driver.pass_index)
Ranks = Mapping[str, Mapping[int, Candidate]]  # EXE -> row start -> the row as score ranks it
Units = Mapping[str, Mapping[int, str]]  # EXE -> row start -> unit
Sequences = Callable[[Key], Sequence[str] | None]  # a row's mnemonics; None: no game/thunk row

ORDER_SCORE = "score"  # the tier queue's own order: level, then score's rank
ORDER_SIMILARITY = "similarity"  # todo similarity-first-picking: the best look-alike first
ORDERS = (ORDER_SCORE, ORDER_SIMILARITY)


class Similarity:
    """Todo similarity-first-picking: each key's best look-alike ratio against the matched keys,
    by contextpack.lookalikes (difflib over mnemonic sequences, the pack's floor and its tie
    order) over the matched keys of every EXE that have a sequence (`sequences`). Below the
    floor, or with no sequence, the ratio is 0.0. Each ratio is computed once, when first asked
    for; `matched` adds a newly matched key and raises every ratio computed so far."""

    def __init__(self, sequences: Sequences, *, matched: Iterable[Key]) -> None:
        self._sequences = sequences
        self._matched = {key: seq for key in matched if (seq := sequences(key)) is not None}
        self._best: dict[Key, float] = {}

    def _against(self, key: Key, matched: Mapping[Key, Sequence[str]]) -> float:
        target = self._sequences(key)
        if target is None:
            return 0.0
        found = lookalikes(target, {k: s for k, s in matched.items() if k != key}, top=1)
        return found[0][1] if found else 0.0

    def ratio(self, key: Key) -> float:
        if key not in self._best:
            self._best[key] = self._against(key, self._matched)
        return self._best[key]

    def matched(self, key: Key) -> None:
        sequence = self._sequences(key)
        if sequence is None or key in self._matched:
            return
        self._matched[key] = sequence
        for other, best in self._best.items():
            self._best[other] = max(best, self._against(other, {key: sequence}))


class Twins:
    """Todo twin-aware-picking (owner approval 2026-11-28): the keys that share a body (their
    relocation-masked bytes, twins.row_bodies) across and inside the EXEs, and each key's
    unmatched twins (`count`): the other keys of its body while none of them is matched, else
    0, since `reverseapoc twins` lands the rest of a body with a matched key without a session.
    A key with no body, or a body of its own, counts 0. `matched` records a new match."""

    def __init__(self, bodies: Mapping[Key, Hashable], *, matched: Iterable[Key]) -> None:
        by_body: defaultdict[Hashable, list[Key]] = defaultdict(list)
        for key, body in bodies.items():
            by_body[body].append(key)
        shared = [keys for keys in by_body.values() if len(keys) > 1]
        self._body = {key: i for i, keys in enumerate(shared) for key in keys}
        self._size = [len(keys) for keys in shared]
        self._unlocked: set[int] = set()  # bodies with a matched key
        for key in matched:
            self.matched(key)

    def count(self, key: Key) -> int:
        body = self._body.get(key)
        if body is None or body in self._unlocked:
            return 0
        return self._size[body] - 1

    def matched(self, key: Key) -> None:
        body = self._body.get(key)
        if body is not None:
            self._unlocked.add(body)


@dataclass(frozen=True, slots=True)
class TierItem:
    """One queued function: its signed tier, its callees-first level in its group (0: a leaf),
    its rank, the pick, whether it is one of the tier's hubs, and (set by `next_item`) the pass
    it would run, one more than its finished passes, and under the similarity order its best
    look-alike ratio (None under the score order)."""

    tier: int
    level: int
    rank: Rank
    pick: Pick
    hub: bool = False
    pass_n: int = 0
    similarity: float | None = None

    @property
    def key(self) -> Key:
        return self.pick.exe, self.pick.start


class TierQueue:
    """The signed tiers' items and, for each, the group callees its SCC waits for (`callees`).

    `matched` is every matched key; `passes` maps a key to its finished passes and is read live,
    never written (the night counts the passes, `use_passes` binds the night's own index).
    `take` marks an item in flight, `finish` ends that (`matched` adds it to the matched set;
    `aborted`, a pass a transient abort ended, sends it behind its group's other work;
    `parked`, a pass a sweep hit ended, quick 261109-gzu, keeps it out for the queue's life).
    `similarity` (todo similarity-first-picking) switches to the similarity order; a match
    `finish` records raises its look-alikes' ratios. `twins` (todo twin-aware-picking) puts a
    key with more unmatched twins first inside its group and pass; a match `finish` records
    ends its body's preference. `pass_first` (owner ruling 2026-12-02, a fixed-list night:
    `only`) orders by passes before the group, so every item gets pass N before any gets N+1."""

    def __init__(self, items: Iterable[TierItem], callees: Mapping[Key, Iterable[Key]], *,
                 matched: Iterable[Key] = (), passes: Passes | None = None,
                 held: Iterable[Key] = (), similarity: Similarity | None = None,
                 twins: Twins | None = None, pass_first: bool = False) -> None:  # fmt: skip
        self._items = tuple(items)
        self._pass_first = pass_first
        self._baseline: Passes | None = None  # `pass_first`: the passes at the first pick
        self._similarity = similarity
        self._twins = twins
        self._held = tuple(held)
        self._callees = {key: tuple(keys) for key, keys in callees.items()}
        self._matched = set(matched)
        self._passes: Passes = {} if passes is None else passes
        self._flight: set[Key] = set()
        self._aborts: Counter[Key] = Counter()  # passes a transient abort ended, this queue's life
        self._parked: set[Key] = set()  # quick 261109-gzu: a sweep hit parked it for the night

    @property
    def items(self) -> tuple[TierItem, ...]:
        return self._items

    @property
    def held(self) -> tuple[Key, ...]:
        """The rows a signed group would have queued but the hold leaves out (07-44), in queue
        order (tier, member before hub, EXE order, address), each once."""
        return self._held

    def use_passes(self, passes: Passes) -> None:
        """Read finished passes from `passes` from now on (the night's pass index)."""
        self._passes = passes
        self._baseline = None

    def _done_once(self, key: Key) -> bool:
        return key in self._matched or self._passes.get(key, 0) > 0

    def _eligible(self, item: TierItem, claimed: Container[tuple[str, str]],
                  skip: Container[Key] = frozenset()) -> bool:  # fmt: skip
        key = item.key
        if key in self._matched or key in self._flight or key in self._parked or key in skip:
            return False
        if (item.pick.exe, item.pick.unit) in claimed:
            return False
        return all(self._done_once(callee) for callee in self._callees.get(key, ()))

    def _order(self, item: TierItem) -> tuple:
        """07-26 review I1 (orchestrator ruling): the group (tier, member before hub) first, so
        an eligible member is never passed over for a hub or a later tier; inside the group
        aborted passes go last, then pass N before N+1 (D-08), then (todo twin-aware-picking)
        the most unmatched twins, then (the similarity order) the best look-alike ratio, highest
        first, then level and rank."""
        key = item.key
        twinned = 0 if self._twins is None else -self._twins.count(key)
        similar = 0.0 if self._similarity is None else -self._similarity.ratio(key)
        return (*self._group(item), twinned, similar, item.level, item.rank,
                EXE_ORDER.index(item.pick.exe))  # fmt: skip

    def _group(self, item: TierItem) -> tuple[int, ...]:
        """`_order`'s head: the group (tier, member before hub), aborted passes, finished passes;
        with `pass_first`, aborted passes and the passes finished since the queue's first pick
        (`_baseline`), then the group (a fixed list's every item gets its pass before any gets
        another, owner ruling 2026-12-02; passes of earlier nights never hold an item back)."""
        key = item.key
        if self._pass_first:
            if self._baseline is None:
                self._baseline = dict(self._passes)
            tonight = self._passes.get(key, 0) - self._baseline.get(key, 0)
            return self._aborts[key], tonight, item.tier, item.hub
        return item.tier, item.hub, self._aborts[key], self._passes.get(key, 0)

    def next_item(self, claimed_units: Container[tuple[str, str]] = frozenset(), *,
                  skip: Container[Key] = frozenset()) -> TierItem | None:  # fmt: skip
        """The eligible item with the least (tier, member before hub, aborted passes, finished
        passes, most unmatched twins, level, rank), its `pass_n` set; None when no item is
        eligible now.
        `claimed_units` holds the (EXE, unit) pairs other passes hold: their items are skipped,
        not dropped. Quick 261112-fdr (WR-01): so are the functions in `skip`, one by one.
        Under the similarity order only the items of the least `_group` are ranked, so a ratio
        is computed only where it can decide."""
        eligible = [item for item in self._items if self._eligible(item, claimed_units, skip)]
        if self._similarity is not None and eligible:
            head = min(map(self._group, eligible))
            eligible = [item for item in eligible if self._group(item) == head]
        best = min(eligible, key=self._order, default=None)
        if best is None:
            return None
        similar = None if self._similarity is None else self._similarity.ratio(best.key)
        return replace(best, pass_n=self._passes.get(best.key, 0) + 1, similarity=similar)

    def next_eligible(self, claimed_units: Container[tuple[str, str]] = frozenset(), *,
                      skip: Container[Key] = frozenset()) -> Pick | None:  # fmt: skip
        item = self.next_item(claimed_units, skip=skip)
        return None if item is None else item.pick

    def preview(self, count: int) -> list[TierItem]:
        """The first `count` distinct picks one worker would take if every pass ended capped,
        each at its next pass (the dry run's and the drafts' list). Nothing is counted or taken
        in this queue."""
        passes = dict(self._passes)
        trial = TierQueue(self._items, self._callees, matched=self._matched, passes=passes,
                          held=self._held, similarity=self._similarity,
                          twins=self._twins, pass_first=self._pass_first)  # fmt: skip
        trial._flight = set(self._flight)
        trial._aborts = Counter(self._aborts)
        trial._parked = set(self._parked)
        out: list[TierItem] = []
        while len(out) < count and (item := trial.next_item()) is not None:
            out.append(item)
            trial.take(item.key)  # once each
            passes[item.key] = passes.get(item.key, 0) + 1  # capped: its callers may follow
        return out

    def only(self, keys: Container[Key]) -> TierQueue:
        """The queue's own items whose key is in `keys`, in the same order, each waiting only
        on callees in `keys` (quick 261101-b5f, OD-3: a Fable trial never offers the rest, so
        nothing may wait on them); the matched set, the passes (read live) and the held rows
        are kept, and so are the similarity and twin orders; the order is `pass_first` (owner
        ruling 2026-12-02: a fixed list gives every pick its pass before any pick a second)."""
        items = [item for item in self._items if item.key in keys]
        callees = {item.key: [c for c in self._callees.get(item.key, ()) if c in keys]
                   for item in items}  # fmt: skip
        return TierQueue(items, callees, matched=self._matched, passes=self._passes,
                         held=self._held, similarity=self._similarity,
                         twins=self._twins, pass_first=True)  # fmt: skip

    def take(self, key: Key) -> None:
        self._flight.add(key)

    def finish(self, key: Key, *, matched: bool, aborted: bool = False,
               capped: bool = False, parked: bool = False) -> None:  # fmt: skip
        """End `key`'s pass. A finished pass (matched or `capped`) clears its abort count, so an
        earlier transient abort sends it behind its group only until then (orchestrator ruling,
        07-30); a pass cut short (neither) keeps it. A `parked` key (quick 261109-gzu: a sweep
        hit ended its pass) is never eligible again in this queue."""
        self._flight.discard(key)
        if matched:
            self._matched.add(key)
            if self._similarity is not None:
                self._similarity.matched(key)
            if self._twins is not None:
                self._twins.matched(key)
        if parked:
            self._parked.add(key)
        if aborted:
            self._aborts[key] += 1
        elif matched or capped:
            self._aborts.pop(key, None)


def _call_graph(mech: Mechanics, exe: str, graph: CallGraph) -> CallGraph:
    """The calls the tier order follows: every edge kind but midrow (owner ruling Q1: a switch
    table is no call), plus the hand edges of mechanics.toml."""
    hand = (Edge(e.src, e.dst, HAND) for e in mech.edges if e.exe == exe)
    full = with_edges(graph, hand)
    return CallGraph(edges={start: tuple(e for e in edges if e.kind in HUB_KINDS)
                            for start, edges in full.edges.items()})  # fmt: skip


def _levels(graph: CallGraph, nodes: frozenset[int]) -> tuple[dict[int, int], dict[int, list[int]]]:
    """Each node's level (its SCC's: 0 for a leaf, else one more than its deepest callee SCC)
    and the group callees its SCC waits for (the edges from the SCC to other group SCCs)."""
    components = sccs(graph, nodes)  # leaves first: every callee SCC comes before its callers
    owner = {node: i for i, comp in enumerate(components) for node in comp}
    level: dict[int, int] = {}
    waits: dict[int, list[int]] = {}
    for i, comp in enumerate(components):
        out = sorted({e.dst for n in comp for e in graph.callees(n)
                      if e.dst in nodes and owner[e.dst] != i})  # fmt: skip
        comp_level = 1 + max((level[d] for d in out), default=-1)
        for node in comp:
            level[node], waits[node] = comp_level, out
    return level, waits


def _group_rows(rows: Sequence[MemberRow], ids: frozenset[str], tier_id: int,
                hub: bool) -> list[MemberRow]:  # fmt: skip
    """A tier's members (role member with a member item of the tier) or its hubs (role hub,
    reached by a tier item). asm and closure rows are never in a group."""
    if hub:
        return [row for row in rows if row.role == ROLE_HUB and tier_id in row.tiers]
    return [row for row in rows if row.role == ROLE_MEMBER and ids.intersection(row.member_items)]


def _tier_pick(row: MemberRow, ranks: Ranks, units: Units) -> tuple[Rank, Pick]:
    return _ranked_pick(row.exe, row.address, ranks, units, "member")


def _ranked_pick(exe: str, address: int, ranks: Ranks, units: Units,
                 what: str) -> tuple[Rank, Pick]:  # fmt: skip
    """The row's rank and pick from `ranks` and `units`; a PickerError naming the row as `what`
    when either has none."""
    where = f"{exe} {what} 0x{address:08X}"
    ranked = ranks.get(exe, {}).get(address)
    if ranked is None:
        raise PickerError(f"{where} has no rank")
    unit = units.get(exe, {}).get(address)
    if not unit:
        raise PickerError(f"{where} has no unit")
    pick = Pick(exe, address, ranked.name, unit, ranked.size, ranked.score)
    return (ranked.chk, ranked.score, ranked.address), pick


def tier_queue(
    mech: Mechanics,
    members: Sequence[MemberRow],
    graphs: Mapping[str, CallGraph],
    ranks: Ranks,
    units: Units,
    *,
    matched: Iterable[Key] = (),
    passes: Passes | None = None,
    held: Iterable[Key] = (),
    retired: Iterable[Key] = (),
    similarity: Similarity | None = None,
    twins: Twins | None = None,
) -> TierQueue:
    """The tier queue of every signed tier (`mechanics.signed_tiers`: signed, digest matching),
    in tier order: each tier's members, then its hubs, a row queued once (by its first tier).
    `graphs` are the EXEs' call graphs, `ranks` every row as score ranks it (no P16 filter),
    `units` each row's unit. A queued row without a rank, a unit or a call graph is refused.
    `held` (07-44; `mechanics.signed_held`) is left out of every group before its levels, so
    nothing waits on it; `TierQueue.held` lists the held rows a group would have queued.
    `retired` (the hand-off board, `read_handoff`) is left out the same way, and listed nowhere.
    `similarity` (todo similarity-first-picking) gives the queue the similarity order, and
    `twins` (todo twin-aware-picking) the twin preference inside each group and pass."""
    hold = frozenset(held)
    items: list[TierItem] = []
    callees: dict[Key, tuple[Key, ...]] = {}
    for group in _groups(mech, members, hold | frozenset(retired)):
        if group.exe not in graphs:
            raise PickerError(f"{group.exe}: no call graph for tier {group.tier}")
        for item, waits in _group_items(mech, group, graphs[group.exe], ranks, units):
            items.append(item)
            callees[item.key] = waits
    return TierQueue(items, callees, matched=matched, passes=passes,
                     held=_held_in_order(mech, members, hold),
                     similarity=similarity, twins=twins)  # fmt: skip


@dataclass(frozen=True)
class _Group:
    """One EXE's rows of one tier's members (hub False) or hubs (hub True)."""

    tier: int
    hub: bool
    exe: str
    rows: tuple[MemberRow, ...]


def _groups(mech: Mechanics, members: Sequence[MemberRow],
            held: frozenset[Key] = frozenset()) -> Iterator[_Group]:  # fmt: skip
    """The groups in queue order: signed tiers ascending, members before hubs, EXEs in order. A
    row is in the first group that has it; a `held` row is in none (07-44), and an EXE whose
    rows are all held yields no group."""
    queued: set[Key] = set()
    for tier_id in signed_tiers(mech, members):
        ids = frozenset(item.id for item in mech.items if item.tier == tier_id)
        for hub in (False, True):
            group = [row for row in _group_rows(members, ids, tier_id, hub)
                     if (row.exe, row.address) not in queued]  # fmt: skip
            queued.update((row.exe, row.address) for row in group)
            kept = [row for row in group if (row.exe, row.address) not in held]
            for exe in sorted({row.exe for row in kept}, key=EXE_ORDER.index):
                yield _Group(tier_id, hub, exe, tuple(row for row in kept if row.exe == exe))


def _held_in_order(mech: Mechanics, members: Sequence[MemberRow],
                   held: frozenset[Key]) -> tuple[Key, ...]:  # fmt: skip
    """The `held` rows the unheld groups would have queued, in their queue order (tier, member
    before hub, EXE order, address), each once (07-44)."""
    if not held:
        return ()
    keys = ((row.exe, row.address) for group in _groups(mech, members) for row in group.rows)
    return tuple(key for key in keys if key in held)


def _group_items(mech: Mechanics, group: _Group, graph: CallGraph, ranks: Ranks,
                 units: Units) -> Iterator[tuple[TierItem, tuple[Key, ...]]]:  # fmt: skip
    """Each row's item and the group keys its SCC waits for."""
    level, waits = _levels(_call_graph(mech, group.exe, graph),
                           frozenset(row.address for row in group.rows))  # fmt: skip
    for row in group.rows:
        rank, pick = _tier_pick(row, ranks, units)
        item = TierItem(group.tier, level[row.address], rank, pick, group.hub)
        yield item, tuple((group.exe, d) for d in waits[row.address])


# ---- the near-miss lane (todo near-miss-lane, 2026-11-13) ----

NEAR_MISS_MIN = 80.0  # the lane's default minimum best_percent (`drive --near-miss` bare)
_FULL_PERCENT = 100.0  # a best already here waits on a flags ruling, not on an attempt


@dataclass(frozen=True, slots=True)
class NearMissItem(TierItem):
    """One near-miss row: a TierItem (tier 0, level 0, score's own rank) with the row's
    status.csv best_percent."""

    best_percent: float = 0.0

    @property
    def bytes_left(self) -> float:
        """The bytes still to match: size * (100 - best_percent) / 100."""
        return self.pick.size * (100.0 - self.best_percent) / 100.0


class NearMissQueue(TierQueue):
    """The near-miss lane's queue: the tier queue's guards (never matched, in flight, parked or
    in a claimed unit) over partial rows, ranked by bytes left ascending (the cheapest finish
    first), ties by size descending, then start; a transient abort still sends a row behind the
    others. Owner-delegated ruling (coordinator, 2026-11-13): callee-first does not apply, as a
    near-miss row already passed its callee gate once, so no row waits on another. A finished
    pass (matched, capped or parked) leaves the queue for its life (one drive): a later drive
    retries it with what the pass learnt, where the tier queue would run its next pass at
    once."""

    def _order(self, item: TierItem) -> tuple:
        key = item.key
        return (self._aborts[key], item.bytes_left, -item.pick.size, item.pick.start,
                EXE_ORDER.index(item.pick.exe))  # fmt: skip

    def finish(self, key: Key, *, matched: bool, aborted: bool = False,
               capped: bool = False, parked: bool = False) -> None:  # fmt: skip
        super().finish(key, matched=matched, aborted=aborted, capped=capped,
                       parked=parked or capped)  # fmt: skip

    def preview(self, count: int) -> list[TierItem]:
        """The first `count` eligible rows in the lane's order, each at its next pass (no wait,
        each once: the dry run's and the drafts' list). Nothing is taken."""
        eligible = sorted((item for item in self._items if self._eligible(item, frozenset())),
                          key=self._order)  # fmt: skip
        return [replace(item, pass_n=self._passes.get(item.key, 0) + 1)
                for item in eligible[:count]]  # fmt: skip


def near_miss_queue(percents: Mapping[Key, float], ranks: Ranks, units: Units, *,
                    minimum: float = NEAR_MISS_MIN,
                    excluded: Container[Key] = frozenset()) -> NearMissQueue:  # fmt: skip
    """The near-miss queue of the partial rows in `percents` (key -> status.csv best_percent)
    at `minimum` or more, minus the `excluded` keys (the signed asm list's asm and held rows)
    and minus rows already at 100: those reached objdiff's 100% and failed the gate, and on
    the committed records each waits on a flags ruling (`needs flags ...`) that another attempt
    cannot give (coordinator, 2026-11-14). A queued row without a rank or a unit is refused."""
    items = []
    for key in sorted(percents, key=lambda k: (EXE_ORDER.index(k[0]), k[1])):
        if not minimum <= percents[key] < _FULL_PERCENT or key in excluded:
            continue
        rank, pick = _ranked_pick(*key, ranks, units, "partial row")
        items.append(NearMissItem(0, 0, rank, pick, best_percent=percents[key]))
    return NearMissQueue(items, {})


# ---- the readability queue (07-38; D-17, DEC-04) ----

UnitKey = tuple[str, str]  # (EXE, unit)
_UNTIERED = float("inf")  # a matched unit holding no signed tier's member sorts after every tier


def _unit_graph(failing: Sequence[UnitKey],
                unit_callees: Mapping[UnitKey, Iterable[UnitKey]]) -> CallGraph:  # fmt: skip
    """The calls between the failing units as a CallGraph over their indexes in `failing`, so
    callgraph.sccs condenses them (an edge into a passing unit, or into the unit itself, is
    dropped: it blocks nothing)."""
    index = {unit: i for i, unit in enumerate(failing)}
    edges = {}
    for i, unit in enumerate(failing):
        targets = sorted({index[c] for c in unit_callees.get(unit, ()) if c in index} - {i})
        edges[i] = tuple(Edge(i, j, HAND) for j in targets)
    return CallGraph(edges=edges)


def readability_queue(
    matched_units: Mapping[UnitKey, Pick],
    tier_units: Mapping[UnitKey, int],
    unit_callees: Mapping[UnitKey, Iterable[UnitKey]],
    passes_readlint: Container[UnitKey],
) -> list[Pick]:
    """The units a readability night offers now, in order (D-17). `matched_units` maps each
    committed unit with a matched row to the pick of its lowest matched function;
    `tier_units` maps a unit to the lowest signed tier whose members it holds; `unit_callees`
    maps a unit to the other units holding its matched callees; `passes_readlint` holds the
    units strict readlint already passes, which are never queued.

    Bottom-up: a failing unit is eligible when every unit holding one of its matched callees
    passes readlint or shares its SCC (a closed sub-tree, its callers known); the rest wait
    until those pass. The eligible units go Tier 1 first, then the other signed tiers in
    order, then the other matched units (the pre-phase and D-13 units need naming too), each
    group by EXE order and start."""
    failing = sorted(unit for unit in matched_units if unit not in passes_readlint)
    graph = _unit_graph(failing, unit_callees)
    owner = {i: comp for comp in sccs(graph, range(len(failing))) for i in comp}
    eligible = [failing[i] for i in range(len(failing))
                if all(e.dst in owner[i] for e in graph.callees(i))]  # fmt: skip

    def order(unit: UnitKey) -> tuple:
        pick = matched_units[unit]
        return (tier_units.get(unit, _UNTIERED), EXE_ORDER.index(pick.exe), pick.start, unit)

    return [matched_units[unit] for unit in sorted(eligible, key=order)]


# ---- the hand-off board (todo long-tail-handoff-board, 2026-11-18) ----

HANDOFF_CSV = "handoff.csv"  # under config/: committed, the owner's alone to edit
# the progress page lists the board by this exact header: never change it
HANDOFF_HEADER = ("exe", "address", "reason", "retired_on", "return_rule")
_HANDOFF_ADDRESS = re.compile(r"0x[0-9A-Fa-f]{8}")  # `0x0008A0E0`, as status.csv writes a start
_HANDOFF_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")  # fromisoformat alone takes 20261118
_HANDOFF_TEXT = ("reason", "return_rule")  # free text, never empty


def _handoff_key(row: Mapping[str, str], where: str) -> Key:
    """The (EXE, start) of one board row; a PickerError naming `where` and the field at fault."""
    if row["exe"] not in EXE_ORDER:
        raise PickerError(f"{where}: exe {row['exe']!r} is not one of {', '.join(EXE_ORDER)}")
    if not _HANDOFF_ADDRESS.fullmatch(row["address"]):
        raise PickerError(f"{where}: address {row['address']!r} is not 0x and 8 hex digits")
    for name in _HANDOFF_TEXT:
        if not row[name].strip():
            raise PickerError(f"{where}: {name} is empty")
    day = row["retired_on"]
    try:
        if not _HANDOFF_DATE.fullmatch(day):
            raise ValueError("not dashed")
        datetime.date.fromisoformat(day)
    except ValueError as exc:
        raise PickerError(f"{where}: retired_on {day!r} is not a YYYY-MM-DD day") from exc
    return row["exe"], int(row["address"], 16)


def read_handoff(path: Path) -> frozenset[Key]:
    """The (EXE, start) of every row of the hand-off board at `path` (HANDOFF_HEADER: the EXE
    key, the row start, why it was retired, the day, and the rule for its return). A missing
    file retires nothing. Another header, a row without every field, an unknown EXE, an address
    that is not 0x and 8 hex digits, an empty reason or return_rule, a retired_on that is not
    YYYY-MM-DD day, a row listed twice, or anything the csv reader refuses is a PickerError
    naming the line."""
    path = Path(path)
    if not path.is_file():
        return frozenset()
    seen: dict[Key, int] = {}
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, restkey="", restval=None)
        try:
            for key, line in _handoff_rows(path, reader):
                if key in seen:
                    raise PickerError(f"{path} line {line}: {key[0]} 0x{key[1]:08X} is listed "
                                      f"again (first on line {seen[key]})")  # fmt: skip
                seen[key] = line
        except csv.Error as exc:
            raise PickerError(f"{path} line {reader.line_num}: {exc}") from exc
    return frozenset(seen)


def _handoff_rows(path: Path, reader: csv.DictReader) -> Iterator[tuple[Key, int]]:
    """Each board row's key and line, the header and each row's fields checked first."""
    if tuple(reader.fieldnames or ()) != HANDOFF_HEADER:
        raise PickerError(f"{path}: header {','.join(reader.fieldnames or ())!r} is not "
                          f"{','.join(HANDOFF_HEADER)!r}")  # fmt: skip
    for row in reader:
        where = f"{path} line {reader.line_num}"
        if "" in row or None in row.values():
            raise PickerError(f"{where}: not the {len(HANDOFF_HEADER)} fields "
                              f"{','.join(HANDOFF_HEADER)}")  # fmt: skip
        yield _handoff_key(row, where), reader.line_num
