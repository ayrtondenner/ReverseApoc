/*
 * src/ufo2p/u_00094280.c: translation unit u_00094280 of UFO2P.EXE, 0x00094280..0x00097170 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00094280`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00094280);
INCLUDE_ASM(func_000943E0);
INCLUDE_ASM(func_000946B0);
INCLUDE_ASM(func_000967E0);
INCLUDE_ASM(func_00096A20);
INCLUDE_ASM(func_00096B80);
INCLUDE_ASM(func_00096C10);
INCLUDE_ASM(func_00096D30);
INCLUDE_ASM(func_000970F0);

extern int D_000E0E7C;

struct unk_0016 {
    /* 0x00 */ s16 n;
    /* 0x02 */ s16 pad_02;
    /* 0x04 */ s16 pad_04;
    /* 0x06 */ s16 lo;
    /* 0x08 */ s16 hi;
    /* 0x0A */ u8 pad_0a[4];
    /* 0x0E */ s32 c;
    /* 0x12 */ s32 d;
}; /* size: 0x16 */

int func_0005CD00(int n);

void func_00096AB0(struct unk_0016 *p)
{
    s16 old;
    s16 r;

    if (p->n > 0 && p->n <= D_000E0E7C) {
        old = (s16)p->c;
        p->c = (u16)func_0005CD00((s16)(((p->hi + p->lo) / 2) + p->c));
        if (p->c > p->hi) {
            p->c = p->hi;
        }
        if (p->lo > p->c) {
            p->c = p->lo;
        }
        p->d += p->c - old;
    }
    if (p->c != 0 && p->lo == 0) {
        p->c = p->c - p->c / 8;
        r = func_0005CD00(100);
        if (r > 40) {
            p->c -= p->c / 5;
        }
        if (r > 70) {
            p->c -= p->c / 3;
        }
    }
}
