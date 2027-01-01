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
INCLUDE_ASM(func_0004D160);

/* One record of tacrec_table; only the fields func_0004D090 reads are named. */
struct unk_049C {
    /* 0x000 */ u8 pad_000[0xAA];
    /* 0x0AA */ s16 field_0AA;
    /* 0x0AC */ s16 field_0AC;
    /* 0x0AE */ s16 field_0AE;
    /* 0x0B0 */ u8 pad_0B0[0x28];
    /* 0x0D8 */ s16 field_0D8;
    /* 0x0DA */ s16 field_0DA;
    /* 0x0DC */ s16 field_0DC;
    /* 0x0DE */ u8 pad_0DE[0x10];
    /* 0x0EE */ s16 field_0EE;
    /* 0x0F0 */ u8 pad_0F0[0x1CC];
    /* 0x2BC */ u8 field_2BC;
    /* 0x2BD */ u8 field_2BD;
    /* 0x2BE */ u8 pad_2BE[0x1DE];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern s16 func_0004D870(s16 a, s16 b, s16 c, s16 d, s16 e, s16 f, s16 g, s16 h);
extern s16 func_0004C060(s16 a, s16 b, s16 c, s16 d, s16 e, s16 f, s16 g, s16 h, s16 i, s16 j);

s16 func_0004D090(struct unk_049C *p)
{
    s16 r;

    r = 0;
    if (func_0004D870(p->field_0AA, p->field_0AC, p->field_0AE, p->field_0D8,
                      p->field_0DA, p->field_0DC, p->field_2BC, p->field_0EE) == 2
        && p->field_2BD == 0) {
        if (func_0004C060(p->field_0AA, p->field_0AC, p->field_0AE, p->field_0D8,
                          p->field_0DA, p->field_0DC, p->field_2BC, 0, p->field_0EE,
                          ((char *)p - (char *)tacrec_table) / 0x49C) == 0) {
            r = 1;
        }
    }
    return r;
}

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
