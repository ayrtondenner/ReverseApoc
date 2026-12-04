/*
 * src/tacp/u_000b4990.c: translation unit u_000b4990 of TACP.EXE, 0x000B4990..0x000B5C40 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b4990`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B4990);
INCLUDE_ASM(func_000B4A60);
INCLUDE_ASM(func_000B4D10);
INCLUDE_ASM(func_000B5010);
INCLUDE_ASM(func_000B5160);

extern u8 *func_0001EB80(s16 a, s16 b, s16 c);
extern u8 D_000F4717[];
extern u8 D_001048D0[];

/* Shape 4: as shape 3, with c - 1 passed directly to the second call. */
int func_000B4F90(s16 a, s16 b, s16 c)
{
    u8 *p;
    u8 *q;
    int r;

    p = func_0001EB80(a, b, c);
    r = 0;
    if (p[3] == 0 && D_000F4717[p[0] * 0x56] == 0) {
        r = 1;
        if (c > 0) {
            q = func_0001EB80(a, b, c - 1);
            q = D_001048D0 + q[3] * 0x56;
            if ((signed char)q[0x51] >= 0x27 && (signed char)q[0x4f] != -1) {
                r = 0;
            }
        }
    }
    return r;
}
