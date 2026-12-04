/*
 * src/tacp/u_0004c350.c: translation unit u_0004c350 of TACP.EXE, 0x0004C350..0x0004D220 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004c350`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004C350);
INCLUDE_ASM(func_0004C5C0);
INCLUDE_ASM(func_0004C690);
INCLUDE_ASM(func_0004CCB0);
INCLUDE_ASM(func_0004CD20);
INCLUDE_ASM(func_0004CE70);
INCLUDE_ASM(func_0004CEC0);
INCLUDE_ASM(func_0004D090);
INCLUDE_ASM(func_0004D160);

extern u8 *func_0001EB80(s16 a, s16 b, s16 c);
extern u8 D_000F46D0[];
extern u8 D_001048D0[];

/* 0x56-byte records; the flag byte sits at +0x48 */
s32 func_0004C530(s16 a, s16 b, s16 c, s16 d)
{
    s32 r;
    s32 i1;
    u8 k;
    u8 *p;
    u8 *t1;
    u8 *t2;

    p = func_0001EB80(a, b, c);
    i1 = p[0] * 0x56;
    r = 0;
    k = p[3];
    t1 = D_000F46D0 + i1;
    t2 = D_001048D0 + k * 0x56;
    if (t1[0x48] || t2[0x48]) {
        p = func_0001EB80(a, b, d);
        t1 = D_000F46D0 + p[0] * 0x56;
        t2 = D_001048D0 + p[3] * 0x56;
        if (t1[0x48] || t2[0x48]) {
            r = 1;
        }
    }
    return r;
}
