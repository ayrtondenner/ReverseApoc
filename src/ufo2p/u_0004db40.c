/*
 * src/ufo2p/u_0004db40.c: translation unit u_0004db40 of UFO2P.EXE, 0x0004DB40..0x0004DFD0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0004db40`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004DB40);

struct unk_016A {
    /* 0x00 */ u8 pad_00[0x4E];
    /* 0x4E */ s16 w4e;
    /* 0x50 */ s16 w50;
    /* 0x52 */ s16 w52;
    /* 0x54 */ u8 pad_54[0x1A];
    /* 0x6E */ s16 w6e;
    /* 0x70 */ u8 pad_70[0x5E];
    /* 0xCE */ s8 bce;
    /* 0xCF */ u8 pad_cf[6];
    /* 0xD5 */ s8 bd5;
    /* 0xD6 */ s16 tbl_d6[5];
    /* 0xE0 */ s16 tbl_e0[5];
    /* 0xEA */ s16 w_ea;
    /* 0xEC */ u8 pad_ec[0x14];
    /* 0x100 */ s16 w100;
    /* 0x102 */ s16 w102;
    /* 0x104 */ u8 pad_104[3];
    /* 0x107 */ s8 b107;
    /* 0x108 */ u8 pad_108[2];
    /* 0x10A */ s16 w10a;
    /* 0x10C */ u8 pad_10c[0x20];
    /* 0x12C */ s16 w12c;
    /* 0x12E */ s16 w12e;
    /* 0x130 */ u8 pad_130[0x38];
    /* 0x168 */ s16 w168;
}; /* size: 0x16A */

extern char D_00160FD8[];

void func_0003C370(struct unk_016A *p);
s16 func_0005FBD0(s16 idx);

void func_0004DEF0(struct unk_016A *p, s16 a, s16 b, s16 c)
{
    s32 idx;

    if (p->bd5 != 0) {
        p->w4e = p->tbl_d6[p->w_ea];
        p->w50 = p->tbl_e0[p->w_ea];
        func_0003C370(p);
    } else {
        p->w4e = a;
        p->w50 = b;
        p->w52 = c;
    }
    if (p->w100 != 0) {
        if ((p->w6e == 0 || p->b107 != 0) && p->w102 == 0) {
            p->w102 = 2;
            p->w6e = 2;
        }
        idx = p->w10a;
        p->bce = 9;
        if (idx != -1) {
            if (idx != -1 && p->w12c == 0 && p->w168 >= p->w12e) {
                p->w168 = p->w12e - 1;
            }
            func_0005FBD0((s16)(((char *)p - D_00160FD8) / 630));
        } else {
            p->b107 = 0;
        }
    }
}
