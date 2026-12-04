/*
 * src/ufo2p/u_000b5020.c: translation unit u_000b5020 of UFO2P.EXE, 0x000B5020..0x000B58D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b5020`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B5020);
INCLUDE_ASM(func_000B50A0);
INCLUDE_ASM(func_000B5110);
INCLUDE_ASM(func_000B5200);
INCLUDE_ASM(func_000B52A0);

/* Byte flags, one per record kind (func_000B52A0 sets them by kind). */
extern u8 D_000DE620;
extern u8 D_000DE62A;
extern u8 D_000DE634;
extern u8 D_000DE63E;
extern u8 D_000DE652;
extern u8 D_000DE65C;
extern u8 D_000DE666;
extern u8 D_000DE670;
extern u8 D_000DE67A;

/* Record of 0xE2 bytes; the kind is the signed short at +0xAA (read with movsx). */
struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xAA];
    /* 0xAA */ s16 kind;
    /* 0xAC */ u8 pad_ac[0x36];
}; /* size: 0xE2 */

/* Pointer to the record array, indexed by record number. */
extern struct unk_00E2 *D_0018276C;

int func_000B5320(int index)
{
    int result;

    result = 1;
    switch ((int)D_0018276C[index].kind) {
    case 0:
        if (D_000DE666 != 0) result = 0;
        return result;
    case 1:
        if (D_000DE652 != 0) result = 0;
        return result;
    case 2:
        if (D_000DE65C != 0) result = 0;
        return result;
    case 3:
        if (D_000DE67A != 0) result = 0;
        return result;
    case 4:
        if (D_000DE634 != 0) result = 0;
        return result;
    case 5:
        if (D_000DE63E != 0) result = 0;
        return result;
    case 6:
        if (D_000DE670 != 0) result = 0;
        return result;
    case 7:
        if (D_000DE62A != 0) result = 0;
        return result;
    case 8:
        if (D_000DE620 != 0) result = 0;
        return result;
    case 9:
        return result;
    default:
        return result;
    }
}

INCLUDE_ASM(func_000B53E0);
INCLUDE_ASM(func_000B5430);
INCLUDE_ASM(func_000B5640);
