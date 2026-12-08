"""relocs.check_function: the relocation check of our OMF function against its original in the LE,
in flat VA space, without ELF or objdiff (SPL-09). Every byte, name and address is made up
(tests/relocpair.py)."""

from __future__ import annotations

import re

import pytest

from conftest import fixup_record
from relocpair import (
    CALL_FIELD,
    CODE_BASE,
    CONST_INDEX,
    FILLER_BODY,
    FILLER_END,
    FILLER_TAIL,
    GOOD_FILLER_ROW,
    GOOD_ORIGINAL,
    GOOD_OURS,
    GOOD_ROW,
    LOAD_FIELD,
    TEXT_INDEX,
    FillerPair,
    absolute,
    call,
    filler_pair,
    game_row,
    good_filler_original,
    good_original,
    good_segment,
    le_off32,
    original,
    our_segment,
    table,
    to_segment,
)
from reverseapoc.le import SRC_OFF32, SRC_SEL16
from reverseapoc.relocs import OwnPublic, RelocError, RelocResult, check_function

# A dump of hex bytes ("e8 0b 00", "E80B0000") or a bytes repr, in either case: no problem may
# hold one (05-REVIEW 10d).
_BYTE_DUMP = re.compile(
    r"\\x[0-9a-f]{2}|\b(?:[0-9a-f]{2} ){2,}|\b(?:[0-9a-f]{2}){3,}\b", re.IGNORECASE
)
GOOD_EXTERNS = ["func_00010010_", "_D_00020004"]


def check(segment, row, orig, symbols=None, *, off=0, size=None, own_publics=(), fixups=None):
    return check_function(
        segment,
        off=off,
        size=len(GOOD_OURS) if size is None else size,
        row=row,
        flat=orig.flat,
        fixups=orig.fixups if fixups is None else fixups,
        symbols=symbols or table(row),
        own_publics=own_publics,
    )


def problems_of(result: RelocResult) -> tuple[str, ...]:
    """The problems of a failed check, each checked to start with a VA and carry no bytes."""
    assert not result.ok
    assert result.problems
    for problem in result.problems:
        assert _BYTE_DUMP.search(problem) is None, problem
        assert re.match(r"0x[0-9A-F]{8}: ", problem), problem
    return result.problems


def test_good_pair_passes():
    result = check(good_segment(), GOOD_ROW, good_original())
    assert isinstance(result, RelocResult)
    assert result.ok, result.problems
    assert result.problems == ()
    assert result.theirs == frozenset({LOAD_FIELD})
    assert result.ours == result.theirs | {CALL_FIELD}
    assert result.to_json() == {
        "ok": True,
        "problems": [],
        "ours": [CALL_FIELD, LOAD_FIELD],
        "theirs": [LOAD_FIELD],
        "filler": 0,
        "surplus": 0,
    }


# ---- the negative suite (SPL-13) ----------------------------------------------------------------


def test_wrong_call_target():
    wrong = ["func_00010020_", "_D_00020004"]
    segment = our_segment(GOOD_OURS, [call(1, 1), absolute(6, 2)], wrong)
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem.startswith(f"0x{CALL_FIELD:08X}: ")
    assert "func_00010020_" in problem


# mov dword [0x20004], offset 0x20010; ret. Both 4-byte fields are relocated, back to back.
STORE_ORIGINAL = bytes.fromhex("c705" "04000000" "10000000" "c3")  # raw fields = target offsets
STORE_OURS = bytes.fromhex("c705" "00000000" "00000000" "c3")
STORE_ROW = game_row(CODE_BASE, CODE_BASE + len(STORE_ORIGINAL))
FIRST_FIELD, SECOND_FIELD = CODE_BASE + 2, CODE_BASE + 6


def store_original():
    fields = le_off32(FIRST_FIELD, 0x4) + le_off32(SECOND_FIELD, 0x10)
    return original({CODE_BASE: STORE_ORIGINAL}, page1=fields)


def store_segment(second: str):
    return our_segment(STORE_OURS, [absolute(2, 1), absolute(6, 2)], ["_D_00020004", second])


def test_adjacent_fields_are_checked_independently():
    result = check(store_segment("_D_00020010"), STORE_ROW, store_original(), size=11)
    assert result.ok, result.problems
    assert result.ours == result.theirs == {FIRST_FIELD, SECOND_FIELD}


def test_wrong_second_relocation():
    """Spike 005 plant P3: objdiff scores this pair 100.0. The check must fail it."""
    result = check(store_segment("_D_00020020"), STORE_ROW, store_original(), size=11)
    (problem,) = problems_of(result)  # the second field only; the first is fine
    assert problem.startswith(f"0x{SECOND_FIELD:08X}: ")
    assert "_D_00020020" in problem


def test_missing_fixup():
    """Our code holds the LE field's raw target offset as a plain constant, with no fixup."""
    segment = our_segment(GOOD_OURS[:6] + GOOD_ORIGINAL[6:], [call(1, 1)], ["func_00010010_"])
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem.startswith(f"0x{LOAD_FIELD:08X}: ")
    assert "ours has none" in problem


@pytest.mark.parametrize("local", ["CONST", "CONST2", "_DATA", "_BSS"])
def test_local_segment_reference(local):
    fixups = [call(1, 1), to_segment(6, CONST_INDEX)]
    segment = our_segment(GOOD_OURS, fixups, ["func_00010010_"], local=local)
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem.startswith(f"0x{LOAD_FIELD:08X}: {local}: ")
    assert "local segment reference, move data to an extern D_ symbol" in problem


def test_length_mismatch():
    longer = GOOD_OURS + bytes.fromhex("90")
    segment = our_segment(longer, [call(1, 1), absolute(6, 2)], GOOD_EXTERNS)
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original(), size=len(longer)))
    assert problem.startswith(f"0x{GOOD_ROW.end:08X}: ")
    assert "length" in problem


def test_differing_byte():
    changed = GOOD_OURS[:-1] + bytes.fromhex("90")  # nop where the original returns
    segment = our_segment(changed, [call(1, 1), absolute(6, 2)], GOOD_EXTERNS)
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem.startswith(f"0x{GOOD_ROW.end - 1:08X}: ")


def test_unknown_symbol():
    segment = our_segment(GOOD_OURS, [call(1, 1), absolute(6, 2)], ["helper_", "_D_00020004"])
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem == f"0x{CALL_FIELD:08X}: unknown symbol helper_"


def test_self_relative_fixup_over_an_le_fixup_fails():
    segment = our_segment(GOOD_OURS, [call(1, 1), call(6, 2)], GOOD_EXTERNS)
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem.startswith(f"0x{LOAD_FIELD:08X}: _D_00020004: ")


def test_le_fixup_must_be_off32():
    sel16 = fixup_record(SRC_SEL16, LOAD_FIELD - CODE_BASE, 2)
    orig = original({CODE_BASE: GOOD_ORIGINAL}, page1=sel16)
    (problem,) = problems_of(check(good_segment(), GOOD_ROW, orig))
    assert problem.startswith(f"0x{LOAD_FIELD:08X}: _D_00020004: ")
    assert "sel16" in problem


def test_our_field_crossing_the_public_end_fails():
    fixups = [call(1, 1), absolute(6, 2), absolute(9, 2)]
    segment = our_segment(GOOD_OURS + bytes(4), fixups, GOOD_EXTERNS)
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem.startswith(f"0x{CODE_BASE + 9:08X}: ")
    assert "crosses" in problem


# ---- references to our own _TEXT ---------------------------------------------------------------

FILLER = bytes.fromhex("90909090")  # the public before ours in the same segment


def test_own_segment_absolute_reference_resolves():
    """mov eax, offset <our own entry>: a segment-relative fixup to our own _TEXT. The public
    sits at segment offset 4, so the segment's VA is start - 4."""
    ours = bytes.fromhex("b8" "04000000" "c3")  # stored = the label's segment offset
    orig_code = bytes.fromhex("b8" "00000000" "c3")  # raw field = target offset of obj1:0
    row = game_row(CODE_BASE, CODE_BASE + len(ours))
    orig = original({CODE_BASE: orig_code}, page1=le_off32(CODE_BASE + 1, 0x0, obj=1))
    publics = [("other_", 0), ("func_00010000_", len(FILLER))]
    segment = our_segment(FILLER + ours, [to_segment(5, TEXT_INDEX)], publics=publics)
    result = check(segment, row, orig, off=len(FILLER), size=len(ours))
    assert result.ok, result.problems


def test_own_segment_jump_inside_the_function_needs_no_map():
    """A self-relative reference to a label inside the checked public is its own row."""
    ours = bytes.fromhex("e8" "05000000" "c3")  # stored = the ret's segment offset
    orig_code = bytes.fromhex("e8" "00000000" "c3")  # rel32 0: lands on the ret at start + 5
    row = game_row(CODE_BASE, CODE_BASE + len(ours))
    segment = our_segment(ours, [to_segment(1, TEXT_INDEX, relative=True)])
    result = check(segment, row, original({CODE_BASE: orig_code}), size=len(ours))
    assert result.ok, result.problems


# call static_: the second public of our unit, at segment offset 6 (2 bytes). In the original its
# row is far from ours, so a layout assumption (start - off + 6) would resolve it wrongly.
STATIC_OFFSET, STATIC_SIZE = 6, 2
STATIC_VA = CODE_BASE + 0x100
CALLER_OURS = bytes.fromhex("e8" "06000000" "c3")  # stored = static_'s segment offset
CALLER_ROW = game_row(CODE_BASE, CODE_BASE + len(CALLER_OURS))


def caller_original():
    rel = STATIC_VA - (CODE_BASE + 5)
    return original({CODE_BASE: bytes.fromhex("e8") + rel.to_bytes(4, "little") + b"\xc3"})


def caller_segment(stored: int = STATIC_OFFSET):
    code = bytes.fromhex("e8") + stored.to_bytes(4, "little") + bytes.fromhex("c3" "40c3")
    publics = [("func_00010000_", 0), ("static_", STATIC_OFFSET)]
    return our_segment(code, [to_segment(1, TEXT_INDEX, relative=True)], publics=publics)


def caller_check(own_publics=(), stored=STATIC_OFFSET):
    return check(caller_segment(stored), CALLER_ROW, caller_original(), size=len(CALLER_OURS),
                 own_publics=own_publics)  # fmt: skip


def test_own_segment_call_to_a_second_public_resolves_through_the_map():
    mapped = [OwnPublic("static_", STATIC_OFFSET, STATIC_SIZE, STATIC_VA)]
    result = caller_check(mapped)
    assert result.ok, result.problems


def test_own_segment_target_inside_a_mapped_public_keeps_its_offset():
    """A target 1 byte into static_ maps to its row start + 1; the original lands on + 0."""
    mapped = [OwnPublic("static_", STATIC_OFFSET, STATIC_SIZE, STATIC_VA)]
    (problem,) = problems_of(caller_check(mapped, stored=STATIC_OFFSET + 1))
    assert f"0x{STATIC_VA + 1:08X}" in problem
    assert f"0x{STATIC_VA:08X}" in problem


def test_own_segment_call_with_a_wrong_map_fails():
    wrong = STATIC_VA + 0x100
    mapped = [OwnPublic("static_", STATIC_OFFSET, STATIC_SIZE, wrong)]
    (problem,) = problems_of(caller_check(mapped))
    assert problem.startswith(f"0x{CODE_BASE + 1:08X}: ")
    assert "static_" in problem
    assert f"0x{wrong:08X}" in problem
    assert f"0x{STATIC_VA:08X}" in problem


@pytest.mark.parametrize(
    "own_publics",
    [(), [OwnPublic("func_00010000_", 0, len(CALLER_OURS), CODE_BASE)]],
    ids=["no map", "no entry for the target"],
)
def test_own_segment_call_without_a_map_entry_is_refused(own_publics):
    """Never resolved by assuming our whole _TEXT sits in the original as in our object."""
    (problem,) = problems_of(caller_check(own_publics))
    assert problem.startswith(f"0x{CODE_BASE + 1:08X}: _TEXT")
    assert "needs the unit's public-to-row map" in problem


def test_own_segment_layout_coincidence_is_not_trusted():
    """Review I1: the original call lands on start + 6, where our object happens to place
    static_, but in the original that is another function. Without the map this must not pass,
    and with the true map (static_ at STATIC_VA) it must fail."""
    lands_next = original({CODE_BASE: bytes.fromhex("e8" "01000000" "c3")})  # rel32 to start + 6
    unmapped = check(caller_segment(), CALLER_ROW, lands_next, size=len(CALLER_OURS))
    (problem,) = problems_of(unmapped)
    assert "needs the unit's public-to-row map" in problem
    mapped = [OwnPublic("static_", STATIC_OFFSET, STATIC_SIZE, STATIC_VA)]
    true_map = check(caller_segment(), CALLER_ROW, lands_next, size=len(CALLER_OURS),
                     own_publics=mapped)  # fmt: skip
    (problem,) = problems_of(true_map)
    assert f"0x{STATIC_VA:08X}" in problem
    assert f"0x{CODE_BASE + 6:08X}" in problem


def test_own_public_of_zero_size_is_refused():
    with pytest.raises(RelocError, match="static_"):
        caller_check([OwnPublic("static_", STATIC_OFFSET, 0, STATIC_VA)])


def test_own_public_outside_our_segment_is_refused():
    with pytest.raises(RelocError, match="other_"):
        caller_check([OwnPublic("other_", 0x40, 4, CODE_BASE + 0x200)])


# ---- 05-REVIEW 12a-12c: own publics are one unambiguous map --------------------------------------


@pytest.mark.parametrize(
    "own_publics",
    [
        [OwnPublic("static_", STATIC_OFFSET, STATIC_SIZE, STATIC_VA),
         OwnPublic("alias_", STATIC_OFFSET, STATIC_SIZE, STATIC_VA + 0x10)],
        [OwnPublic("alias_", STATIC_OFFSET + 1, 1, STATIC_VA + 0x10),
         OwnPublic("static_", STATIC_OFFSET, STATIC_SIZE, STATIC_VA)],
    ],
    ids=["same offset", "overlapping spans"],
)
def test_duplicate_own_publics_are_refused(own_publics):
    """12a: two entries covering one offset would make resolution order-dependent (the last
    entry won), so the map is refused, naming both, before any fixup is resolved."""
    with pytest.raises(RelocError) as refused:
        caller_check(own_publics)
    assert "static_" in str(refused.value) and "alias_" in str(refused.value)


def test_adjacent_own_publics_are_accepted():
    mapped = [OwnPublic("func_00010000_", 0, len(CALLER_OURS), CODE_BASE),
              OwnPublic("static_", STATIC_OFFSET, STATIC_SIZE, STATIC_VA)]  # fmt: skip
    result = caller_check(mapped)
    assert result.ok, result.problems


def test_target_at_own_public_end_is_refused():
    """12b: an own public is [offset, offset + size); its end belongs to no entry, so the field
    is refused rather than resolved through the public before it."""
    mapped = [OwnPublic("static_", STATIC_OFFSET, 1, STATIC_VA)]
    (problem,) = problems_of(caller_check(mapped, stored=STATIC_OFFSET + 1))
    assert problem.startswith(f"0x{CODE_BASE + 1:08X}: _TEXT")
    assert "needs the unit's public-to-row map" in problem


def test_wrong_target_inside_function_fails():
    """12c: a self-relative target inside the checked function 1 byte off the original's."""
    ours = bytes.fromhex("e8" "05000000" "c3")  # stored = the ret's segment offset (5)
    orig_code = bytes.fromhex("e8" "01000000" "c3")  # rel32 1: lands on start + 6
    row = game_row(CODE_BASE, CODE_BASE + len(ours))
    segment = our_segment(ours, [to_segment(1, TEXT_INDEX, relative=True)])
    (problem,) = problems_of(check(segment, row, original({CODE_BASE: orig_code}),
                                   size=len(ours)))  # fmt: skip
    assert problem == (f"0x{CODE_BASE + 1:08X}: _TEXT+0x5 resolves to 0x{CODE_BASE + 5:08X}, "
                       f"the original lands on 0x{CODE_BASE + 6:08X}")  # fmt: skip


# ---- 05-REVIEW 10a: the fixup frame ------------------------------------------------------------


@pytest.mark.parametrize(
    "frame",
    [(0, TEXT_INDEX), (2, 1), (3, None), (4, None), (5, None)],
    ids=["F0 segment", "F2 extern", "F3 frame number", "F4 location", "F5 target"],
)
def test_unexpected_frame_is_refused(frame):
    """wcc386 10.6 frames every flat-code fixup with F1 FLAT (the real objects of 06-03); any
    other frame method is refused at the field's VA, even when target and bytes agree."""
    segment = our_segment(GOOD_OURS, [call(1, 1, frame=frame), absolute(6, 2)], GOOD_EXTERNS)
    (problem,) = problems_of(check(segment, GOOD_ROW, good_original()))
    assert problem.startswith(f"0x{CALL_FIELD:08X}: func_00010010_: ")
    assert f"F{frame[0]}" in problem and "frame" in problem


def test_unsorted_le_fixups_give_the_same_result():
    orig = store_original()
    segment = store_segment("_D_00020010")
    forward = check(segment, STORE_ROW, orig, size=11)
    backward = check(segment, STORE_ROW, orig, size=11, fixups=list(reversed(orig.fixups)))
    assert backward == forward
    assert backward.ok, backward.problems


# ---- edges ---------------------------------------------------------------------------------------


def test_straddler_passes():
    """P3: an off32 LE field crossing the page boundary inside the function is one field."""
    start = 0x10FFD  # mov eax,[0x20040] with its field at 0x10FFE..0x11001; ret
    ours = bytes.fromhex("a1" "00000000" "c3")
    first, second = bytes.fromhex("a1" "4000"), bytes.fromhex("0000" "c3")
    page1 = fixup_record(SRC_OFF32, 0xFFE, 2, 0x40, off32=True)
    page2 = fixup_record(SRC_OFF32, -2, 2, 0x40, off32=True)  # the same field, listed on page 2 too
    orig = original({start: first, start + len(first): second}, page1=page1, page2=page2)
    row = game_row(start, start + len(ours))
    segment = our_segment(ours, [absolute(1, 1)], ["_D_00020040"])
    result = check(segment, row, orig, size=len(ours))
    assert result.ok, result.problems
    assert result.theirs == {start + 1}


def test_no_relocations():
    code = bytes.fromhex("31c0" "c3")  # xor eax,eax; ret
    row = game_row(CODE_BASE, CODE_BASE + len(code))
    result = check(our_segment(code), row, original({CODE_BASE: code}), size=len(code))
    assert result.ok, result.problems
    assert result.ours == result.theirs == frozenset()


def test_zero_size_public_is_refused():
    with pytest.raises(RelocError, match="size"):
        check(good_segment(), GOOD_ROW, good_original(), size=0)


def test_zero_length_row_is_refused():
    with pytest.raises(RelocError, match="row"):
        check(good_segment(), game_row(CODE_BASE, CODE_BASE), good_original())


def test_public_past_the_segment_end_is_refused():
    with pytest.raises(RelocError, match="segment"):
        check(good_segment(), GOOD_ROW, good_original(), off=1)


def test_problems_sorted():
    wrong = ["func_00010020_", "_D_00020020"]
    forward = our_segment(GOOD_OURS, [call(1, 1), absolute(6, 2)], wrong)
    backward = our_segment(GOOD_OURS, [absolute(6, 2), call(1, 1)], wrong)
    a = problems_of(check(forward, GOOD_ROW, good_original()))
    b = problems_of(check(backward, GOOD_ROW, good_original()))
    assert a == b
    assert [p[:10] for p in a] == [f"0x{CALL_FIELD:08X}", f"0x{LOAD_FIELD:08X}"]


# ---- original trailing Watcom filler (07-48, owner ruling: option A) ----------------------------
#
# HEAD refused every length difference with the bare `length differs` prefix, so each negative
# asserts the reason of the condition that must refuse it: that proves the order too.

_LENGTH = re.compile(r"length differs: ours \d+ bytes, original \d+ bytes; ")


def check_filler(pair, *, size=None):
    return check(pair.segment, pair.row, pair.orig, size=len(pair.ours) if size is None else size)


def refusal(pair, *, size=None) -> str:
    """The one problem of a refused filler pair: the length prefix, then a reason."""
    (problem,) = problems_of(check_filler(pair, size=size))
    assert _LENGTH.search(problem), problem
    return problem


def test_filler_accepts_a_mixed_nine_byte_tail():
    pair = filler_pair()
    result = check_filler(pair)
    assert result.ok, result.problems
    assert result.filler == len(FILLER_TAIL) == 9
    assert result.length == len(pair.ours)
    assert result.to_json()["filler"] == 9


def test_filler_with_fixups_checks_fields_over_ours():
    result = check(good_segment(), GOOD_FILLER_ROW, good_filler_original())
    assert result.ok, result.problems
    assert result.filler == 5
    assert result.theirs == frozenset({LOAD_FIELD})
    assert result.ours == result.theirs | {CALL_FIELD}


def test_filler_refuses_ours_longer_than_the_row():
    body = FILLER_BODY + FILLER_TAIL
    pair = filler_pair(b"", ours=body + bytes.fromhex("90"), body=body)  # one nop too many
    problem = refusal(pair)
    assert "; ours is longer than the row" in problem


@pytest.mark.parametrize(
    "tail",
    [
        "cc" "8d7600" "89ff" "8d4900",  # int3, then filler
        "8b00" "8d7600" "8d4900" "90",  # mov eax, dword ptr [eax]: a load
        "8d7601" "89ff" "8d4900" "90",  # lea esi, [esi + 1]
        "8d3406" "89ff" "8d4900" "90",  # lea esi, [esi + eax]
    ],
)
def test_filler_refuses_a_tail_that_is_not_filler(tail):
    tail = bytes.fromhex(tail)
    assert len(tail) == len(FILLER_TAIL)
    assert "is not alignment filler" in refusal(filler_pair(tail))


def test_filler_refuses_a_tail_that_does_not_decode_to_the_end():
    tail = bytes.fromhex("8d7600" "89ff" "8d4900" "8d")  # the last lea is cut off by the row end
    assert "does not decode to the row end" in refusal(filler_pair(tail))


def test_filler_refuses_an_unaligned_row_end():
    assert "16-byte boundary" in refusal(filler_pair(shift=1))


def test_filler_refuses_a_shortfall_of_16():
    tail = bytes.fromhex("90" * 16)  # sixteen nops, the row end still aligned
    assert "more than 15 bytes" in refusal(filler_pair(tail))


def test_filler_refuses_an_le_fixup_in_the_tail():
    pair = filler_pair(tail_fixup_at=2)
    assert "LE fixup field lies in the original's tail" in refusal(pair)


def test_filler_still_compares_the_bytes_before_the_tail():
    changed = bytes.fromhex("b802000000" "40" "c3")  # mov eax, 2 where the original has 1
    problems = problems_of(check_filler(filler_pair(ours=changed)))
    assert any("differing bytes" in problem for problem in problems), problems
    assert not any("length differs" in problem for problem in problems), problems


def test_filler_refuses_ours_without_a_terminal_last_instruction():
    body = bytes.fromhex("b801000000" "40" "40")  # mov eax, 1; inc eax; inc eax
    assert "terminal instruction" in refusal(filler_pair(body=body))


def test_filler_refuses_ours_ending_in_inline_data():
    """Condition 4 decodes ours as x86.decode does everywhere: an instruction start at one of our
    fixup fields is inline data (a jump table), so it ends our code there, even when the data's
    bytes would happen to decode on to a `ret`."""
    body = bytes.fromhex("c3" "909090c3")  # ret, then a 4-byte table entry (a fixup field)
    tail = bytes.fromhex("8d7600" "89ff" "8d4900" "90" "8d7600")  # 12 bytes: end aligned
    plain = filler_pair(tail, body=body)
    segment = our_segment(body, [absolute(1, 1)], ["_D_00020004"])
    pair = FillerPair(segment, body, plain.row, plain.orig)
    assert "terminal instruction" in refusal(pair)


# ---- 07-48b: a leading jump table is data, so only its span skips condition 4 ------------------

DATA_ONLY = b"DATA"  # made-up non-code bytes: inc esp; inc ecx; push esp; inc ecx, no terminal


def test_check_function_without_table_keeps_condition_4():
    """A data-only "public" short of its 16-aligned row by filler: a function check (the
    default) refuses it for its missing terminal instruction; only `table=True`, the span of a
    leading jump table (check.py `_head_reloc`), accepts the gap as filler."""
    pair = filler_pair(body=DATA_ONLY)
    assert "terminal instruction" in refusal(pair)
    result = check_function(
        pair.segment, off=0, size=len(pair.ours), row=pair.row, flat=pair.orig.flat,
        fixups=pair.orig.fixups, symbols=table(pair.row), table=True,
    )  # fmt: skip
    assert result.ok, result.problems
    assert result.filler == len(FILLER_TAIL)


# ---- rule 1b (owner ruling 2026-12-08): ours longer than the row by our own alignment filler ----
#
# Under -ot/-oneatx wcc386 pads before the next function, so our public runs past a row that
# stops at its `ret` (spike 014 E1). The original row is FILLER_BODY; the original's bytes after
# it, up to the next row at the 16-aligned FILLER_END, are `gap`; ours is FILLER_BODY + `tail`.
# Each negative asserts its own reason, after the length prefix.

SURPLUS_PREFIX = re.compile(r"length differs: ours \d+ bytes, original \d+ bytes; ")


def surplus_pair(
    tail: bytes = FILLER_TAIL,
    *,
    gap: bytes = FILLER_TAIL,
    body: bytes = FILLER_BODY,
    after: bytes = b"",
    gap_fixup_at: int | None = None,
    fixups=(),
    externs=(),
) -> FillerPair:
    """The original holds `body` (the row), `gap` up to FILLER_END, then `after` (the next
    row's first bytes); ours is `body` + `tail`."""
    start = FILLER_END - len(body) - len(gap)
    page1 = b"" if gap_fixup_at is None else le_off32(start + len(body) + gap_fixup_at, 0x4)
    orig = original({start: body + gap + after}, page1=page1)
    ours = body + tail
    segment = our_segment(ours, list(fixups), list(externs))
    return FillerPair(segment, ours, game_row(start, start + len(body)), orig)


def check_surplus(pair, *, next_start=FILLER_END):
    return check_function(
        pair.segment, off=0, size=len(pair.ours), row=pair.row, flat=pair.orig.flat,
        fixups=pair.orig.fixups, symbols=table(pair.row), next_start=next_start,
    )  # fmt: skip


def surplus_refusal(pair, *, next_start=FILLER_END) -> str:
    (problem,) = problems_of(check_surplus(pair, next_start=next_start))
    assert SURPLUS_PREFIX.search(problem), problem
    return problem


def test_surplus_accepts_our_filler_equal_to_the_original_up_to_the_next_row():
    """The tracer (tacp func_000B9F40's shape: 11 bytes of row, 5 of our filler): the verdict
    judges the row's bytes only and records the surplus; nothing is kept from the original."""
    pair = surplus_pair()
    result = check_surplus(pair)
    assert result.ok, result.problems
    assert result.surplus == len(FILLER_TAIL) == 9
    assert result.length == len(FILLER_BODY)
    assert result.filler == 0
    assert result.to_json()["surplus"] == 9


def test_surplus_may_end_before_the_next_row():
    """Ours stops 4 bytes short of the next row: those original bytes are not ours to judge."""
    pair = surplus_pair(FILLER_TAIL[:5], gap=FILLER_TAIL[:5] + bytes.fromhex("8d7600" "90"))
    result = check_surplus(pair)
    assert result.ok, result.problems
    assert result.surplus == 5


def test_surplus_refuses_a_byte_that_differs_from_the_original():
    tail = bytes.fromhex("8d7600" "89f6" "8d4900" "90")  # mov esi, esi where the original has edi
    assert len(tail) == len(FILLER_TAIL)
    problem = surplus_refusal(surplus_pair(tail))
    assert "our filler past the row differs from the original's bytes there" in problem


def test_surplus_refuses_filler_past_the_next_row():
    """Ours is 12 bytes past the row, the next row starts 9 bytes after it; the original's
    bytes there are the same filler, so only the next row's start refuses it."""
    more = bytes.fromhex("8d7600")
    pair = surplus_pair(FILLER_TAIL + more, after=more)
    assert "our filler past the row runs past the next row" in surplus_refusal(pair)


def test_surplus_refuses_an_unaligned_next_row():
    pair = surplus_pair(FILLER_TAIL[:5], gap=FILLER_TAIL[:5] + bytes.fromhex("8d7600" "90"))
    problem = surplus_refusal(pair, next_start=FILLER_END - 1)
    assert "the next row does not start on a 16-byte boundary" in problem


def test_surplus_refuses_without_a_next_row():
    assert "ours is longer than the row" in surplus_refusal(surplus_pair(), next_start=None)


def test_surplus_refuses_more_than_15_bytes():
    tail = bytes.fromhex("8d7600" * 4 + "89ff" "89ff")  # 16 bytes
    pair = surplus_pair(tail, gap=tail)
    assert "more than 15 bytes longer" in surplus_refusal(pair, next_start=FILLER_END)


@pytest.mark.parametrize(
    ("body", "tail", "reason"),
    [
        (FILLER_BODY, bytes.fromhex("40" "8d7600" "89ff" "8d4900"),  # inc eax: code
         "our bytes past the row are not alignment filler"),
        (FILLER_BODY, bytes.fromhex("cc" "8d7600" "89ff" "8d4900"),  # int3
         "our bytes past the row are not alignment filler"),
        (bytes.fromhex("b801000000" "40" "40"), FILLER_TAIL,  # no terminal: falls into it
         "ours does not decode to a terminal instruction at the row end"),
        (bytes.fromhex("85c0" "7401" "c3"), FILLER_TAIL,  # je to the row end, into the surplus
         "a branch of ours lands past the row"),
    ],
    ids=["inc", "int3", "falls-through", "branch-into"],
)  # fmt: skip
def test_surplus_refuses_code_of_ours(body, tail, reason):
    """The surplus is identical to the original in every case, so only its being code refuses
    it."""
    pair = surplus_pair(tail, gap=tail, body=body)
    assert reason in surplus_refusal(pair)


def test_surplus_refuses_a_fixup_of_ours_past_the_row():
    """lea esi, [esi + 0] in disp32 form is filler-shaped, but our fixup makes it an address."""
    tail = bytes.fromhex("8db600000000" "8d7600")  # lea esi, [esi + 0] (disp32), lea (disp8)
    pair = surplus_pair(tail, gap=tail, fixups=[absolute(len(FILLER_BODY) + 2, 1)],
                        externs=["_D_00020004"])  # fmt: skip
    assert "a fixup of ours lies past the row" in surplus_refusal(pair)


def test_surplus_refuses_an_le_fixup_in_the_original_there():
    pair = surplus_pair(gap_fixup_at=2)
    assert "an LE fixup field lies in the original's bytes past the row" in surplus_refusal(pair)


def test_surplus_still_compares_the_row():
    changed = bytes.fromhex("b802000000" "40" "c3")  # mov eax, 2 where the original has 1
    pair = surplus_pair()
    ours = changed + FILLER_TAIL
    bad = FillerPair(our_segment(ours), ours, pair.row, pair.orig)
    problems = problems_of(check_surplus(bad))
    assert any("differing bytes" in p for p in problems), problems
    assert not any("length differs" in p for p in problems), problems
