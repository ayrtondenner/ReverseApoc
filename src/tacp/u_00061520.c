/*
 * src/tacp/u_00061520.c: translation unit u_00061520 of TACP.EXE, 0x00061520..0x00062740 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00061520`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

int abs(int);
#pragma intrinsic(abs)

/* Largest of the three absolute axis differences between two points. */
s16 func_00061520(s16 x1, s16 y1, s16 z1, s16 x2, s16 y2, s16 z2)
{
    s16 dist;
    s16 dx;

    dx = abs(x2 - x1);
    dist = dx;
    if (abs(y2 - y1) > dx) {
        dist = abs(y2 - y1);
    }
    if (abs(z2 - z1) > dist) {
        dist = abs(z2 - z1);
    }
    return dist;
}

INCLUDE_ASM(func_000615A0);
INCLUDE_ASM(func_00062190);
