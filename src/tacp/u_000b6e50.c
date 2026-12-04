/*
 * src/tacp/u_000b6e50.c: translation unit u_000b6e50 of TACP.EXE, 0x000B6E50..0x000B99B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b6e50`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B6E50);
INCLUDE_ASM(func_000B70D0);

struct unk_0072 {
    /* 0x00 */ u8 pad_00[0x38];
    /* 0x38 */ s16 f38;
    /* 0x3A */ u8 pad_3a[0x0B];
    /* 0x45 */ u8 f45;
    /* 0x46 */ u8 pad_46[0x0C];
    /* 0x52 */ u8 f52;
    /* 0x53 */ u8 pad_53[0x05];
    /* 0x58 */ u8 f58;
    /* 0x59 */ u8 f59;
    /* 0x5A */ u8 f5a;
    /* 0x5B */ u8 pad_5b[0x16];
    /* 0x71 */ u8 f71;
}; /* size: 0x72 */

extern u8 D_0027A808;

/* void: EAX holds only the last byte load at ret; the callers decide. */
void func_000B9920(struct unk_0072 *p)
{
    int a;
    int b;
    int c;
    int c2;
    int d;
    int r;

    b = p->f71;
    a = p->f58;
    c = !D_0027A808 ? p->f38 : 0;
    if (b == 0 && c == 0) {
        return;
    }
    c2 = c * c;
    d = b * 16 * b;
    c = d - c2;
    b = a * 2 * c + d + c2;
    c2 = c2 + d;
    d = c2 * 2;
    r = b / d;
    if (r <= 0) {
        r = 0;
    }
    p->f59 = r;
    if (p->f45 <= 1 && p->f52 != 0) {
        p->f59 -= 10;
    }
    if (p->f59 <= 9) {
        p->f59 = 10;
    }
    p->f5a = p->f59;
}
