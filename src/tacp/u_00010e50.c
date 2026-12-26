/*
 * src/tacp/u_00010e50.c: translation unit u_00010e50 of TACP.EXE, 0x00010E50..0x000113C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00010e50`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_0027F6A0;
extern u8 D_0027F6A4[];
extern u8 D_0027F6A5[];
extern u8 D_0027F6A6[];
extern u8 D_000E506D;
extern u8 D_000E506E;
extern u8 D_000E506F;
extern void func_000268E1(int a, int b, int c, int d);

/* void: eax holds only the constant 251 passed to func_000268E1 at ret, so nothing is returned. */
void func_00010E50(void)
{
    int i;

    D_0027F6A0++;
    if (D_0027F6A0 == 12)
        D_0027F6A0 = 0;
    i = D_0027F6A0;
    D_000E506D = D_0027F6A4[i * 3];
    D_000E506E = D_0027F6A5[i * 3];
    D_000E506F = D_0027F6A6[i * 3];
    func_000268E1(251, D_0027F6A4[i * 3], D_0027F6A5[i * 3], D_000E506F);
}

/*
 * func_00010EE0 stays above func_00010E50: the data-in-code row D_00010EC4 sits right
 * before func_00010EE0's row, so a later switch in func_00010EE0 can only lead the unit
 * if its definition comes first in the file.
 */
INCLUDE_ASM(func_00010EE0);
