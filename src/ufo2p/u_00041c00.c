/*
 * src/ufo2p/u_00041c00.c: translation unit u_00041c00 of UFO2P.EXE, 0x00041C00..0x00041DC0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00041c00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00041C00);
INCLUDE_ASM(func_00041C70);

struct unk_0034 {
    /* 0x00 */ u8 pad_00[0xA];
    /* 0x0A */ u8 unk_0A;
    /* 0x0B */ u8 pad_0B[0x29];
}; /* size: 0x34 */

struct unk_011C {
    /* 0x000 */ u8 pad_000[0x30];
    /* 0x030 */ s16 unk_030;
    /* 0x032 */ s16 unk_032;
    /* 0x034 */ s16 unk_034;
    /* 0x036 */ u8 pad_036[0x2E];
    /* 0x064 */ u16 unk_064;
    /* 0x066 */ u8 pad_066[0x86];
    /* 0x0EC */ s16 unk_0EC;
    /* 0x0EE */ s16 unk_0EE;
    /* 0x0F0 */ s16 unk_0F0;
    /* 0x0F2 */ u8 pad_0F2[0x26];
    /* 0x118 */ s16 unk_118;
    /* 0x11A */ s16 pad_11A;
}; /* size: 0x11C (at least 0x11A) */

struct unk_0034 *func_0005C940(s32 x, s32 y, s32 z);

void func_00041CE0(struct unk_011C *p)
{
    s32 a;
    s32 b;
    s32 h;
    struct unk_0034 *t;

    a = 0;
    b = 0;
    if (p->unk_030 >= 0 && p->unk_030 < 100 && p->unk_032 >= 0 && p->unk_032 < 100
        && p->unk_034 >= 0 && p->unk_034 < 10) {
        t = func_0005C940(p->unk_030, p->unk_032, p->unk_034);
        a = (p->unk_034 << 4) + t->unk_0A;
    }
    if (p->unk_0EC >= 0 && p->unk_0EC < 100 && p->unk_0EE >= 0 && p->unk_0EE < 100
        && p->unk_0F0 >= 0 && p->unk_0F0 < 10) {
        t = func_0005C940(p->unk_0EC, p->unk_0EE, p->unk_0F0);
        h = p->unk_0F0 << 4;
        b = t->unk_0A + h;
    }
    p->unk_118 = a;
    p->unk_118 += (b - a) * p->unk_064 / 0x180;
}
