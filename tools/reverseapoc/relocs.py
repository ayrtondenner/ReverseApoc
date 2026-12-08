# Derived from KKND-Decomp tools/build_kknd.py (CC0 1.0), https://github.com/Wyrelade/KKND-Decomp
"""The relocation check (SPL-09): our compiled OMF function against its functions.csv row in the
original LE, in flat VA space, with no ELF and no objdiff (research Pattern 7).

objdiff is not the gate. Spike 005 (plant P3) showed it scores 100.0 when only the second
relocation of one instruction (`mov dword [A], imm32 B`) names the wrong target. This check is
independent of objdiff and fails that case:

1. Length: our public's size equals the row's end - start, or falls short of it only by the
   original's trailing Watcom filler (`_trailing_filler`, plan 07-48, owner ruling: option A).
   Each original object held one function and the linker aligned its `_TEXT` to 16, so the row
   can end in up to 15 bytes of filler that our unit (the next function an INCLUDE_ASM stub)
   never emits (spike 011). The shortfall is accepted when all five conditions hold, checked in
   this order: (1) 0 < shortfall <= `_MAX_FILLER`; (2) the row end is a multiple of `_ALIGN`;
   (3) no LE fixup field overlaps the tail [start + size, end); (4) ours decodes exactly to its
   size and its last instruction is terminal; (5) the tail decodes exactly to the row end and
   every instruction is `x86.is_alignment_filler`. Any other length difference is refused as
   `length differs: ours N bytes, original M bytes; <the first failing condition's reason>`.
   An accepted tail is recorded in `RelocResult.filler`, and rules 2-5 then run over
   [start, start + size). land patches our bytes only, so the tail keeps the original bytes and
   the whole-EXE SHA-1 still decides. `check_function(..., table=True)` is for the span of a
   leading jump table only (check.py `_head_reloc`, plan 07-48b): a table is data and has no
   terminal instruction, so condition 4 is skipped there and conditions 1, 2, 3 and 5 accept
   the original's filler between the table and its 16-aligned head. The table is never landed.
   The span may also be longer than the row by our own alignment filler (owner ruling
   2026-11-24, flag-blocked-rows Q2-B: ours sits at `_TEXT+0` and wcc386 pads it to a 16-aligned
   head, while the original's table ends right at its head). With `table` that surplus is
   accepted when all of these hold, in this order: (a) surplus <= `_MAX_FILLER`; (b) the row
   end (the original head) is a multiple of `_ALIGN`; (c) our head, off + size, is a multiple
   of `_ALIGN`; (d) no fixup of ours overlaps the surplus [off + row length, off + size); (e)
   the surplus decodes exactly to its end, every instruction `x86.is_alignment_filler`. Rules
   2-5 then run over the row's length; the surplus is never compared and never landed. Check.py
   refuses it first when the original's span holds filler after its table (`_padded_table`).
   Rule 1b (owner ruling 2026-12-08, spike 014 E1): a function of ours (not a table span) may be
   longer than its row by its own alignment filler, which wcc386 emits before the next function
   under -ot/-oneatx. `_row_surplus` accepts the surplus when all of these hold, in this order:
   `next_start` (the next functions.csv row) is known; surplus <= `_MAX_FILLER`; `next_start` is
   a multiple of `_ALIGN`; our end is at or before it; no fixup of ours and no LE fixup field
   lies in it; our bytes decode exactly to the row's length, end in a terminal instruction and
   hold no direct branch to the row end or past it (so the surplus is unreachable, not code);
   the surplus decodes exactly to alignment filler; and it equals the original's bytes at the
   same addresses. Rules 2-5 then run over the row's length, the verdict records `surplus`, and
   land patches the row alone (check.py `landed_function`): the original keeps its equal bytes.
2. Fields: `ours` are the VAs our OMF fixups cover (segment offset mapped to start + offset - off);
   `theirs` are the LE fixup fields inside the row.
3. Bytes: every byte outside the fields of both sides is equal (`_bytes`).
4. Each of our fixups lands on the original target `want`:
   - an extern: want = address_of(symbol) + stored + displacement (symbols.py);
   - our own `_TEXT` at segment offset t = stored + displacement (`_own_segment`): inside the
     checked public, want = start + (t - off), its own row; anywhere else, t must lie in one of
     `own_publics`, our unit's other publics with the original row each sits at, and want = that
     row's start + (t - the public's offset). Without such an entry the field is refused, never
     resolved by assuming our whole `_TEXT` sits in the original as in our object. The caller
     owes the map: it builds `own_publics` from the unit's units.csv and functions.csv rows
     (05-17 `check`, 05-18), each entry no longer than its row, plus one entry for a jump
     table that leads the unit's `_TEXT` paired through its data-in-code row (check.py
     `leading_table`, DI-02); two entries over one offset are refused (RelocError);
   a fixup whose frame method is not F1 (a group frame, the method wcc386 10.6 emits for flat
   code; the frame datum is not checked) fails;
   then by the fixup's kind:
   - self-relative: have = F + 4 + int32(original field), and the LE has no fixup at F (a rel32
     call is not an LE fixup) (`_self_relative`);
   - segment-relative: an off32 LE fixup at F whose target_va == want (`_segment_relative`);
   - another segment of our module (CONST, CONST2, _DATA, _BSS) cannot be checked against the
     original's layout and fails (`_local_segment`); an unknown symbol fails with SymbolError's
     message.
5. Reverse coverage: every LE fixup field in the row is one of ours (`_reverse_coverage`). The
   raw LE field holds the target offset, so a constant of ours equal to it would otherwise pass
   the byte compare.

A page-straddling LE field is one Fixup from le.fixups(), checked by its VA like any other.
Problems are `0xVVVVVVVV: <what>` strings sorted by VA, the same for any order of our fixups.
They carry VAs, symbol names, addresses and counts, never byte values. The result names what it
judged (the row start, and the length and SHA-1 of our bytes), so land can refuse a verdict paired
with another row or other bytes (05-REVIEW row 10b).
"""

from __future__ import annotations

import hashlib
import struct
from bisect import bisect_left, bisect_right
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from itertools import pairwise
from typing import Any

from .functions import FunctionRow
from .le import SRC_OFF32, SRC_SIZE, Fixup
from .omf import LOC_OFFSET32, OMFFixup, Segment
from .symbols import SymbolError, SymbolTable
from .x86 import decode

FIELD_SIZE = SRC_SIZE[SRC_OFF32]  # every field the check accepts: offset32 / rel32
_MAX_LE_FIELD = max(SRC_SIZE.values())
_INT32 = struct.Struct("<i")
_ADDRESS_MASK = 0xFFFFFFFF  # VAs and targets are compared modulo 2**32
_TARGET_EXTERN = "extern"
_TARGET_SEGMENT = "segment"
LOCAL_SEGMENT_PROBLEM = "local segment reference, move data to an extern D_ symbol"
# OMF frame method F1: the frame is a group, named by the datum. Every fixup of the real
# wcc386 10.6 objects (both Phase 5 matched units, 06-03) has frame method F1 (its datum names
# FLAT there); the check accepts exactly that observed set of methods (05-REVIEW 10a). Only the
# method is checked: omf.py does not keep the frame datum, so which group an F1 fixup names is
# not checked. The sample held extern targets only; a fixup to the unit's own _TEXT framed
# otherwise would fail closed here.
FRAME_GROUP = 1
FLAT_CODE_FRAMES = frozenset({FRAME_GROUP})
_FLAT_CODE_FRAME_NAMES = " or ".join(f"F{method}" for method in sorted(FLAT_CODE_FRAMES))

# Rule 1's trailing filler (07-48, option A).
_ALIGN = 16  # the linker's _TEXT alignment of a one-function original object (spike 011)
_MAX_FILLER = _ALIGN - 1  # alignment to _ALIGN never pads a full _ALIGN bytes
REASON_LONGER = "ours is longer than the row"
REASON_SHORTFALL = f"more than {_MAX_FILLER} bytes short, more than alignment filler"
REASON_UNALIGNED = f"the row does not end on a {_ALIGN}-byte boundary"
REASON_TAIL_FIXUP = "an LE fixup field lies in the original's tail"
REASON_OURS_OPEN = "ours does not decode to a terminal instruction at its end"
REASON_TAIL_UNDECODED = "the original's tail does not decode to the row end"
REASON_TAIL_NOT_FILLER = "the original's tail is not alignment filler"
# A leading table's span longer by our alignment filler (flag-blocked-rows Q2-B).
REASON_PAD_LONG = f"ours is more than {_MAX_FILLER} bytes longer, more than alignment filler"
REASON_PAD_UNALIGNED = f"our head is not on a {_ALIGN}-byte boundary"
REASON_PAD_FIXUP = "a fixup of ours lies in our bytes after the table"
REASON_PAD_NOT_FILLER = "our bytes after the table are not alignment filler"
# Rule 1b: a function of ours longer than its row by our own alignment filler (owner ruling
# 2026-12-08, spike 014 E1). REASON_PAD_LONG names its 15-byte bound too.
REASON_NEXT_UNALIGNED = f"the next row does not start on a {_ALIGN}-byte boundary"
REASON_SURPLUS_PAST_NEXT = "our filler past the row runs past the next row"
REASON_SURPLUS_FIXUP = "a fixup of ours lies past the row"
REASON_SURPLUS_LE_FIXUP = "an LE fixup field lies in the original's bytes past the row"
REASON_SURPLUS_OPEN = "ours does not decode to a terminal instruction at the row end"
REASON_SURPLUS_BRANCH = "a branch of ours lands past the row"
REASON_SURPLUS_NOT_FILLER = "our bytes past the row are not alignment filler"
REASON_SURPLUS_DIFFERS = "our filler past the row differs from the original's bytes there"


class RelocError(ValueError):
    """The inputs of a check do not describe one function."""


@dataclass(frozen=True)
class OwnPublic:
    """Another public of our unit's `_TEXT`: [offset, offset + size) in our segment, and the
    start VA of the functions.csv row it matches in the original."""

    name: str
    offset: int
    size: int
    start: int


@dataclass(frozen=True)
class RelocResult:
    """The verdict of one function. `ours` and `theirs` are field start VAs; `problems` are
    `0xVVVVVVVV: <what>` strings sorted by VA. Addresses and names only, never bytes.

    `start`, `length` and `sha1` name what the verdict judged: the row's start VA, and the
    length and SHA-1 (hex) of our bytes checked against it. check_function always sets them;
    land refuses an ok verdict that lacks them or names another row or other bytes
    (05-REVIEW row 10b). A verdict built elsewhere for a RelocError leaves them None.

    `filler` is the bytes of original trailing filler the verdict accepted after our bytes
    (rule 1, 07-48): land requires `length + filler` to equal the row's length.

    `surplus` is the bytes of our own alignment filler past the row the verdict accepted (rule
    1b, or Q2-B for a table span): `length` is then the row's length, and only those bytes
    land; the surplus equals the original's bytes there (rule 1b), so the EXE keeps them."""

    ok: bool
    problems: tuple[str, ...]
    ours: frozenset[int]
    theirs: frozenset[int]
    start: int | None = None
    length: int | None = None
    sha1: str | None = None
    filler: int = 0
    surplus: int = 0

    def to_json(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "problems": list(self.problems),
            "ours": sorted(self.ours),
            "theirs": sorted(self.theirs),
            "filler": self.filler,
            "surplus": self.surplus,
        }


def _va(va: int) -> str:
    return f"0x{va:08X}"


@dataclass(frozen=True)
class _Pair:
    segment: Segment
    off: int
    size: int
    row: FunctionRow
    flat: bytes
    symbols: SymbolTable
    theirs: Mapping[int, Fixup]  # LE fixups whose field overlaps the row, by src_va
    own_publics: tuple[OwnPublic, ...]  # sorted by offset

    def va(self, offset: int) -> int:
        """The VA of our segment offset `offset`."""
        return self.row.start + offset - self.off

    def inside(self, fx: OMFFixup) -> bool:
        return self.off <= fx.offset and fx.offset + fx.size <= self.off + self.size

    def stored(self, fx: OMFFixup) -> int:
        return _INT32.unpack_from(self.segment.data, fx.offset)[0]

    def original(self, va: int) -> int:
        return _INT32.unpack_from(self.flat, va)[0]


def _check_inputs(segment: Segment, off: int, size: int, row: FunctionRow, flat: bytes) -> None:
    if size <= 0:
        raise RelocError(f"{row.name}: public size {size} is not positive")
    if row.end <= row.start:
        raise RelocError(f"{row.name}: zero-length row [{_va(row.start)}, {_va(row.end)})")
    if off < 0 or off + size > len(segment.data):
        raise RelocError(
            f"{row.name}: public [{off:#x}, {off + size:#x}) lies outside segment "
            f"{segment.name} ({len(segment.data)} bytes)"
        )
    if row.end > len(flat):
        raise RelocError(f"{row.name}: row ends at {_va(row.end)}, past the image")


def _check_own_publics(own_publics: Sequence[OwnPublic], segment: Segment) -> None:
    """Every own public is a non-empty span of `segment`, and no two share a byte: with two
    entries over one offset, resolution would depend on their order (05-REVIEW 12a)."""
    for public in own_publics:
        end = public.offset + public.size
        if public.size <= 0 or public.offset < 0 or end > len(segment.data):
            raise RelocError(
                f"own public {public.name}: [{public.offset:#x}, {end:#x}) is empty or lies "
                f"outside segment {segment.name}"
            )
    ordered = sorted(own_publics, key=lambda public: (public.offset, public.size))
    for before, after in pairwise(ordered):
        if after.offset < before.offset + before.size:
            raise RelocError(
                f"own publics {before.name} [{before.offset:#x}, "
                f"{before.offset + before.size:#x}) and {after.name} [{after.offset:#x}, "
                f"{after.offset + after.size:#x}) overlap, so a target in both has no one row"
            )


def _le_fields(fixups: Sequence[Fixup], lo: int, hi: int) -> Iterator[Fixup]:
    """LE fixups whose field overlaps [lo, hi). `fixups` must be sorted by src_va; check_function
    sorts them, so a caller's order never matters."""
    first = bisect_left(fixups, lo - _MAX_LE_FIELD + 1, key=lambda fx: fx.src_va)
    for fx in fixups[first:]:
        if fx.src_va >= hi:
            return
        if fx.src_va + fx.size > lo:
            yield fx


def _our_fixups(pair: _Pair) -> Iterator[OMFFixup]:
    """Our fixups whose field overlaps the public [off, off + size)."""
    for fx in pair.segment.fixups:
        if fx.offset < pair.off + pair.size and fx.offset + fx.size > pair.off:
            yield fx


# ---- one helper per rule ----


def _shortfall_reason(shortfall: int) -> str | None:
    """Condition 1: 0 < shortfall <= _MAX_FILLER (a negative shortfall: ours is longer)."""
    if shortfall < 0:
        return REASON_LONGER
    if shortfall > _MAX_FILLER:
        return REASON_SHORTFALL
    return None


def _alignment_reason(row: FunctionRow) -> str | None:
    """Condition 2: the row ends on an _ALIGN boundary, where the linker's padding stops."""
    return None if row.end % _ALIGN == 0 else REASON_UNALIGNED


def _tail_fixup_reason(pair: _Pair) -> str | None:
    """Condition 3: no LE fixup field overlaps the tail [start + size, end)."""
    tail = pair.row.start + pair.size
    fields = pair.theirs.values()
    if any(fx.src_va < pair.row.end and fx.src_va + fx.size > tail for fx in fields):
        return REASON_TAIL_FIXUP
    return None


def _ours_reason(pair: _Pair) -> str | None:
    """Condition 4: ours decodes exactly to its size and ends in a terminal instruction, so
    no code of ours could run on into the tail. An instruction start at one of our fixup
    fields is inline data and ends the decode there (x86.decode's data sites)."""
    code = pair.segment.data[pair.off : pair.off + pair.size]
    sites = frozenset(pair.va(fx.offset) for fx in _our_fixups(pair))
    insns = list(decode(bytes(code), pair.row.start, data_sites=sites))
    if sum(insn.size for insn in insns) != pair.size or not insns[-1].is_terminal:
        return REASON_OURS_OPEN
    return None


def _tail_reason(pair: _Pair) -> str | None:
    """Condition 5: the original's tail decodes exactly to the row end, all alignment
    filler. The reason names the first other instruction by mnemonic and VA, never bytes."""
    tail = pair.row.start + pair.size
    insns = list(decode(pair.flat[tail : pair.row.end], tail))
    if sum(insn.size for insn in insns) != pair.row.end - tail:
        return REASON_TAIL_UNDECODED
    other = next((insn for insn in insns if not insn.is_alignment_filler), None)
    if other is not None:
        return f"{REASON_TAIL_NOT_FILLER} ({other.mnemonic} at {_va(other.va)})"
    return None


def _surplus_reason(pair: _Pair) -> str | None:
    """Conditions (c) to (e) of a table span longer than its row: our head (the span's end) is
    16-aligned, and our surplus after the row's length holds no fixup of ours and decodes
    exactly to alignment filler. The reason names the first other instruction by mnemonic and
    our segment offset, never bytes."""
    lo, hi = pair.off + pair.row.end - pair.row.start, pair.off + pair.size
    if hi % _ALIGN:
        return REASON_PAD_UNALIGNED
    if any(fx.offset < hi and fx.offset + fx.size > lo for fx in pair.segment.fixups):
        return REASON_PAD_FIXUP
    insns = list(decode(bytes(pair.segment.data[lo:hi]), lo))
    if sum(insn.size for insn in insns) != hi - lo:
        return REASON_PAD_NOT_FILLER
    other = next((insn for insn in insns if not insn.is_alignment_filler), None)
    if other is not None:
        return f"{REASON_PAD_NOT_FILLER} ({other.mnemonic} at our offset {other.va:#x})"
    return None


def _table_surplus(pair: _Pair) -> str | None:
    """A leading table's span longer than its row (Q2-B): None when the surplus is our
    alignment filler before our 16-aligned head (conditions (a) to (e), the module
    docstring's order), else the first failing condition's reason."""
    if pair.size - (pair.row.end - pair.row.start) > _MAX_FILLER:
        return REASON_PAD_LONG
    return _alignment_reason(pair.row) or _surplus_reason(pair)


def _surplus_code_reason(pair: _Pair, length: int) -> str | None:
    """Rule 1b (d), our code ends at the row end: our row bytes decode exactly to the row's
    length (an instruction start at one of our fixup fields ends the decode as inline data),
    the last instruction is terminal, and no direct branch of ours lands past the row (a branch
    whose rel32 field is one of our fixups targets another symbol, not a VA of ours)."""
    sites = frozenset(pair.va(fx.offset) for fx in _our_fixups(pair))
    code = bytes(pair.segment.data[pair.off : pair.off + length])
    insns = list(decode(code, pair.row.start, data_sites=sites))
    if sum(insn.size for insn in insns) != length or not insns[-1].is_terminal:
        return REASON_SURPLUS_OPEN
    for insn in insns:
        if insn.branch_target is None or insn.rel32_field in sites:
            continue
        if insn.branch_target >= pair.row.end:
            return REASON_SURPLUS_BRANCH
    return None


def _surplus_filler_reason(pair: _Pair, length: int) -> str | None:
    """Rule 1b (d) and (b): our bytes past the row decode exactly to alignment filler, and
    equal the original's bytes at the same addresses. Mnemonic and VA only, never bytes."""
    surplus = bytes(pair.segment.data[pair.off + length : pair.off + pair.size])
    insns = list(decode(surplus, pair.row.end))
    if sum(insn.size for insn in insns) != len(surplus):
        return REASON_SURPLUS_NOT_FILLER
    other = next((insn for insn in insns if not insn.is_alignment_filler), None)
    if other is not None:
        return f"{REASON_SURPLUS_NOT_FILLER} ({other.mnemonic} at {_va(other.va)})"
    if surplus != pair.flat[pair.row.end : pair.row.end + len(surplus)]:
        return REASON_SURPLUS_DIFFERS
    return None


def _row_surplus(pair: _Pair, fixups: Sequence[Fixup], next_start: int | None) -> str | None:
    """Rule 1b (owner ruling 2026-12-08): ours longer than its row only by our own alignment
    filler, the conditions in the module docstring's order. None when accepted, else the first
    failing condition's reason."""
    length = pair.row.end - pair.row.start
    surplus, end = pair.size - length, pair.row.start + pair.size
    lo, hi = pair.off + length, pair.off + pair.size
    if next_start is None:
        return REASON_LONGER
    if surplus > _MAX_FILLER:
        return REASON_PAD_LONG
    if next_start % _ALIGN:
        return REASON_NEXT_UNALIGNED
    if end > next_start:
        return REASON_SURPLUS_PAST_NEXT
    if any(fx.offset < hi and fx.offset + fx.size > lo for fx in pair.segment.fixups):
        return REASON_SURPLUS_FIXUP
    if any(_le_fields(fixups, pair.row.end, end)):
        return REASON_SURPLUS_LE_FIXUP
    return _surplus_code_reason(pair, length) or _surplus_filler_reason(pair, length)


def _trailing_filler(
    pair: _Pair, *, table: bool, fixups: Sequence[Fixup] = (), next_start: int | None = None
) -> int | str:
    """Rule 1: 0 for equal lengths; the shortfall when it is the original's trailing Watcom
    filler (the five conditions, in the module docstring's order); else the first failing
    condition's reason. With `table` (the span of a leading jump table, 07-48b) condition 4 is
    skipped: a table is data, so it has no terminal instruction; and a negative shortfall is
    accepted when it is our alignment filler before our 16-aligned head (Q2-B). Without
    `table` a negative shortfall is accepted under rule 1b (`_row_surplus`): `fixups` are the
    LE fixups sorted by src_va, `next_start` the start of the row after this one."""
    shortfall = pair.row.end - pair.row.start - pair.size
    if shortfall == 0:
        return 0
    if shortfall < 0:
        reason = _table_surplus(pair) if table else _row_surplus(pair, fixups, next_start)
        return shortfall if reason is None else reason
    reason = (
        _shortfall_reason(shortfall)
        or _alignment_reason(pair.row)
        or _tail_fixup_reason(pair)
        or (None if table else _ours_reason(pair))
        or _tail_reason(pair)
    )
    return shortfall if reason is None else reason


def _length(pair: _Pair, reason: str) -> str:
    """Rule 1's problem: the length prefix (attempt keys and the docs read it), then why the
    difference is not the original's trailing filler."""
    length = pair.row.end - pair.row.start
    at = pair.row.start + min(pair.size, length)
    return f"{_va(at)}: length differs: ours {pair.size} bytes, original {length} bytes; {reason}"


def _masked(pair: _Pair, ours: Sequence[OMFFixup]) -> set[int]:
    """Every VA a field of either side covers."""
    covered = {pair.va(fx.offset) + i for fx in ours for i in range(fx.size)}
    covered.update(fx.src_va + i for fx in pair.theirs.values() for i in range(fx.size))
    return covered


def _bytes(pair: _Pair, masked: set[int]) -> Iterator[str]:
    """Rule 3: every byte in [start, end) outside the fields of both sides is equal."""
    data, flat, start = pair.segment.data, pair.flat, pair.row.start
    differing = [
        start + i
        for i in range(pair.size)
        if start + i not in masked and data[pair.off + i] != flat[start + i]
    ]
    if differing:
        yield (
            f"{_va(differing[0])}: first of {len(differing)} differing bytes outside the "
            "relocated fields"
        )


def _containing(publics: Sequence[OwnPublic], t: int) -> OwnPublic | None:
    """The public with the largest offset <= t, if t lies inside it."""
    index = bisect_right(publics, t, key=lambda public: public.offset) - 1
    if index < 0 or t >= publics[index].offset + publics[index].size:
        return None
    return publics[index]


def _own_segment(pair: _Pair, field: int, fx: OMFFixup) -> tuple[str, int] | str:
    """Rule 4, our own `_TEXT`: (label, want) through the checked public or `own_publics`, or
    the refusal when the target's original row is unknown."""
    t = (pair.stored(fx) + fx.displacement) & _ADDRESS_MASK
    label = f"{fx.target_name}+{t:#x}"
    if pair.off <= t < pair.off + pair.size:
        return label, pair.va(t)
    public = _containing(pair.own_publics, t)
    if public is None:
        return (
            f"{_va(field)}: {fx.target_name}: own _TEXT target {t:#x} outside {pair.row.name} "
            "needs the unit's public-to-row map"
        )
    return f"{label} ({public.name})", (public.start + t - public.offset) & _ADDRESS_MASK


def _local_segment(field: int, fx: OMFFixup) -> str:
    """Rule 4, another segment of our module: the original cannot be compared, so it fails."""
    return f"{_va(field)}: {fx.target_name}: {LOCAL_SEGMENT_PROBLEM}"


def _want(pair: _Pair, field: int, fx: OMFFixup) -> tuple[str, int] | str:
    """(label, the VA our fixup targets), or the problem that stops checking this field."""
    if fx.target_kind == _TARGET_SEGMENT:
        if fx.target_index == pair.segment.index:
            return _own_segment(pair, field, fx)
        return _local_segment(field, fx)
    if fx.target_kind != _TARGET_EXTERN:
        return f"{_va(field)}: {fx.target_name}: fixup target {fx.target_kind} is not supported"
    try:
        base = pair.symbols.address_of(fx.target_name)
    except SymbolError as exc:
        return f"{_va(field)}: {exc}"
    return fx.target_name, (base + pair.stored(fx) + fx.displacement) & _ADDRESS_MASK


def _self_relative(pair: _Pair, field: int, name: str, want: int) -> Iterator[str]:
    """Rule 4, self-relative: the original rel32 lands on the same target, with no LE fixup."""
    if field in pair.theirs:
        yield (
            f"{_va(field)}: {name}: a self-relative fixup where the original has an "
            "LE fixup"
        )
        return
    have = (field + FIELD_SIZE + pair.original(field)) & _ADDRESS_MASK
    if have != want:
        yield (
            f"{_va(field)}: {name} resolves to {_va(want)}, "
            f"the original lands on {_va(have)}"
        )


def _segment_relative(pair: _Pair, field: int, name: str, want: int) -> Iterator[str]:
    """Rule 4, segment-relative: an off32 LE fixup at the field with the same target."""
    le = pair.theirs.get(field)
    if le is None:
        yield f"{_va(field)}: {name}: the original has no LE fixup here"
        return
    if le.kind != SRC_OFF32:
        yield f"{_va(field)}: {name}: the original LE fixup is {le.kind_name}, not off32"
        return
    if le.target_va != want:
        yield (
            f"{_va(field)}: {name} resolves to {_va(want)}, "
            f"the original targets {_va(le.target_va)}"
        )


def _fixup(pair: _Pair, fx: OMFFixup) -> Iterator[str]:
    """Rule 4 for one of our fixups."""
    field = pair.va(fx.offset)
    if not pair.inside(fx):
        yield f"{_va(field)}: {fx.target_name}: the fixup field crosses the function boundary"
        return
    if fx.location != LOC_OFFSET32:
        yield f"{_va(field)}: {fx.target_name}: fixup location {fx.location} is not offset32"
        return
    if fx.frame_method not in FLAT_CODE_FRAMES:
        yield (
            f"{_va(field)}: {fx.target_name}: fixup frame method F{fx.frame_method} is not "
            f"{_FLAT_CODE_FRAME_NAMES}, the frame method wcc386 10.6 emits for flat code"
        )
        return
    target = _want(pair, field, fx)
    if isinstance(target, str):
        yield target
        return
    rule = _segment_relative if fx.segment_relative else _self_relative
    yield from rule(pair, field, *target)


def _reverse_coverage(pair: _Pair, ours: set[int]) -> Iterator[str]:
    """Rule 5: every LE fixup field in the row is one of ours."""
    for va, fx in pair.theirs.items():
        if va not in ours:
            yield (
                f"{_va(va)}: the original has an {fx.kind_name} LE fixup here and ours has "
                "none (a constant where the original has an address)"
            )


def check_function(
    segment: Segment,
    *,
    off: int,
    size: int,
    row: FunctionRow,
    flat: bytes,
    fixups: Sequence[Fixup],
    symbols: SymbolTable,
    own_publics: Sequence[OwnPublic] = (),
    table: bool = False,
    next_start: int | None = None,
) -> RelocResult:
    """Check our public [off, off + size) of `segment` against `row` of the original. `flat` is
    le.load_flat(relocate=False) and `fixups` le.fixups() (any order). `own_publics` maps our
    unit's other publics to their original rows (rule 4); a reference to our own `_TEXT` outside
    the checked public fails without it. `table=True` is for the span of a leading jump table
    only (check.py `_head_reloc`, 07-48b): a table is data with no terminal instruction, so rule
    1 skips condition 4 for it, and accepts a span of ours longer by our own alignment filler
    before our 16-aligned head (Q2-B), checking only the row's length; the table is never
    landed. Every function check keeps the default. `next_start` is the start VA of the
    functions.csv row after `row` (any unit, any kind): with it, ours may run past the row by
    our own alignment filler under rule 1b; None refuses any public longer than its row.
    Raises RelocError for a zero-size public, a
    zero-length row, or a public, own public or row outside its data."""
    _check_inputs(segment, off, size, row, flat)
    _check_own_publics(own_publics, segment)
    ordered = sorted(fixups, key=lambda fx: fx.src_va)
    theirs = {fx.src_va: fx for fx in _le_fields(ordered, row.start, row.end)}
    publics = tuple(sorted(own_publics, key=lambda public: public.offset))
    pair = _Pair(segment, off, size, row, flat, symbols, theirs, publics)
    filler = _trailing_filler(pair, table=table, fixups=ordered, next_start=next_start)
    surplus = 0
    if not isinstance(filler, str) and filler < 0:  # 1b or Q2-B: our filler past the row
        pair, filler, surplus = replace(pair, size=row.end - row.start), 0, -filler
    ours = list(_our_fixups(pair))
    fields = {pair.va(fx.offset) for fx in ours}
    if isinstance(filler, str):  # the rest compares [start, start + size) with the row's bytes
        return _verdict(pair, [_length(pair, filler)], fields)
    problems = [
        *_bytes(pair, _masked(pair, ours)),
        *(problem for fx in ours for problem in _fixup(pair, fx)),
        *_reverse_coverage(pair, fields),
    ]
    return _verdict(pair, problems, fields, filler, surplus)


def bytes_sha1(data: bytes) -> str:
    """The SHA-1 (hex) a RelocResult records for the bytes it judged."""
    return hashlib.sha1(data).hexdigest()


def _verdict(
    pair: _Pair, problems: Sequence[str], fields: set[int], filler: int = 0, surplus: int = 0
) -> RelocResult:
    """The result for `pair`, naming the row start, the length and SHA-1 of our bytes, the
    original trailing filler accepted after them, and our own filler accepted past the row."""
    ours = pair.segment.data[pair.off : pair.off + pair.size]
    return RelocResult(
        not problems, tuple(sorted(problems)), frozenset(fields), frozenset(pair.theirs),
        start=pair.row.start, length=pair.size, sha1=bytes_sha1(bytes(ours)), filler=filler,
        surplus=surplus,
    )  # fmt: skip
