"""lift.py on hand-written encodings and a stub EXE. Every encoding is written here, never game
bytes. The lifter reads five things of an EXE: `flat`, `rows`, `fixups`, `symbols` and `stem`.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import pytest

from reverseapoc import batch, fileio, lift, slots, symbols
from reverseapoc.cli import main
from reverseapoc.functions import KIND_DATA_IN_CODE, FunctionRow
from reverseapoc.le import Fixup

VA = 0x1000
ROW_SPACING = 0x100  # one row per slot, so a row's address does not depend on the one before it
FIELD_SIZE = 4
TABLE_VA = 0x8000
DISP32_OFFSET = 2  # opcode and modrm come first in `mov eax, [ebp + disp32]`


class StubSymbols:
    def c_name(self, va: int, *, data: bool = False) -> str:
        return f"{'D' if data else 'func'}_{va:08x}"


@dataclass
class StubExe:
    flat: bytes
    rows: tuple[FunctionRow, ...]
    fixups: tuple[Fixup, ...]
    symbols: StubSymbols
    stem: str = "stub"


def stub_exe(*codes: str, fixups: tuple[Fixup, ...] = ()) -> StubExe:
    """One game row per hex string, the first at VA, each ROW_SPACING after the one before."""
    flat = bytearray(VA + ROW_SPACING * len(codes))
    rows = []
    for n, text in enumerate(codes):
        code = bytes.fromhex(text)
        start = VA + ROW_SPACING * n
        flat[start : start + len(code)] = code
        rows.append(FunctionRow(start, start + len(code), f"row{n}", "game", "u_stub", "test"))
    return StubExe(bytes(flat), tuple(rows), fixups, StubSymbols())


def data_fixup(src_va: int, target_va: int) -> Fixup:
    return Fixup(src_va, 7, target_va, 2, target_va, FIELD_SIZE)


def clear_caches() -> None:
    for cache in (lift._RESULT_USED, lift._BUILDING, lift._INDEX, lift._FIXUPS):
        cache.clear()


@pytest.fixture(autouse=True)
def fresh_lifter(monkeypatch, tmp_path):
    """The caches key on a stem and on id(exe), so a stub must never read stale rows, leave rows
    behind for a later test, or write the real census."""
    monkeypatch.setattr(lift, "CACHE_DIR", tmp_path)
    clear_caches()
    yield
    clear_caches()


# ---- ebp ----


def test_ebp_as_a_general_register_lifts():
    # mov ebp, eax; mov eax, [ebp + 4]; ret
    text = lift.lift_row(stub_exe("89c5 8b4504 c3"), VA)
    assert "return *(int *)" in text


def test_a_real_ebp_frame_still_refuses():
    # push ebp; mov ebp, esp; pop ebp; ret
    with pytest.raises(lift.Unliftable, match="frame: ebp frame"):
        lift.lift_row(stub_exe("55 89e5 5d c3"), VA)


def test_ebp_holding_a_scaled_index_reads_an_array_element():
    # lea ebp, [ecx*4]; mov eax, [ebp + disp32]; ret
    field = VA + 7 + DISP32_OFFSET
    exe = stub_exe("8d2c8d00000000 8b8500000000 c3", fixups=(data_fixup(field, TABLE_VA),))
    assert f"((int *)D_{TABLE_VA:08x})[r_ecx]" in lift.lift_row(exe, VA)


# ---- a jump into an instruction ----

BAD_ROW = "31c0 75fd c3"  # xor eax, eax; jne into the xor's second byte; ret


def call_to(src: int, target: int) -> str:
    """`call target` at `src`, as hex."""
    size = 5
    return "e8" + (target - (src + size)).to_bytes(4, "little", signed=True).hex()


def test_a_jump_into_an_instruction_is_unliftable():
    with pytest.raises(lift.Unliftable, match="jump: into an instruction"):
        lift.lift_row(stub_exe(BAD_ROW), VA)


def test_a_bad_callee_leaves_its_signature_unknown():
    # mov eax, 1; call the bad row; ret
    caller = f"b801000000 {call_to(VA + 5, VA + ROW_SPACING)} c3"
    exe = stub_exe(caller, BAD_ROW)
    bad = VA + ROW_SPACING
    callee_second: dict = {}
    text = lift.Lifter(exe, exe.rows[0], callee_second).lift()
    callee_first: dict = {}
    with pytest.raises(lift.Unliftable):
        lift.Lifter(exe, exe.rows[1], callee_first).lift()
    assert lift.Lifter(exe, exe.rows[0], callee_first).lift() == text
    assert callee_second[bad] is None
    assert f"func_{bad:08x}(1)" in text


# ---- declaration order ----


def test_locals_declare_by_distance_from_entry():
    # sub esp, 10h; mov [esp], eax; mov [esp + 8], edx; mov eax, [esp]; add eax, [esp + 8];
    # add esp, 10h; ret
    text = lift.lift_row(stub_exe("83ec10 890424 89542408 8b0424 03442408 83c410 c3"), VA)
    assert text.index("int s_8;") < text.index("int s_10;")


# ---- use and def ----


def test_sbb_of_a_register_with_itself_reads_nothing():
    # cmp eax, edx; sbb ecx, ecx; mov eax, ecx; ret. A read of ecx would invent a parameter.
    exe = stub_exe("39d0 19c9 89c8 c3")
    assert lift.Lifter(exe, exe.rows[0]).signature().nregs == 2


# ---- high bytes ----


def first_insn(code: str):
    exe = stub_exe(code)
    return lift.Lifter(exe, exe.rows[0]).decode()[0]


def test_high_byte_read_lifts():
    # movzx eax, ah; ret
    assert "(r_eax >> 8) & 255" in lift.lift_row(stub_exe("0fb6c4 c3"), VA)


def test_high_byte_read_is_a_byte_of_any_register():
    # mov eax, 0; mov al, dh; ret: dh reads edx, and the result is that one byte
    text = lift.lift_row(stub_exe("b800000000 88f0 c3"), VA)
    assert "(r_edx >> 8) & 255" in text


def test_a_parameter_read_through_its_high_byte_stays_wide():
    # movzx eax, ah; ret. As an `unsigned char` the parameter would have no high byte to read.
    assert "unsigned char r_eax" not in lift.lift_row(stub_exe("0fb6c4 c3"), VA)


def test_high_byte_write_keeps_the_low_bytes():
    # mov eax, edx; mov ah, 1; ret
    text = lift.lift_row(stub_exe("89d0 b401 c3"), VA)
    assert "(r_edx & -65281) | ((1 & 255) << 8)" in text
    assert lift._use_def(first_insn("b401 c3")) == ({"eax"}, {"eax"})


def test_a_high_byte_write_is_a_use_so_the_register_is_an_argument():
    # mov dh, 1; mov eax, edx; ret. As a plain def, the write would end edx's liveness.
    exe = stub_exe("b601 89d0 c3")
    assert lift.Lifter(exe, exe.rows[0]).signature().nregs == 2


def test_a_high_byte_write_returns_the_full_register():
    # mov ah, 1; ret. A byte return type would drop the byte just written.
    assert lift.lift_row(stub_exe("b401 c3"), VA).startswith("\nint func_")


def test_clearing_a_high_byte_keeps_the_rest_and_reads_it():
    # xor ah, ah; ret. `xor r, r` reads nothing, but this one keeps three bytes of eax.
    assert lift._use_def(first_insn("30e4 c3")) == ({"eax"}, {"eax"})
    assert "return r_eax & -65281;" in lift.lift_row(stub_exe("30e4 c3"), VA)


def test_arithmetic_on_a_high_byte_stays_in_that_byte():
    # add ah, 1; ret
    text = lift.lift_row(stub_exe("80c401 c3"), VA)
    assert "(r_eax & -65281) | (((((r_eax >> 8) & 255) + 1) & 255) << 8)" in text


# ---- stack structs ----

FRAME = "83ec10"  # sub esp, 10h
UNFRAME = "83c410 c3"  # add esp, 10h; ret


def in_frame(code: str) -> str:
    return lift.lift_row(stub_exe(f"{FRAME} {code} {UNFRAME}"), VA)


def test_esp_read_is_the_address_of_the_lowest_local():
    # mov eax, esp
    text = in_frame("89e0")
    assert "char s_10[16];" in text
    assert "return (int)s_10;" in text


def test_lea_of_a_stack_slot_makes_a_memory_local():
    # lea eax, [esp + 8]; mov [esp + 8], edx; mov edx, [esp + 0Ch]; add eax, edx
    text = in_frame("8d442408 89542408 8b54240c 01d0")
    assert "char s_8[8];" in text
    assert "*(int *)s_8 = r_edx;" in text
    assert "(int)s_8" in text
    assert "*(int *)(s_8 + 4)" in text


def test_a_word_inside_an_array_reads_at_its_own_width():
    # lea eax, [esp + 8]; movsx eax, word ptr [esp + 0Ah]
    assert "*(short *)(s_8 + 2)" in in_frame("8d442408 0fbf44240a")


def test_an_array_runs_to_the_next_address_taken_slot():
    # lea eax, [esp + 4]; lea edx, [esp + 8]; add eax, edx
    text = in_frame("8d442404 8d542408 01d0")
    assert "int s_c[1];" in text  # 4 bytes: one int, which keeps M2 where char[4] does not
    assert "char s_8[8];" in text


# lea eax, [esp + 4]; lea edx, [esp + 8]; lea ecx, [esp + 0Ch]; add eax, edx; add eax, ecx
THREE_TAKEN = "8d442404 8d542408 8d4c240c 01d0 01c8"


def _slot_declarations(text: str) -> list[str]:
    return [line.strip() for line in text.split("\n") if re.match(r"\s+\w+ s_\w+\[\d+\];$", line)]


def test_a_four_byte_taken_slot_is_one_int():
    # three char[4] leave M2 on wcc386 10.6 (07.1-REVIEW CR-01); int[1] keeps it
    text = in_frame(THREE_TAKEN)
    assert "int s_c[1];" in text
    assert "int s_8[1];" in text
    assert "int s_4[1];" in text
    assert "char s_c[4];" not in text
    # lea eax, [esp]; lea edx, [esp + 8]; add eax, edx: slots of 8 bytes stay char arrays
    wide = in_frame("8d0424 8d542408 01d0")
    assert "char s_10[8];" in wide
    assert "char s_8[8];" in wide


def test_four_byte_slots_follow_m2():
    """The declarations put each slot where slots.frame_layout places `int[1]` locals: the first
    declared highest, and frame_layout counts from the lowest of them, at esp + 4."""
    declared = _slot_declarations(in_frame(THREE_TAKEN))
    assert declared == ["int s_4[1];", "int s_8[1];", "int s_c[1];"]
    names = [line.split()[1].split("[")[0] for line in declared]
    layout = slots.frame_layout([slots.Local(name, 4) for name in names])
    assert layout == {"s_4": 8, "s_8": 4, "s_c": 0}


def test_a_byte_inside_a_one_int_slot_is_reached_through_char():
    # lea eax, [esp + 4]; lea edx, [esp + 8]; movsx ecx, byte ptr [esp + 5]; add eax, ecx:
    # `s_c + 1` on an int array would step 4 bytes, so the offset is added to a char pointer
    text = in_frame("8d442404 8d542408 0fbe4c2405 01c8")
    assert "int s_c[1];" in text
    assert "*(signed char *)((char *)s_c + 1)" in text


def test_an_array_found_late_still_covers_an_earlier_access():
    # mov [esp + 0Ch], edx; lea eax, [esp + 8]: the store comes first, and is still inside it
    assert "*(int *)(s_8 + 4) = r_edx;" in in_frame("8954240c 8d442408")


def test_a_slot_below_every_array_stays_a_scalar():
    # mov [esp], edx; lea eax, [esp + 8]; add eax, [esp]
    text = in_frame("891424 8d442408 030424")
    assert "int s_10;" in text
    assert "s_10 = r_edx;" in text


def test_indexed_slot_reads_through_the_local():
    # mov eax, [esp + ecx*4 + 8]
    text = in_frame("8b448c08")
    assert "char s_8[8];" in text
    assert "return ((int *)s_8)[r_ecx];" in text


def test_indexed_slot_writes_through_the_local():
    # mov [esp + ecx*4 + 8], eax
    assert "((int *)s_8)[r_ecx] = r_eax;" in in_frame("89448c08")


def test_an_indexed_slot_of_another_scale_is_an_address():
    # mov eax, [esp + ecx*2 + 8]
    assert "*(int *)(s_8 + (r_ecx * 2))" in in_frame("8b444c08")


def test_a_store_through_the_array_keeps_its_order_with_a_read():
    # lea ecx, [esp + 8]; mov eax, [esp + 8]; mov [ecx], edx: eax must not read after the store
    text = in_frame("8d4c2408 8b442408 8911")
    assert text.index("r_eax = *(int *)s_8;") < text.index("= r_edx;")


def test_a_row_with_no_address_taken_keeps_its_scalars():
    # mov [esp + 8], eax; mov eax, [esp + 8]
    text = in_frame("89442408 8b442408")
    assert "int s_8;" in text
    assert "char" not in text


def test_an_address_outside_the_frame_refuses():
    # push eax; mov edx, esp; pop eax; ret: this esp is the pushed value, below the frame
    with pytest.raises(lift.Unliftable, match="stack: address outside the frame"):
        lift.lift_row(stub_exe("50 89e2 58 c3"), VA)


# ---- setcc and sbb ----

COMPARE = "39d0"  # cmp eax, edx
MASK_EAX = "25ff000000"  # and eax, 0FFh
UNSIGNED = "((unsigned)r_eax) {} ((unsigned)r_edx)"
SETCC = {  # the condition: the setcc opcode's second byte, and the C it reads as
    "je": ("94", "r_eax == r_edx"),
    "jne": ("95", "r_eax != r_edx"),
    "jl": ("9c", "r_eax < r_edx"),
    "jge": ("9d", "r_eax >= r_edx"),
    "jg": ("9f", "r_eax > r_edx"),
    "jle": ("9e", "r_eax <= r_edx"),
    "jb": ("92", UNSIGNED.format("<")),
    "jae": ("93", UNSIGNED.format(">=")),
    "ja": ("97", UNSIGNED.format(">")),
    "jbe": ("96", UNSIGNED.format("<=")),
    "js": ("98", "(r_eax - r_edx) < 0"),
    "jns": ("99", "(r_eax - r_edx) >= 0"),
}


def test_setcc_covers_every_condition():
    assert set(SETCC) == set(lift.JCC)


@pytest.mark.parametrize(("opcode", "expected"), SETCC.values(), ids=SETCC)
def test_sete_and_mask_is_a_compare(opcode, expected):
    # cmp eax, edx; set<cc> al; and eax, 0FFh; ret
    text = lift.lift_row(stub_exe(f"{COMPARE} 0f{opcode}c0 {MASK_EAX} c3"), VA)
    assert f"return {expected};" in text


def test_setcc_on_a_result_compares_it_with_zero():
    # test eax, eax; sete al; and eax, 0FFh; ret
    assert "return r_eax == 0;" in lift.lift_row(stub_exe(f"85c0 0f94c0 {MASK_EAX} c3"), VA)


def test_setcc_of_another_register_masks_that_register():
    # cmp eax, edx; sete cl; and ecx, 0FFh; mov eax, ecx; ret
    text = lift.lift_row(stub_exe(f"{COMPARE} 0f94c1 81e1ff000000 89c8 c3"), VA)
    assert "return r_eax == r_edx;" in text


def test_a_byte_mask_still_masks_any_other_value():
    # and eax, 0FFh; ret
    assert "return r_eax & 255;" in lift.lift_row(stub_exe(f"{MASK_EAX} c3"), VA)


def test_setcc_without_a_flag_source_refuses():
    # sete al; ret
    with pytest.raises(lift.Unliftable, match="jcc: no flag source"):
        lift.lift_row(stub_exe("0f94c0 c3"), VA)


def test_a_setcc_with_no_jcc_keeps_its_own_refusal():
    # cmp eax, edx; seto al; ret
    with pytest.raises(lift.Unliftable, match="op: seto"):
        lift.lift_row(stub_exe(f"{COMPARE} 0f90c0 c3"), VA)


def test_sign_jump_after_a_compare_is_the_sign_of_the_difference():
    # cmp eax, edx; js +1; inc eax; ret
    text = lift.lift_row(stub_exe(f"{COMPARE} 7801 40 c3"), VA)
    assert "if ((r_eax - r_edx) < 0) goto" in text


def test_sbb_same_register_after_a_compare():
    # cmp eax, edx; sbb eax, eax; ret
    text = lift.lift_row(stub_exe(f"{COMPARE} 19c0 c3"), VA)
    assert f"return -({UNSIGNED.format('<')});" in text


def test_sbb_without_a_flag_source_still_refuses():
    # sbb eax, eax; ret
    with pytest.raises(lift.Unliftable, match="jcc: no flag source"):
        lift.lift_row(stub_exe("19c0 c3"), VA)


def test_sbb_of_two_registers_keeps_its_refusal():
    # cmp eax, edx; sbb eax, edx; ret
    with pytest.raises(lift.Unliftable, match="op: sbb"):
        lift.lift_row(stub_exe(f"{COMPARE} 19d0 c3"), VA)


def test_sbb_after_a_result_keeps_its_refusal():
    # add eax, edx; sbb ecx, ecx; mov eax, ecx; ret. The carry of an add is not a compare.
    with pytest.raises(lift.Unliftable, match="op: sbb"):
        lift.lift_row(stub_exe("01d0 19c9 89c8 c3"), VA)


# ---- switch tables ----

TABLE_AT = VA - 0x40  # the data-in-code row, right before the function as Watcom lays it out


def table_jump(register: int = 0, table: int = TABLE_AT) -> str:
    """`jmp dword ptr cs:[reg*4 + table]`, the form the game's -4r code has."""
    sib = 0x85 | register << 3
    return f"2eff24{sib:02x}" + table.to_bytes(FIELD_SIZE, "little").hex()


JUMP_SIZE = len(bytes.fromhex(table_jump()))
JUMP_FIELD = JUMP_SIZE - FIELD_SIZE  # the displacement closes the instruction


def with_table(exe: StubExe, entries: tuple[int, ...], jump_at: int, start: int = TABLE_AT):
    """`exe` with a data-in-code row at `start` holding `entries` as off32 fixups, and the fixup
    on the displacement of the jump at `jump_at`."""
    end = start + FIELD_SIZE * len(entries)
    table = FunctionRow(start, end, "table", KIND_DATA_IN_CODE, "u_stub", "test")
    fields = tuple(
        data_fixup(start + FIELD_SIZE * n, target) for n, target in enumerate(entries)
    )
    fixups = (*exe.fixups, data_fixup(jump_at + JUMP_FIELD, start), *fields)
    return StubExe(exe.flat, (table, *exe.rows), fixups, exe.symbols)


# cmp eax, 1; ja DEFAULT; jmp [eax*4 + table]; each target then returns its own constant
GUARDED = f"83f801 7708 {table_jump()} b801000000 c3 b802000000 c3 b803000000 c3"
GUARD_JUMP = VA + 5
CASE_0 = GUARD_JUMP + JUMP_SIZE
CASE_1 = CASE_0 + 6
DEFAULT = CASE_1 + 6


def test_switch_table_lifts_to_a_switch():
    exe = with_table(stub_exe(GUARDED.replace("7708", f"77{DEFAULT - GUARD_JUMP:02x}")),
                     (CASE_0, CASE_1), GUARD_JUMP)  # fmt: skip
    text = lift.lift_row(exe, VA)
    assert "switch (r_eax) {" in text
    assert f"case 0: goto L{CASE_0:X};" in text
    assert f"case 1: goto L{CASE_1:X};" in text
    assert f"default: goto L{DEFAULT:X};" in text
    assert "if (" not in text  # the guard is the default, not a test of its own


def test_a_switch_with_no_guard_has_no_default():
    # jmp [eax*4 + table]; two targets that return
    code = f"{table_jump()} b801000000 c3 b802000000 c3"
    text = lift.lift_row(with_table(stub_exe(code), (VA + JUMP_SIZE, VA + JUMP_SIZE + 6), VA), VA)
    assert "switch (r_eax) {" in text
    assert "default:" not in text


def test_a_guard_some_instructions_before_the_jump_still_folds():
    # cmp eax, 1; ja DEFAULT; mov ecx, 5; jmp [eax*4 + table]
    other = "b905000000"
    jump_at = VA + 5 + 5
    first = jump_at + JUMP_SIZE
    default = first + 6
    code = f"83f801 77{default - (VA + 5):02x} {other} {table_jump()} b801000000 c3 b803000000 c3"
    text = lift.lift_row(with_table(stub_exe(code), (first, first), jump_at), VA)
    assert f"default: goto L{default:X};" in text
    assert "switch (r_eax) {" in text
    assert "if (" not in text


def test_a_guard_on_another_register_stays_a_branch():
    # cmp ebx, 1; ja DEFAULT; jmp [eax*4 + table]
    default = GUARD_JUMP + JUMP_SIZE + 6
    code = f"83fb01 77{default - GUARD_JUMP:02x} {table_jump()} b801000000 c3 b803000000 c3"
    text = lift.lift_row(with_table(stub_exe(code), (GUARD_JUMP + JUMP_SIZE,), GUARD_JUMP), VA)
    assert f"if (((unsigned)r_ebx) > 1) goto L{default:X};" in text
    assert "switch (r_eax) {" in text
    assert "default:" not in text


def test_a_guard_on_a_copy_of_the_index_still_folds():
    # mov eax, ebx; cmp ebx, 1; ja DEFAULT; jmp [eax*4 + table]
    jump_at = VA + 2 + 5
    first = jump_at + JUMP_SIZE
    default = first + 6
    code = f"89d8 83fb01 77{default - jump_at:02x} {table_jump()} b801000000 c3 b803000000 c3"
    text = lift.lift_row(with_table(stub_exe(code), (first,), jump_at), VA)
    assert f"default: goto L{default:X};" in text
    assert "if (" not in text


def test_a_guard_on_a_load_still_folds():
    # mov eax, [ecx]; cmp eax, 1; ja DEFAULT; jmp [eax*4 + table]; the cases read eax
    jump_at = VA + 2 + 5
    first = jump_at + JUMP_SIZE
    default = first + 1
    code = f"8b01 83f801 77{default - jump_at:02x} {table_jump()} c3 b803000000 c3"
    text = lift.lift_row(with_table(stub_exe(code), (first,), jump_at), VA)
    assert f"default: goto L{default:X};" in text
    assert "if (" not in text


def test_an_index_changed_after_the_guard_stays_a_branch():
    # cmp eax, 1; ja DEFAULT; and eax, 0FFFFh; jmp [eax*4 + table]
    jump_at = VA + 5 + 5
    first = jump_at + JUMP_SIZE
    default = first + 6
    mask = "25ffff0000"
    code = f"83f801 77{default - (VA + 5):02x} {mask} {table_jump()} b801000000 c3 b803000000 c3"
    text = lift.lift_row(with_table(stub_exe(code), (first,), jump_at), VA)
    assert "switch (r_eax & 65535) {" in text
    assert f"if (((unsigned)r_eax) > 1) goto L{default:X};" in text
    assert "default:" not in text


def test_a_guard_dropped_in_a_row_with_an_array_stays_a_branch():
    # sub esp, 10h; lea ecx, [esp + 8]; cmp ebx, 1; ja DEFAULT; jmp [eax*4 + table]
    guard = VA + 3 + 4 + 3
    jump_at = guard + 2
    first = jump_at + JUMP_SIZE
    default = first + 4
    code = f"83ec10 8d4c2408 83fb01 77{default - jump_at:02x} {table_jump()} 83c410 c3 83c410 c3"
    text = lift.lift_row(with_table(stub_exe(code), (first,), jump_at), VA)
    assert f"if (((unsigned)r_ebx) > 1) goto L{default:X};" in text
    assert "default:" not in text


def test_a_ja_with_no_compare_stays_a_branch():
    # test eax, eax; ja DEFAULT; jmp [eax*4 + table]: this `ja` bounds nothing
    jump_at = VA + 4
    first = jump_at + JUMP_SIZE
    default = first + 6
    code = f"85c0 77{default - jump_at:02x} {table_jump()} b801000000 c3 b803000000 c3"
    text = lift.lift_row(with_table(stub_exe(code), (first,), jump_at), VA)
    assert f"goto L{default:X};" in text
    assert "if (" in text
    assert "default:" not in text


def test_two_tables_of_one_row_each_end_where_the_next_starts():
    # test ecx, ecx; je SECOND; jmp [eax*4 + first]; A; SECOND: jmp [edx*4 + second]; B
    second_table = TABLE_AT + FIELD_SIZE * 2
    first_jump = VA + 4
    target_a = first_jump + JUMP_SIZE
    second_jump = target_a + 6
    target_b = second_jump + JUMP_SIZE
    code = (f"85c9 74{second_jump - first_jump:02x} {table_jump()} b801000000 c3 "
            f"{table_jump(2, second_table)} b802000000 c3")  # fmt: skip
    exe = with_table(stub_exe(code), (target_a, target_a, target_b, target_b), first_jump)
    field = data_fixup(second_jump + JUMP_FIELD, second_table)
    exe = StubExe(exe.flat, exe.rows, (*exe.fixups, field), exe.symbols)
    text = lift.lift_row(exe, VA)
    assert text.count("switch (") == 2
    assert text.count("case 0:") == 2
    assert text.count("case 1:") == 2
    assert "case 2:" not in text


def test_an_indirect_jump_with_no_table_row_refuses():
    # jmp [eax*4 + table], its displacement naming a game row
    code = f"{table_jump(table=VA + ROW_SPACING)} c3"
    exe = stub_exe(code, "c3", fixups=(data_fixup(VA + JUMP_FIELD, VA + ROW_SPACING),))
    with pytest.raises(lift.Unliftable, match=r"jump: indirect \(switch table\)"):
        lift.lift_row(exe, VA)


def test_an_indirect_jump_with_no_fixup_refuses():
    with pytest.raises(lift.Unliftable, match=r"jump: indirect \(switch table\)"):
        lift.lift_row(stub_exe(f"{table_jump()} c3"), VA)


def test_a_table_jump_of_another_scale_refuses():
    # jmp [eax*2 + table]: no table of dwords is read this way
    code = "2eff2445" + TABLE_AT.to_bytes(FIELD_SIZE, "little").hex() + " c3"
    exe = with_table(stub_exe(code), (VA + JUMP_SIZE,), VA)
    with pytest.raises(lift.Unliftable, match=r"jump: indirect \(switch table\)"):
        lift.lift_row(exe, VA)


def test_a_table_whose_fields_are_not_dwords_in_step_refuses():
    # one entry, then a field two bytes on: the row cannot be a table of dwords
    target = VA + JUMP_SIZE
    exe = with_table(stub_exe(f"{table_jump()} c3"), (target, target), VA)
    bent = data_fixup(TABLE_AT + 2, target)
    exe = StubExe(exe.flat, exe.rows, (*exe.fixups, bent), exe.symbols)
    with pytest.raises(lift.Unliftable, match=r"jump: indirect \(switch table\)"):
        lift.lift_row(exe, VA)


def test_a_case_inside_an_instruction_is_unliftable():
    exe = with_table(stub_exe(f"{table_jump()} b801000000 c3"), (VA + JUMP_SIZE + 1,), VA)
    with pytest.raises(lift.Unliftable, match="jump: into an instruction"):
        lift.lift_row(exe, VA)


def test_a_case_outside_the_row_is_unliftable():
    exe = with_table(stub_exe(f"{table_jump()} c3", "c3"), (VA + ROW_SPACING,), VA)
    with pytest.raises(lift.Unliftable, match="jump: into an instruction"):
        lift.lift_row(exe, VA)


def test_a_register_a_case_reads_is_an_argument():
    # jmp [eax*4 + table]; mov eax, edx; ret: edx is read only past the jump
    exe = with_table(stub_exe(f"{table_jump()} 89d0 c3"), (VA + JUMP_SIZE,), VA)
    assert lift.Lifter(exe, exe.rows[1]).signature().nregs == 2


def test_a_register_live_into_a_merged_case_is_assigned_before_the_switch():
    # mov ecx, 5; jmp [eax*4 + table]; A: inc ecx; B: mov eax, ecx; ret. B has two ways in.
    jump_at = VA + 5
    first = jump_at + JUMP_SIZE
    code = f"b905000000 {table_jump()} 41 89c8 c3"
    text = lift.lift_row(with_table(stub_exe(code), (first, first + 1), jump_at), VA)
    assert text.index("r_ecx = 5;") < text.index("switch (")


def test_a_case_never_inherits_the_flags_of_the_block_above_it():
    # jmp [eax*4 + table]; A: test eax, eax; je +0; B: jne: B is entered from the table too
    first = VA + JUMP_SIZE
    second = first + 4
    code = f"{table_jump()} 85c0 7400 7500 c3"
    exe = with_table(stub_exe(code), (first, second), VA)
    with pytest.raises(lift.Unliftable, match="jcc: no flag source"):
        lift.lift_row(exe, VA)


# ---- x87 ----

FLD_A = "d9442408"  # fld dword ptr [esp + 8]: s_8
FLD_B = "d944240c"  # fld dword ptr [esp + 0Ch]: s_4
FSTP_C = "d95c2404"  # fstp dword ptr [esp + 4]: s_c
FLOAT_GLOBAL = 0x9000


def float_global(opcode: str, code_before: str = "") -> StubExe:
    """`opcode [disp32]` with a fixup on the displacement, inside a frame."""
    field = VA + len(bytes.fromhex(FRAME + code_before)) + len(bytes.fromhex(opcode))
    disp = FLOAT_GLOBAL.to_bytes(FIELD_SIZE, "little").hex()
    code = f"{FRAME} {code_before} {opcode} {disp} {FSTP_C} {UNFRAME}"
    return stub_exe(code, fixups=(data_fixup(field, FLOAT_GLOBAL),))


def test_x87_load_operate_store():
    # fld a; fadd dword ptr [esp + 0Ch]; fstp c
    text = in_frame(f"{FLD_A} d844240c {FSTP_C}")
    assert "s_c = s_8 + s_4;" in text
    assert "float s_c;" in text
    assert "float s_8;" in text
    assert "float s_4;" in text


def test_a_qword_operand_is_a_double():
    # fld qword ptr [esp + 8]; fstp qword ptr [esp]
    text = in_frame("dd442408 dd1c24")
    assert "double s_8;" in text
    assert "double s_10;" in text
    assert "s_10 = s_8;" in text


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("d864240c", "s_8 - s_4"),  # fsub dword ptr [esp + 0Ch]
        ("d86c240c", "s_4 - s_8"),  # fsubr dword ptr [esp + 0Ch]
        ("d874240c", "s_8 / s_4"),  # fdiv dword ptr [esp + 0Ch]
        ("d87c240c", "s_4 / s_8"),  # fdivr dword ptr [esp + 0Ch]
        ("d84c240c", "s_8 * s_4"),  # fmul dword ptr [esp + 0Ch]
    ],
)
def test_x87_arithmetic_with_memory(code, expected):
    assert f"s_c = {expected};" in in_frame(f"{FLD_A} {code} {FSTP_C}")


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("dec1", "s_8 + s_4"),  # faddp st(1)
        ("dec9", "s_8 * s_4"),  # fmulp st(1)
        ("dee9", "s_8 - s_4"),  # fsubp st(1): st(1) - st(0)
        ("dee1", "s_4 - s_8"),  # fsubrp st(1): st(0) - st(1)
        ("def9", "s_8 / s_4"),  # fdivp st(1)
        ("def1", "s_4 / s_8"),  # fdivrp st(1)
    ],
)
def test_x87_arithmetic_that_pops(code, expected):
    # fld a; fld b; <op>; fstp c
    assert f"s_c = {expected};" in in_frame(f"{FLD_A} {FLD_B} {code} {FSTP_C}")


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("d8e1", "s_4 - s_8"),  # fsub st(1): st(0) - st(1)
        ("d8e9", "s_8 - s_4"),  # fsubr st(1): st(1) - st(0)
    ],
)
def test_x87_arithmetic_into_the_top(code, expected):
    # fld a; fld b; <op>; fstp c; fstp st(0)
    assert f"s_c = {expected};" in in_frame(f"{FLD_A} {FLD_B} {code} {FSTP_C} ddd8")


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("dce9", "s_8 - s_4"),  # fsub st(1), st(0): st(1) - st(0)
        ("dce1", "s_4 - s_8"),  # fsubr st(1), st(0): st(0) - st(1)
    ],
)
def test_x87_arithmetic_into_a_lower_register(code, expected):
    # fld a; fld b; <op>; fstp st(0); fstp c
    assert f"s_c = {expected};" in in_frame(f"{FLD_A} {FLD_B} {code} ddd8 {FSTP_C}")


def test_fld_of_a_register_copies_it():
    # fld a; fld st(0); faddp st(1); fstp c
    assert "s_c = s_8 + s_8;" in in_frame(f"{FLD_A} d9c0 dec1 {FSTP_C}")


def test_fstp_of_a_register_overwrites_it():
    # fld a; fld b; fstp st(1); fstp c: b replaces a
    assert "s_c = s_4;" in in_frame(f"{FLD_A} {FLD_B} ddd9 {FSTP_C}")


def test_fst_keeps_the_value_on_the_stack():
    # fld a; fst dword ptr [esp + 4]; fstp dword ptr [esp]
    text = in_frame(f"{FLD_A} d9542404 d91c24")
    assert "s_c = s_8;" in text
    assert "s_10 = s_8;" in text


def test_fild_reads_an_integer():
    # fild dword ptr [esp + 8]; fstp c
    text = in_frame(f"db442408 {FSTP_C}")
    assert "int s_8;" in text
    assert "s_c = (double)s_8;" in text


def test_fild_of_a_word_reads_a_short():
    # fild word ptr [esp + 8]; fstp c
    assert "short s_8;" in in_frame(f"df442408 {FSTP_C}")


def test_fistp_stores_an_integer():
    # fld a; fistp dword ptr [esp + 4]
    text = in_frame(f"{FLD_A} db5c2404")
    assert "int s_c;" in text
    assert "s_c = (int)s_8;" in text


def test_fchs_and_fabs_wrap():
    # fld a; fchs; fabs; fstp c
    text = in_frame(f"{FLD_A} d9e0 d9e1 {FSTP_C}")
    assert "s_c = fabs(-s_8);" in text
    assert "#include <math.h>" in text  # a bare prototype compiles to call fabs_
    assert "double fabs(double);" not in text


def test_a_float_inside_an_array_reads_at_its_own_type():
    # lea eax, [esp + 8]; fld dword ptr [esp + 0Ch]; fstp c
    text = in_frame(f"8d442408 d944240c {FSTP_C}")
    assert "s_c = *(float *)(s_8 + 4);" in text


def test_float_constant_is_an_extern():
    # fld dword ptr [D]; fstp c
    text = lift.lift_row(float_global("d905"), VA)
    assert f"extern char D_{FLOAT_GLOBAL:08x}[];" in text
    assert "*(float *)" in text
    assert not re.search(r"\d\.\d", text)


def test_a_double_constant_operates_through_its_extern():
    # fld a; fmul qword ptr [D]; fstp c
    text = lift.lift_row(float_global("dc0d", FLD_A), VA)
    assert "*(double *)" in text
    assert f"D_{FLOAT_GLOBAL:08x}" in text
    assert not re.search(r"\d\.\d", text)


def test_a_float_array_of_a_global_reads_as_an_element():
    # fld dword ptr [eax*4 + D]; fstp c
    text = lift.lift_row(float_global("d90485"), VA)
    assert f"s_c = ((float *)D_{FLOAT_GLOBAL:08x})[r_eax];" in text


def compare_row(compare: str, jump: str = "72") -> StubExe:
    """`compare; fnstsw ax; sahf; j<cc> +0` in a frame."""
    return stub_exe(f"{FRAME} {compare} dfe0 9e {jump}00 {UNFRAME}")


def test_x87_compare_drives_a_branch():
    # fld a; fcomp dword ptr [esp + 0Ch]; fnstsw ax; sahf; jb
    text = lift.lift_row(compare_row(f"{FLD_A} d85c240c"), VA)
    assert "if (s_8 < s_4) goto" in text
    assert "unsigned" not in text


def test_fcompp_compares_the_two_top_registers():
    # fld a; fld b; fcompp; fnstsw ax; sahf; jae: st(0) is b
    text = lift.lift_row(compare_row(f"{FLD_A} {FLD_B} ded9", "73"), VA)
    assert "if (s_4 >= s_8) goto" in text


def test_fcomp_of_a_register_pops_one():
    # fld a; fld b; fcomp st(1); fnstsw ax; sahf; jbe: a stays loaded past the block's end
    with pytest.raises(lift.Unliftable, match="x87: stack live across a block end"):
        lift.lift_row(compare_row(f"{FLD_A} {FLD_B} d8d9", "76"), VA)


def test_the_status_word_is_no_return_value():
    # the compare row writes ax through fnstsw and nothing else of eax
    assert lift.lift_row(compare_row(f"{FLD_A} d85c240c"), VA).startswith("\nvoid func_")


def test_the_status_word_is_nothing_else_can_read():
    # fld a; fcomp b; fnstsw ax; test ah, 41h; ret
    code = f"{FRAME} {FLD_A} d85c240c dfe0 f6c441 {UNFRAME}"
    with pytest.raises(lift.Unliftable, match="reg: eax read before any write"):
        lift.lift_row(stub_exe(code), VA)


def test_fnstsw_with_no_compare_keeps_its_refusal():
    with pytest.raises(lift.Unliftable, match="op: fnstsw"):
        lift.lift_row(stub_exe("dfe0 9e c3"), VA)


def test_sahf_with_no_status_word_keeps_its_refusal():
    with pytest.raises(lift.Unliftable, match="op: sahf"):
        lift.lift_row(stub_exe("9e c3"), VA)


@pytest.mark.parametrize(
    ("code", "reason"),
    [
        ("d9eb", "op: fldpi"),
        ("d9ec", "op: fldlg2"),
        ("db6c2408", "op: fld"),  # a ten-byte load
        ("df6c2408", "op: fild"),  # a qword integer load
    ],
)
def test_other_x87_forms_keep_their_refusal(code, reason):
    with pytest.raises(lift.Unliftable, match=reason):
        in_frame(f"{FLD_A} {code}")


FLD_D = "d90424"  # fld dword ptr [esp]: s_10
FLDLN2, FXCH_1, FYL2X = "d9ed", "d9c9", "d9f1"
FLD1, FLDZ = "d9e8", "d9ee"


def test_fsqrt_is_sqrt():
    text = in_frame(f"{FLD_A} d9fa {FSTP_C}")
    assert "s_c = sqrt(s_8);" in text
    assert "#include <math.h>" in text


def test_fldln2_fxch_fyl2x_is_log():
    text = in_frame(f"{FLD_A} {FLDLN2} {FXCH_1} {FYL2X} {FSTP_C}")
    assert "s_c = log(s_8);" in text
    assert "#include <math.h>" in text


def test_fldln2_alone_is_the_value_of_ln_2():
    assert "s_c = log(2.0);" in in_frame(f"{FLDLN2} {FSTP_C}")


def test_fyl2x_over_anything_but_ln_2_refuses():
    with pytest.raises(lift.Unliftable, match="^op: fyl2x$"):
        in_frame(f"{FLD_A} {FLD_B} {FYL2X} {FSTP_C}")


@pytest.mark.parametrize(
    ("code", "expected"),
    [(f"{FLD1} dee1", "1.0 - s_8"), (f"{FLD1} dec1", "s_8 + 1.0")],  # fsubrp / faddp st(1)
)
def test_fld1_pushes_one(code, expected):
    assert f"s_c = {expected};" in in_frame(f"{FLD_A} {code} {FSTP_C}")


def test_fldz_pushes_zero():
    # fldz; fcomp dword ptr [esp + 0Ch]; fnstsw ax; sahf; jbe
    text = lift.lift_row(compare_row(f"{FLDZ} d85c240c", "76"), VA)
    assert "if (0.0 <= s_4) goto" in text


def test_fxch_swaps_the_top_with_st1():
    # fld a; fld b; fxch st(1); fsubp st(1); fstp c: without the fxch it is s_8 - s_4
    assert "s_c = s_4 - s_8;" in in_frame(f"{FLD_A} {FLD_B} {FXCH_1} dee9 {FSTP_C}")


def test_fxch_swaps_the_top_with_any_register():
    # fld a; fld b; fld d; fxch st(2); fstp c three times: s_8, s_4, then s_10
    text = in_frame(f"{FLD_A} {FLD_B} {FLD_D} d9ca {FSTP_C} {FSTP_C} {FSTP_C}")
    stores = [line.strip() for line in text.splitlines() if line.strip().startswith("s_c =")]
    assert stores == ["s_c = s_8;", "s_c = s_4;", "s_c = s_10;"]


def test_fxch_with_one_value_loaded_refuses():
    with pytest.raises(lift.Unliftable, match="x87: stack read before any load"):
        in_frame(f"{FLD_A} {FXCH_1} {FSTP_C}")


def test_a_qword_fistp_keeps_its_refusal():
    with pytest.raises(lift.Unliftable, match="op: fistp"):
        in_frame(f"{FLD_A} df7c2404")


def test_a_pop_of_the_empty_stack_refuses():
    with pytest.raises(lift.Unliftable, match="x87: stack read before any load"):
        in_frame(FSTP_C)


def test_fstp_to_a_register_below_the_stack_refuses():
    # fld a; fstp st(1): nothing was loaded under a
    with pytest.raises(lift.Unliftable, match="x87: stack read before any load"):
        in_frame(f"{FLD_A} ddd9")


def test_a_stack_left_at_a_block_end_refuses():
    with pytest.raises(lift.Unliftable, match="x87: stack live across a block end"):
        in_frame(FLD_A)


# ---- holes ----

CMPSD = "a7"  # a form the converter does not take: esi, edi and the flags move
HOLED = f"b801000000 {CMPSD} b802000000 c3"  # mov eax, 1; cmpsd; mov eax, 2; ret
HOLE_AT = VA + 5


def with_holes(exe: StubExe) -> str:
    return lift.Lifter(exe, exe.rows[0], holes=True).lift()


def test_a_hole_keeps_the_lift_going():
    text = with_holes(stub_exe(HOLED))
    assert f"/* HOLE 0x{HOLE_AT:X}: op: cmpsd */" in text
    assert "return 2;" in text


def test_holes_stay_off_by_default():
    with pytest.raises(lift.Unliftable, match="op: cmpsd"):
        lift.lift_row(stub_exe(HOLED), VA)


def test_a_frame_refusal_is_never_a_hole():
    # push ebp; mov ebp, esp; pop ebp; ret
    with pytest.raises(lift.Unliftable, match="frame: ebp frame"):
        with_holes(stub_exe("55 89e5 5d c3"))


def test_a_decode_refusal_is_never_a_hole():
    # the row ends inside mov eax, imm32
    with pytest.raises(lift.Unliftable, match="decode: row does not decode to its end"):
        with_holes(stub_exe("b801"))


def test_a_jump_with_no_table_is_never_a_hole():
    with pytest.raises(lift.Unliftable, match=r"jump: indirect \(switch table\)"):
        with_holes(stub_exe(f"{table_jump()} c3"))


def test_the_mark_is_the_spelling_of_a_hole():
    assert lift.HOLE_MARK in with_holes(stub_exe(HOLED))
    assert lift.HOLE_MARK == "/* HOLE "


def test_each_register_a_hole_writes_reads_as_its_local():
    # cmpsd; mov eax, esi; ret
    text = with_holes(stub_exe(f"{CMPSD} 89f0 c3"))
    assert "int h_1000;" in text
    assert "return h_1000;" in text


def test_a_hole_that_writes_no_register_declares_nothing():
    # fldpi writes no general register: fldpi; ret, the stack left behind is its own hole
    text = with_holes(stub_exe("d9eb c3"))
    assert "op: fldpi" in text
    assert "h_" not in text


def test_the_flags_do_not_survive_a_hole():
    # cmp eax, edx; cmpsd; je +0; ret: cmpsd may not have kept what je reads, so je is a hole too
    text = with_holes(stub_exe(f"39d0 {CMPSD} 7400 c3"))
    assert "jcc: no flag source" in text
    assert "if (" not in text


def test_a_stack_left_at_a_block_end_is_a_hole():
    assert "x87: stack live across a block end" in with_holes(
        stub_exe(f"{FRAME} {FLD_A} {UNFRAME}")
    )


def test_a_hole_appears_once_when_the_row_runs_twice():
    # lea eax, [esp + 8] takes an address, so the blocks run again with the array known
    text = with_holes(stub_exe(f"{FRAME} 8d442408 {CMPSD} {UNFRAME}"))
    assert text.count(lift.HOLE_MARK) == 1


def test_a_row_with_nothing_to_refuse_has_no_hole():
    exe = stub_exe("89d0 c3")
    assert with_holes(exe) == lift.lift_row(exe, VA)


# ---- the short hint ----

STORE = "89442408"  # mov [esp + 8], eax
READ_MOVSX = "0fbf442408"  # movsx eax, word ptr [esp + 8]


def test_short_hint_types_a_slot_read_only_as_a_word():
    assert "short s_8;" in in_frame(f"{STORE} {READ_MOVSX}")


def test_one_dword_read_keeps_the_slot_as_it_was():
    # the same, then mov edx, [esp + 8]
    text = in_frame(f"{STORE} {READ_MOVSX} 8b542408")
    assert "int s_8;" in text
    assert "short" not in text


def test_a_word_load_widened_by_cwde_is_a_sign_extending_read():
    # mov ax, word ptr [esp + 8]; cwde
    assert "short s_8;" in in_frame(f"{STORE} 668b442408 98")


def test_a_plain_word_load_is_no_sign_extending_read():
    # mov ax, word ptr [esp + 8]
    assert "int s_8;" in in_frame(f"{STORE} 668b442408")


def test_a_zero_extending_read_keeps_the_slot_as_it_was():
    # movsx eax, word ptr [esp + 8]; movzx edx, word ptr [esp + 8]
    assert "int s_8;" in in_frame(f"{STORE} {READ_MOVSX} 0fb7542408")


def test_a_float_read_keeps_the_slot_as_it_was():
    # movsx eax, word ptr [esp + 8]; fild dword ptr [esp + 8]; fstp c
    assert "int s_8;" in in_frame(f"{STORE} {READ_MOVSX} db442408 {FSTP_C}")


def test_a_slot_nothing_reads_keeps_its_type():
    assert "int s_8;" in in_frame(STORE)


def test_a_slot_that_turns_out_to_be_an_array_stays_one():
    # the word read comes before lea eax, [esp + 8], which the first run has not seen yet
    text = in_frame(f"{STORE} 0fbf542408 8d442408")
    assert "char s_8[8];" in text
    assert "short" not in text


# ---- the idiom check ----

# cmp eax, edx; jne T; mov eax, 1; jmp J; T: xor eax, eax; J: ret
BOOLEAN = "39d0 7507 b801000000 eb02 31c0 c3"
BRANCH_AT = VA + 2  # the conditional jump an idiom is named at


def idioms(code: str) -> list[str]:
    exe = stub_exe(code)
    return lift.Lifter(exe, exe.rows[0]).idioms()


def test_idiom_check_names_a_boolean_helper():
    assert idioms(BOOLEAN) == [f"0x{BRANCH_AT:X}: inlined boolean helper"]
    assert f"/* IDIOM 0x{BRANCH_AT:X}: inlined boolean helper */" in lift.lift_row(
        stub_exe(BOOLEAN), VA
    )


def test_a_boolean_helper_may_write_its_values_either_way_round():
    # cmp eax, edx; jne T; xor eax, eax; jmp J; T: mov eax, 1; J: ret
    assert len(idioms("39d0 7504 31c0 eb05 b801000000 c3")) == 1


def test_two_other_constants_are_no_boolean_helper():
    # cmp eax, edx; jne T; mov eax, 2; jmp J; T: xor eax, eax; J: ret
    assert idioms("39d0 7507 b802000000 eb02 31c0 c3") == []


def test_two_registers_are_no_boolean_helper():
    # cmp eax, edx; jne T; mov eax, 1; jmp J; T: xor edx, edx; J: ret
    assert idioms("39d0 7507 b801000000 eb02 31d2 c3") == []


def test_arms_that_do_not_join_are_no_boolean_helper():
    # cmp eax, edx; jne T; mov eax, 1; ret; T: xor eax, eax; ret
    assert idioms("39d0 7506 b801000000 c3 31c0 c3") == []


@pytest.mark.parametrize(
    ("code", "name"),
    [
        ("39d0 7e02 89d0 c3", "MIN"),  # cmp eax, edx; jle +2; mov eax, edx; ret
        ("39d0 7c02 89d0 c3", "MIN"),  # jl
        ("39d0 7602 89d0 c3", "MIN"),  # jbe
        ("39d0 7d02 89d0 c3", "MAX"),  # jge
        ("39d0 7f02 89d0 c3", "MAX"),  # jg
        ("39d0 7302 89d0 c3", "MAX"),  # jae
        ("39c2 7e02 89d0 c3", "MAX"),  # cmp edx, eax; jle +2; mov eax, edx: the compare swapped
    ],
)
def test_idiom_check_names_min_and_max(code, name):
    assert idioms(code) == [f"0x{BRANCH_AT:X}: {name} written out"]


def test_a_skip_of_two_moves_is_no_min_or_max():
    # cmp eax, edx; jle +4; mov eax, edx; mov ecx, edx; ret
    assert idioms("39d0 7e04 89d0 89d1 c3") == []


def test_a_move_of_something_else_is_no_min_or_max():
    # cmp eax, edx; jle +2; mov eax, ecx; ret
    assert idioms("39d0 7e02 89c8 c3") == []


def test_an_equality_skip_is_no_min_or_max():
    # cmp eax, edx; je +2; mov eax, edx; ret
    assert idioms("39d0 7402 89d0 c3") == []


def test_a_skip_with_no_compare_is_no_min_or_max():
    # test eax, eax; jle +2; mov eax, edx; ret
    assert idioms("85c0 7e02 89d0 c3") == []


def test_idioms_change_no_code(monkeypatch):
    # a draft is its idiom comments, then what it would be with none
    named = lift.lift_row(stub_exe(BOOLEAN), VA)
    clear_caches()
    monkeypatch.setattr(lift.Lifter, "idioms", lambda self: [])
    plain = lift.lift_row(stub_exe(BOOLEAN), VA)
    first, rest = named.split("\n", 1)
    assert first.startswith("/* IDIOM ")
    assert rest == plain


def test_a_row_with_no_idiom_has_no_comment():
    assert "IDIOM" not in lift.lift_row(stub_exe("89d0 c3"), VA)


# ---- statement order ----


def test_a_counted_loop_steps_once():
    # xor eax, eax; L: inc eax; dec edx; jne L; ret
    text = lift.lift_row(stub_exe("31c0 40 4a 75fc c3"), VA)
    assert "r_edx = r_edx - 1;" in text
    assert f"if (r_edx != 0) goto L{VA + 2:X};" in text


def test_a_jump_reads_the_variable_its_register_just_became():
    # dec edx; jne L; inc eax; L: mov eax, edx; ret
    text = lift.lift_row(stub_exe("4a 7501 40 89d0 c3"), VA)
    assert text.index("r_edx = r_edx - 1;") < text.index("if (r_edx != 0) goto")


def test_an_operand_overwritten_before_the_jump_compares_a_temporary():
    # cmp eax, edx; mov eax, 5; je L; mov eax, 6; L: ret. L is a merge, so r_eax = 5 comes first.
    text = lift.lift_row(stub_exe("39d0 b805000000 7405 b806000000 c3"), VA)
    order = ("t_0 = r_eax;", "r_eax = 5;", "if (t_0 == r_edx) goto")
    assert sorted(order, key=text.index) == list(order)


def test_both_operands_of_a_compare_share_the_temporary():
    # cmp eax, eax; mov eax, 5; je L; mov eax, 6; L: ret
    text = lift.lift_row(stub_exe("39c0 b805000000 7405 b806000000 c3"), VA)
    assert "if (t_0 == t_0) goto" in text
    assert "t_1" not in text


def test_a_flag_overwritten_before_a_store_keeps_its_temporary():
    # cmp eax, edx; mov eax, [ecx]; mov [ecx], edx; je L; inc eax; L: ret
    text = lift.lift_row(stub_exe("39d0 8b01 8911 7401 40 c3"), VA)
    assert text.index("t_0 = r_eax;") < text.index("r_eax = *(int *)")
    assert "if (t_0 == r_edx) goto" in text


def test_the_fall_through_reads_the_temporary_too():
    # cmp eax, edx; mov eax, 5; je L; jb M; inc eax; L: ret; M: ret. Both jumps read one compare.
    text = lift.lift_row(stub_exe("39d0 b805000000 7403 7202 40 c3 c3"), VA)
    assert "if (t_0 == r_edx) goto" in text
    assert "((unsigned)t_0) < ((unsigned)r_edx)" in text


def test_a_flag_written_again_keeps_no_temporary():
    # cmp eax, edx; mov eax, [ecx]; mov [ecx], edx; test eax, eax; je L; inc eax; L: ret
    assert "t_0" not in lift.lift_row(stub_exe("39d0 8b01 8911 85c0 7401 40 c3"), VA)


def test_a_flag_a_call_ends_keeps_no_temporary():
    # cmp eax, edx; mov eax, [ecx]; mov [ecx], edx; call f; ret
    callee = VA + ROW_SPACING
    exe = stub_exe(f"39d0 8b01 8911 {call_to(VA + 6, callee)} c3", "b801000000 c3")
    assert "t_0" not in lift.lift_row(exe, VA)


def test_an_operand_left_in_its_variable_still_compares():
    # cmp eax, edx; mov eax, 5; je L; ret; L: ret. No merge: r_eax keeps the value compared.
    assert "if (r_eax == r_edx) goto" in lift.lift_row(stub_exe("39d0 b805000000 7401 c3 c3"), VA)


def test_a_flag_nothing_reads_keeps_no_temporary():
    # cmp eax, edx; jne L; mov eax, 5; L: ret. The compare's flags reach the fall through unread.
    text = lift.lift_row(stub_exe("39d0 7505 b805000000 c3"), VA)
    assert "r_eax = 5;" in text
    assert "t_0" not in text


def test_a_list_walk_dereferences_once():
    # mov eax, [eax]; test eax, eax; je L; inc eax; L: ret
    text = lift.lift_row(stub_exe("8b00 85c0 7401 40 c3"), VA)
    assert text.count("*(int *)") == 1
    assert "if (r_eax == 0) goto" in text


def test_a_store_to_memory_is_what_the_jump_reads():
    # mov esi, eax; dec dword ptr [esi + 4]; jne L; inc eax; L: ret
    text = lift.lift_row(stub_exe("89c6 ff4e04 7501 40 c3"), VA)
    assert text.count(" - 1") == 1


def test_a_stored_value_is_read_after_the_flush():
    # mov eax, [eax]; mov [edx], eax; inc eax; ret
    text = lift.lift_row(stub_exe("8b00 8902 40 c3"), VA)
    assert "*(int *)((char *)r_edx) = r_eax;" in text


def test_a_call_argument_is_read_after_the_flush():
    # mov edx, [edx]; call f; mov eax, edx; ret
    callee = VA + ROW_SPACING
    exe = stub_exe(f"8b12 {call_to(VA + 2, callee)} 89d0 c3", "c3")
    assert f"func_{callee:08x}(r_eax, r_edx);" in lift.lift_row(exe, VA)


# ---- readers of an overwritten name ----


def test_a_copy_outlives_the_call_that_overwrites_eax():
    # mov ebx, eax; call f; add eax, ebx; ret
    callee = VA + ROW_SPACING
    exe = stub_exe(f"89c3 {call_to(VA + 2, callee)} 01d8 c3", "b801000000 c3")
    text = lift.lift_row(exe, VA)
    assert text.index("r_ebx = r_eax;") < text.index(f"r_eax = func_{callee:08x}(")
    assert "return r_eax + r_ebx;" in text


def test_an_argument_nothing_reads_later_stays_in_the_call():
    # mov ebx, eax; call f; ret: the call reads ebx, and its own statement overwrites eax after
    callee = VA + ROW_SPACING
    exe = stub_exe(f"89c3 {call_to(VA + 2, callee)} c3", "b801000000 c3")
    assert "r_ebx =" not in lift.lift_row(exe, VA)


def test_a_copy_of_the_node_survives_the_step_to_the_next():
    # mov ecx, eax; mov eax, [eax]; mov [edx], ecx; ret
    text = lift.lift_row(stub_exe("89c1 8b00 890a c3"), VA)
    assert text.index("r_ecx = r_eax;") < text.index("r_eax = *(int *)")
    assert "*(int *)((char *)r_edx) = r_ecx;" in text


def test_a_swap_across_a_merge_goes_through_a_temporary():
    # test ebx, ebx; je L; mov ecx, eax; mov eax, edx; mov edx, ecx; L: add eax, edx; ret
    text = lift.lift_row(stub_exe("85db 7406 89c1 89d0 89ca 01d0 c3"), VA)
    assert "int t_0;" in text
    order = ("t_0 = r_edx;", "r_edx = r_eax;", "r_eax = t_0;")
    assert sorted(order, key=text.index) == list(order)


def test_a_slot_read_outlives_the_store_to_the_slot():
    # mov eax, [esp + 8]; mov [esp + 8], edx
    text = in_frame("8b442408 89542408")
    assert text.index("r_eax = s_8;") < text.index("s_8 = r_edx;")
    assert "return r_eax;" in text


def test_a_flag_that_read_a_slot_keeps_it_past_the_store():
    # mov ecx, [esp + 8]; test ecx, ecx; mov [esp + 8], edx; je +0
    text = in_frame("8b4c2408 85c9 89542408 7400")
    assert text.index("t_0 = s_8;") < text.index("s_8 = r_edx;")
    assert "if (t_0 == 0) goto" in text


def test_a_pending_push_keeps_the_value_it_pushed():
    # inc ecx; push eax; mov eax, [eax]; mov [edx], ecx; call f; ret, f taking one stack argument
    callee = VA + ROW_SPACING
    exe = stub_exe(f"41 50 8b00 890a {call_to(VA + 6, callee)} c3", "b801000000 c20400")
    text = lift.lift_row(exe, VA)
    assert text.index("t_0 = r_eax;") < text.index("r_eax = *(int *)")
    assert ", t_0);" in text


def test_a_loaded_float_keeps_the_address_it_was_loaded_from():
    # fld dword ptr [eax]; mov eax, [edx]; mov [edx], ecx; fstp c
    text = in_frame(f"d900 8b02 890a {FSTP_C}")
    assert text.index("t_0 = r_eax;") < text.index("r_eax = *(int *)")
    assert "s_c = *(float *)((char *)t_0);" in text


def test_a_float_stored_over_its_own_slot_needs_no_temporary():
    # fld a; fadd dword ptr [esp + 0Ch]; fstp a
    text = in_frame(f"{FLD_A} d844240c d95c2408")
    assert "s_8 = s_8 + s_4;" in text
    assert "t_0" not in text


def test_a_float_kept_past_the_store_to_its_slot_reads_a_float_temporary():
    # fld a; fadd dword ptr [esp + 0Ch]; fst a; fstp c
    text = in_frame(f"{FLD_A} d844240c d9542408 {FSTP_C}")
    assert "float t_0;" in text
    assert "s_c = t_0 + s_4;" in text


def test_a_flag_on_a_copy_reads_the_variable_the_copy_became():
    # mov ebx, eax; mov eax, 5; test ebx, ebx; je L; mov eax, 6; L: add eax, ebx; ret
    text = lift.lift_row(stub_exe("89c3 b805000000 85db 7405 b806000000 01d8 c3"), VA)
    assert text.index("r_ebx = r_eax;") < text.index("r_eax = 5;")
    assert "if (r_ebx == 0) goto" in text


# ---- the census ----


def test_a_cold_census_gives_the_warm_draft():
    # call B; call D; xor eax, eax; ret. Nobody reads what D leaves in eax, so D is void.
    b, d = VA + ROW_SPACING, VA + 2 * ROW_SPACING
    exe = stub_exe(f"{call_to(VA, b)} {call_to(VA + 5, d)} 31c0 c3", "c3", "b801000000 c3")
    cold = lift.lift_row(exe, VA)
    assert lift.lift_row(exe, VA) == cold
    assert f"void func_{d:08x}(void);" in cold


def test_the_census_asks_for_no_signatures():
    exe = stub_exe("c3")
    assert lift.result_used(exe) == (set(), set())


def census_file():
    return lift.CACHE_DIR / "result-used-stub.json"


@pytest.mark.parametrize(
    "bad",
    [
        '{"key": KEY, "used": [',
        '{"key": KEY, "called": []}',
        "[]",
        '{"key": KEY, "used": 1, "called": 2}',
        '{"key": KEY, "used": [[]], "called": []}',
        '{"used": [], "called": []}',
        '{"key": "of other inputs", "used": [], "called": []}',
    ],
    ids=["truncated", "wrong keys", "a list", "not lists", "unhashable", "no key", "stale"],
)
def test_a_bad_census_file_reads_as_no_census(bad):
    """Todo stale-pack-inputs: a census of other rows, names or code is none either. Without
    the key a table under a current key could be built from it."""
    callee = VA + ROW_SPACING
    exe = stub_exe(f"{call_to(VA, callee)} c3", "c3")
    census_file().write_text(bad.replace("KEY", f'"{lift.inputs_key(exe)}"'), encoding="utf-8")
    assert callee in lift.result_used(exe)[1]
    assert str(callee) in census_file().read_text(encoding="utf-8")


def test_a_census_under_the_current_key_is_read_not_built(monkeypatch):
    exe = stub_exe("c3")
    built = lift.result_used(exe)
    clear_caches()
    monkeypatch.setattr(lift, "_census", lambda _exe: pytest.fail("built again"))
    assert lift.result_used(exe) == built


class RenamedSymbols(StubSymbols):
    def c_name(self, va: int, *, data: bool = False) -> str:
        return "made_up_name" if va == VA and not data else super().c_name(va, data=data)


def test_the_inputs_key_follows_the_rows_and_their_names():
    exe = stub_exe("c3")
    longer = replace(exe.rows[0], end=exe.rows[0].end + 1)
    keys = [lift.inputs_key(e) for e in (
        exe, replace(exe, rows=(longer,)), replace(exe, symbols=RenamedSymbols()))]  # fmt: skip
    assert len(set(keys)) == 3
    assert lift.inputs_key(stub_exe("c3")) == keys[0]


@pytest.mark.parametrize("name", ["lift.py", "x86.py", "asm.py"])
def test_the_inputs_key_follows_the_decoding_code(tmp_path, monkeypatch, name):
    """x86.py decodes and says what is filler, asm.py holds the fixup index: a table or a census
    depends on them as on the lifter."""
    copies = [tmp_path / path.name for path in lift.KEY_CODE]
    for path, copy in zip(lift.KEY_CODE, copies, strict=True):
        copy.write_bytes(path.read_bytes())
    exe = stub_exe("c3")
    before = lift.inputs_key(exe)
    monkeypatch.setattr(lift, "KEY_CODE", tuple(copies))
    assert lift.inputs_key(exe) == before
    with (tmp_path / name).open("ab") as code:
        code.write(b"# a made-up change\n")
    assert lift.inputs_key(exe) != before


def test_a_failed_census_write_leaves_no_file(monkeypatch):
    def refuse(*_args):
        raise OSError("disk full")

    monkeypatch.setattr(fileio.os, "replace", refuse)
    with pytest.raises(OSError, match="disk full"):
        lift.result_used(stub_exe("c3"))
    assert list(lift.CACHE_DIR.iterdir()) == []


def test_a_failed_census_build_keeps_the_demotion_on(monkeypatch):
    def crash(*_args, **_kwargs):
        raise RuntimeError("bug")

    with monkeypatch.context() as patch:
        patch.setattr(lift.Lifter, "prepare", crash)
        with pytest.raises(RuntimeError, match="bug"):
            lift.result_used(stub_exe("c3"))
    assert lift.result_used(stub_exe("c3")) is not None


# ---- pop and add esp ----


def test_a_pop_restores_what_was_pushed():
    # mov ecx, edx; push eax; mov eax, 1; pop eax; ret
    assert "return r_eax;" in lift.lift_row(stub_exe("89d1 50 b801000000 58 c3"), VA)


def test_add_esp_moves_esp_with_a_push_pending():
    # sub esp, 10h; push eax; call f; add esp, 4; mov eax, [esp]; add esp, 10h; ret
    callee = VA + ROW_SPACING
    code = f"83ec10 50 {call_to(VA + 4, callee)} 83c404 8b0424 83c410 c3"
    text = lift.lift_row(stub_exe(code, "c3"), VA)
    assert "return s_10;" in text
    assert "s_14" not in text


def test_add_esp_drops_the_pushes_it_releases():
    # mov eax, 1; push edx; push eax; add esp, 4; pop eax; ret: the pop finds edx's value
    assert "return r_edx;" in lift.lift_row(stub_exe("b801000000 52 50 83c404 58 c3"), VA)


def test_a_pop_of_nothing_pushed_refuses():
    # mov ecx, edx; pop eax; inc eax; ret
    with pytest.raises(lift.Unliftable, match="pop: value not pushed in the block"):
        lift.lift_row(stub_exe("89d1 58 40 c3"), VA)


def test_a_pop_of_a_register_the_prologue_did_not_save_refuses():
    # mov ecx, edx; pop eax; ret
    with pytest.raises(lift.Unliftable, match="pop: value not pushed in the block"):
        lift.lift_row(stub_exe("89d1 58 c3"), VA)


def test_a_pop_of_a_saved_register_read_later_refuses():
    # push ebx; mov ebx, 1; pop ebx; mov eax, ebx; ret
    with pytest.raises(lift.Unliftable, match="pop: value not pushed in the block"):
        lift.lift_row(stub_exe("53 bb01000000 5b 89d8 c3"), VA)


def test_epilogue_pops_restore_nothing_the_draft_shows():
    # push ebx; push ecx; mov eax, 1; pop ecx; pop ebx; ret
    assert "return 1;" in lift.lift_row(stub_exe("53 51 b801000000 59 5b c3"), VA)


def test_an_epilogue_may_end_in_a_tail_jump():
    # push esi; mov eax, 1; pop esi; jmp g
    callee = VA + ROW_SPACING
    jump = "e9" + (callee - (VA + 12)).to_bytes(4, "little", signed=True).hex()
    assert f"func_{callee:08x}(" in lift.lift_row(stub_exe(f"56 b801000000 5e {jump}", "c3"), VA)


# ---- cdq ----


def test_cdq_reaches_the_divide():
    # cdq; idiv ecx; ret
    assert "return r_eax / r_ecx;" in lift.lift_row(stub_exe("99 f7f9 c3"), VA)


def test_a_sign_made_by_sar_reaches_the_divide():
    # mov edx, eax; sar edx, 31; idiv ecx; ret
    assert "return r_eax / r_ecx;" in lift.lift_row(stub_exe("89c2 c1fa1f f7f9 c3"), VA)


@pytest.mark.parametrize(
    "code",
    [
        "99 31d0 29d0 c3",  # cdq; xor eax, edx; sub eax, edx; ret: abs
        "89c2 c1fa1f 01d0 c3",  # mov edx, eax; sar edx, 31; add eax, edx; ret
        "99 8911 c3",  # cdq; mov [ecx], edx; ret
        "99 85c9 7401 41 f7f9 c3",  # cdq; test ecx, ecx; je L; inc ecx; L: idiv ecx; ret
    ],
    ids=["abs", "sar", "store", "merge"],
)
def test_only_a_divide_reads_a_cdq(code):
    with pytest.raises(lift.Unliftable, match="op: cdq"):
        lift.lift_row(stub_exe(code), VA)


def test_a_power_of_two_divide_by_two_lifts():
    # mov edx, eax; sar edx, 31; sub eax, edx; sar eax, 1; ret
    assert "return r_eax / 2;" in lift.lift_row(stub_exe("89c2 c1fa1f 29d0 d1f8 c3"), VA)


def test_a_power_of_two_divide_by_two_after_cdq_lifts():
    # cdq; sub eax, edx; sar eax, 1; ret
    assert "return r_eax / 2;" in lift.lift_row(stub_exe("99 29d0 d1f8 c3"), VA)


def test_a_power_of_two_sub_with_no_closing_sar_refuses():
    # mov edx, eax; sar edx, 31; sub eax, edx; ret
    with pytest.raises(lift.Unliftable, match="op: cdq"):
        lift.lift_row(stub_exe("89c2 c1fa1f 29d0 c3"), VA)


def test_a_power_of_two_sub_then_another_count_refuses():
    # mov edx, eax; sar edx, 31; sub eax, edx; sar eax, 2; ret
    with pytest.raises(lift.Unliftable, match="op: cdq"):
        lift.lift_row(stub_exe("89c2 c1fa1f 29d0 c1f802 c3"), VA)


def test_a_power_of_two_divide_by_four_lifts():
    # mov edx, eax; sar edx, 31; shl edx, 2; sbb eax, edx; sar eax, 2; ret
    assert "return r_eax / 4;" in lift.lift_row(stub_exe("89c2 c1fa1f c1e202 19d0 c1f802 c3"), VA)


def test_a_power_of_two_divide_by_sixteen_lifts():
    # mov edx, eax; sar edx, 31; shl edx, 4; sbb eax, edx; sar eax, 4; ret
    assert "return r_eax / 16;" in lift.lift_row(stub_exe("89c2 c1fa1f c1e204 19d0 c1f804 c3"), VA)


def test_a_power_of_two_divide_after_cdq_lifts():
    # cdq; shl edx, 2; sbb eax, edx; sar eax, 2; ret
    assert "return r_eax / 4;" in lift.lift_row(stub_exe("99 c1e202 19d0 c1f802 c3"), VA)


@pytest.mark.parametrize(
    ("code", "text"),
    [
        # mov ecx, ebx; sar ecx, 31; sub ebx, ecx; sar ebx, 1; mov eax, ebx; ret
        ("89d9 c1f91f 29cb d1fb 89d8 c3", "return r_ebx / 2;"),
        # mov ecx, ebx; sar ecx, 31; shl ecx, 3; sbb ebx, ecx; sar ebx, 3; mov eax, ebx; ret
        ("89d9 c1f91f c1e103 19cb c1fb03 89d8 c3", "return r_ebx / 8;"),
    ],
    ids=["sub", "sbb"],
)
def test_a_power_of_two_divide_in_other_registers_lifts(code, text):
    assert text in lift.lift_row(stub_exe(code), VA)


def test_a_power_of_two_divide_of_a_load_lifts():
    # mov eax, [eax]; mov edx, eax; sar edx, 31; shl edx, 3; sbb eax, edx; sar eax, 3; ret
    text = lift.lift_row(stub_exe("8b00 89c2 c1fa1f c1e203 19d0 c1f803 c3"), VA)
    assert "return (*(int *)((char *)r_eax)) / 8;" in text  # a load prints as every load does


@pytest.mark.parametrize(
    ("code", "reason"),
    [
        # mov edx, eax; sar edx, 31; shl edx, 2; sbb eax, edx; sar eax, 3; ret
        ("89c2 c1fa1f c1e202 19d0 c1f803 c3", "op: sbb"),
        # mov edx, eax; sar edx, 31; shl edx, 2; test eax, eax; sbb eax, edx; sar eax, 2; ret
        ("89c2 c1fa1f c1e202 85c0 19d0 c1f802 c3", "op: sbb"),
        # mov edx, eax; sar edx, 31; shl edx, 2; mov eax, edx; ret
        ("89c2 c1fa1f c1e202 89d0 c3", "op: cdq"),
        # mov ecx, ebx; sar ecx, 31; shl ecx, 2; sbb ebx, ecx; sar ebx, 3; mov eax, ebx; ret
        ("89d9 c1f91f c1e102 19cb c1fb03 89d8 c3", "op: sbb"),
    ],
    ids=["another-count", "flags-between", "shifted-sign-read", "ebx-another-count"],
)
def test_a_power_of_two_partial_form_refuses(code, reason):
    with pytest.raises(lift.Unliftable, match=reason):
        lift.lift_row(stub_exe(code), VA)


def test_a_power_of_two_shifted_cdq_is_no_dividend():
    # cdq; shl edx, 2; idiv ecx; ret
    with pytest.raises(lift.Unliftable, match="idiv: dividend is not a cdq of eax"):
        lift.lift_row(stub_exe("99 c1e202 f7f9 c3"), VA)


def test_a_power_of_two_sub_in_other_registers_with_no_sar_keeps_its_text():
    # mov ecx, ebx; sar ecx, 31; sub ebx, ecx; mov eax, ebx; ret
    text = lift.lift_row(stub_exe("89d9 c1f91f 29cb 89d8 c3"), VA)
    assert "return r_ebx - (r_ebx >> 31);" in text


# ---- low parts ----


def test_a_low_read_of_a_wide_value_narrows_it():
    # call f; test al, al; sete al; ret
    callee = VA + ROW_SPACING
    exe = stub_exe(f"{call_to(VA, callee)} 84c0 0f94c0 c3", "b801000000 c3")
    assert "((unsigned char)r_eax) == 0" in lift.lift_row(exe, VA)


def test_a_word_read_of_a_wide_value_narrows_it():
    # mov eax, edx; cmp ax, 5; je +0; ret
    assert "if (((short)r_edx) == 5) goto" in lift.lift_row(stub_exe("89d0 6683f805 7400 c3"), VA)


def test_a_low_read_of_a_narrow_parameter_is_the_parameter():
    # test al, al; je +0; ret
    assert "if (r_eax == 0) goto" in lift.lift_row(stub_exe("84c0 7400 c3"), VA)


def test_a_low_read_of_a_constant_is_the_constant():
    # mov eax, 5; mov [edx], al; ret
    assert "((char *)r_edx) = 5;" in lift.lift_row(stub_exe("b805000000 8802 c3"), VA)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("89d0 0fb6c8 89c8 c3", "return (unsigned char)r_edx;"),  # movzx ecx, al
        ("89d0 0fbec8 89c8 c3", "return (signed char)r_edx;"),  # movsx ecx, al
        ("89d0 98 c3", "return (short)r_edx;"),  # cwde
    ],
)
def test_a_widening_read_casts_once(code, expected):
    # mov eax, edx; <widen>; ret
    assert expected in lift.lift_row(stub_exe(code), VA)


# ---- flags ----


@pytest.mark.parametrize(
    ("jump", "expected"),
    [
        ("77", "((unsigned)t_0) > ((unsigned)r_edx)"),  # ja
        ("72", "((unsigned)t_0) < ((unsigned)r_edx)"),  # jb
        ("74", "t_0 == r_edx"),  # je
        ("7c", "t_0 < r_edx"),  # jl
    ],
    ids=["ja", "jb", "je", "jl"],
)
def test_a_jump_after_a_sub_compares_its_operands(jump, expected):
    # sub eax, edx; j<cc> +0; ret
    assert f"if ({expected}) goto" in lift.lift_row(stub_exe(f"29d0 {jump}00 c3"), VA)


def test_a_sub_of_memory_keeps_its_result():
    # sub [ecx], edx; je +0; ret: the first operand is gone by the jump
    assert "if ((*(int *)((char *)r_ecx)) == 0) goto" in lift.lift_row(stub_exe("2911 7400 c3"), VA)


@pytest.mark.parametrize(
    "code",
    [
        "01d0 7700 c3",  # add eax, edx; ja +0; ret
        "01d0 7200 c3",  # add eax, edx; jb +0; ret
        "40 7600 c3",  # inc eax; jbe +0; ret: inc keeps the carry of whatever came before
        "2911 7700 c3",  # sub [ecx], edx; ja +0; ret
        "01d0 0f92c0 c3",  # add eax, edx; setb al; ret
    ],
    ids=["add ja", "add jb", "inc jbe", "sub memory", "add setb"],
)
def test_an_unsigned_condition_on_a_result_refuses(code):
    with pytest.raises(lift.Unliftable, match="jcc: carry of a result"):
        lift.lift_row(stub_exe(code), VA)


def test_an_unsigned_condition_on_a_test_reads_no_carry():
    # test eax, eax; ja +0; ret: test clears the carry, so this is a compare with zero
    assert "if (((unsigned)r_eax) > 0) goto" in lift.lift_row(stub_exe("85c0 7700 c3"), VA)


def test_not_changes_no_flag():
    # cmp eax, edx; not ecx; je +0; ret
    assert "if (r_eax == r_edx) goto" in lift.lift_row(stub_exe("39d0 f7d1 7400 c3"), VA)


def test_a_xor_of_a_register_with_itself_sets_the_flags():
    # cmp eax, edx; xor ecx, ecx; je +0; ret: the jump is always taken
    assert "if (0 == 0) goto" in lift.lift_row(stub_exe("39d0 31c9 7400 c3"), VA)


# ---- compares and constants ----


def compare_global(opcode: str, imm: str, jump: str) -> str:
    """`cmp <width> ptr [D], imm; j<cc> +0; ret`, with a fixup on the displacement."""
    field = VA + len(bytes.fromhex(opcode))
    disp = FLOAT_GLOBAL.to_bytes(FIELD_SIZE, "little").hex()
    code = f"{opcode} {disp} {imm} {jump}00 c3"
    return lift.lift_row(stub_exe(code, fixups=(data_fixup(field, FLOAT_GLOBAL),)), VA)


BYTE_COMPARE = "803d"
WORD_COMPARE = "66813d"
SHORT_WORD_COMPARE = "66833d"


@pytest.mark.parametrize(
    ("opcode", "imm", "jump", "read", "expected"),
    [
        (BYTE_COMPARE, "ff", "74", "signed char", "== -1"),  # je: a compare that can be true
        (BYTE_COMPARE, "ff", "7c", "signed char", "< -1"),  # jl
        (BYTE_COMPARE, "80", "72", "unsigned char", "< 128"),  # jb: no sign extension first
        (BYTE_COMPARE, "ff", "77", "unsigned char", "> 255"),  # ja
        (WORD_COMPARE, "0080", "73", "unsigned short", ">= 32768"),  # jae
        (WORD_COMPARE, "ffff", "75", "short", "!= -1"),  # jne
        (SHORT_WORD_COMPARE, "ff", "74", "short", "== -1"),  # je, the immediate sign-extended
        (SHORT_WORD_COMPARE, "ff", "76", "unsigned short", "<= 65535"),  # jbe, the same
    ],
)
def test_a_narrow_compare_reads_memory_as_its_condition_does(opcode, imm, jump, read, expected):
    text = compare_global(opcode, imm, jump)
    assert f"*({read} *)" in text
    assert f" {expected}) goto" in text


def test_a_setcc_is_the_condition_of_its_compare():
    # cmp byte ptr [D], 80h; setb al; and eax, 0FFh; ret
    disp = FLOAT_GLOBAL.to_bytes(FIELD_SIZE, "little").hex()
    code = f"803d {disp} 80 0f92c0 {MASK_EAX} c3"
    text = lift.lift_row(stub_exe(code, fixups=(data_fixup(VA + 2, FLOAT_GLOBAL),)), VA)
    assert "*(unsigned char *)" in text
    assert " < 128;" in text


def test_a_dword_compare_keeps_its_read():
    # cmp dword ptr [D], 5; jb +0; ret
    disp = FLOAT_GLOBAL.to_bytes(FIELD_SIZE, "little").hex()
    code = f"833d {disp} 05 7200 c3"
    text = lift.lift_row(stub_exe(code, fixups=(data_fixup(VA + 2, FLOAT_GLOBAL),)), VA)
    assert "*(int *)" in text


def test_a_byte_register_compare_keeps_the_whole_immediate():
    # mov eax, edx; cmp al, 0FFh; je +0; ret
    assert "((unsigned char)r_edx) == 255" in lift.lift_row(stub_exe("89d0 3cff 7400 c3"), VA)


def test_a_word_register_compare_is_a_signed_immediate():
    # mov eax, edx; cmp ax, 0FFFFh; je +0; ret
    assert "((short)r_edx) == -1" in lift.lift_row(stub_exe("89d0 6683f8ff 7400 c3"), VA)


def test_a_large_negative_compare_stays_signed():
    # cmp eax, -5000; jl +0; ret
    assert "if (r_eax < -5000) goto" in lift.lift_row(stub_exe("3d78ecffff 7c00 c3"), VA)


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (5, "5"),
        (-1, "-1"),
        (-5000, "-5000"),
        (0xFFFFEC78, "-5000"),
        (65535, "65535"),
        (0x10000, "0x10000"),
        (0x7FFFFFFF, "0x7fffffff"),
        (-0x7FFFFFFF, "-2147483647"),
        (-0x80000000, "(-2147483647 - 1)"),
        (0x80000000, "(-2147483647 - 1)"),
    ],
)
def test_a_constant_prints_as_its_signed_value(value, text):
    assert lift.const(value).text == text


# ---- parameter types ----


@pytest.mark.parametrize(
    "code",
    [
        "88c2 8b08 c3",  # mov dl, al; mov ecx, [eax]; ret
        "88c2 8908 c3",  # mov dl, al; mov [eax], ecx; ret
        "88c2 8b0c82 c3",  # mov dl, al; mov ecx, [edx + eax*4]; ret
        "88c2 8d4801 c3",  # mov dl, al; lea ecx, [eax + 1]; ret
        "84c0 7402 8b00 c3",  # test al, al; je L; mov eax, [eax]; L: ret
        "84c0 7402 89d0 8b00 c3",  # test al, al; je L; mov eax, edx; L: mov eax, [eax]; ret
    ],
    ids=["base", "store base", "index", "lea", "next block", "one path written"],
)
def test_a_parameter_read_whole_anywhere_stays_wide(code):
    assert "int r_eax" in lift.lift_row(stub_exe(code), VA)


def test_a_parameter_written_before_a_later_block_stays_narrow():
    # test al, al; je L; ret; L: mov eax, 1; mov eax, [eax]; ret
    assert "unsigned char r_eax" in lift.lift_row(stub_exe("84c0 7401 c3 b801000000 8b00 c3"), VA)


def test_a_loop_of_narrow_reads_stays_narrow():
    # L: test al, al; jne L; ret
    assert "unsigned char r_eax" in lift.lift_row(stub_exe("84c0 75fc c3"), VA)


def test_a_word_parameter_takes_its_sign_from_its_own_reads():
    # movsx eax, ax; movzx ecx, dx; add eax, ecx; ret
    text = lift.lift_row(stub_exe("0fbfc0 0fb7ca 01c8 c3"), VA)
    assert "(short r_eax, unsigned short r_edx)" in text


# ---- what the excepts let through ----

BUGS = (AttributeError, StopIteration, RecursionError)


@pytest.mark.parametrize("bug", BUGS)
def test_a_bug_in_a_callee_is_no_unknown_signature(monkeypatch, bug):
    callee = VA + ROW_SPACING
    exe = stub_exe(f"{call_to(VA, callee)} c3", "c3")
    signature = lift.Lifter.signature

    def broken(self):
        if self.row.start == callee:
            raise bug("bug")
        return signature(self)

    monkeypatch.setattr(lift.Lifter, "signature", broken)
    with pytest.raises(bug):
        lift.Lifter(exe, exe.rows[0]).callee(callee)


@pytest.mark.parametrize("bug", BUGS)
def test_a_bug_in_a_row_is_no_shorter_census(monkeypatch, bug):
    def broken(*_args, **_kwargs):
        raise bug("bug")

    monkeypatch.setattr(lift.Lifter, "prepare", broken)
    with pytest.raises(bug):
        lift.result_used(stub_exe("c3"))


def test_a_row_the_census_cannot_read_is_left_out():
    # the bad row refuses, and the row beside it still counts
    callee = VA + 2 * ROW_SPACING
    exe = stub_exe(BAD_ROW, f"{call_to(VA + ROW_SPACING, callee)} c3", "c3")
    assert lift.result_used(exe)[1] == {callee}


# ---- a row that calls itself ----


def test_a_recursive_row_is_declared_by_its_definition_alone():
    # test al, al; je +5; call self; ret
    text = lift.lift_row(stub_exe(f"84c0 7405 {call_to(VA + 4, VA)} c3"), VA)
    assert f"func_{VA:08x}(r_eax);" in text
    assert text.count(f"func_{VA:08x}(") == 2  # the definition and the call, no prototype


def test_another_callee_keeps_its_prototype():
    # call f; ret
    callee = VA + ROW_SPACING
    text = lift.lift_row(stub_exe(f"{call_to(VA, callee)} c3", "b801000000 c3"), VA)
    assert f"int func_{callee:08x}(void);" in text


# ---- one argument count per callee (E1151) ----


def arities(text: str, name: str) -> set[int]:
    """The argument count at every `name(` in `text`: the prototype, the definition and each
    call. E1151 is a call whose count differs from the declaration in scope, so a set of one
    member means the draft has none."""
    counts = set()
    for m in re.finditer(rf"\b{re.escape(name)}\(", text):
        depth, commas, k = 1, 0, m.end()
        while depth:
            ch = text[k]
            depth += (ch == "(") - (ch == ")")
            commas += ch == "," and depth == 1
            k += 1
        inside = text[m.end() : k - 1].strip()
        counts.add(0 if inside in ("", "void") else commas + 1)
    return counts


COUNTED = VA + ROW_SPACING  # the callee of every one-count row
ADD_ARGS = "01d0 c3"  # add eax, edx; ret
# mov eax, 1; mov edx, 2; call C; mov ecx, eax; mov eax, 5; mov edx, 6; call C;
# add eax, ecx; ret (ecx holds the first result across the second call)
LATER_SITE = (
    f"b801000000 ba02000000 {call_to(VA + 10, COUNTED)} 89c1 b805000000 ba06000000"
    f" {call_to(VA + 27, COUNTED)} 01c8 c3"
)
ONE_COUNT_ROWS: dict[str, tuple[str, ...]] = {
    "later_site": (LATER_SITE, ADD_ARGS),
    # mov ecx, 7; mov eax, 1; mov edx, 2; call C; mov edx, 6; call C; add eax, ecx; ret
    # (ecx is loaded before the first call to survive both)
    "first_site": (
        f"b907000000 b801000000 ba02000000 {call_to(VA + 15, COUNTED)} ba06000000"
        f" {call_to(VA + 25, COUNTED)} 01c8 c3",
        ADD_ARGS,
    ),
    "unknown_callee": (LATER_SITE, BAD_ROW),  # the later_site caller; the callee's Sig is None
    # test eax, eax; je L; mov ebx, eax; dec eax; call self; add eax, ebx; L: ret
    "row_itself": (f"85c0 740a 89c3 48 {call_to(VA + 7, VA)} 01d8 c3",),
}


def one_count_exe(name: str) -> StubExe:
    return stub_exe(*ONE_COUNT_ROWS[name])


def test_one_count_when_a_later_site_holds_a_register_across_the_call():
    text = lift.lift_row(one_count_exe("later_site"), VA)
    assert arities(text, f"func_{COUNTED:08x}") == {2}
    assert f"func_{COUNTED:08x}(1, 2)" in text
    assert f"func_{COUNTED:08x}(5, 6)" in text
    assert f"int func_{VA:08x}(void)" in text  # no invented r_ebx parameter


def test_one_count_when_the_first_site_holds_a_register_across_the_call():
    text = lift.lift_row(one_count_exe("first_site"), VA)
    assert arities(text, f"func_{COUNTED:08x}") == {2}


def test_one_count_kept_where_every_site_agrees():
    # mov edx, 1; call C; mov edx, 2; call C; ret, with C `mov eax, 1; ret` (no arguments)
    caller = f"ba01000000 {call_to(VA + 5, COUNTED)} ba02000000 {call_to(VA + 15, COUNTED)} c3"
    text = lift.lift_row(stub_exe(caller, "b801000000 c3"), VA)
    assert f"int func_{COUNTED:08x}(int, int);" in text
    assert arities(text, f"func_{COUNTED:08x}") == {2}


def test_one_count_for_an_unknown_callee_is_the_fewest_a_site_shows():
    text = lift.lift_row(one_count_exe("unknown_callee"), VA)
    assert arities(text, f"func_{COUNTED:08x}") == {2}


def test_one_count_reaches_a_tail_jump():
    # mov eax, 1; mov edx, 2; call C; mov ebx, eax; mov eax, 5; mov edx, 6; jmp C
    tail = "e9" + call_to(VA + 27, COUNTED)[2:]
    caller = f"b801000000 ba02000000 {call_to(VA + 10, COUNTED)} 89c3 b805000000 ba06000000 {tail}"
    text = lift.lift_row(stub_exe(caller, ADD_ARGS), VA)
    assert arities(text, f"func_{COUNTED:08x}") == {2}
    assert f"return func_{COUNTED:08x}(5, 6);" in text


def test_one_count_for_a_call_to_the_row_itself_is_the_definition_count():
    text = lift.lift_row(one_count_exe("row_itself"), VA)
    assert len(arities(text, f"func_{VA:08x}")) == 1  # the definition and the call


def test_one_count_for_a_stack_argument_callee_is_four_registers_and_its_stack():
    # push 1; call C; push 2; call C; ret, with C `mov eax, 1; ret 4`
    caller = f"6a01 {call_to(VA + 2, COUNTED)} 6a02 {call_to(VA + 9, COUNTED)} c3"
    text = lift.lift_row(stub_exe(caller, "b801000000 c20400"), VA)
    assert arities(text, f"func_{COUNTED:08x}") == {5}


# ---- slot widths ----


@pytest.mark.parametrize(
    "code",
    [
        "88442408 8b442408",  # mov byte ptr [esp + 8], al; mov eax, [esp + 8]
        "6689442408 8b442408",  # mov word ptr [esp + 8], ax; mov eax, [esp + 8]
        f"{FLD_A} dd442408 {FSTP_C} {FSTP_C}",  # fld dword, then fld qword, of the slot at 8
    ],
    ids=["byte", "word", "float"],
)
def test_a_slot_read_wider_than_its_declaration_refuses(code):
    with pytest.raises(lift.Unliftable, match="stack: slot read at two widths"):
        in_frame(code)


def test_a_slot_read_narrower_than_its_declaration_keeps_it():
    # mov [esp + 8], eax; movzx eax, byte ptr [esp + 8]
    assert "int s_8;" in in_frame("89442408 0fb6442408")


def test_the_short_hint_covers_a_word_read_of_a_byte_store():
    # mov byte ptr [esp + 8], al; movsx eax, word ptr [esp + 8]
    assert "short s_8;" in in_frame(f"88442408 {READ_MOVSX}")


def test_a_saved_register_is_no_local():
    # push ebx; mov eax, [esp]; pop ebx; ret
    with pytest.raises(lift.Unliftable, match="stack: saved register slot"):
        lift.lift_row(stub_exe("53 8b0424 5b c3"), VA)


def test_a_store_to_a_saved_register_refuses():
    # push ebx; mov [esp], eax; pop ebx; ret
    with pytest.raises(lift.Unliftable, match="stack: saved register slot"):
        lift.lift_row(stub_exe("53 890424 5b c3"), VA)


# ---- shapes no Tier 1 row has ----


def test_a_jump_to_the_first_block_has_its_label():
    # L: dec eax; jne L; ret
    text = lift.lift_row(stub_exe("48 75fd c3"), VA)
    assert f"L{VA:X}:;" in text
    assert text.index(f"L{VA:X}:;") < text.index("r_eax = r_eax - 1;")
    assert f"if (r_eax != 0) goto L{VA:X};" in text


def test_a_first_block_nothing_jumps_to_has_no_label():
    assert f"L{VA:X}" not in lift.lift_row(stub_exe("89d0 c3"), VA)


@pytest.mark.parametrize(
    "code",
    ["29c4 c3", "01cc c3"],  # sub esp, eax; ret and add esp, ecx; ret
    ids=["sub", "add"],
)
def test_esp_moved_by_a_register_refuses(code):
    with pytest.raises(lift.Unliftable, match="stack: esp moved by a register"):
        lift.lift_row(stub_exe(code), VA)


def test_a_lea_with_a_fixup_on_a_zero_field_is_no_filler():
    # lea eax, [eax + D]; ret, the field holding 0 until the loader relocates it
    exe = stub_exe("8d8000000000 c3", fixups=(data_fixup(VA + DISP32_OFFSET, FLOAT_GLOBAL),))
    assert f"D_{FLOAT_GLOBAL:08x}" in lift.lift_row(exe, VA)


def test_a_table_with_a_gap_is_no_table():
    target = VA + JUMP_SIZE
    exe = with_table(stub_exe(f"{table_jump()} c3"), (target, target, target), VA)
    gap = TABLE_AT + FIELD_SIZE
    kept = tuple(fixup for fixup in exe.fixups if fixup.src_va != gap)
    with pytest.raises(lift.Unliftable, match=r"jump: indirect \(switch table\)"):
        lift.lift_row(StubExe(exe.flat, exe.rows, kept, exe.symbols), VA)


def test_neg_of_a_negative_constant_is_c():
    # mov eax, -5; neg eax; ret
    assert "return -(-5);" in lift.lift_row(stub_exe("b8fbffffff f7d8 c3"), VA)


class TrailingSymbols(StubSymbols):
    def c_name(self, va: int, *, data: bool = False) -> str:
        return super().c_name(va, data=data) + "_"


def test_the_address_of_a_function_names_the_function_a_call_names():
    # mov eax, offset g; ret, g's symbol carrying the runtime's trailing underscore
    callee = VA + ROW_SPACING
    exe = stub_exe("b800000000 c3", "c3", fixups=(data_fixup(VA + 1, callee),))
    text = lift.lift_row(StubExe(exe.flat, exe.rows, exe.fixups, TrailingSymbols()), VA)
    assert f"return (int)func_{callee:08x};" in text
    assert f"func_{callee:08x}_" not in text


# ---- filler ----


def test_filler_in_any_register_reads_nothing():
    # mov ebx, ebx; lea ecx, [ecx + 0]; nop; mov eax, edx; ret. Read as code, ecx is an argument.
    exe = stub_exe("89db 8d4900 90 89d0 c3")
    assert lift.Lifter(exe, exe.rows[0]).signature().nregs == 2


# ---- the verb ----


def test_the_verb_lifts_no_data_in_code_row(monkeypatch, capsys):
    exe = with_table(stub_exe(f"{table_jump()} c3"), (VA + JUMP_SIZE,), VA)
    monkeypatch.setattr(batch, "load_exe_inputs", lambda *_args, **_kwargs: exe)
    assert main(["lift", "stub", f"0x{TABLE_AT:08X}"]) == 2
    assert "data-in-code" in capsys.readouterr().err


# ---- the argument registers at each call (attempt asm, 07.1-05, D-05) ----

RETURNS = "b807000000 c3"  # mov eax, 7; ret
CALLEE = VA + ROW_SPACING
MOV_EAX_5 = "b805000000"
MOV_EAX_SIZE = 5
TAKES_EAX = "89c2 c3"  # mov edx, eax; ret: one argument, void


def notes_of(exe: StubExe) -> dict[int, str]:
    return lift.call_notes(exe, exe.rows[0])


def test_call_notes_show_the_argument_registers():
    # mov eax, 5; mov edx, ebx; call; ret
    call_at = VA + MOV_EAX_SIZE + 2
    exe = stub_exe(f"{MOV_EAX_5} 89da {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "eax=5 edx=r_ebx"}


def test_call_notes_show_a_value_before_the_call_names_it():
    # mov ebx, [D]; call; mov eax, ebx; ret: ebx is read after the call, so the call's own flush
    # turns the load into r_ebx, and the note must show the load
    call_at = VA + 6
    exe = stub_exe(f"8b1d00800000 {call_to(call_at, CALLEE)} 89d8 c3", "c3",
                   fixups=(data_fixup(VA + DISP32_OFFSET, TABLE_VA),))  # fmt: skip
    assert notes_of(exe)[call_at].endswith(f"ebx=*(int *)((D_{TABLE_VA:08x}))")


def test_call_notes_leave_out_an_unknown_register():
    # mov eax, 5; call C; call D; ret: eax is gone after the first call, and nothing else was
    # known. C takes eax and D takes nothing, so each callee's sites agree on its count.
    first = VA + MOV_EAX_SIZE
    second = first + 5
    takes_nothing = CALLEE + ROW_SPACING
    code = f"{MOV_EAX_5} {call_to(first, CALLEE)} {call_to(second, takes_nothing)} c3"
    assert notes_of(stub_exe(code, TAKES_EAX, "c3")) == {first: "eax=5"}


def test_call_notes_drop_eax_a_callee_without_arguments_never_reads():
    """The callee takes nothing and its sites show 1 and 0: its own count, 0, is the one count,
    so eax loaded before the first call is no argument and gets no note (the E1151 over-count)."""
    # mov eax, 5; call C; call C; ret, with C `ret`
    first = VA + MOV_EAX_SIZE
    code = f"{MOV_EAX_5} {call_to(first, CALLEE)} {call_to(first + 5, CALLEE)} c3"
    assert notes_of(stub_exe(code, "c3")) == {}


def test_call_notes_leave_out_a_register_the_lifter_only_named():
    """edx is a variable for the merge below, so the entry block holds its name too. Nothing
    wrote it and nothing reads it at the call: `edx=r_edx` would be read as a value."""
    # mov eax, 1; call; mov edx, 2; test eax, eax; je M; mov edx, 3; M: mov eax, edx; ret
    call_at = VA + MOV_EAX_SIZE
    code = f"b801000000 {call_to(call_at, CALLEE)} ba02000000 85c0 7405 ba03000000 89d0 c3"
    assert notes_of(stub_exe(code, RETURNS)) == {call_at: "eax=1"}


def test_call_notes_survive_a_hole():
    # mov eax, 5; bswap eax (no such step: a hole); mov edx, 7; call; ret
    hole_at = VA + MOV_EAX_SIZE
    call_at = hole_at + 2 + MOV_EAX_SIZE
    exe = stub_exe(f"{MOV_EAX_5} 0fc8 ba07000000 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: f"eax=h_{hole_at:x} edx=7"}


def test_call_notes_show_a_call_the_lifter_refuses():
    # mov eax, 5; call ebx; ret: an indirect call is a hole, and its registers are still known
    call_at = VA + MOV_EAX_SIZE
    assert notes_of(stub_exe(f"{MOV_EAX_5} ffd3 c3")) == {call_at: "eax=5"}


def test_call_notes_keep_what_came_before_a_refusal():
    """A refusal outside any one instruction ends the run: `cdq` falling into a merge."""
    # mov eax, 5; call; test eax, eax; je M; cdq; M: mov eax, edx; ret
    call_at = VA + MOV_EAX_SIZE
    code = f"{MOV_EAX_5} {call_to(call_at, CALLEE)} 85c0 7401 99 89d0 c3"
    exe = stub_exe(code, RETURNS)
    with pytest.raises(lift.Unliftable, match="op: cdq"):
        lift.Lifter(exe, exe.rows[0], holes=True).lift()
    assert notes_of(exe)[call_at].startswith("eax=5")


def test_call_notes_are_empty_for_a_row_that_cannot_start():
    # push ebp; mov ebp, esp; mov eax, 5; call; pop ebp; ret
    call_at = VA + 3 + MOV_EAX_SIZE
    exe = stub_exe(f"55 89e5 {MOV_EAX_5} {call_to(call_at, CALLEE)} 5d c3", "c3")
    assert notes_of(exe) == {}


def test_call_notes_are_empty_for_a_data_in_code_row():
    """Its bytes only happen to decode, as the `lift` verb knows."""
    call_at = VA + MOV_EAX_SIZE
    exe = stub_exe(f"{MOV_EAX_5} {call_to(call_at, CALLEE)} c3", "c3")
    data_row = replace(exe.rows[0], kind=KIND_DATA_IN_CODE)
    assert lift.call_notes(exe, data_row) == {}


@pytest.mark.parametrize("cache", [None, "{"], ids=["absent", "truncated"])
def test_call_notes_never_build_the_census(monkeypatch, cache):
    """A live session must not walk every row of the EXE, nor write under CACHE_DIR."""
    if cache is not None:
        census_file().write_text(cache, encoding="utf-8")
    before = sorted(path.name for path in lift.CACHE_DIR.iterdir())

    def no_census(_exe):
        raise AssertionError("call_notes built the census")

    monkeypatch.setattr(lift, "_census", no_census)
    call_at = VA + MOV_EAX_SIZE
    exe = stub_exe(f"{MOV_EAX_5} {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "eax=5"}
    assert sorted(path.name for path in lift.CACHE_DIR.iterdir()) == before
    assert lift._BUILDING == set()


def test_call_notes_let_a_fault_through(monkeypatch):
    """Only the lifter's refusal is an answer: a fault is cmd_asm's to report."""
    def fault(_self):
        raise KeyError("made-up")

    monkeypatch.setattr(lift.Lifter, "lift", fault)
    exe = stub_exe("c3")
    with pytest.raises(KeyError):
        notes_of(exe)
    assert lift._BUILDING == set()


# ---- a note prints the width written (07.1-05 review, WR-01) ----

MOV_EAX_1234 = "b834120000"
MOV_AL_5 = "b005"


@pytest.mark.parametrize(
    ("write", "name"),
    [(MOV_AL_5, "al"), ("66ba0500", "dx"), ("b305", "bl"), ("66b90500", "cx")],
    ids=["al", "dx", "bl", "cx"],
)
def test_call_notes_print_a_narrow_write_at_its_width(write, name):
    """The rest of the register is whatever it held, so the full name would state a false value."""
    call_at = VA + len(bytes.fromhex(write))
    exe = stub_exe(f"{write} {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe)[call_at].split()[-1] == f"{name}=5"


def test_call_notes_print_a_byte_written_over_a_known_register_at_its_width():
    # mov eax, 1234h; mov al, 5; call; ret: the machine holds 0x1205
    call_at = VA + MOV_EAX_SIZE + 2
    exe = stub_exe(f"{MOV_EAX_1234} {MOV_AL_5} {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "al=5"}


def test_call_notes_print_a_word_load_at_its_width():
    # mov dx, [eax]; call; ret
    call_at = VA + 3
    exe = stub_exe(f"668b10 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "eax=r_eax dx=*(unsigned short *)((char *)r_eax)"}


def test_call_notes_keep_the_full_name_of_a_movzx_result():
    # movzx edx, word ptr [eax]; call; ret: the zero extension writes all of edx
    call_at = VA + 3
    exe = stub_exe(f"0fb710 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "eax=r_eax edx=*(unsigned short *)((char *)r_eax)"}


def test_call_notes_keep_the_full_name_after_a_full_write():
    # mov al, 5; mov eax, 7; call; ret
    call_at = VA + 2 + MOV_EAX_SIZE
    exe = stub_exe(f"{MOV_AL_5} b807000000 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "eax=7"}


def test_call_notes_carry_the_width_through_a_copy():
    # mov eax, 1234h; mov al, 5; mov edx, eax; call; ret: edx holds 0x1205, not 5
    call_at = VA + MOV_EAX_SIZE + 2 + 2
    exe = stub_exe(f"{MOV_EAX_1234} {MOV_AL_5} 89c2 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "al=5 dl=5"}


def test_call_notes_widen_a_low_byte_to_the_word_a_high_byte_write_makes():
    # mov eax, 1234h; mov al, 5; xor ah, ah; call; ret: the top half is still not in the text
    call_at = VA + MOV_EAX_SIZE + 2 + 2
    exe = stub_exe(f"{MOV_EAX_1234} {MOV_AL_5} 30e4 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe)[call_at].startswith("ax=5 ")


def test_call_notes_keep_the_full_name_of_a_high_byte_write_on_a_whole_value():
    # mov eax, 1234h; xor ah, ah; call; ret: every byte of eax is in the text
    call_at = VA + MOV_EAX_SIZE + 2
    exe = stub_exe(f"{MOV_EAX_1234} 30e4 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe)[call_at].startswith("eax=")


# ---- a census that exists reaches the notes (07.1-05 review, WR-03) ----

VOID_WITH_A_CENSUS = "85f6 7405 b801000000 c3"  # test esi, esi; je +5; mov eax, 1; ret


def test_call_notes_read_a_census_that_exists(monkeypatch):
    """Nobody reads what the callee leaves in eax, so the census makes it void. Without that, a
    path that keeps eax reads as returning an argument, and eax reads as passed to the call."""
    def no_census(_exe):
        raise AssertionError("call_notes built the census")

    monkeypatch.setattr(lift, "_census", no_census)
    # test edx, edx; je +0; call; xor eax, eax; ret
    call_at = VA + 4
    exe = stub_exe(f"85d2 7400 {call_to(call_at, CALLEE)} 31c0 c3", VOID_WITH_A_CENSUS)
    assert notes_of(exe) == {call_at: "eax=r_eax"}
    census = f'{{"key": "{lift.inputs_key(exe)}", "used": [], "called": [{CALLEE}]}}'
    census_file().write_text(census, encoding="utf-8")
    assert notes_of(exe) == {}
    assert census_file().read_text(encoding="utf-8") == census
    assert lift._BUILDING == set()


# ---- a note names no stack slot the lifter cannot vouch for (07.1-05 review, CR-01) ----

TAKES_TWO = "01d0 c3"  # add eax, edx; ret
POPS_8 = "b801000000 c20800 c3"  # mov eax, 1; ret 8; ret (no path reaches the last one)
FRAME_AND_STORE = "83ec10 894c2408"  # sub esp, 10h; mov [esp + 8], ecx
FRAME_AND_STORE_SIZE = 7
READ_SLOT_8 = "8b542408"  # mov edx, [esp + 8]
READ_SLOT_C = "8b54240c"  # mov edx, [esp + 0Ch]
READ_SIZE = 4
CALL_SIZE = 5
TAKES_TWO_AT = VA + 2 * ROW_SPACING  # where a row's second callee sits


def nstack_of(code: str) -> int:
    exe = stub_exe(code)
    return lift.Lifter(exe, exe.rows[0]).signature().nstack


def test_a_reachable_ret_n_counts_the_stack_arguments_before_a_last_ret():
    assert nstack_of(POPS_8) == 2


def test_an_unreachable_ret_n_counts_nothing():
    """Bytes past the row's last path can decode as anything."""
    # ret; ret 8
    assert nstack_of("c3 c20800") == 0


@pytest.mark.parametrize(
    "code",
    ["85c0 7403 c20800 c20c00", "85c0 7403 c20800 c3"],
    ids=["ret 8 and ret 0Ch", "ret 8 and ret"],
)
def test_returns_that_pop_different_amounts_leave_the_signature_unknown(code):
    """test eax, eax; je +3; then two returns. One function has one stack count: no pick."""
    with pytest.raises(lift.Unliftable, match="stack: reachable returns pop different amounts"):
        nstack_of(code)


def test_call_notes_follow_a_callee_that_pops_before_its_last_ret():
    """The caller's esp comes back up after a `ret 8` that is not the callee's last instruction."""
    # ...; push ecx; push ecx; call; mov edx, [esp + 8]; call; add esp, 10h; ret
    pops_at = VA + FRAME_AND_STORE_SIZE + 2
    call_at = pops_at + CALL_SIZE + READ_SIZE
    code = (f"{FRAME_AND_STORE} 51 51 {call_to(pops_at, CALLEE)} {READ_SLOT_8} "
            f"{call_to(call_at, TAKES_TWO_AT)} 83c410 c3")  # fmt: skip
    assert notes_of(stub_exe(code, POPS_8, TAKES_TWO))[call_at].endswith("edx=s_8")


def test_call_notes_name_a_slot_the_lifter_can_vouch_for():
    call_at = VA + FRAME_AND_STORE_SIZE + READ_SIZE
    code = f"{FRAME_AND_STORE} {READ_SLOT_8} {call_to(call_at, CALLEE)} 83c410 c3"
    assert notes_of(stub_exe(code, TAKES_TWO)) == {call_at: "eax=r_eax edx=s_8"}


def test_call_notes_leave_out_a_slot_after_a_block_entered_off_the_frame():
    """The REVIEW's first row. Nothing is a hole: the push sits before the branch, and each block
    starts at esp0."""
    # ...; push ecx; test ecx, ecx; je +1; nop; mov edx, [esp + 0Ch]; call; add esp, 14h; ret
    call_at = VA + FRAME_AND_STORE_SIZE + 1 + 2 + 2 + 1 + READ_SIZE
    code = (f"{FRAME_AND_STORE} 51 85c9 7401 90 {READ_SLOT_C} {call_to(call_at, CALLEE)} "
            "83c414 c3")  # fmt: skip
    assert notes_of(stub_exe(code, TAKES_TWO)) == {call_at: "eax=r_eax"}


def test_call_notes_leave_out_a_slot_after_a_hole_that_moves_esp():
    """The REVIEW's second row."""
    # ...; push esi (read before any write: a hole); mov edx, [esp + 0Ch]; call; add esp, 14h; ret
    call_at = VA + FRAME_AND_STORE_SIZE + 1 + READ_SIZE
    code = f"{FRAME_AND_STORE} 56 {READ_SLOT_C} {call_to(call_at, CALLEE)} 83c414 c3"
    assert notes_of(stub_exe(code, TAKES_TWO)) == {call_at: "eax=r_eax"}


def test_call_notes_leave_out_a_stack_parameter_after_a_hole_that_moves_esp():
    # mov eax, ecx; push esi (a hole); mov edx, [esp + 4]; call; add esp, 4; ret 4
    call_at = VA + 2 + 1 + READ_SIZE
    code = f"89c8 56 8b542404 {call_to(call_at, CALLEE)} 83c404 c20400"
    assert notes_of(stub_exe(code, TAKES_TWO)) == {call_at: "eax=r_ecx"}


def test_call_notes_leave_out_a_slot_a_block_inherits_from_a_lost_block():
    """Read before the hole, but the block after it has the text and no hole of its own. The two
    holes cancel on the machine, so only the block before can say the name is unvouched."""
    # ...; mov edx, [esp + 8]; push esi; pop esi; test ecx, ecx; je +5; call; add esp, 10h; ret
    call_at = VA + FRAME_AND_STORE_SIZE + READ_SIZE + 1 + 1 + 2 + 2
    code = (f"{FRAME_AND_STORE} {READ_SLOT_8} 56 5e 85c9 7405 {call_to(call_at, CALLEE)} "
            "83c410 c3")  # fmt: skip
    assert notes_of(stub_exe(code, TAKES_TWO)) == {call_at: "eax=r_eax"}


def test_call_notes_keep_a_slot_across_a_block_edge_the_stack_is_level_at():
    """A callee popping its own argument leaves esp at esp0, so the next block is on the frame."""
    # ...; push ecx; call pops 4; test ecx, ecx; je +1; nop; mov edx, [esp + 8]; call; ...
    pops_at = VA + FRAME_AND_STORE_SIZE + 1
    call_at = pops_at + CALL_SIZE + 2 + 2 + 1 + READ_SIZE
    code = (f"{FRAME_AND_STORE} 51 {call_to(pops_at, CALLEE)} 85c9 7401 90 {READ_SLOT_8} "
            f"{call_to(call_at, TAKES_TWO_AT)} 83c410 c3")  # fmt: skip
    assert notes_of(stub_exe(code, "b801000000 c20400", TAKES_TWO))[call_at].endswith("edx=s_8")


@pytest.mark.parametrize(
    "callee",
    [BAD_ROW, "85c0 7403 c20800 c20c00"],
    ids=["no signature", "returns that disagree"],
)
def test_call_notes_leave_out_a_slot_after_a_call_with_an_unknown_signature(callee):
    """No signature says what the callee pops, so esp after it is a guess."""
    # ...; call; mov edx, [esp + 8]; call; add esp, 10h; ret
    first = VA + FRAME_AND_STORE_SIZE
    call_at = first + CALL_SIZE + READ_SIZE
    code = (f"{FRAME_AND_STORE} {call_to(first, CALLEE)} {READ_SLOT_8} "
            f"{call_to(call_at, TAKES_TWO_AT)} 83c410 c3")  # fmt: skip
    assert "edx" not in notes_of(stub_exe(code, callee, TAKES_TWO))[call_at]


def test_call_notes_leave_out_a_slot_in_the_block_after_an_unknown_signature():
    # ...; call; test ecx, ecx; je +1; nop; mov edx, [esp + 8]; call; add esp, 10h; ret
    first = VA + FRAME_AND_STORE_SIZE
    call_at = first + CALL_SIZE + 2 + 2 + 1 + READ_SIZE
    code = (f"{FRAME_AND_STORE} {call_to(first, CALLEE)} 85c9 7401 90 {READ_SLOT_8} "
            f"{call_to(call_at, TAKES_TWO_AT)} 83c410 c3")  # fmt: skip
    assert "edx" not in notes_of(stub_exe(code, BAD_ROW, TAKES_TWO))[call_at]


def test_call_notes_leave_out_a_slot_after_an_indirect_call():
    # ...; call ebx (a hole); mov edx, [esp + 8]; call; add esp, 10h; ret
    call_at = VA + FRAME_AND_STORE_SIZE + 2 + READ_SIZE
    code = f"{FRAME_AND_STORE} ffd3 {READ_SLOT_8} {call_to(call_at, CALLEE)} 83c410 c3"
    assert "edx" not in notes_of(stub_exe(code, TAKES_TWO))[call_at]


@pytest.mark.parametrize(
    "move",
    ["89dc", "8d642404", "8d6304"],
    ids=["mov esp, ebx", "lea esp, [esp + 4]", "lea esp, [ebx + 4]"],
)
def test_call_notes_leave_out_a_slot_after_esp_is_moved_outright(move):
    """No hole: these lift, and Block_.esp does not follow them."""
    call_at = VA + FRAME_AND_STORE_SIZE + len(bytes.fromhex(move)) + READ_SIZE
    code = f"{FRAME_AND_STORE} {move} {READ_SLOT_8} {call_to(call_at, CALLEE)} 83c410 c3"
    assert "edx" not in notes_of(stub_exe(code, TAKES_TWO))[call_at]


def test_call_notes_leave_out_a_slot_in_the_block_after_esp_is_moved_outright():
    # ...; mov esp, ebx; test ecx, ecx; je +1; nop; mov edx, [esp + 8]; call; add esp, 10h; ret
    call_at = VA + FRAME_AND_STORE_SIZE + 2 + 2 + 2 + 1 + READ_SIZE
    code = (f"{FRAME_AND_STORE} 89dc 85c9 7401 90 {READ_SLOT_8} {call_to(call_at, CALLEE)} "
            "83c410 c3")  # fmt: skip
    assert "edx" not in notes_of(stub_exe(code, TAKES_TWO))[call_at]


# ---- a value derived from a partial write leaves the note (07.1-05 review, WR-01) ----

ADD_EAX_1 = "83c001"
XOR_EAX = "31c0"
NARROW_EAX = f"{MOV_EAX_1234} {MOV_AL_5}"  # eax holds 0x1205, and the text says 5
NARROW_EAX_SIZE = MOV_EAX_SIZE + 2


def test_call_notes_leave_out_arithmetic_on_a_partial_write():
    # ...; add eax, 1; call; ret: the machine holds 0x1206, and `5 + 1` is false
    call_at = VA + NARROW_EAX_SIZE + 3
    exe = stub_exe(f"{NARROW_EAX} {ADD_EAX_1} {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {}


def test_call_notes_keep_arithmetic_on_a_write_over_a_known_zero():
    # xor eax, eax; mov al, 5; add eax, 1; call; ret: every byte is in the text
    call_at = VA + 2 + 2 + 3
    exe = stub_exe(f"{XOR_EAX} {MOV_AL_5} {ADD_EAX_1} {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "eax=5 + 1"}


def test_call_notes_keep_a_second_byte_over_a_known_zero():
    # xor eax, eax; mov al, 5; mov al, 6; add eax, 1; call; ret
    call_at = VA + 2 + 2 + 2 + 3
    code = f"{XOR_EAX} {MOV_AL_5} b006 {ADD_EAX_1} {call_to(call_at, CALLEE)} c3"
    assert notes_of(stub_exe(code, "c3")) == {call_at: "eax=6 + 1"}


def test_call_notes_keep_arithmetic_at_the_width_written():
    # ...; add al, 1; call; ret: al is 6 whatever the rest of eax holds
    call_at = VA + NARROW_EAX_SIZE + 2
    exe = stub_exe(f"{NARROW_EAX} 0401 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "al=5 + 1"}


def test_call_notes_keep_a_sign_extension_of_the_width_written():
    # ...; movsx edx, al; call; ret
    call_at = VA + NARROW_EAX_SIZE + 3
    exe = stub_exe(f"{NARROW_EAX} 0fbed0 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "al=5 edx=(signed char)5"}


def test_call_notes_leave_out_a_copy_of_a_derived_value():
    # ...; add eax, 1; mov edx, eax; call; ret
    call_at = VA + NARROW_EAX_SIZE + 3 + 2
    exe = stub_exe(f"{NARROW_EAX} {ADD_EAX_1} 89c2 {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {}


@pytest.mark.parametrize(
    ("read", "size"),
    [("8b10", 2), ("88e2", 2), ("6689c2", 3)],
    ids=["an address", "the high byte", "a word past the byte"],
)
def test_call_notes_leave_out_a_read_past_the_width_written(read, size):
    # ...; mov edx, [eax], or mov dl, ah, or mov dx, ax; call; ret
    call_at = VA + NARROW_EAX_SIZE + size
    exe = stub_exe(f"{NARROW_EAX} {read} {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {call_at: "al=5"}


def test_call_notes_leave_out_arithmetic_after_a_high_byte_write_on_a_partial_write():
    # ...; xor ah, ah; add eax, 1; call; ret: the top half is still not in the text
    call_at = VA + NARROW_EAX_SIZE + 2 + 3
    exe = stub_exe(f"{NARROW_EAX} 30e4 {ADD_EAX_1} {call_to(call_at, CALLEE)} c3", "c3")
    assert notes_of(exe) == {}


def test_call_notes_show_the_result_of_a_call_given_a_derived_value():
    """The callee's result is the callee's, whatever it was passed."""
    # ...; add eax, 1; call; mov edx, eax; call; ret
    first = VA + NARROW_EAX_SIZE + 3
    call_at = first + CALL_SIZE + 2
    code = (f"{NARROW_EAX} {ADD_EAX_1} {call_to(first, CALLEE)} 89c2 "
            f"{call_to(call_at, TAKES_TWO_AT)} c3")  # fmt: skip
    assert notes_of(stub_exe(code, RETURNS, TAKES_TWO)) == {call_at: "eax=r_eax edx=r_eax"}


# ---- a draft is a function of its input, not of the string hash (07.1-05 review, IN-05) ----

SEEDS = ("0", "1", "2", "3", "4", "5")
# Lift one stub row and print the draft. A child process, because the seed is read at its start.
LIFT_ONE_ROW = """
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import test_lift
from reverseapoc import lift
lift.CACHE_DIR = Path(sys.argv[2])
exe = test_lift.stub_exe(sys.argv[3])
print(lift.Lifter(exe, exe.rows[0], holes=True).lift())
"""
# mov ebx, [eax]; mov ecx, [eax + 4]; mov edx, [eax + 8]; mov esi, [eax + 0Ch]
LOADS = "8b18 8b4804 8b5008 8b700c"
SUMS = "01cb 01d3 01f3 89d8 c3"  # add ebx, ecx; add ebx, edx; add ebx, esi; mov eax, ebx; ret


def draft_under(seed: str, code: str, cache) -> str:
    args = [sys.executable, "-c", LIFT_ONE_ROW, str(Path(__file__).parent), str(cache), code]
    env = {**os.environ, "PYTHONHASHSEED": seed}
    return subprocess.run(args, env=env, check=True, capture_output=True, text=True,
                          timeout=120).stdout  # fmt: skip


@pytest.mark.parametrize(
    "code",
    [
        f"{LOADS} 894010 85c0 7400 {SUMS}",  # ...; mov [eax + 10h], eax; test eax, eax; je +0; ...
        f"61 {LOADS} 894010 {SUMS}",  # popad (a hole writing them all); ...; mov [eax + 10h], eax
    ],
    ids=["registers live into a merge", "registers a hole wrote"],
)
def test_a_draft_does_not_depend_on_the_string_hash(tmp_path, code):
    """The store makes the loads assign, one statement each, in the order `regs` holds them."""
    drafts = {draft_under(seed, code, tmp_path) for seed in SEEDS}
    assert len(drafts) == 1


# ---- string ops ----

COPY_SETUP = "56 57 89c7 89d6"  # push esi; push edi; mov edi, eax; mov esi, edx
COPY_END = "5f 5e c3"  # pop edi; pop esi; ret
REP_SETUP = "51 56 57 b9{count} 89c7 89d6"  # push ecx; push esi; push edi; mov ecx, N; ...
REP_END = "5f 5e 59 c3"  # pop edi; pop esi; pop ecx; ret
DWORD_MOVE, WORD_MOVE, BYTE_MOVE = "a5", "66a5", "a4"  # movsd, movsw, movsb
REP_MOVE = "f3a5"  # rep movsd
REPNE_MOVE = "f2a5"  # movsd behind REPNE, as the inline memcpy writes it
COPY_GLOBAL = 0x9000


def unrolled(size: int) -> str:
    """The run Watcom 10.6 -4r writes for a copy of `size` bytes, up to four dwords."""
    words, rest = divmod(size, 4)
    return " ".join([DWORD_MOVE] * words + [WORD_MOVE] * (rest >= 2) + [BYTE_MOVE] * (rest % 2))


def rep_copy(count: int, tail: str = "", between: str = "") -> str:
    setup = REP_SETUP.format(count=count.to_bytes(4, "little").hex())
    return f"{setup} {REP_MOVE} {tail} {between} {REP_END}"


def copy_statement(size: int, dst: str = "r_eax", src: str = "r_edx") -> str:
    return f"*(struct copy_{size} *){dst} = *(struct copy_{size} *){src};"


def test_an_unrolled_struct_copy_lifts_to_one_assignment():
    text = lift.lift_row(stub_exe(f"{COPY_SETUP} a5 a5 66a5 {COPY_END}"), VA)
    assert f"void func_{VA:08x}(int r_eax, int r_edx)" in text
    assert "struct copy_10 { char b[10]; };" in text
    assert text.index("struct copy_10 {") < text.index(f"func_{VA:08x}(")
    assert copy_statement(10) in text


@pytest.mark.parametrize(
    ("count", "tail", "size"), [(5, "", 20), (0xB, WORD_MOVE, 46), (5, BYTE_MOVE, 21)]
)
def test_a_rep_struct_copy_lifts_to_one_assignment(count, tail, size):
    text = lift.lift_row(stub_exe(rep_copy(count, tail)), VA)
    assert f"struct copy_{size} {{ char b[{size}]; }};" in text
    assert copy_statement(size) in text


@pytest.mark.parametrize("size", [s for s in range(3, 20) if s != 4])
def test_every_unrolled_size_lifts(size):
    text = lift.lift_row(stub_exe(f"{COPY_SETUP} {unrolled(size)} {COPY_END}"), VA)
    assert copy_statement(size) in text


def test_after_a_copy_the_pointers_have_moved_by_its_size():
    # ...; movsd; movsd; mov eax, esi; pop edi; pop esi; ret
    text = lift.lift_row(stub_exe(f"{COPY_SETUP} a5 a5 89f0 {COPY_END}"), VA)
    assert "return r_edx + 8;" in text


def test_after_a_rep_copy_the_count_is_zero():
    # ...; rep movsd; mov eax, ecx; pop edi; pop esi; pop ecx; ret
    text = lift.lift_row(stub_exe(rep_copy(5, between="89c8")), VA)
    assert "return 0;" in text


def test_a_copy_from_a_global_reads_its_extern():
    # push esi; push edi; mov edi, eax; mov esi, D; movsd; movsd; movsw; pop edi; pop esi; ret
    field = VA + len(bytes.fromhex("5657 89c7 be"))
    imm = COPY_GLOBAL.to_bytes(FIELD_SIZE, "little").hex()
    code = f"56 57 89c7 be{imm} a5 a5 66a5 {COPY_END}"
    text = lift.lift_row(stub_exe(code, fixups=(data_fixup(field, COPY_GLOBAL),)), VA)
    assert f"extern char D_{COPY_GLOBAL:08x}[];" in text
    assert copy_statement(10, src=f"(int)D_{COPY_GLOBAL:08x}") in text


@pytest.mark.parametrize(
    ("code", "reason"),
    [
        (DWORD_MOVE, "op: movsd"),  # four bytes go through a register
        (WORD_MOVE, "op: movsw"),
        (BYTE_MOVE, "op: movsb"),
        (" ".join([DWORD_MOVE] * 5), "op: movsd"),  # five dwords are a rep
        (f"{BYTE_MOVE} {DWORD_MOVE}", "op: movsb"),  # a tail before a dword
        (f"{DWORD_MOVE} {BYTE_MOVE} {WORD_MOVE}", "op: movsd"),  # the tail out of order
        (REPNE_MOVE, "op: repne movsd"),
    ],
)
def test_a_move_no_struct_copy_makes_refuses_before_any_read(code, reason):
    # esi and edi are never written, so any register read would refuse another way
    with pytest.raises(lift.Unliftable, match=f"^{reason}$"):
        lift.lift_row(stub_exe(f"{code} c3"), VA)


@pytest.mark.parametrize(
    "code",
    [f"b904000000 {REP_MOVE}", f"89d9 {REP_MOVE}"],  # mov ecx, 4 / mov ecx, ebx; rep movsd
    ids=["short count", "count not constant"],
)
def test_a_rep_copy_of_no_struct_copy_count_refuses(code):
    with pytest.raises(lift.Unliftable, match="^op: rep movsd$"):
        lift.lift_row(stub_exe(f"{COPY_SETUP} {code} {COPY_END}"), VA)


def test_a_repne_movsd_reads_and_writes_ecx():
    u, d = lift._use_def(first_insn(f"{REPNE_MOVE} c3"))
    assert "ecx" in u
    assert "ecx" in d


def test_a_plain_movsd_leaves_ecx_alone():
    u, d = lift._use_def(first_insn(f"{DWORD_MOVE} c3"))
    assert "ecx" not in u | d


def test_sub_of_a_register_from_itself_is_zero_and_reads_nothing():
    # sub ecx, ecx; mov eax, ecx; ret. A read of ecx would invent a fourth argument.
    exe = stub_exe("29c9 89c8 c3")
    assert lift.Lifter(exe, exe.rows[0]).signature().nregs == 0
    assert "return 0;" in lift.lift_row(exe, VA)
    assert lift._use_def(first_insn("29c9 c3"))[0] == set()


# push ecx; push edi; mov edi, eax; sub ecx, ecx; dec ecx; xor eax, eax; repne scasb; not ecx;
# dec ecx, then pop edi; pop ecx; ret around what reads the length
STRLEN_HEAD = "51 57 89c7 29c9 49 31c0 f2ae f7d1 49"
STRLEN_END = "5f 59 c3"
# push ecx; push esi; push edi; mov ecx, <count>; mov esi, edx; mov edi, eax; push edi;
# mov eax, ecx; shr ecx, 2; repne movsd; mov cl, al; and cl, 3; repne movsb; pop edi; pop edi;
# pop esi; pop ecx; ret
MEMCPY_ROW = "51 56 57 {count} 89d6 89c7 57 89c8 c1e902 f2a5 8ac8 80e103 f2a4 5f 5f 5e 59 c3"


def test_the_inline_strlen_lifts_to_strlen():
    text = lift.lift_row(stub_exe(f"{STRLEN_HEAD} 89c8 {STRLEN_END}"), VA)  # mov eax, ecx
    assert "#include <string.h>" in text
    assert text.index("#include <string.h>") < text.index(f"func_{VA:08x}(")
    assert f"int func_{VA:08x}(int r_eax)" in text
    assert "return strlen((char *)r_eax);" in text


def test_a_jump_after_the_inline_strlen_tests_the_length():
    # ...; je L; pop edi; pop ecx; ret; L: pop edi; pop ecx; ret: the flags are the last dec ecx
    text = lift.lift_row(stub_exe(f"{STRLEN_HEAD} 7403 {STRLEN_END} {STRLEN_END}"), VA)
    assert "if ((strlen((char *)r_eax)) == 0) goto" in text


@pytest.mark.parametrize(
    "code",
    [
        "57 2bc9 49 b000 f2ae 4f 5f c3",  # the strcat head: mov al, 0 and dec edi
        "57 89c7 29c9 49 b000 f2ae f7d1 49 89c8 5f c3",  # mov al, 0 in place of xor eax, eax
        "f2ae c3",
    ],
    ids=["strcat head", "another neighbour", "alone"],
)
def test_any_other_repne_scasb_keeps_its_refusal(code):
    with pytest.raises(lift.Unliftable, match="^op: repne scasb$"):
        lift.lift_row(stub_exe(code), VA)


def test_the_inline_memcpy_lifts_to_memcpy():
    text = lift.lift_row(stub_exe(MEMCPY_ROW.format(count="89d9")), VA)  # mov ecx, ebx
    assert "#include <string.h>" in text
    assert "memcpy((void *)r_eax, (void *)r_edx, r_ebx);" in text


def test_an_impure_memcpy_count_is_read_before_the_copy():
    text = lift.lift_row(stub_exe(MEMCPY_ROW.format(count="8b0b")), VA)  # mov ecx, [ebx]
    assert "memcpy((void *)r_eax, (void *)r_edx, r_ecx);" in text
    assert text.index("r_ecx = *(int *)") < text.index("memcpy(")


def test_a_repne_movsb_outside_the_memcpy_keeps_its_refusal():
    with pytest.raises(lift.Unliftable, match="^op: repne movsb$"):
        lift.lift_row(stub_exe("f2a4 c3"), VA)


# ---- a hole on a switch guard (07.1 review, IN-03) ----

SWITCH_CALL_AT = VA + MOV_EAX_SIZE
SWITCH_GUARD = SWITCH_CALL_AT + CALL_SIZE + 3  # after `cmp eax, 1`
SWITCH_JUMP = SWITCH_GUARD + 2
SWITCH_CASE_0 = SWITCH_JUMP + JUMP_SIZE
SWITCH_DEFAULT = SWITCH_CASE_0 + MOV_EAX_SIZE + 1


def switch_guard_row(monkeypatch) -> tuple[StubExe, FunctionRow]:
    """mov eax, 5; call; cmp eax, 1; ja DEFAULT; jmp [eax*4 + table]; case 0 and DEFAULT return,
    with the flush at the guard refusing."""
    guard = f"83f801 77{SWITCH_DEFAULT - SWITCH_JUMP:02x}"  # cmp eax, 1; ja DEFAULT
    code = f"{MOV_EAX_5} {call_to(SWITCH_CALL_AT, CALLEE)} {guard} {table_jump()}"
    code += " b801000000 c3 b803000000 c3"
    exe = with_table(stub_exe(code, "c3"), (SWITCH_CASE_0,), SWITCH_JUMP)
    flush = lift.Block_.flush

    def refusing(self, ci):
        if ci.address == SWITCH_GUARD:
            raise lift.Unliftable("op: refused at the guard")
        return flush(self, ci)

    monkeypatch.setattr(lift.Block_, "flush", refusing)
    return exe, next(r for r in exe.rows if r.start == VA)


def test_call_notes_survive_a_hole_on_a_switch_guard(monkeypatch):
    """Patched, not real bytes: whichever form refuses in that flush today may lift tomorrow,
    and the contract holds for any refusal there."""
    exe, row = switch_guard_row(monkeypatch)
    assert lift.call_notes(exe, row) == {SWITCH_CALL_AT: "eax=5"}


def test_a_switch_guard_that_is_a_hole_does_not_fold(monkeypatch):
    """Patched, not real bytes, as above: a guard whose compare was never recorded."""
    exe, row = switch_guard_row(monkeypatch)
    text = lift.Lifter(exe, row, holes=True).lift()
    assert f"/* HOLE 0x{SWITCH_GUARD:X}: op: refused at the guard */" in text
    assert "switch (" in text
    assert f"case 0: goto L{SWITCH_CASE_0:X};" in text
    assert "default:" not in text


# ---- a conditional tail jump defines nothing on the fall-through (07.1 review, IN-01) ----

TAIL_AT = VA + 2 * ROW_SPACING


def jne_to(src: int, target: int) -> str:
    """`jne target` at `src` in its rel32 form, as hex."""
    size = 6
    return "0f85" + (target - (src + size)).to_bytes(4, "little", signed=True).hex()


def test_a_conditional_tail_jump_keeps_eax_live_on_the_path_that_falls_through():
    # call; test ebx, ebx; jne TAIL_AT; ret: the ret reads the call's eax
    code = f"{call_to(VA, CALLEE)} 85db {jne_to(VA + CALL_SIZE + 2, TAIL_AT)} c3"
    text = lift.lift_row(stub_exe(code, RETURNS, "c3"), VA)
    assert f"r_eax = func_{CALLEE:08x}();" in text
    assert "return r_eax;" in text


# ---- a byte written over a known word is a partial write (07.1 review, IN-02) ----

MOV_AX_1234 = "66b83412"


def test_call_notes_leave_out_arithmetic_on_a_byte_written_over_a_known_word():
    # xor eax, eax; mov ax, 1234h; mov al, 5; add eax, 1; call; ret: the machine holds 0x1206
    call_at = VA + 2 + 4 + 2 + 3
    code = f"{XOR_EAX} {MOV_AX_1234} {MOV_AL_5} {ADD_EAX_1} {call_to(call_at, CALLEE)} c3"
    assert notes_of(stub_exe(code, "c3")) == {}


def test_call_notes_keep_arithmetic_on_a_word_written_over_a_known_word():
    # xor eax, eax; mov ax, 1234h; mov ax, 5; add eax, 1; call; ret: the word covers the word
    call_at = VA + 2 + 4 + 4 + 3
    code = f"{XOR_EAX} {MOV_AX_1234} 66b80500 {ADD_EAX_1} {call_to(call_at, CALLEE)} c3"
    assert notes_of(stub_exe(code, "c3")) == {call_at: "eax=5 + 1"}


# ---- a callee an included header declares keeps the header's prototype (261107-qkd) ----

FABS_ROW = f"{FLD_A} d9e1 {FSTP_C}"  # fld a; fabs; fstp c: the draft includes math.h
SET_ARGS = "b801000000 ba02000000 bb03000000"  # mov eax, 1; mov edx, 2; mov ebx, 3
MEMSET_ROW = "01d8 01d0 c3"  # add eax, ebx; add eax, edx; ret: three arguments, a result
FLOOR_ROW = "40 c3"  # inc eax; ret: one argument, a result


class NamedSymbols(StubSymbols):
    """StubSymbols, but the rows in `names` carry a library function's name."""

    def __init__(self, names: dict[int, str]):
        self.names = names

    def c_name(self, va: int, *, data: bool = False) -> str:
        return self.names.get(va) or super().c_name(va, data=data)


HEADER_CALLERS = {  # header -> (the code before the calls, the code after them, what it declares)
    "string.h": (f"{STRLEN_HEAD} 89c8", STRLEN_END, "memset"),  # the inline strlen; mov eax, ecx
    "math.h": (f"{FRAME} {FABS_ROW}", UNFRAME, "floor"),
}


def header_callee_exe(header: str) -> StubExe:
    """A row that includes `header` and calls rows named memset and floor."""
    memset_at, floor_at = VA + ROW_SPACING, VA + 2 * ROW_SPACING
    before, after, _ = HEADER_CALLERS[header]
    head = f"{before} {SET_ARGS}"
    call_memset = VA + len(bytes.fromhex(head))
    call_floor = call_memset + CALL_SIZE
    code = f"{head} {call_to(call_memset, memset_at)} {call_to(call_floor, floor_at)} {after}"
    exe = stub_exe(code, MEMSET_ROW, FLOOR_ROW)
    return replace(exe, symbols=NamedSymbols({memset_at: "memset_", floor_at: "floor_"}))


@pytest.mark.parametrize("header", HEADER_CALLERS)
def test_a_callee_an_included_header_declares_has_no_prototype_of_its_own(header):
    text = lift.lift_row(header_callee_exe(header), VA)
    assert f"#include <{header}>" in text
    memset_call, floor_call = {  # the included header's own argument casts (261109-gzt)
        "string.h": ("r_eax = memset((void *)1, 2, 3);", "r_eax = floor(r_eax);"),
        "math.h": ("r_eax = memset(1, 2, 3);", "r_eax = floor((double)r_eax);"),
    }[header]
    assert memset_call in text, text
    assert floor_call in text, text
    declared = HEADER_CALLERS[header][2]
    assert not re.search(rf"^\w+ {declared}\(", text, re.M), text


@pytest.mark.parametrize(("header", "name"), [("string.h", "memset"), ("math.h", "floor")])
def test_the_header_table_names_the_functions_the_lifter_can_meet(header, name):
    assert name in lift.HEADER_DECLARES[header]


# ---- a callee an included header declares takes the header's count and types (261109-gzt) ----

HEADER_CALLEE = VA + ROW_SPACING  # the one callee of every HEADER_ARGUMENT_ROWS row


STRCMP_ROW = "29d0 c3"  # sub eax, edx; ret: two arguments, a result
STRLEN_BODY = "89c7 29c9 49 31c0 f2ae f7d1 49"  # STRLEN_HEAD past its push ecx; push edi
MOV_EAX_1_EDX_2 = "b801000000 ba02000000"  # mov eax, 1; mov edx, 2


def _then_call(head: str) -> str:
    """`head`, then `call HEADER_CALLEE` at its end."""
    return f"{head} {call_to(VA + len(bytes.fromhex(head)), HEADER_CALLEE)}"


def _then_jump(head: str) -> str:
    """`head`, then a tail jump to HEADER_CALLEE at its end."""
    return f"{head} e9{call_to(VA + len(bytes.fromhex(head)), HEADER_CALLEE)[2:]}"


HEADER_ARGUMENT_ROWS = {  # case -> (caller code, callee code, callee symbol)
    # the inline strlen; mov eax, ecx; mov eax, 1; mov edx, 2; mov ebx, 3; mov ecx, 4;
    # call memset_; add eax, ecx; pop edi; pop ecx; ret: string.h first, one register too many
    "memset_extra": (
        f"{_then_call(f'{STRLEN_HEAD} 89c8 {SET_ARGS} b904000000')} 01c8 {STRLEN_END}",
        MEMSET_ROW,
        "memset_",
    ),
    # mov eax, 1; mov edx, 2; mov ebx, 3; mov ecx, 4; call memset_; add eax, ecx; ret: no header
    "memset_no_header": (f"{_then_call(f'{SET_ARGS} b904000000')} 01c8 c3", MEMSET_ROW, "memset_"),
    # sub esp, 10h; fld a; fabs; fstp c; mov eax, 1; mov edx, 2; call floor_; add esp, 10h; ret:
    # math.h first, a callee with no signature and two registers set
    "floor_two": (
        f"{_then_call(f'{FRAME} {FABS_ROW} {MOV_EAX_1_EDX_2}')} {UNFRAME}",
        BAD_ROW,
        "floor_",
    ),
    # sub esp, 10h; mov eax, 1; mov edx, 2; call floor_; fld a; fabs; fstp c; add esp, 10h; ret:
    # the call comes before the instruction that includes math.h
    "floor_before": (
        f"{_then_call(f'{FRAME} {MOV_EAX_1_EDX_2}')} {FABS_ROW} {UNFRAME}",
        BAD_ROW,
        "floor_",
    ),
    # push ecx; push edi; call strcmp_; the strlen body; mov eax, ecx; pop edi; pop ecx; ret:
    # strcmp on the int parameters, before the inline strlen includes string.h
    "strcmp_before": (
        f"{_then_call('51 57')} {STRLEN_BODY} 89c8 {STRLEN_END}",
        STRCMP_ROW,
        "strcmp_",
    ),
    # push ecx; push edi; the strlen body; mov edx, ecx; mov eax, edi; pop edi; pop ecx;
    # jmp strcmp_: string.h first, then a tail jump
    "strcmp_tail": (_then_jump(f"51 57 {STRLEN_BODY} 89ca 89f8 5f 59"), STRCMP_ROW, "strcmp_"),
}


def header_argument_exe(name: str) -> StubExe:
    """The HEADER_ARGUMENT_ROWS row `name` at VA, its callee at HEADER_CALLEE under its symbol."""
    code, callee, symbol = HEADER_ARGUMENT_ROWS[name]
    return replace(stub_exe(code, callee), symbols=NamedSymbols({HEADER_CALLEE: symbol}))


def test_header_args_take_the_header_count():
    text = lift.lift_row(header_argument_exe("memset_extra"), VA)
    assert "r_eax = memset((void *)1, 2, 3);" in text, text
    assert "return r_eax + 4;" in text, text  # ecx survives the call


def test_header_args_cast_a_double():
    text = lift.lift_row(header_argument_exe("floor_two"), VA)
    assert "r_eax = floor((double)1);" in text, text


@pytest.mark.parametrize(
    ("name", "call"),
    [
        ("floor_before", "r_eax = floor((double)1);"),
        ("strcmp_before", "r_eax = strcmp((const char *)r_eax, (const char *)r_edx);"),
    ],
)
def test_header_args_reach_a_call_before_the_include(name, call):
    text = lift.lift_row(header_argument_exe(name), VA)
    assert call in text, text


def _top_level_args(inside: str) -> list[str]:
    """The arguments of a call whose text between its outer parentheses is `inside`."""
    args, depth, start = [], 0, 0
    for n, ch in enumerate(inside):
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if ch == "," and depth == 0:
            args.append(inside[start:n].strip())
            start = n + 1
    return [*args, inside[start:].strip()]


def test_header_args_reach_a_tail_jump():
    text = lift.lift_row(header_argument_exe("strcmp_tail"), VA)
    m = re.search(r"return strcmp\((.*)\);", text)
    assert m, text
    args = _top_level_args(m[1])
    assert len(args) == 2, text
    assert all(a.startswith("(const char *)") for a in args), text
    assert "r_ebx" not in re.search(r"^int func_\w+\((.*)\)$", text, re.M)[1], text


def test_header_args_leave_a_draft_without_the_header_alone():
    text = lift.lift_row(header_argument_exe("memset_no_header"), VA)
    assert "int memset(int, int, int, int);" in text, text
    assert "r_eax = memset(1, 2, 3, 4);" in text, text
    assert "#include" not in text, text


class RowStartSymbols(StubSymbols):
    """StubSymbols, but a function name exists only at a row start, as in symbols.SymbolTable."""

    def __init__(self, starts: set[int]):
        self.starts = starts

    def c_name(self, va: int, *, data: bool = False) -> str:
        if not data and va not in self.starts:
            raise symbols.SymbolError(f"no functions.csv row starts at {va:#010x}")
        return super().c_name(va, data=data)


def test_a_call_into_a_row_with_a_header_included_is_unliftable():
    # the inline strlen; mov eax, ecx; mov eax, 1; mov edx, 2; mov ebx, 3; call one byte into
    # the next row; pop edi; pop ecx; ret: string.h is included, the target has no name
    head = f"{STRLEN_HEAD} 89c8 {SET_ARGS}"
    code = f"{head} {call_to(VA + len(bytes.fromhex(head)), HEADER_CALLEE + 1)} {STRLEN_END}"
    exe = stub_exe(code, MEMSET_ROW)
    exe = replace(exe, symbols=RowStartSymbols({row.start for row in exe.rows}))
    with pytest.raises(lift.Unliftable, match="call: target is not a row start"):
        lift.lift_row(exe, VA)
