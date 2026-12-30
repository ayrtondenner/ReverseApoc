/*
 * src/ufo2p/u_00030100.c: translation unit u_00030100 of UFO2P.EXE, 0x00030100..0x00030A10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00030100`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00030100);
INCLUDE_ASM(func_00030130);

int abs(int);
#pragma intrinsic(abs)

/*
 * Approximate 2D distance: 2 * max(|dx|, |dy|) + min(|dx|, |dy|), all shorts.
 * Args in eax, edx, ebx, ecx: y0, x0, y1, x1.
 */
s16 func_00030500(s16 y0, s16 x0, s16 y1, s16 x1)
{
    s16 dx;
    s16 dy;

    dx = abs(x0 - x1);
    dy = abs(y0 - y1);
    if (dx > dy) {
        return dy + dx * 2;
    }
    return dy * 2 + dx;
}

INCLUDE_ASM(func_00030540);
INCLUDE_ASM(func_00030980);
