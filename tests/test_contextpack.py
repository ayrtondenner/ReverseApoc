"""The per-function context pack (AGT-08, D-13, D-14). Synthetic inputs only: every listing,
draft and LE byte below is made up, and every pack is written under pytest's tmp_path."""

from __future__ import annotations

import dataclasses
import hashlib
import sys
from pathlib import Path

import pytest

from conftest import REPO_ROOT, build_le_image, fixup_record
from reverseapoc import asm, contextpack, hooks, structs
from reverseapoc.contextpack import (
    PACK_CAP,
    ContextPackError,
    Lookalike,
    Neighbour,
    build_pack,
    write_pack,
)
from reverseapoc.functions import FunctionRow, SymbolRow
from reverseapoc.le import LE
from reverseapoc.symbols import SymbolTable

ORDER = (
    "Target listing",
    "Control-flow outline",
    "Unit file",
    "Owner hints",
    "Callers",
    "Callees",
    "Callee signatures",
    "D_ externs",
    "Struct shapes",
    "include/common.h",
    "Ghidra draft",
    "Earlier best C",
    "Matching idioms",
    "Earlier give-ups",
    "Earlier notes",
    "Look-alikes",
)


def _inputs(**overrides):
    inputs = {
        "function": "func_00010010",
        "listing": "# func_00010010  0x00010010..0x00010020  16 bytes, game\n  0x00010010  ret\n",
        "unit_text": '#include "common.h"\n\nINCLUDE_ASM(func_00010010);\n',
        "callers": (Neighbour("func_00010000", "game", "matched", "void func_00010000(void)"),),
        "callees": (Neighbour("func_00010020", "game", "unmatched", None),),
        "externs": ("D_00020100",),
        "struct_shapes": "none",
        "common_h": "#define INCLUDE_ASM(name) extern int INCLUDE_ASM_##name\n",
        "draft": "void func_00010010(void)\n{\n}\n",
        "idioms": "## Known idioms\n\nMade-up idiom text.\n",
        "notes": "attempt 1: PARTIAL 80%, the made-up loop order differs\n",
        "lookalikes": (
            Lookalike("func_00010030", 0x10030, 0.75, "void func_00010030(void)\n{\n}"),
        ),
    }
    inputs.update(overrides)
    return inputs


def _headings(text: str) -> list[str]:
    """The `## ` headings outside fenced blocks (fenced inputs may hold headings of their own)."""
    headings, fence = [], None
    for line in text.splitlines():
        run = len(line) - len(line.lstrip("`"))
        if run >= 3 and (fence is None or (run >= fence and not line[run:].strip())):
            fence = run if fence is None else None
            continue
        if fence is None and line.startswith("## "):
            headings.append(line[3:])
    return headings


def test_pack_has_every_section_in_order():
    pack = build_pack(**_inputs())
    assert tuple(section.title for section in pack.sections) == ORDER
    assert _headings(pack.text) == list(ORDER)
    body = {section.title: section.body for section in pack.sections}
    assert "```asm\n# func_00010010" in body["Target listing"]
    assert "```c\n#include" in body["Unit file"]
    assert "func_00010000 (game, matched): void func_00010000(void);" in body["Callers"]
    assert "func_00010020 (game, unmatched)" in body["Callees"]
    assert "D_00020100" in body["D_ externs"]
    assert "```c\nvoid func_00010010(void)" in body["Ghidra draft"]
    assert "func_00010030" in body["Look-alikes"] and "0.750" in body["Look-alikes"]
    assert pack.pack_bytes == len(pack.text.encode("utf-8"))
    assert pack.truncated == ()
    assert pack.to_json()["pack_bytes"] == pack.pack_bytes


def test_a_pack_without_struct_shapes_leaves_the_section_out():
    """Pack variant no-struct-shapes (held-v3): struct_shapes None packs no Struct shapes
    section at all, and every other section and the frame are as in the full pack."""
    full = build_pack(**_inputs())
    pack = build_pack(**_inputs(struct_shapes=None))
    without = tuple(title for title in ORDER if title != "Struct shapes")
    assert tuple(section.title for section in pack.sections) == without
    assert _headings(pack.text) == list(without)
    assert pack.sections == tuple(s for s in full.sections if s.title != "Struct shapes")
    assert pack.text == full.text.replace("## Struct shapes\n\nnone\n\n", "")
    assert pack.truncated == ()


def test_write_pack_stays_under_build_driver(tmp_path: Path):
    pack = build_pack(**_inputs())
    root = tmp_path / "repo"
    out = root / "build" / "driver" / "r" / "ufo2p" / "func_00010010"
    written = write_pack(pack, out, root=root)
    assert written == out / "context.md"
    assert written.read_bytes() == pack.text.encode("utf-8")
    with pytest.raises(ContextPackError, match="build/driver"):
        write_pack(pack, root / "src", root=root)
    assert not (root / "src").exists()


@pytest.mark.parametrize(
    "where",
    [
        "repo/build/driver/../../src",  # `..` back out of build/driver
        "repo/x/build/driver/r",  # a build/driver that is not the repository's
        "elsewhere/build/driver/r",  # outside the repository
        "repo/build/drivers/r",
        "repo/build",
    ],
)
def test_write_pack_refuses_paths_outside_the_repo_build_driver(tmp_path: Path, where: str):
    pack = build_pack(**_inputs())
    with pytest.raises(ContextPackError, match="build/driver"):
        write_pack(pack, tmp_path / where, root=tmp_path / "repo")
    assert not list((tmp_path).rglob("context.md"))


def test_write_pack_compares_build_driver_with_exact_case(tmp_path: Path):
    """`Build/Driver` is not ignored by .gitignore's `build/` on a case-sensitive file system
    (the container's), so it is refused even where the host folds case."""
    pack = build_pack(**_inputs())
    root = tmp_path / "repo"
    root.mkdir()
    with pytest.raises(ContextPackError, match="build/driver"):
        write_pack(pack, root / "Build" / "Driver" / "r", root=root)


def test_write_pack_refuses_a_link_out_of_build_driver(tmp_path: Path):
    """A junction (Windows) or a symlink (POSIX) inside build/driver that points at src/ is
    resolved before the check."""
    pack = build_pack(**_inputs())
    root = tmp_path / "repo"
    (root / "build" / "driver").mkdir(parents=True)
    (root / "src").mkdir()
    link = root / "build" / "driver" / "r"
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(root / "src"), str(link))
    else:
        link.symlink_to(root / "src", target_is_directory=True)
    with pytest.raises(ContextPackError, match="build/driver"):
        write_pack(pack, link / "ufo2p", root=root)
    assert not (root / "src" / "ufo2p").exists()


def test_write_pack_refuses_a_symlink_out_of_build_driver(tmp_path: Path):
    pack = build_pack(**_inputs())
    root = tmp_path / "repo"
    (root / "build" / "driver").mkdir(parents=True)
    (root / "src").mkdir()
    link = root / "build" / "driver" / "s"
    try:
        link.symlink_to(root / "src", target_is_directory=True)
    except OSError:
        pytest.skip("symlink creation needs privileges on this host")
    with pytest.raises(ContextPackError, match="build/driver"):
        write_pack(pack, link, root=root)
    assert not (root / "src" / "context.md").exists()


def test_empty_inputs_say_none():
    pack = build_pack(**_inputs(callers=(), callees=(), externs=(), draft=None, notes=None,
                                lookalikes=()))  # fmt: skip
    body = {section.title: section.body for section in pack.sections}
    for title in ("Callers", "Callees", "D_ externs", "Ghidra draft", "Earlier notes",
                  "Look-alikes", "Earlier best C", "Earlier give-ups"):  # fmt: skip
        assert body[title] == "none", title
    assert pack.truncated == ()


def test_pack_cap_is_24_kib():
    assert PACK_CAP == 24576


# ---- the neighbourhood from a synthetic LE (Task 2) ----

CODE = 0x10000
FUNC_A = CODE  # calls B; also loads the address of C (a code pointer, not a call or extern)
FUNC_B = CODE + 0x10  # reads and writes two data words, then calls C
FUNC_C = CODE + 0x20
END = CODE + 0x30
A_BYTES = (
    b"\xe8\x0b\x00\x00\x00"  # call FUNC_B (rel32 0xB from FUNC_A + 5)
    + b"\xb8\x20\x00\x00\x00"  # mov eax, 0x20 (off32 field, LE fixup -> FUNC_C)
    + b"\xc3"  # ret
    + b"\x90" * 5
)
B_BYTES = (
    b"\xa1\x00\x02\x00\x00"  # mov eax, [0x200] (off32 field -> data + 0x200)
    + b"\xa3\x00\x01\x00\x00"  # mov [0x100], eax (off32 field -> data + 0x100)
    + b"\xe8\x01\x00\x00\x00"  # call FUNC_C (rel32 1 from FUNC_B + 15)
    + b"\xc3"  # ret
)
C_BYTES = b"\xc3" + b"\x90" * 15
UNIT_AB = "u_00010000"
UNIT_C = "u_00010020"
UNIT_AB_TEXT = (
    '#include "common.h"\n'
    "\n"
    "extern int D_00020100;\n"
    "\n"
    "/* made-up comment\n"
    "   with a { and a ; */ int func_00010000(void)\n"
    "{\n"
    "    return func_00010010();\n"
    "}\n"
    "\n"
    "int func_00010010(void)\n"
    "{\n"
    "    return D_00020100;\n"
    "}\n"
)


def _le_inputs():
    records = (
        fixup_record(7, 0x06, 1, 0x20)
        + fixup_record(7, 0x11, 2, 0x200)
        + fixup_record(7, 0x16, 2, 0x100)
    )
    data = build_le_image(
        fixups=[records, b"", b""], patches={FUNC_A: A_BYTES, FUNC_B: B_BYTES, FUNC_C: C_BYTES}
    ).data
    le = LE(data)
    rows = [
        FunctionRow(FUNC_A, FUNC_B, "func_00010000", "game", UNIT_AB, "call"),
        FunctionRow(FUNC_B, FUNC_C, "func_00010010", "game", UNIT_AB, "call"),
        FunctionRow(FUNC_C, END, "func_00010020", "game", UNIT_C, "call"),
    ]
    symbols = SymbolTable.build(
        rows, [SymbolRow(0x20200, "_g_counter", "data")], data_ranges=asm.data_ranges(le)
    )
    return rows, le.load_flat(relocate=False), le.fixups(), symbols


def _gather(row, tmp_path: Path, status, **overrides):
    rows, flat, fixups, symbols = _le_inputs()
    kwargs = {
        "rows": rows,
        "flat": flat,
        "fixups": fixups,
        "symbols": symbols,
        "status": status,
        "unit_texts": {UNIT_AB: UNIT_AB_TEXT},
        "listing_dir": tmp_path / "asm",
        "draft_dir": tmp_path / "asm" / "ghidra",
        "common_h": "/* made-up common.h */\n",
        "idioms": "made-up idioms\n",
        "notes": None,
    }
    kwargs.update(overrides)
    return contextpack.gather(rows[row], **kwargs)


def test_callers_and_callees_from_the_le(tmp_path: Path):
    rows, flat, fixups, _ = _le_inputs()
    index = contextpack.CallIndex.build(rows, flat, fixups)
    assert index.callees_of(FUNC_A) == (FUNC_B,)
    assert index.callees_of(FUNC_B) == (FUNC_C,)
    assert index.callers_of(FUNC_B) == (FUNC_A,)
    assert index.callers_of(FUNC_C) == (FUNC_B,)  # the code pointer in A is not a call
    (tmp_path / "asm").mkdir()
    (tmp_path / "asm" / "func_00010010.s").write_text("# made-up listing\n", encoding="utf-8")
    inputs = _gather(1, tmp_path, {FUNC_A: "matched", FUNC_C: "partial"})
    assert inputs["callers"] == (
        contextpack.Neighbour("func_00010000", "game", "matched", "int func_00010000(void)"),
    )
    assert inputs["callees"] == (contextpack.Neighbour("func_00010020", "game", "partial", None),)
    assert inputs["listing"] == "# made-up listing\n"
    assert inputs["draft"] is None  # no draft file: the section says none
    assert inputs["unit_text"] == UNIT_AB_TEXT
    build_pack(**inputs)  # gather's dict is exactly build_pack's keywords


def test_struct_shapes_are_the_ones_the_row_touches(tmp_path: Path):
    field = structs.Field
    touched = structs.Shape(
        "shape_made_up", (structs.Base(structs.ARG, FUNC_B, 0),),
        (field(0, 4, "", (), (FUNC_A, FUNC_B)), field(8, 2, "s", (), (FUNC_A,))),
    )  # fmt: skip
    other = structs.Shape(
        "shape_other", (structs.Base(structs.ARG, FUNC_C, 0),),
        (field(0, 4, "", (), (FUNC_C,)), field(4, 4, "", (), (FUNC_C,))),
    )  # fmt: skip
    shapes = structs.Shapes("ufo2p", (touched, other), rows=3, skipped=0, bases=2, links=0,
                            refused=0)
    inputs = _gather(1, tmp_path, {FUNC_A: "matched"}, shapes=shapes)
    assert inputs["struct_shapes"] == structs.section(shapes, FUNC_B, frozenset({FUNC_A}))
    assert "shape_made_up: 2 fields, 2 functions (1 matched)" in inputs["struct_shapes"]
    assert "shape_other" not in inputs["struct_shapes"]
    body = {s.title: s.body for s in build_pack(**inputs).sections}
    assert body["Struct shapes"] == inputs["struct_shapes"]


def test_no_struct_shapes_says_how_to_make_them(tmp_path: Path):
    assert "reverseapoc structs" in _gather(1, tmp_path, {})["struct_shapes"]


def test_matched_callee_carries_its_prototype(tmp_path: Path):
    inputs = _gather(0, tmp_path, {FUNC_B: "matched"})
    assert inputs["callees"] == (
        contextpack.Neighbour("func_00010010", "game", "matched", "int func_00010010(void)"),
    )
    unmatched = _gather(1, tmp_path, {})
    assert unmatched["callees"] == (
        contextpack.Neighbour("func_00010020", "game", "unmatched", None),
    )


def test_externs_are_the_d_symbols_the_row_touches(tmp_path: Path):
    # The symbols.csv data row _g_counter is C g_counter (07-16, D-29: its C name, not its
    # linker name).
    assert _gather(1, tmp_path, {})["externs"] == ("D_00020100", "g_counter")
    assert _gather(0, tmp_path, {})["externs"] == ()  # its only off32 targets code
    assert _gather(2, tmp_path, {})["externs"] == ()


# ---- definition heads sliced from the original text (orchestrator ruling R2-3) ----

TRICKY_UNIT = (
    '#include "common.h"\r\n'
    "#if 0\r\n"
    "int func_00010000(int a) { return a; }\r\n"
    "#endif\r\n"
    'static const char trigraphs[] = "??=??( {";\r\n'
    "/* a comment with a { brace\r\n"
    "   and a ; */ int func_00010000(void)\r\n"
    "{\r\n"
    "    return 1; /* } */\r\n"
    "}\r\n"
    "#define LIMIT 3\r\n"
    "unsigned\r\n"
    "func_00010010(void)\r\n"
    "{\r\n"
    "    return LIMIT;\r\n"
    "}\r\n"
)


def test_callee_prototype_offsets_survive_comments_trigraphs_and_crlf():
    found = contextpack.definitions(TRICKY_UNIT)
    assert set(found) == {"func_00010000", "func_00010010"}
    first = found["func_00010000"]
    assert first.head == "int func_00010000(void)"  # the #if 0 copy is dead code
    assert first.source == "int func_00010000(void)\r\n{\r\n    return 1; /* } */\r\n}"
    assert found["func_00010010"].head == "unsigned\r\nfunc_00010010(void)"  # not the #define


@pytest.mark.parametrize(
    ("unit", "name", "head", "body"),
    [
        # R2-3 names this file: its comment block before the definition holds braces and
        # backticks, and code_text's offsets do not map onto it
        ("tacp/u_00054f20.c", "func_00055080", "void func_00055080(void)",
         "\n{\n    D_0028DF70 = clock_read_ticks();\n}"),
        ("ufo2p/u_000a34f0.c", "func_000A3980", "int func_000A3980(void)", None),
    ],
)  # fmt: skip
def test_callee_prototype_on_the_real_units(unit: str, name: str, head: str, body: str | None):
    """The first match of each EXE, read as the unit readers read it (bytes, strict UTF-8,
    no newline translation). Later matches add names, so only these are pinned."""
    text = (REPO_ROOT / "src" / unit).read_bytes().decode("utf-8")
    found = contextpack.definitions(text)
    assert name in found
    assert found[name].head == head
    assert found[name].source.startswith(head + "\n{") and found[name].source.endswith("}")
    assert found[name].source in text
    if body is not None:
        assert found[name].source == head + body


def test_callee_prototype_head_skips_a_splice_before_it():
    text = "int x = 1; \\  \t\nint func_00010000(void)\n{\n    return 0;\n}\n"
    assert contextpack.definitions(text)["func_00010000"].head == "int func_00010000(void)"


def test_callee_prototype_unreadable_unit_gives_none():
    # a lone CR and an #if the D-12 parser cannot evaluate: no head is guessed
    assert contextpack.definitions("int func_00010000(void) {}\r\n#if FOO\n#endif\n") == {}
    assert contextpack.definitions("int func_00010000(void) {}\rint x;\n") == {}


# ---- look-alikes and the 24 KB cap (Task 3) ----

TARGET = tuple("abcdefghij")  # made-up mnemonics; SequenceMatcher ratio = 2 * matches / 20


def test_lookalikes_rank_by_mnemonic_similarity():
    matched = {
        0x300: (*TARGET[:9], "z"),  # 0.9
        0x100: (*TARGET[:7], "x", "y", "z"),  # 0.7
        0x200: (*TARGET[:5], "v", "w", "x", "y", "z"),  # 0.5, under the 0.6 floor
    }
    assert contextpack.lookalikes(TARGET, matched) == [(0x300, 0.9), (0x100, 0.7)]
    tied = {0x400: (*TARGET[:9], "z"), **matched, 0x050: (*TARGET[:9], "y")}
    assert contextpack.lookalikes(TARGET, tied) == [(0x050, 0.9), (0x300, 0.9), (0x400, 0.9)]
    assert contextpack.lookalikes(TARGET, tied, top=1) == [(0x050, 0.9)]


def test_lookalikes_come_from_matched_rows_with_c(tmp_path: Path):
    rows, flat, fixups, _ = _le_inputs()
    assert contextpack.mnemonics(rows[1], flat, fixups) == ("mov", "mov", "call", "ret")
    # C (ret + 15 nops) against A (call, mov, ret, 5 nops): 6 of 24 mnemonics pair up, 0.5
    inputs = _gather(2, tmp_path, {FUNC_A: "matched"}, lookalike_floor=0.5)
    (only,) = inputs["lookalikes"]
    assert (only.name, only.start, only.ratio) == ("func_00010000", FUNC_A, 0.5)
    assert only.source.startswith("int func_00010000(void)\n{")
    assert _gather(2, tmp_path, {FUNC_A: "matched"})["lookalikes"] == ()  # floor 0.6


def _big_inputs(pad: int = 1, **overrides):
    """Inputs with three 2000-byte look-alikes, three long caller lines and a 3000-byte draft;
    `pad` (at least 1, so the fenced section grows byte for byte) ASCII bytes go into the
    required idioms section."""
    lookalikes = tuple(
        Lookalike(f"func_0001{n}000", 0x10000 + n * 0x1000, 0.9 - n / 10, "/*" + "x" * 2000 + "*/")
        for n in range(1, 4)
    )
    callers = tuple(Neighbour(f"func_0002{n}000", "game", "matched", "int " + "y" * 200)
                    for n in range(1, 4))  # fmt: skip
    inputs = {
        "lookalikes": lookalikes,
        "callers": callers,
        "draft": "z" * 3000,
        "idioms": "i" * pad,
    }
    inputs.update(overrides)
    return _inputs(**inputs)


def _size(**inputs) -> int:
    return build_pack(**inputs, cap=10**9).pack_bytes


def test_pack_at_the_cap_is_kept_whole():
    pad = PACK_CAP - _size(**_big_inputs()) + 1  # the base has pad 1
    pack = build_pack(**_big_inputs(pad))
    assert pack.pack_bytes == PACK_CAP
    assert pack.truncated == ()
    assert len(pack.text.encode("utf-8")) == PACK_CAP


def test_pack_one_byte_over_is_truncated_in_order():
    looks = ("look-alike func_00013000", "look-alike func_00012000", "look-alike func_00011000")
    callers = ("caller func_00023000", "caller func_00022000", "caller func_00021000")
    stages = [
        (_size(**_big_inputs()), looks[:1], "1 of 3 look-alikes"),
        (_size(**_big_inputs(lookalikes=())), (*looks, callers[0]),
         "3 of 3 look-alikes, 1 of 3 callers"),
        (_size(**_big_inputs(lookalikes=(), callers=())), (*looks, *callers, "draft"),
         "3 of 3 look-alikes, 3 of 3 callers, draft"),
    ]  # fmt: skip
    for full, expected, header in stages:
        pad = PACK_CAP - full + 2  # one byte over: the base has pad 1
        pack = build_pack(**_big_inputs(pad))
        assert pack.truncated == expected
        assert pack.pack_bytes <= PACK_CAP
        assert f"\nTruncated: {header}\n" in pack.text
        whole = build_pack(**_big_inputs(pad), cap=10**9)
        required = ("Target listing", "Unit file", "Callees", "D_ externs", "include/common.h",
                    "Matching idioms", "Earlier notes")  # fmt: skip
        kept = {s.title: s.body for s in pack.sections}
        assert all(kept[s.title] == s.body for s in whole.sections if s.title in required)
        assert pack.to_json()["truncated"] == list(expected)


def test_required_sections_alone_over_the_cap():
    message = r"required sections plus the pack's frame and cut marks are \d+ bytes"
    with pytest.raises(ContextPackError, match=message):
        build_pack(**_big_inputs(unit_text="u" * PACK_CAP))


def test_a_pack_over_the_cap_names_its_function_size_and_cap():
    """Quick 261113: the over-cap refusal is its own ContextPackError, carrying the function,
    the size and the cap the message names, so the driver can leave just that function."""
    inputs = _big_inputs(unit_text="u" * PACK_CAP)
    with pytest.raises(contextpack.PackOverCap) as raised:
        build_pack(**inputs)
    over = raised.value
    assert isinstance(over, ContextPackError)
    assert (over.function, over.cap) == (inputs["function"], PACK_CAP)
    assert over.size > PACK_CAP
    assert f"{over.size} bytes" in str(over) and f"{PACK_CAP}-byte cap" in str(over)


def _many_callers(count: int) -> tuple[Neighbour, ...]:
    return tuple(Neighbour(f"func_{0x30000 + n:08X}", "game", "unmatched") for n in range(count))


def test_many_cut_callers_never_exhaust_the_cap():
    """Review I-1: a per-name truncation header grew by 22 bytes per cut 35-byte caller line,
    so 600 callers raised although the required sections fit. The header now summarises each
    section with counts and stays small; the per-item list is only in `truncated`."""
    required = 22_581
    base = _size(**_inputs(callers=(), lookalikes=(), draft=None, idioms="i"))
    pack = build_pack(**_inputs(callers=_many_callers(600), lookalikes=(), draft=None,
                                idioms="i" * (required - base + 1)))  # fmt: skip
    assert pack.pack_bytes <= PACK_CAP
    cut = sum(1 for item in pack.truncated if item.startswith("caller "))
    assert 0 < cut < 600
    header = next(line for line in pack.text.splitlines() if line.startswith("Truncated: "))
    assert header == f"Truncated: {cut} of 600 callers"
    assert len(pack.to_json()["truncated"]) == cut


def test_cut_sections_are_marked_in_place():
    """Review M-3: a partly cut list ends with how many items were cut, and a fully cut
    section says so instead of `none` (which means no input)."""
    pad = PACK_CAP - _size(**_big_inputs(lookalikes=())) + 2
    body = {s.title: s.body for s in build_pack(**_big_inputs(pad)).sections}
    assert body["Look-alikes"] == "cut (3 items)"
    assert body["Callers"].endswith("\n... 1 more cut")
    assert body["Callers"].count("\n- ") == 1  # two of the three caller lines stay
    pad = PACK_CAP - _size(**_big_inputs(lookalikes=(), callers=())) + 2
    body = {s.title: s.body for s in build_pack(**_big_inputs(pad)).sections}
    assert (body["Callers"], body["Ghidra draft"]) == ("cut (3 items)", "cut (1 item)")


LOOKS = ("look-alike func_00013000", "look-alike func_00012000", "look-alike func_00011000")
CALLERS = ("caller func_00023000", "caller func_00022000", "caller func_00021000")
NOTES_LABEL = "--- progress/attempts.jsonl"


def _notes(*texts: str, records: int = 2):
    return contextpack.Notes(
        texts=tuple(f"--- run0/ufo2p/func_00010010/attempt-{n}/notes.md\n{text}"
                    for n, text in enumerate(texts, start=1)),
        records=tuple(f'{{"kind": "attempt", "n": {n}, "pad": "{"r" * 500}"}}'
                      for n in range(1, records + 1)),
        records_label=NOTES_LABEL,
    )  # fmt: skip


def test_notes_render_texts_before_records():
    """M11: notes.md texts come before the attempts.jsonl records, oldest first."""
    pack = build_pack(**_inputs(notes=_notes("OLDEST", "NEWEST", records=1)))
    body = {s.title: s.body for s in pack.sections}["Earlier notes"]
    assert body.index("OLDEST") < body.index("NEWEST") < body.index(NOTES_LABEL)
    assert body.index(NOTES_LABEL) < body.index('"n": 1')


def test_notes_are_cut_only_after_the_d14_cuts_records_first():
    """M11 (an extension of D-14): notes are cut only when the pack is still over the cap
    after look-alikes, callers and the draft; the attempt records go first, oldest first."""
    notes = _notes("OLDEST" + "o" * 3000, "MIDDLE" + "m" * 3000, "NEWEST" + "n" * 3000)
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None,
                               notes=dataclasses.replace(notes, records=())))  # fmt: skip
    pack = build_pack(**_big_inputs(PACK_CAP - bare - 200, notes=notes))
    assert pack.pack_bytes <= PACK_CAP
    assert pack.truncated == (*LOOKS, *CALLERS, "draft", "attempt record 1", "attempt record 2")
    body = {s.title: s.body for s in pack.sections}["Earlier notes"]
    assert "OLDEST" in body and "MIDDLE" in body and "NEWEST" in body
    assert NOTES_LABEL not in body
    assert "2 of 2 attempt records" in pack.text.split("\n## ")[0]


def test_notes_cut_the_oldest_first_and_keep_the_newest():
    """M11: then the notes.md texts, oldest first; the newest is the last thing cut."""
    notes = _notes("OLDEST" + "o" * 3000, "MIDDLE" + "m" * 3000, "NEWEST" + "n" * 3000)
    newest = contextpack.Notes(texts=notes.texts[-1:])
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None, notes=newest))
    pack = build_pack(**_big_inputs(PACK_CAP - bare - 200, notes=notes))
    assert pack.pack_bytes <= PACK_CAP
    assert pack.truncated[7:] == ("attempt record 1", "attempt record 2", "earlier note 1",
                                  "earlier note 2")  # fmt: skip
    body = {s.title: s.body for s in pack.sections}["Earlier notes"]
    assert "NEWEST" in body and "OLDEST" not in body and "MIDDLE" not in body
    assert body.startswith("... 2 older notes and 2 attempt records cut")


# ---- 07.2-02 (999.5): the earlier give-ups and the earlier best C ----

GIVEUP_LINES = ("run1 attempt 1: stack_layout; still differs: made-up frame; suspected: made-up "
                "spill; best checks/0002.c",
                "run2 attempt 1: flags; still differs: made-up -ot; suspected: made-up flag; "
                "best none")  # fmt: skip
BEST_C = "int func_00010010(void)\n{\n    return 1; /* made-up best C */\n}"


def test_titles_of_the_new_sections():
    assert contextpack.TITLE_GIVEUPS == "Earlier give-ups"
    assert contextpack.TITLE_BEST_C == "Earlier best C"
    assert contextpack.ORDER == ORDER


def test_giveups_section():
    """Two give-up lines render just before the earlier notes, one line each, fenced."""
    pack = build_pack(**_inputs(notes=contextpack.Notes(giveups=GIVEUP_LINES)))
    titles = [s.title for s in pack.sections]
    assert titles.index("Earlier give-ups") == titles.index("Earlier notes") - 1
    body = {s.title: s.body for s in pack.sections}["Earlier give-ups"]
    assert body.startswith("```text\n") and body.endswith("\n```")
    assert body.splitlines()[1:-1] == list(GIVEUP_LINES)
    assert {s.title: s.body for s in pack.sections}["Earlier notes"] == "none"


def test_best_c_section():
    """The earlier best C sits after the draft and before the idioms, fenced like the draft."""
    pack = build_pack(**_inputs(notes=contextpack.Notes(best_c=BEST_C)))
    titles = [s.title for s in pack.sections]
    assert titles.index("Ghidra draft") + 1 == titles.index("Earlier best C")
    assert titles.index("Earlier best C") + 1 == titles.index("Matching idioms")
    body = {s.title: s.body for s in pack.sections}["Earlier best C"]
    assert body == f"```c\n{BEST_C}\n```"


def test_best_c_section_says_when_the_best_c_is_gone():
    """Todo near-miss-lane: the best earlier attempt's own C is not readable here (`best_gone`):
    with no earlier C the section says plainly that it is not available and why, instead of
    `none`; with a weaker attempt's C it says so before that C."""
    gone = "run2 attempt 2, 98.33%"
    pack = build_pack(**_inputs(notes=contextpack.Notes(best_gone=gone)))
    body = {s.title: s.body for s in pack.sections}["Earlier best C"]
    assert body.startswith("not available: ") and gone in body and "build/driver/" in body
    pack = build_pack(**_inputs(notes=contextpack.Notes(best_c=BEST_C, best_gone=gone)))
    body = {s.title: s.body for s in pack.sections}["Earlier best C"]
    assert body.startswith("not the best: ") and gone in body
    assert body.endswith(f"\n\n```c\n{BEST_C}\n```")


def test_cut_order_with_giveups_and_best_c():
    """Over the cap: look-alikes from the last, the earlier best C, callers from the last, the
    draft, attempt records oldest first, give-ups oldest first, then notes texts oldest first;
    the header names each cut and the pack fits."""
    giveups = tuple(f"run{n} attempt 1: other; still differs: {'g' * 600}; suspected: x; best none"
                    for n in (1, 2))  # fmt: skip
    notes = dataclasses.replace(_notes("OLDEST" + "o" * 3000, "NEWEST" + "n" * 3000),
                                giveups=giveups, best_c="int " + "b" * 3000)  # fmt: skip
    newest = contextpack.Notes(texts=notes.texts[-1:])
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None, notes=newest))
    pack = build_pack(**_big_inputs(PACK_CAP - bare - 400, notes=notes))
    assert pack.pack_bytes <= PACK_CAP
    assert pack.truncated == (*LOOKS, "earlier best C", *CALLERS, "draft", "attempt record 1",
                              "attempt record 2", "give-up 1", "give-up 2", "earlier note 1")
    header = pack.text.split("\n## ")[0]
    assert ("Truncated: 3 of 3 look-alikes, earlier best C, 3 of 3 callers, draft, "
            "2 of 2 attempt records, 2 of 2 give-ups, 1 of 2 earlier notes") in header
    body = {s.title: s.body for s in pack.sections}
    assert (body["Earlier best C"], body["Earlier give-ups"]) == ("cut (1 item)", "cut (2 items)")
    assert "NEWEST" in body["Earlier notes"] and "OLDEST" not in body["Earlier notes"]


def test_giveups_cut_the_oldest_first():
    giveups = tuple(f"run{n} attempt 1: other; still differs: {'g' * 600}; suspected: x; best none"
                    for n in (1, 2, 3))  # fmt: skip
    notes = contextpack.Notes(giveups=giveups)
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None,
                               notes=contextpack.Notes(giveups=giveups[-1:])))  # fmt: skip
    pack = build_pack(**_big_inputs(PACK_CAP - bare - 300, notes=notes))
    assert pack.truncated[-2:] == ("give-up 1", "give-up 2")
    body = {s.title: s.body for s in pack.sections}["Earlier give-ups"]
    assert body.startswith("... 2 older give-ups cut\n\n```text\nrun3 attempt 1")
    assert "run1 attempt" not in body and "run2 attempt" not in body


# ---- spike 015, owner ruling 2026-12-15: rows of 256 B and up get 32 KB, best C cut last ----

LARGE = contextpack.LARGE_FUNCTION_BYTES


def _all_optional_notes():
    """Two notes texts, two records, two give-ups and a 3000-byte best C, every item over the
    400 bytes of slack the large-row tests leave."""
    giveups = tuple(f"run{n} attempt 1: other; still differs: {'g' * 600}; suspected: x; best none"
                    for n in (1, 2))  # fmt: skip
    return dataclasses.replace(_notes("OLDEST" + "o" * 3000, "NEWEST" + "n" * 3000),
                               giveups=giveups, best_c="int " + "b" * 3000)  # fmt: skip


def test_large_function_constants():
    assert (contextpack.LARGE_FUNCTION_BYTES, contextpack.LARGE_PACK_CAP) == (256, 32768)
    assert contextpack.pack_cap(0) == contextpack.pack_cap(LARGE - 1) == PACK_CAP
    assert contextpack.pack_cap(LARGE) == contextpack.pack_cap(4096) == 32768


def test_a_large_function_keeps_its_best_c_while_everything_else_optional_is_cut():
    """Spike 015: on rows of 256 B and up the cap cut the earlier best C right after the
    look-alikes. There the draft, the outline, the records, the give-ups and the notes go
    first, and the best C stays."""
    notes = _all_optional_notes()
    extra = {"outline": "o" * 2000, "function_bytes": LARGE}
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None,
                               notes=contextpack.Notes(best_c=notes.best_c), **extra))  # fmt: skip
    pack = build_pack(**_big_inputs(contextpack.LARGE_PACK_CAP - bare - 400, notes=notes,
                                    **extra))  # fmt: skip
    assert PACK_CAP < pack.pack_bytes <= contextpack.LARGE_PACK_CAP
    assert pack.truncated == (*LOOKS, *CALLERS, "draft", "control-flow outline",
                              "attempt record 1", "attempt record 2", "give-up 1", "give-up 2",
                              "earlier note 1", "earlier note 2")  # fmt: skip
    body = {s.title: s.body for s in pack.sections}
    assert body["Earlier best C"] == f"```c\n{notes.best_c}\n```"
    assert body["Ghidra draft"] == body["Control-flow outline"] == "cut (1 item)"
    assert body["Earlier notes"] == "cut (4 items)"


def test_a_large_function_cuts_its_best_c_last():
    notes = _all_optional_notes()
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None, function_bytes=LARGE,
                               notes=contextpack.Notes(best_c=notes.best_c)))  # fmt: skip
    pad = contextpack.LARGE_PACK_CAP - bare + 2  # one byte over with the best C alone kept
    pack = build_pack(**_big_inputs(pad, notes=notes, function_bytes=LARGE))
    assert pack.pack_bytes <= contextpack.LARGE_PACK_CAP
    assert pack.truncated[-1] == "earlier best C"
    assert pack.truncated[:-1] == (*LOOKS, *CALLERS, "draft", "attempt record 1",
                                   "attempt record 2", "give-up 1", "give-up 2",
                                   "earlier note 1", "earlier note 2")  # fmt: skip
    assert {s.title: s.body for s in pack.sections}["Earlier best C"] == "cut (1 item)"


def _required_only(size: int, function_bytes: int) -> dict:
    """Inputs with no optional section whose pack is `size` bytes."""
    inputs = _inputs(callers=(), lookalikes=(), draft=None, notes=None, idioms="i",
                     function_bytes=function_bytes)  # fmt: skip
    return {**inputs, "idioms": "i" * (size - _size(**inputs) + 1)}


@pytest.mark.parametrize("size", [PACK_CAP + 1, 30_000, contextpack.LARGE_PACK_CAP])
def test_a_large_pack_up_to_32_kib_is_accepted(size: int):
    pack = build_pack(**_required_only(size, LARGE))
    assert (pack.pack_bytes, pack.truncated) == (size, ())


def test_a_large_pack_over_32_kib_is_over_its_cap():
    with pytest.raises(contextpack.PackOverCap) as raised:
        build_pack(**_required_only(contextpack.LARGE_PACK_CAP + 1, LARGE))
    assert raised.value.cap == contextpack.LARGE_PACK_CAP


def test_the_256_byte_threshold():
    """255 bytes keeps the 24 KB cap; 256 bytes gets the 32 KB one."""
    inputs = _required_only(PACK_CAP + 1, LARGE - 1)
    with pytest.raises(contextpack.PackOverCap) as raised:
        build_pack(**inputs)
    assert raised.value.cap == PACK_CAP
    assert build_pack(**{**inputs, "function_bytes": LARGE}).pack_bytes == PACK_CAP + 1


@pytest.mark.parametrize("function_bytes", [0, 1, LARGE - 1])
def test_a_small_function_keeps_the_24_kib_cap_and_cuts_best_c_second(function_bytes: int):
    """Under 256 bytes nothing changes: the cap is 24,576 and the best C goes right after the
    look-alikes (test_cut_order_with_giveups_and_best_c with the size given)."""
    notes = _all_optional_notes()
    newest = contextpack.Notes(texts=notes.texts[-1:])
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None, notes=newest))
    inputs = _big_inputs(PACK_CAP - bare - 400, notes=notes)
    pack = build_pack(**inputs, function_bytes=function_bytes)
    assert pack == build_pack(**inputs)
    assert pack.pack_bytes <= PACK_CAP
    assert pack.truncated == (*LOOKS, "earlier best C", *CALLERS, "draft", "attempt record 1",
                              "attempt record 2", "give-up 1", "give-up 2", "earlier note 1")


def test_gather_gives_the_function_size(tmp_path: Path):
    assert _gather(1, tmp_path, {})["function_bytes"] == FUNC_C - FUNC_B


def test_notes_as_text_stay_one_uncut_block():
    """A plain string (a manual note) is one note, rendered as before."""
    body = {s.title: s.body for s in build_pack(**_inputs()).sections}["Earlier notes"]
    assert body == "```text\nattempt 1: PARTIAL 80%, the made-up loop order differs\n```"


def test_cap_counts_utf8_bytes_not_characters():
    """Review M-10: a 2-byte character where the character count fits but the byte count is
    one over is cut; at exactly the cap in bytes the pack is kept whole."""
    base = _size(**_big_inputs())  # its idioms is one ASCII byte

    def idioms(size: int) -> str:  # `size` UTF-8 bytes, mostly 2-byte characters
        return "é" * (size // 2) + "i" * (size % 2)

    at_cap = PACK_CAP - base + 1
    whole = build_pack(**_big_inputs(idioms=idioms(at_cap)))
    assert (whole.pack_bytes, whole.truncated) == (PACK_CAP, ())
    assert len(whole.text) < PACK_CAP
    uncut = build_pack(**_big_inputs(idioms=idioms(at_cap + 1)), cap=10**9)
    assert uncut.pack_bytes == PACK_CAP + 1 and len(uncut.text) < PACK_CAP
    over = build_pack(**_big_inputs(idioms=idioms(at_cap + 1)))
    assert over.truncated == ("look-alike func_00013000",)
    assert over.pack_bytes <= PACK_CAP


def test_prototypes_render_on_one_line():
    """Review M-1: a head is printed outside any fence, so its whitespace is collapsed and
    no CR, line break, `##` or `#if` from the C text can start a markdown line."""
    callers = (
        Neighbour("func_00010010", "game", "matched", "unsigned\r\nfunc_00010010(void)"),
        Neighbour(
            "func_00010000", "game", "matched", "int /*\n## injected\n*/ func_00010000(void)"
        ),
        Neighbour("func_00010020", "game", "matched", "int\n#if 0\n#endif\nfunc_00010020(void)"),
    )
    pack = build_pack(**_inputs(callers=callers))
    assert "\r" not in pack.text
    assert _headings(pack.text) == list(ORDER)
    body = {s.title: s.body for s in pack.sections}["Callers"]
    assert body.splitlines() == [
        "- func_00010010 (game, matched): unsigned func_00010010(void);",
        "- func_00010000 (game, matched): int /* ## injected */ func_00010000(void);",
        "- func_00010020 (game, matched): int #if 0 #endif func_00010020(void);",
    ]


def test_gather_refuses_an_unknown_status(tmp_path: Path):
    """Review M-6: a typo such as `Matched` would silently drop prototypes and look-alikes."""
    assert contextpack.STATUSES == ("matched", "partial", "unmatched")
    with pytest.raises(ContextPackError, match="Matched"):
        _gather(1, tmp_path, {FUNC_A: "Matched"})


def test_pack_is_deterministic():
    assert build_pack(**_big_inputs(5000)).text == build_pack(**_big_inputs(5000)).text
    forward = {0x100: (*TARGET[:8], "y", "z"), 0x200: (*TARGET[:8], "z", "y")}
    backward = dict(reversed(forward.items()))
    assert contextpack.lookalikes(TARGET, forward) == contextpack.lookalikes(TARGET, backward)


# ---- owner hints, callee signatures and the control-flow outline (U10 todos) ----

HINT = "made-up: the first argument is a pointer to the unit struct; ignore the dead store"
SIGNATURE_LINES = ("- func_00010020 (game, unmatched): int func_00010020(int); lifter: args in "
                   "eax, the result in eax",)  # fmt: skip
OUTLINE = "16 bytes: 1 block, 0 branches (0 conditional), 0 loops, 0 switches, 0 calls, 1 return"


def test_new_sections_render_in_place():
    pack = build_pack(**_inputs(hint=HINT, callee_signatures=SIGNATURE_LINES, outline=OUTLINE))
    body = {s.title: s.body for s in pack.sections}
    assert body["Owner hints"] == f"```text\n{HINT}\n```"
    assert body["Callee signatures"] == SIGNATURE_LINES[0]
    assert body["Control-flow outline"] == f"```text\n{OUTLINE}\n```"
    assert _headings(pack.text) == list(ORDER)


def test_new_sections_say_none_without_input():
    body = {s.title: s.body for s in build_pack(**_inputs()).sections}
    for title in ("Owner hints", "Callee signatures", "Control-flow outline"):
        assert body[title] == "none", title


def test_owner_hints_are_never_cut_and_signatures_then_outline_go_after_the_draft():
    inputs = {"hint": HINT * 20, "callee_signatures": ("- s" + "s" * 2000,),
              "outline": "o" * 2000}  # fmt: skip
    bare = _size(**_big_inputs(lookalikes=(), callers=(), draft=None, notes=None, **inputs,
                               ))  # fmt: skip
    pad = PACK_CAP - bare + 2  # one byte over with the signatures and the outline kept
    pack = build_pack(**_big_inputs(pad, notes=None, **inputs))
    assert pack.pack_bytes <= PACK_CAP
    assert pack.truncated == (*LOOKS, *CALLERS, "draft", "callee signatures")
    body = {s.title: s.body for s in pack.sections}
    assert body["Callee signatures"] == "cut (1 item)"
    assert body["Owner hints"] == f"```text\n{HINT * 20}\n```"
    pack = build_pack(**_big_inputs(pad + 2100, notes=None, **inputs))
    assert pack.truncated[-2:] == ("callee signatures", "control-flow outline")
    assert "callee signatures, control-flow outline" in pack.text.split("\n## ")[0]


def _hints(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "ufo2p.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_read_hints_by_row_start(tmp_path: Path):
    path = _hints(tmp_path, f'0x00010010 = """\n{HINT}\n"""\n0x00010020 = "made-up: a flag"\n')
    hints = contextpack.read_hints(path, {FUNC_B, FUNC_C})
    assert hints == {FUNC_B: HINT + "\n", FUNC_C: "made-up: a flag"}
    assert contextpack.read_hints(tmp_path / "none.toml", {FUNC_B}) == {}


@pytest.mark.parametrize(
    ("text", "match"),
    [
        ('func_00010010 = "x"\n', "func_00010010"),  # not an address
        ('0x10010 = "x"\n', "0x10010"),  # not eight hex digits
        ("0x00010010 = 3\n", "0x00010010"),  # not text
        ('0x00010010 = " "\n', "0x00010010"),  # blank
        ('0x00010030 = "x"\n', "0x00010030"),  # no row starts there
        ("0x00010010 = \n", "ufo2p.toml"),  # not TOML
    ],
)
def test_read_hints_refuses_a_bad_entry(tmp_path: Path, text: str, match: str):
    with pytest.raises(ContextPackError, match=match):
        contextpack.read_hints(_hints(tmp_path, text), {FUNC_B, FUNC_C})


def test_read_hints_refuses_lower_case_hex(tmp_path: Path):
    """TOML keeps 0x0001001a and 0x0001001A as two keys of one row: one hint would be lost."""
    path = _hints(tmp_path, '0x0001001a = "x"\n0x0001001A = "y"\n')
    with pytest.raises(ContextPackError, match="0x0001001a"):
        contextpack.read_hints(path, {0x1001A})


@pytest.mark.parametrize("stem", ["ufo2p", "tacp"])
def test_committed_hint_files_hold_no_hint(stem: str):
    """The owner writes hints; the repository ships each file as a commented example only."""
    path = REPO_ROOT / "config" / "hints" / f"{stem}.toml"
    assert path.is_file()
    assert contextpack.read_hints(path, set()) == {}


def test_gather_carries_the_hint_and_the_callee_signatures(tmp_path: Path):
    from reverseapoc.signatures import Entry, Table

    table = Table({FUNC_C: Entry(1, 0, True)})
    inputs = _gather(1, tmp_path, {}, hint=HINT, signatures=table)
    assert inputs["hint"] == HINT
    assert inputs["callee_signatures"] == ("- func_00010020 (game, unmatched): int "
                                           "func_00010020(int); lifter: args in eax, the result "
                                           "in eax",)  # fmt: skip
    # a matched callee's prototype is in Callees already: no second copy, and no section
    assert _gather(0, tmp_path, {FUNC_B: "matched"}, signatures=table)["callee_signatures"] == ()
    missing = _gather(1, tmp_path, {}, signatures=Table({}, "made-up: no table here"))
    assert missing["callee_signatures"] == ("made-up: no table here",)  # one line, not N
    leaf = _gather(2, tmp_path, {}, signatures=Table({}, "made-up: no table here"))
    assert leaf["callee_signatures"] == ()  # no callee: no note either
    absent = _gather(0, tmp_path, {}, signatures=Table({}))
    assert absent["callee_signatures"] == ("- func_00010010 (game, unmatched): not in the "
                                           "table",)  # fmt: skip
    build_pack(**inputs)


def test_gather_outlines_only_large_rows(tmp_path: Path, monkeypatch):
    from reverseapoc import structure

    assert _gather(1, tmp_path, {})["outline"] is None  # 16 bytes: under the line
    monkeypatch.setattr(structure, "MIN_SIZE", 16)
    outline = _gather(1, tmp_path, {})["outline"]
    assert outline.splitlines()[0].startswith("16 bytes: 1 block, 0 branches")
    assert "B0  0x00010010..0x00010020  4 insns, 1 call: ret" in outline


# ---- todo cross-exe-lookalikes-in-pack: look-alikes matched in the other EXE ----

# sha256 of the pack below as the code built it before the todo (a86b0278): a pack with no
# cross-EXE look-alike stays byte for byte what it was
SAME_EXE_PACK_SHA256 = "49ce130929114f9d9b443ecb1b159cc628819106aa4248a6429f1bdecc4b0807"


def _same_exe_pack(tmp_path: Path, **overrides) -> str:
    inputs = _gather(2, tmp_path, {FUNC_A: "matched"}, lookalike_floor=0.5, **overrides)
    return build_pack(**inputs).text


def test_a_pack_with_no_cross_exe_lookalike_is_unchanged(tmp_path: Path):
    text = _same_exe_pack(tmp_path)
    assert "### func_00010000 (0x00010000, similarity 0.500)\n" in text
    assert hashlib.sha256(text.encode("utf-8")).hexdigest() == SAME_EXE_PACK_SHA256


def _tacp_candidates(status):
    """The synthetic LE's matched rows with their C, standing in for the other EXE's."""
    rows, flat, fixups, symbols = _le_inputs()
    return contextpack.lookalike_candidates(rows, flat=flat, fixups=fixups, symbols=symbols,
                                            status=status, unit_texts={UNIT_AB: UNIT_AB_TEXT})


def test_no_cross_exe_lookalike_leaves_the_pack_as_it_was(tmp_path: Path):
    today = _same_exe_pack(tmp_path)
    assert _same_exe_pack(tmp_path, others={}) == today
    assert _same_exe_pack(tmp_path, others={"tacp": ()}) == today
    assert _same_exe_pack(tmp_path, others={"tacp": _tacp_candidates({})}) == today  # none


def test_lookalike_candidates_are_the_matched_rows_with_c():
    (only,) = _tacp_candidates({FUNC_A: "matched", FUNC_B: "partial", FUNC_C: "matched"})
    assert (only.name, only.start) == ("func_00010000", FUNC_A)  # FUNC_C's unit has no text
    assert only.sequence[:3] == ("call", "mov", "ret")
    assert only.source.startswith("int func_00010000(void)\n{")


def test_a_lookalike_matched_only_in_the_other_exe_is_labelled_with_it(tmp_path: Path):
    others = {"tacp": _tacp_candidates({FUNC_A: "matched"})}
    inputs = _gather(2, tmp_path, {}, lookalike_floor=0.5, others=others)
    (only,) = inputs["lookalikes"]
    assert (only.name, only.start, only.ratio, only.exe) == ("func_00010000", FUNC_A, 0.5, "tacp")
    assert only.source.startswith("int func_00010000(void)\n{")
    body = {s.title: s.body for s in build_pack(**inputs).sections}["Look-alikes"]
    assert body.startswith("### func_00010000 (tacp, 0x00010000, similarity 0.500)\n\n```c\n")


def test_an_equal_cross_exe_lookalike_ranks_after_the_own_exe_one(tmp_path: Path):
    others = {"tacp": _tacp_candidates({FUNC_A: "matched"})}
    inputs = _gather(2, tmp_path, {FUNC_A: "matched"}, lookalike_floor=0.5, others=others)
    assert [(item.exe, item.start) for item in inputs["lookalikes"]] == [("", FUNC_A),
                                                                         ("tacp", FUNC_A)]


def test_a_cut_cross_exe_lookalike_names_its_exe():
    looks = (Lookalike("func_00011000", 0x11000, 0.9, "/*" + "x" * 2000 + "*/", "tacp"),)
    pad = PACK_CAP - _size(**_big_inputs(lookalikes=looks)) + 2  # one byte over
    pack = build_pack(**_big_inputs(pad, lookalikes=looks))
    assert pack.truncated == ("look-alike func_00011000 (tacp)",)


# ---- address order: a definition goes where its row sits (spike 014 E2, F-0021) ----

APPENDED = ('/* made up */\n#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n'
            "INCLUDE_ASM(func_00010040);\n\n/* named: a renamed row after both */\n"
            "void named_last(void)\n{\n}\n\nstruct unk_0004 {\n    short id;\n};\n\n"
            "extern struct unk_0004 table_0004[];\n\n/* void: EAX is not set */\n"
            "void func_00010010(void)\n{\n    table_0004[0].id = -1;\n}\n")  # fmt: skip
ORDER_STARTS = {"func_00010000": 0x10000, "func_00010010": 0x10010, "func_00010040": 0x10040,
                "named_last": 0x10080}  # fmt: skip


def _positions(text: str, *needles: str) -> list[int]:
    return [text.index(needle) for needle in needles]


def test_in_address_order_moves_an_appended_definition_to_its_place():
    """A definition after a row of a later address moves before the first such row, with its
    leading comment and the declarations it needs; the rest of the file keeps its order."""
    text = contextpack.in_address_order(APPENDED, ORDER_STARTS.get)
    first, moved, comment, table, later, last = _positions(
        text, "INCLUDE_ASM(func_00010000);", "void func_00010010(void)", "/* void: EAX",
        "extern struct unk_0004 table_0004[];", "INCLUDE_ASM(func_00010040);",
        "void named_last(void)")  # fmt: skip
    assert first < table < comment < moved < later < last
    assert text.count("struct unk_0004 {") == 1 and text.count("table_0004[];") == 1
    assert text.count("/* void: EAX is not set */") == 1
    assert contextpack.definitions(text)["func_00010010"].source == (
        contextpack.definitions(APPENDED)["func_00010010"].source)
    assert contextpack.in_address_order(text, ORDER_STARTS.get) == text


def test_in_address_order_leaves_an_ordered_unit_and_unknown_names_alone():
    ordered = ('#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n\n'
               "static int helper(void)\n{\n    return 1;\n}\n\n"
               "int func_00010010(void)\n{\n    return helper();\n}\n")  # fmt: skip
    assert contextpack.in_address_order(ordered, ORDER_STARTS.get) == ordered


# ---- `#pragma intrinsic` (owner ruling 2026-12-30) goes with the definition that needs it ----

_INTRINSIC_SOURCE = """#include "common.h"

double sqrt(double);
#pragma intrinsic(sqrt)
#pragma intrinsic(abs)

int func_00010000(int a)
{
    return (int)sqrt((double)a);
}
"""


def test_splice_carries_the_intrinsic_pragma_of_a_called_library_function():
    unit = '#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n'
    spliced = contextpack.splice_definition(unit, "func_00010000", _INTRINSIC_SOURCE)
    assert spliced.count("double sqrt(double);\n#pragma intrinsic(sqrt)\n") == 1
    assert "abs" not in spliced  # nothing calls it
    again = contextpack.splice_definition(spliced, "func_00010000", _INTRINSIC_SOURCE)
    assert again.count("#pragma intrinsic(sqrt)") == 1


def test_splice_still_drops_every_other_pragma():
    unit = '#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n'
    source = _INTRINSIC_SOURCE.replace("#pragma intrinsic(sqrt)", "#pragma pack(1)")
    assert "#pragma" not in contextpack.splice_definition(unit, "func_00010000", source)


@pytest.mark.parametrize(
    ("written", "carried"),
    [
        ("#pragma intrinsic(sqrt, \\\n    fabs)", None),  # None: carried whole, as written
        ("#pragma intrinsic(sqrt, \\\r\n    fabs)", None),
        ("#pragma intrinsic(sqrt) /* a\n   b */", None),
        ("/* c */ #pragma intrinsic(sqrt)", "#pragma intrinsic(sqrt)"),
        ("/* a\n   b */ #pragma intrinsic(sqrt)", "#pragma intrinsic(sqrt)"),
    ],
    ids=["continued", "continued-crlf", "comment-runs-on", "after-a-comment", "after-two-lines"],
)
def test_splice_carries_every_form_of_the_intrinsic_pragma(written: str, carried: str | None):
    """The forms hooks.asm_problem accepts and wcc386 honours: a comment is one space and a
    backslash-newline nothing (C89 translation phases 2 and 3)."""
    source = _INTRINSIC_SOURCE.replace("#pragma intrinsic(sqrt)", written)
    assert hooks.asm_problem(source, any_pragma=True, intrinsic=True) is None
    unit = '#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n'
    spliced = contextpack.splice_definition(unit, "func_00010000", source)
    assert f"double sqrt(double);\n{carried or written}\n\nint func_00010000" in spliced


@pytest.mark.parametrize(
    ("written", "carried"),
    [
        ("/* c */ #define A 1", "#define A 1"),
        ("#define A 1 /* a\n   b */", "#define A 1 /* a\n   b */"),
        ("#define \\\n    A 1", "#define \\\n    A 1"),
    ],
    ids=["after-a-comment", "comment-runs-on", "continued"],
)
def test_splice_carries_every_form_of_a_macro(written: str, carried: str):
    unit = '#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n'
    body = "int func_00010000(void)\n{\n    return A;\n}\n"
    source = f'/* c */ #include "common.h"\n\n{written}\n\n{body}'
    spliced = contextpack.splice_definition(unit, "func_00010000", source)
    assert spliced == f'#include "common.h"\n\n{carried}\n\n{body}'


@pytest.mark.parametrize("later", ["", "\ndouble sqrt(double);\n"], ids=["none", "after-it"])
def test_splice_puts_the_intrinsic_pragma_after_a_carried_prototype(later: str):
    """wcc386 ignores `#pragma intrinsic(f)` when a prototype of f follows it, so the unit's own
    pragma does not stand for the source's once the prototype is carried after it."""
    head = '#include "common.h"\n\n#pragma intrinsic(sqrt)\n\nINCLUDE_ASM(func_0000FFF0);\n\n'
    tail = "\nINCLUDE_ASM(func_00010040);\n"
    unit = f"{head}INCLUDE_ASM(func_00010000);\n{later}{tail}"
    spliced = contextpack.splice_definition(unit, "func_00010000", _INTRINSIC_SOURCE)
    block = _INTRINSIC_SOURCE.split("\n\n", 1)[1].replace("#pragma intrinsic(abs)\n", "")
    assert spliced == f"{head}{block}{later and chr(10)}{tail}"
    assert contextpack.splice_definition(spliced, "func_00010000", _INTRINSIC_SOURCE) == spliced


_TWO_NAMES = "#pragma intrinsic(sqrt, abs)"
_USES_SQRT = "int func_00010000(int a)\n{\n    return (int)sqrt((double)a);\n}\n"
_USES_ABS = "int func_00010040(int a)\n{\n    return abs(a);\n}\n"


@pytest.mark.parametrize("declared", ["int abs(int);\n", ""], ids=["in-both", "in-the-unit"])
def test_splice_moves_every_declaration_a_moved_intrinsic_pragma_names(declared: str):
    """The unit's `#pragma intrinsic(sqrt, abs)` moves above the function that needs it for
    sqrt. `int abs(int);` goes with it, before it: left below, wcc386 ignores the pragma for
    abs, which func_00010040 uses."""
    own = f"int abs(int);\ndouble sqrt(double);\n{_TWO_NAMES}\n"
    unit = f'#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n\n{own}\n{_USES_ABS}'
    source = f'#include "common.h"\n\n{declared}double sqrt(double);\n{_TWO_NAMES}\n\n{_USES_SQRT}'
    spliced = contextpack.splice_definition(unit, "func_00010000", source)
    assert spliced == (f'#include "common.h"\n\ndouble sqrt(double);\nint abs(int);\n{_TWO_NAMES}'
                       f"\n\n{_USES_SQRT}\n\n{_USES_ABS}")  # fmt: skip
    assert contextpack.splice_definition(spliced, "func_00010000", source) == spliced


@pytest.mark.parametrize("size_t", ["typedef unsigned int size_t;", '#include "made_up.h"'],
                         ids=["typedef", "header"])  # fmt: skip
def test_splice_moves_what_a_moved_intrinsic_pragmas_declarations_use(size_t: str):
    """A header is not read, so one that may declare what they use moves with them."""
    pragma = "#pragma intrinsic(sqrt, memset)\n"
    own = (f"{size_t}\nvoid *memset(void *, int, size_t);\n"
           f"double sqrt(double);\n{pragma}")  # fmt: skip
    unit = f'#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n\n{own}'
    source = f'#include "common.h"\n\ndouble sqrt(double);\n{pragma}\n{_USES_SQRT}'
    spliced = contextpack.splice_definition(unit, "func_00010000", source)
    at = _positions(spliced, size_t, "void *memset(", pragma, "int func_00010000(")
    assert at == sorted(at)


def test_in_address_order_keeps_a_two_name_intrinsic_pragma_after_its_declarations():
    own = f"double sqrt(double);\nint abs(int);\n{_TWO_NAMES}\n"
    later = _USES_ABS.replace("abs(a)", "a")
    unit = f'#include "common.h"\n\n{later}\n{own}\n{_USES_SQRT}'
    starts = {"func_00010000": 0x10000, "func_00010040": 0x10040}
    text = contextpack.in_address_order(unit, starts.get)
    assert text.startswith(f'#include "common.h"\n\n{own}\n{_USES_SQRT}')
    assert text.count("int abs(int);") == text.count("#pragma") == 1


def test_splice_leaves_a_declaration_whose_pragma_the_unit_does_not_hold():
    """The unit calls abs with no pragma for it. `int abs(int);` stays below the carried pragma,
    which wcc386 then ignores for abs, so the unit's own code keeps its call."""
    unit = f'#include "common.h"\n\nINCLUDE_ASM(func_00010000);\n\nint abs(int);\n\n{_USES_ABS}'
    source = (f'#include "common.h"\n\nint abs(int);\ndouble sqrt(double);\n{_TWO_NAMES}\n\n'
              f"{_USES_SQRT}")  # fmt: skip
    spliced = contextpack.splice_definition(unit, "func_00010000", source)
    at = _positions(spliced, "double sqrt(double);", _TWO_NAMES, "int func_00010000(",
                    "int abs(int);", _USES_ABS)  # fmt: skip
    assert at == sorted(at)


# ---- a prototype with and without `extern` is one declaration (C89 6.1.2.2, 6.5.1) ----

CALLEE = "void func_00010010(void)"


def _clashing(declaration: str, definition: str, use: str) -> str:
    """A unit whose last function (the lowest address) moves to the top past `definition` and
    uses the name that `declaration` and `definition` both declare."""
    return (f'#include "common.h"\n\n{declaration}\n\n{definition}\n\n'
            f"void func_00010000(void)\n{{\n    {use};\n}}\n")  # fmt: skip


@pytest.mark.parametrize("storage", ["extern ", ""], ids=["extern", "plain"])
@pytest.mark.parametrize("before", [True, False], ids=["declared-first", "declared-later"])
def test_in_address_order_takes_a_prototype_and_its_definition_as_one(before: bool, storage: str):
    """A function declared (`extern` or not) and defined in one file is no conflict with
    itself, and the file still declares it once, before its caller."""
    prototype, body = f"{storage}{CALLEE};", f"{CALLEE}\n{{\n}}"
    later = "void func_00010040(void)\n{\n}"
    parts = [prototype, later] if before else [later, prototype]
    text = contextpack.in_address_order(_clashing("\n\n".join(parts), body, "func_00010010()"),
                                        ORDER_STARTS.get)  # fmt: skip
    declared, caller, callee, last = _positions(
        text, f"{CALLEE};", "void func_00010000(void)", body, later)  # fmt: skip
    assert declared < caller < callee < last
    assert text.count(f"{CALLEE};") == 1 and text.count(body) == 1


@pytest.mark.parametrize(
    ("declaration", "definition", "use", "name"),
    [
        ("extern void func_00010010(int);", f"{CALLEE}\n{{\n}}", "func_00010010()",
         "func_00010010"),
        (f"static {CALLEE};", f"{CALLEE}\n{{\n}}", "func_00010010()", "func_00010010"),
        (f"extern {CALLEE};", f"static {CALLEE}\n{{\n}}", "func_00010010()", "func_00010010"),
        ("extern int D_00020000;", "int D_00020000;", "D_00020000 = 1", "D_00020000"),
        ("extern void (*D_00020000)(void);", "void (*D_00020000)(void);", "D_00020000()",
         "D_00020000"),
        ("extern int func_00010010(void), D_00020000;", "int func_00010010(void), D_00020000;",
         "D_00020000 = 1", "D_00020000"),
    ],
    ids=["parameter-type", "static-prototype", "static-definition", "data", "function-pointer",
         "data-beside-a-prototype"],
)  # fmt: skip
def test_in_address_order_still_refuses_a_real_disagreement(
    declaration: str, definition: str, use: str, name: str
):
    unit = _clashing(declaration, f"{definition}\n\nINCLUDE_ASM(func_00010040);", use)
    with pytest.raises(contextpack.SpliceConflict, match=name):
        contextpack.in_address_order(unit, ORDER_STARTS.get)
