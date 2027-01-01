/*
 * src/ufo2p/u_000514a0.c: translation unit u_000514a0 of UFO2P.EXE, 0x000514A0..0x00051810 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000514a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_000A {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ s16 f_02;
    /* 0x04 */ s16 f_04;
    /* 0x06 */ s16 f_06;
    /* 0x08 */ s16 f_08;
}; /* size: 0x0A */

struct unk_00E2 {
    /* 0x00 */ u8 data[0xE2];
};
struct unk_011A {
    /* 0x000 */ u8 pad_000[0x10A];
    /* 0x10A */ s16 index;
    /* 0x10C */ u8 pad_10C[8];
    /* 0x114 */ s16 a;
    /* 0x116 */ s16 b;
    /* 0x118 */ s16 c;
};
extern short D_000D4CD2;
extern short D_000D4CD4;
extern short D_000D4D42;
extern short D_000D4D70;
extern short D_000D4D72;
extern short D_000D4D74;
extern struct unk_00E2 *D_0018276C;
extern int D_00182CDC;
extern int D_00182CE0;
extern short D_00183B04;
extern short D_00183B06;
/* void: the callers decide; EAX holds only the last stored value at ret. */
void func_000514A0(struct unk_000A *p)
{
    int x, y, a, b;

    x = p->f_02 + (p->f_04 - p->f_02) / 2;
    y = p->f_06 + (p->f_08 - p->f_06) / 2;
    x = x * 32;
    y = y * 32;
    D_00182CDC = x - y - 320;
    D_00182CE0 = (x + y) / 2 - 176;
    a = D_00182CE0 - D_00182CDC / 2 - 480;
    b = D_00182CDC + a + 320;
    D_00183B06 = b / 32;
    D_000D4CD2 = b % 32;
    D_00183B04 = a / 32;
    D_000D4CD4 = a % 32;
    D_000D4D42 = D_00182CDC % 2;
    D_000D4D72 = D_00183B06 - 25;
    D_000D4D74 = D_00183B04 - 6;
}

void func_000515B0(struct unk_011A *p)
{
    int y, z, w;

    if (p->index == -1) {
        D_00182CDC = p->a - p->b - 320;
        y = (p->b + p->a) / 2;
        if (D_000D4D70 == 0)
            D_00182CE0 = y - p->c - 176;
        else
            D_00182CE0 = y - 176;
        z = D_00182CE0 - D_00182CDC / 2 - 480;
        w = D_00182CDC + z + 320;
        D_00183B06 = w / 32;
        D_000D4CD2 = w % 32;
        D_00183B04 = z / 32;
        D_000D4CD4 = z % 32;
        D_000D4D42 = D_00182CDC % 2;
        D_000D4D72 = D_00183B06 - 25;
        D_000D4D74 = D_00183B04 - 6;
    } else {
        func_000514A0((struct unk_000A *)&D_0018276C[p->index]);
    }
}

INCLUDE_ASM(func_000516F0);
