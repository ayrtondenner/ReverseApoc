/*
 * src/ufo2p/u_00049a80.c: translation unit u_00049a80 of UFO2P.EXE, 0x00049A80..0x0004A940 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00049a80`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00049A80);
INCLUDE_ASM(func_00049CC0);
INCLUDE_ASM(func_00049E30);
INCLUDE_ASM(func_00049FC0);
INCLUDE_ASM(func_0004A360);
INCLUDE_ASM(func_0004A690);

struct unk_00AC {
    u8 pad_00[0xAA];
    u16 value;
}; /* size: 0xAC */

extern u8 D_000DE666, D_000DE628, D_000DE652, D_000DE632;
extern u8 D_000DE65C, D_000DE63C, D_000DE67A, D_000DE646;
extern u8 D_000DE634, D_000DE650, D_000DE63E, D_000DE65A;
extern u8 D_000DE670, D_000DE664, D_000DE62A, D_000DE66E;
extern u8 D_000DE620, D_000DE678, D_000DE682;

int func_0004A1E0(struct unk_00AC *p)
{
    int result;
    result = 0;
    switch (p->value) {
    case 0: if (!D_000DE666 && D_000DE628) result = 1; return result;
    case 1: if (!D_000DE652 && D_000DE632) result = 1; return result;
    case 2: if (!D_000DE65C && D_000DE63C) result = 1; return result;
    case 3: if (!D_000DE67A && D_000DE646) result = 1; return result;
    case 4: if (!D_000DE634 && D_000DE650) result = 1; return result;
    case 5: if (!D_000DE63E && D_000DE65A) result = 1; return result;
    case 6: if (!D_000DE670 && D_000DE664) result = 1; return result;
    case 7: if (!D_000DE62A && D_000DE66E) result = 1; return result;
    case 8: if (!D_000DE620 && D_000DE678) result = 1; return result;
    case 9: if (D_000DE682) result = 1; break;
    }
    return result;
}
