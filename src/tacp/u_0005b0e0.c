/*
 * src/tacp/u_0005b0e0.c: translation unit u_0005b0e0 of TACP.EXE, 0x0005B0E0..0x0005B360 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0005b0e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0220 {
    /* 0x000 */ u8 pad_000[0x38];
    /* 0x038 */ s16 field_038;
    /* 0x03A */ u8 pad_03a[0x0B];
    /* 0x045 */ u8 field_045;
    /* 0x046 */ u8 pad_046[0x0C];
    /* 0x052 */ u8 field_052;
    /* 0x053 */ u8 pad_053[0x1E];
    /* 0x071 */ u8 field_071;
    /* 0x072 */ u8 pad_072[0x86];
    /* 0x0F8 */ u16 field_0f8;
    /* 0x0FA */ u8 pad_0fa[0x04];
    /* 0x0FE */ u16 field_0fe;
    /* 0x100 */ u16 field_100;
    /* 0x102 */ u16 field_102;
    /* 0x104 */ u8 pad_104[0x11A];
    /* 0x21E */ u16 field_21e;
};
extern u8 D_0027A808;

void func_0005B0E0(struct unk_0220 *p)
{
    int a;
    int b;
    int c;
    int c2;
    int d;
    int e;
    int r;

    a = p->field_0fe;
    b = p->field_071;
    c = !D_0027A808 ? p->field_038 : 0;
    if (b != 0 || c != 0) {
        d = b * 16 * b;
        c2 = c * c;
        e = d - c2;
        c = a * 2;
        c = c * e + d + c2;
        c2 = c2 + d;
        d = c2 * 2;
        r = c / d;
        if (r <= 0) {
            r = 0;
        }
        p->field_100 = r;
        if (p->field_045 <= 1 && p->field_052 != 0) {
            p->field_100 -= 1;
        }
        if (p->field_100 <= 0) {
            p->field_100 = a > 1 ? 1 : a;
        }
    }
    if (p->field_0f8 > 0) {
        if (p->field_21e == 0) {
            p->field_102 = p->field_100 / 3 > 1 ? p->field_100 / 3 : 1;
        }
        if (p->field_21e == 1) {
            p->field_102 = p->field_100 / 2 > 1 ? p->field_100 / 2 : 1;
        }
        if (p->field_21e == 2) {
            p->field_102 = p->field_100 > 1 ? p->field_100 : 1;
        }
    }
}

INCLUDE_ASM(func_0005B2C0);

 /* size: 0x220 as far as this function reads */
