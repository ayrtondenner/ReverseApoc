"""classify.py, the failure classes and the route table.

Every pair is a clean-room encoding written here, never game bytes. A body has a real row's shape,
a saved register, a frame, the code under test, then the frame and the register back, because the
stack mask reads the prologue and the epilogue too.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from relocpair import CALLEES, CODE_BASE, call, game_row, original, our_object, table
from reverseapoc import batch, classify

VA = 0x1000
NO_RELOCS: set[int] = set()

LOAD_SLOT_4 = "8b442404"  # mov eax, [esp + 4]
LOAD_SLOT_8 = "8b442408"  # mov eax, [esp + 8]


def body(code: str, frame: int = 0x10) -> bytes:
    """push ebx; sub esp, frame; `code`; add esp, frame; pop ebx; ret."""
    return bytes.fromhex(f"53 83ec{frame:02x} {code} 83c4{frame:02x} 5b c3")


def record(**fields) -> dict:
    """A compiled, not-exact record, as far as the classifier reads one."""
    return {"compiled": True, "exact": False, "exact_trim": False, "score": 50.0,
            "key": "mov R, R | mov R, R", **fields}  # fmt: skip


def classed(ours: bytes, theirs: bytes, **options) -> str:
    return classify.classify_pair(ours, theirs, VA, NO_RELOCS, **options)


def test_stack_offsets_alone_are_class_slot():
    assert classed(body(LOAD_SLOT_4), body(LOAD_SLOT_8)) == "slot"


def test_slot_routes_to_the_search():
    assert classify.route(record(score=95.0), "slot") == "search"


def test_exact_routes_to_the_converter():
    labelled = classify.with_class(record(exact=True, score=100.0), None, VA, None)
    assert labelled["route"] == "converter"
    assert "class" not in labelled


# ---- the other classes ----

FILLER = bytes.fromhex("8bc0")  # mov eax, eax
LOAD_SLOT_0 = "8b0424"  # mov eax, [esp]
COPY_ESP = "89e0"  # mov eax, esp, the address of slot 0
LEA_SLOT_4 = "8d442404"  # lea eax, [esp + 4]
MOVE_EBX_TO_EAX = "89d8"
MOVE_EBX_TO_EDX = "89da"
INC_EAX = "40"
DEC_EAX = "48"
JE = "7402"  # je past the two bytes after it
JNE = "7502"
RELOCATED = {"ours": "b801000000", "theirs": "b802000000"}  # mov eax, imm32
RELOCATED_FIELD = set(range(VA + 5, VA + 9))  # the imm32, behind push ebx and sub esp, 0x10


def ebp_body(code: str, frame: int = 0x10) -> bytes:
    """push ebp; mov ebp, esp; sub esp, frame; `code`; mov esp, ebp; pop ebp; ret."""
    return bytes.fromhex(f"55 89e5 83ec{frame:02x} {code} 89ec 5d c3")


def test_exact_trim_is_class_tail():
    ours = body(MOVE_EBX_TO_EAX)
    theirs = body(MOVE_EBX_TO_EDX)
    assert classed(ours, theirs, exact_trim=True) == "tail"


@pytest.mark.parametrize("swap", [False, True])
def test_a_prefix_is_class_tail(swap):
    pair = (body(LOAD_SLOT_4), body(LOAD_SLOT_4) + FILLER)
    assert classed(*(reversed(pair) if swap else pair)) == "tail"


def test_equal_tokens_are_not_class_tail():
    """R10d: the prefix is strict. A relocation-only failure has equal token lists, and no stack
    offset differs either, so it is not class slot and no tool's class fits it."""
    ours, theirs = body(RELOCATED["ours"]), body(RELOCATED["theirs"])
    assert classify.classify_pair(ours, theirs, VA, RELOCATED_FIELD) == "mixed"


def test_equal_tokens_of_different_lengths_are_class_size():
    short_jump, near_jump = "eb00", "e900000000"  # jmp to the next instruction, two encodings
    assert classed(body(short_jump), body(near_jump)) == "size"


def test_equal_but_for_the_frame_is_class_size():
    assert classed(body(LOAD_SLOT_4, 0x10), body(LOAD_SLOT_4, 0x14)) == "size"


def test_a_second_sub_esp_is_part_of_the_frame():
    ours = body(f"83ec04 {LOAD_SLOT_4} 83c404")
    theirs = body(f"83ec08 {LOAD_SLOT_4} 83c408")
    assert classed(ours, theirs) == "size"


def test_a_different_frame_is_class_size_whatever_else_differs():
    assert classed(body(MOVE_EBX_TO_EAX, 0x10), body(MOVE_EBX_TO_EDX, 0x14)) == "size"
    assert classed(body(INC_EAX, 0x10), body(DEC_EAX, 0x14)) == "size"


def test_different_length_is_class_size():
    assert classed(body(INC_EAX), body(DEC_EAX + DEC_EAX)) == "size"


@pytest.mark.parametrize(
    ("ours", "theirs"),
    [
        (body(LOAD_SLOT_0), body(LOAD_SLOT_4)),  # a bare [esp], one byte shorter
        (body(COPY_ESP), body(LEA_SLOT_4)),  # the two spellings of a slot's address
        (ebp_body("8b45fc"), ebp_body("8b45f8")),  # [ebp - 4] and [ebp - 8] under an ebp frame
    ],
)
def test_every_spelling_of_a_stack_slot_is_class_slot(ours, theirs):
    assert classed(ours, theirs) == "slot"


def test_an_ebp_frame_of_another_size_is_class_size():
    assert classed(ebp_body("8b45fc", 0x10), ebp_body("8b45fc", 0x14)) == "size"


def test_register_names_alone_are_class_register():
    assert classed(body(MOVE_EBX_TO_EAX), body(MOVE_EBX_TO_EDX)) == "register"


def test_stack_and_register_together_are_class_register():
    ours = body(f"{LOAD_SLOT_4} {MOVE_EBX_TO_EAX}")
    theirs = body(f"{LOAD_SLOT_8} {MOVE_EBX_TO_EDX}")
    assert classed(ours, theirs) == "register"


def test_esp_is_no_register_choice():
    """`[esp + N]` must not read as a relocated `[ebx + N]`: no allocator picks esp."""
    theirs = body("8b8345230100")  # mov eax, [ebx + 0x12345], its displacement relocated
    field = set(range(VA + 6, VA + 10))
    assert classify.classify_pair(body(LOAD_SLOT_4), theirs, VA, field) == "size"


def test_a_jcc_difference_is_class_branch():
    tail = f"{MOVE_EBX_TO_EAX} {INC_EAX}"
    assert classed(body(f"{JE} {tail}"), body(f"{JNE} {tail}")) == "branch"


def test_a_jump_and_a_register_together_are_class_branch():
    ours = body(f"{JE} {MOVE_EBX_TO_EAX}")
    theirs = body(f"{JNE} {MOVE_EBX_TO_EDX}")
    assert classed(ours, theirs) == "branch"


def test_nothing_fits_is_class_mixed():
    assert classed(body(INC_EAX), body(DEC_EAX)) == "mixed"


def test_no_function_in_the_object_is_class_mixed(monkeypatch):
    monkeypatch.setattr(batch, "function_body", lambda *a: "not defined")
    compiled = SimpleNamespace(job=SimpleNamespace(obj=None))
    labelled = classify.with_class(record(key="not defined", score=0.0), None, VA, compiled)
    assert (labelled["class"], labelled["route"]) == ("mixed", "agent")


# ---- the other routes ----


def test_mixed_routes_to_an_agent():
    assert classify.route(record(), "mixed") == "agent"


def test_near_routes_to_the_converter():
    assert classify.route(record(score=classify.NEAR), "size") == "converter"
    assert classify.route(record(score=classify.NEAR - 0.01), "size") == "agent"


def test_a_hole_draft_routes_to_an_agent():
    assert classify.route(record(score=95.0), "slot", hole=True) == "agent"


def test_the_best_cell_is_exact_then_the_higher_raw_score():
    near, low, exact = record(score=92.0), record(score=40.0), record(exact=True, score=99.0)
    assert classify.best_cell([low, near]) is near
    assert classify.best_cell([near, exact]) is exact


# ---- what a mask must not hide from class slot ----

JE_OVER_THE_MOVE = "7402"  # lands on INC_EAX
JE_OVER_BOTH = "7403"  # lands on the load after INC_EAX
JMP_RELOCATED = {"ours": "e900000000", "theirs": "e940000000"}  # rel32, at RELOCATED_FIELD


def test_another_jump_target_is_not_class_slot():
    tail = f"{MOVE_EBX_TO_EAX} {INC_EAX}"
    ours = body(f"{JE_OVER_THE_MOVE} {tail} {LOAD_SLOT_4}")
    theirs = body(f"{JE_OVER_BOTH} {tail} {LOAD_SLOT_8}")
    assert classed(ours, theirs) == "mixed"


def test_a_jump_over_a_shifted_slot_is_class_slot():
    """The bare `[esp]` is one byte shorter, so the jump's bytes differ and its target does not."""
    ours = body(f"7403 {LOAD_SLOT_0} {INC_EAX}")
    theirs = body(f"7404 {LOAD_SLOT_4} {INC_EAX}")
    assert classed(ours, theirs) == "slot"


def test_a_relocated_jump_is_left_to_the_relocation_check():
    """Our rel32 is a placeholder until it links, so its target says nothing."""
    ours = body(f"{JMP_RELOCATED['ours']} {LOAD_SLOT_4}")
    theirs = body(f"{JMP_RELOCATED['theirs']} {LOAD_SLOT_8}")
    assert classify.classify_pair(ours, theirs, VA, RELOCATED_FIELD) == "slot"


@pytest.mark.parametrize(
    ("ours", "theirs"),
    [
        (body(f"{LOAD_SLOT_4} 83c408"), body(f"{LOAD_SLOT_4} 83c40c")),
        (bytes.fromhex("53 83ec10 83c410 5b c3"), bytes.fromhex("53 83ec10 83c414 5b c3")),
    ],
    ids=["after a call", "in the epilogue"],
)
def test_an_add_esp_difference_alone_is_not_class_slot(ours, theirs):
    assert classed(ours, theirs) == "size"


# ---- what decoded is all a class may read ----

UNREADABLE = "ffff"  # capstone stops here


@pytest.mark.parametrize("swap", [False, True])
def test_an_empty_body_is_not_class_tail(swap):
    pair = (b"", body(LOAD_SLOT_4))
    assert classed(*(reversed(pair) if swap else pair)) == "size"


def test_a_decode_that_stops_short_is_not_class_tail():
    """Equal lengths, and `theirs` reads as `ours` cut after the frame."""
    ours = body(f"{INC_EAX} {INC_EAX} {LOAD_SLOT_4}")
    theirs = body(f"{UNREADABLE} {LOAD_SLOT_4}")
    assert classed(ours, theirs) == "mixed"


@pytest.mark.parametrize(
    ("after", "klass"), [(DEC_EAX, "mixed"), (DEC_EAX * 3, "size")], ids=["equal", "longer"]
)
def test_a_decode_that_stops_short_is_not_class_slot(after, klass):
    """Only a stack offset differs before the stop, and other code follows it."""
    ours = body(f"{LOAD_SLOT_4} {UNREADABLE} {INC_EAX}")
    theirs = body(f"{LOAD_SLOT_8} {UNREADABLE} {after}")
    assert classed(ours, theirs) == klass


def test_exact_trim_needs_no_decode():
    """exact_trim is check's own verdict on the bytes, so it stands on an unreadable body."""
    assert classed(body(UNREADABLE), body(INC_EAX), exact_trim=True) == "tail"


# ---- the class of an object, through the real relocation check ----

ROW = CODE_BASE + 0x30  # clear of the CALLEES rows
CALLED, OTHER = CALLEES[1], CALLEES[0]
CALL_AT = 4  # behind push ebx and sub esp, 0x10
CALL_FIELD = CALL_AT + 1
PLACEHOLDER = "e800000000"  # a call until it links
LINKED = b"\xe8" + (CALLED.start - (ROW + CALL_FIELD + 4)).to_bytes(4, "little", signed=True)


def class_of_object(tmp_path, ours: bytes, theirs: bytes, callee: str | None = None) -> str:
    """`_class_of` with `ours` in an OMF object on disk and `theirs` as the row of a synthetic EXE.
    `callee` is the extern our call at CALL_FIELD names."""
    row = game_row(ROW, ROW + len(theirs))
    orig = original({ROW: theirs})
    symbols = table(row)
    exe = SimpleNamespace(rows=(row,), flat=orig.flat, fixups=tuple(orig.fixups), symbols=symbols,
                          target=SimpleNamespace(name="SYNTH.EXE"))  # fmt: skip
    obj = tmp_path / "f.obj"
    fixups, externs = ([call(CALL_FIELD, 1)], [callee]) if callee else ([], [])
    publics = [(symbols.linker_name(ROW), 0)]
    obj.write_bytes(our_object(ours, fixups, externs, publics=publics))
    return classify._class_of(exe, ROW, obj, False)


def test_a_stack_offset_fails_the_relocation_check_and_stays_class_slot(tmp_path):
    """The check fails on any byte outside a field, so `reloc.ok` alone would end class slot."""
    assert class_of_object(tmp_path, body(LOAD_SLOT_4), body(LOAD_SLOT_8)) == "slot"


def test_a_shifted_body_with_no_relocation_stays_class_slot(tmp_path):
    assert class_of_object(tmp_path, body(LOAD_SLOT_0), body(LOAD_SLOT_4)) == "slot"


def test_a_right_relocation_stays_class_slot(tmp_path):
    ours = body(f"{PLACEHOLDER} {LOAD_SLOT_4}")
    theirs = body(f"{LINKED.hex()} {LOAD_SLOT_8}")
    assert class_of_object(tmp_path, ours, theirs, f"{CALLED.name}_") == "slot"


def test_a_wrong_relocation_is_not_class_slot(tmp_path):
    ours = body(f"{PLACEHOLDER} {LOAD_SLOT_4}")
    theirs = body(f"{LINKED.hex()} {LOAD_SLOT_8}")
    assert class_of_object(tmp_path, ours, theirs, f"{OTHER.name}_") == "mixed"


def test_a_shift_leaves_a_relocation_unread_so_it_is_not_class_slot(tmp_path):
    """Another length stops the check before any field, so the mask may hide a wrong target."""
    ours = body(f"{PLACEHOLDER} {LOAD_SLOT_0}")
    theirs = body(f"{LINKED.hex()} {LOAD_SLOT_4}")
    assert class_of_object(tmp_path, ours, theirs, f"{CALLED.name}_") == "mixed"


# ---- a row's trailing filler changes no class ----


@pytest.mark.parametrize(
    ("ours", "theirs", "klass"),
    [
        (body(LOAD_SLOT_4), body(LOAD_SLOT_4), "tail"),
        (body(LOAD_SLOT_4), body(LOAD_SLOT_8), "slot"),
        (body(MOVE_EBX_TO_EAX), body(MOVE_EBX_TO_EDX), "register"),
        (body(f"{JE} {MOVE_EBX_TO_EAX} {INC_EAX}"), body(f"{JNE} {MOVE_EBX_TO_EAX} {INC_EAX}"),
         "branch"),
        (body(LOAD_SLOT_4, 0x10), body(LOAD_SLOT_4, 0x14), "size"),
        (body(INC_EAX), body(DEC_EAX + DEC_EAX), "size"),
        (body(INC_EAX), body(DEC_EAX), "mixed"),
    ],
    ids=["tail", "slot", "register", "branch", "frame", "length", "mixed"],
)  # fmt: skip
def test_a_filler_tail_changes_no_class(tmp_path, ours, theirs, klass):
    assert class_of_object(tmp_path, ours, theirs + FILLER) == klass


LEA_EDX = bytes.fromhex("8d5200")  # lea edx, [edx + 0]: filler our object's trim does not take


@pytest.mark.parametrize(
    ("ours", "theirs", "klass"),
    [(LOAD_SLOT_4, LOAD_SLOT_8, "slot"), (MOVE_EBX_TO_EAX, MOVE_EBX_TO_EDX, "register")],
)
def test_filler_on_both_sides_changes_no_class(tmp_path, ours, theirs, klass):
    """Our object keeps filler of another register or form, so both sides are cut."""
    assert class_of_object(tmp_path, body(ours) + LEA_EDX, body(theirs) + LEA_EDX) == klass


@pytest.mark.parametrize("filler", [b"", FILLER, FILLER * 7])
def test_a_wrong_relocation_is_mixed_with_or_without_filler(tmp_path, filler):
    ours = body(f"{PLACEHOLDER} {LOAD_SLOT_4}")
    theirs = body(f"{LINKED.hex()} {LOAD_SLOT_4}") + filler
    assert class_of_object(tmp_path, ours, theirs, f"{OTHER.name}_") == "mixed"


def test_equal_bytes_with_no_filler_are_not_tail(tmp_path):
    """Only filler makes a pair tail: equal bytes that are not exact still say nothing."""
    assert class_of_object(tmp_path, body(LOAD_SLOT_4), body(LOAD_SLOT_4)) == "mixed"


def test_without_filler_keeps_a_body_that_does_not_decode_to_its_end():
    code = body(LOAD_SLOT_8) + FILLER + bytes.fromhex(UNREADABLE)
    assert classify._without_filler(code, VA) == code


def test_an_undecodable_tail_is_not_cut(tmp_path):
    """Decode stops at the unread bytes, so the filler before them is no row's end."""
    theirs = body(LOAD_SLOT_8) + FILLER + bytes.fromhex(UNREADABLE)
    assert class_of_object(tmp_path, body(LOAD_SLOT_4), theirs) == "size"


def test_a_right_relocation_on_a_filler_row_is_class_slot(tmp_path):
    """18 bytes and 14 of filler end the row 16-aligned at ROW, so the filler rule accepts it."""
    ours = body(f"{PLACEHOLDER} {LOAD_SLOT_4}")
    theirs = body(f"{LINKED.hex()} {LOAD_SLOT_8}") + FILLER * 7
    assert class_of_object(tmp_path, ours, theirs, f"{CALLED.name}_") == "slot"


def test_a_wrong_relocation_on_a_filler_row_is_not_class_slot(tmp_path):
    ours = body(f"{PLACEHOLDER} {LOAD_SLOT_4}")
    theirs = body(f"{LINKED.hex()} {LOAD_SLOT_8}") + FILLER * 7
    assert class_of_object(tmp_path, ours, theirs, f"{OTHER.name}_") == "mixed"


def test_a_relocation_on_a_row_ending_off_16_stays_mixed(tmp_path):
    """The row's end is off 16, so the length problem stops the check before it reads the fields,
    and the mask may hide a wrong target."""
    ours = body(f"{PLACEHOLDER} {LOAD_SLOT_4}")
    theirs = body(f"{LINKED.hex()} {LOAD_SLOT_8}") + FILLER
    assert class_of_object(tmp_path, ours, theirs, f"{CALLED.name}_") == "mixed"


def test_classify_pair_still_reads_a_filler_tail_as_another_length():
    """The cut lives in _class_of, and classify_pair's contract does not change."""
    assert classed(body(LOAD_SLOT_4), body(LOAD_SLOT_8) + FILLER) == "size"


# ---- the full aligned diff (attempt diff): every differing run, each with its class ----


def runs(ours: bytes, theirs: bytes, masked: set[int] = NO_RELOCS) -> list[tuple[str, int, int]]:
    """(class, our instructions, the original's) of each run diff_runs finds."""
    return [(run.klass, len(run.ours), len(run.original))
            for run in classify.diff_runs(ours, theirs, VA, masked)]  # fmt: skip


TWO_RUNS = (body(f"{MOVE_EBX_TO_EAX} {INC_EAX} {INC_EAX} {JE} {INC_EAX} {INC_EAX}"),
            body(f"{MOVE_EBX_TO_EDX} {INC_EAX} {INC_EAX} {JNE} {INC_EAX} {INC_EAX}"))  # fmt: skip


def test_a_two_run_mismatch_has_two_runs_each_with_its_class():
    assert runs(*TWO_RUNS) == [("register", 1, 1), ("branch", 1, 1)]


def test_a_run_shows_both_sides_instructions():
    first, second = classify.diff_runs(*TWO_RUNS, VA, NO_RELOCS)
    assert [(i.va, i.mnemonic, i.operands) for i in first.ours] == [(VA + 4, "mov", "eax, ebx")]
    assert [(i.va, i.mnemonic, i.operands) for i in first.original] == [(VA + 4, "mov", "edx, ebx")]
    assert (second.ours[0].mnemonic, second.original[0].mnemonic) == ("je", "jne")


def test_equal_bodies_have_no_run():
    assert runs(body(LOAD_SLOT_4), body(LOAD_SLOT_4)) == []


def test_a_stack_offset_run_is_class_slot():
    assert runs(body(LOAD_SLOT_4), body(LOAD_SLOT_8)) == [("slot", 1, 1)]


def test_a_missing_end_is_class_tail():
    ours = bytes.fromhex(f"{INC_EAX} c3")
    assert runs(ours, ours + FILLER) == [("tail", 0, 1)]


def test_an_inserted_instruction_is_class_size():
    assert runs(body(f"{INC_EAX} {INC_EAX}"), body(INC_EAX)) == [("size", 1, 0)]


def test_a_run_says_where_each_side_starts():
    """Spike 016e: an empty side's place is where its next instruction (or its end) is."""
    ours = bytes.fromhex(f"7401 {INC_EAX} 41 c3")
    theirs = bytes.fromhex(f"7401 {INC_EAX} {DEC_EAX} 41 c3")
    (run,) = classify.diff_runs(ours, theirs, VA, NO_RELOCS)
    assert (run.ours_at, run.original_at) == (VA + 3, VA + 3)
    short = bytes.fromhex(f"{INC_EAX} c3")
    (tail,) = classify.diff_runs(short, short + FILLER, VA, NO_RELOCS)
    assert (tail.ours_at, tail.original_at) == (VA + 2, VA + 2)
    first, _ = classify.diff_runs(*TWO_RUNS, VA, NO_RELOCS)
    assert (first.ours_at, first.original_at) == (VA + 4, VA + 4)


def test_nothing_fits_a_run_is_class_mixed():
    assert runs(body(INC_EAX), body(DEC_EAX)) == [("mixed", 1, 1)]


def test_another_encoding_of_the_same_text_is_a_run():
    """mov eax, ebx both ways: equal text, other bytes, so no mask explains it."""
    assert runs(body(MOVE_EBX_TO_EAX), body("8bc3")) == [("mixed", 1, 1)]


def test_a_jump_to_another_instruction_is_class_branch():
    """Tokens hide jump targets, so an equal-looking jump that lands elsewhere is a run too."""
    ours = bytes.fromhex(f"7401 {INC_EAX} {INC_EAX} c3")
    theirs = bytes.fromhex(f"7402 {INC_EAX} {INC_EAX} c3")
    assert runs(ours, theirs) == [("branch", 1, 1)]


def test_a_jump_over_a_shifted_body_is_no_run():
    """Both jumps land on the same aligned instruction, whatever their displacement."""
    ours = bytes.fromhex(f"7403 {INC_EAX} {INC_EAX} {INC_EAX} c3")
    theirs = bytes.fromhex(f"7402 {INC_EAX} {INC_EAX} c3")
    assert runs(ours, theirs) == [("size", 1, 0)]


def test_a_jump_to_the_start_of_inserted_code_is_no_extra_run():
    """The original's jump lands on the instruction it inserted, ours on the one after: the
    inserted run already shows that place, so the jumps land alike."""
    ours = bytes.fromhex(f"7401 {INC_EAX} 41 c3")  # je over inc eax to inc ecx
    theirs = bytes.fromhex(f"7401 {INC_EAX} {DEC_EAX} 41 c3")  # je to the inserted dec eax
    assert runs(ours, theirs) == [("size", 0, 1)]


def test_a_relocated_operand_is_no_run():
    ours, theirs = body(RELOCATED["ours"]), body(RELOCATED["theirs"])
    assert runs(ours, theirs, RELOCATED_FIELD) == []
    (run,) = classify.diff_runs(ours, body(DEC_EAX), VA, RELOCATED_FIELD)
    assert run.ours[0].relocated and not run.original[0].relocated


def full_diff_of_object(tmp_path, ours: bytes, theirs: bytes) -> classify.FullDiff | str:
    """full_diff with `ours` in an OMF object on disk and `theirs` as the row of a synthetic EXE."""
    row = game_row(ROW, ROW + len(theirs))
    orig = original({ROW: theirs})
    symbols = table(row)
    exe = SimpleNamespace(rows=(row,), flat=orig.flat, fixups=tuple(orig.fixups), symbols=symbols,
                          target=SimpleNamespace(name="SYNTH.EXE"))  # fmt: skip
    obj = tmp_path / "f.obj"
    obj.write_bytes(our_object(ours, [], [], publics=[(symbols.linker_name(ROW), 0)]))
    return classify.full_diff(exe, obj, ROW)


def test_full_diff_has_the_class_the_runs_and_checks_byte_count(tmp_path):
    ours, theirs = TWO_RUNS
    diff = full_diff_of_object(tmp_path, ours, theirs)
    assert diff.klass == "branch"
    assert [run.klass for run in diff.runs] == ["register", "branch"]
    assert (diff.differing, diff.first_va, diff.whole) == (2, ROW + 5, True)
    assert diff.to_json()["runs"][0] == {
        "class": "register",
        "ours": [{"va": f"0x{ROW + 4:08X}", "mnemonic": "mov", "operands": "eax, ebx",
                  "relocated": False}],
        "original": [{"va": f"0x{ROW + 4:08X}", "mnemonic": "mov", "operands": "edx, ebx",
                      "relocated": False}],
        "ours_at": f"0x{ROW + 4:08X}",
        "original_at": f"0x{ROW + 4:08X}",
    }  # fmt: skip


def test_full_diff_leaves_out_the_kept_filler(tmp_path):
    """check counts the original's kept trailing filler as ours, so no run shows it."""
    rest = f"{LOAD_SLOT_4} {INC_EAX} {INC_EAX} {INC_EAX}"  # 18 bytes and 14 of filler: 16-aligned
    ours = body(f"{MOVE_EBX_TO_EAX} {rest}")
    diff = full_diff_of_object(tmp_path, ours, body(f"{MOVE_EBX_TO_EDX} {rest}") + FILLER * 7)
    assert [run.klass for run in diff.runs] == ["register"]


def test_full_diff_of_an_object_without_the_function_says_why(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "function_body", lambda *_: "not defined")
    assert full_diff_of_object(tmp_path, body(INC_EAX), body(DEC_EAX)) == "not defined"
