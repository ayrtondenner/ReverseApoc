/*
 * src/ufo2p/u_0004c9f0.c: translation unit u_0004c9f0 of UFO2P.EXE, 0x0004C9F0..0x0004D390 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0004c9f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004C9F0);
INCLUDE_ASM(func_0004CA60);
INCLUDE_ASM(func_0004CCA0);
INCLUDE_ASM(func_0004CDB0);

struct unk_0008 {
    /* 0x00 */ s32 a;
    /* 0x04 */ s32 b;
}; /* size: 0x08 */

extern s16 D_000E72D8;

struct unk_0008 func_0004CDB0(s16 a, s16 b, s16 c, s16 d);

struct unk_0008 func_0004CD70(s16 a, s16 b, s16 c, s16 d)
{
    struct unk_0008 r;

    D_000E72D8 = 1;
    r = func_0004CDB0(a, b, c, d);
    D_000E72D8 = 0;
    return r;
}
