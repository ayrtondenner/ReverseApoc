/*
 * src/tacp/u_0005fea0.c: translation unit u_0005fea0 of TACP.EXE, 0x0005FEA0..0x00060C00 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0005fea0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x26];
    /* 0x026 */ s16 unk_026;
    /* 0x028 */ u8 pad_028[0x1D];
    /* 0x045 */ u8 unk_045;
    /* 0x046 */ s16 unk_046[15];
    /* 0x064 */ s16 unk_064;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 unk_080;
    /* 0x082 */ u8 pad_082[0x1D2];
    /* 0x254 */ s16 unk_254;
    /* 0x256 */ u8 pad_256[0x65];
    /* 0x2BB */ u8 unk_2BB;
    /* 0x2BC */ u8 pad_2BC[0x1E0];
};
struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 unk_02;
    /* 0x03 */ u8 pad_03[0x2D];
};
struct unk_0012 {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 pad_01[0x11];
};
struct unk_000A {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 unk_04;
    /* 0x05 */ u8 unk_05;
    /* 0x06 */ u8 pad_06[4];
};
extern u8 D_001B25FC[];
extern s16 D_002B1DF8[];
extern s16 D_002B1BB8[][18];
extern struct unk_0030 D_000EA2BE[];
extern struct unk_0012 D_002B2855[];
extern struct unk_000A D_002B257C[];
extern s16 D_000E6D46;
extern s16 D_000E6CC0;
void func_0005FC20(struct unk_049C *p);

void func_0005FEA0(struct unk_049C *p, s16 arg1, s16 arg2, s16 arg3)
{
    s16 flag;
    struct unk_0030 *rec;
    struct unk_000A *q;

    flag = p->unk_080 >= p->unk_064;
    if (D_001B25FC[arg3] == 0 && p->unk_254 != 0) {
        arg1 = arg1 * D_002B1DF8[arg3] / 100;
        if (arg1 < p->unk_254) {
            arg1 = 0;
        } else {
            arg1 -= p->unk_254;
        }
    }
    if (p->unk_045 == 0) {
        if (p->unk_046[arg2] != -1) {
            rec = &D_000EA2BE[p->unk_046[arg2]];
            q = &D_002B257C[D_002B2855[rec->unk_02].unk_00];
            arg1 = arg1 * D_002B1BB8[q->unk_05][arg3] / 100;
            if (arg1 > q->unk_04) {
                arg1 -= q->unk_04;
            } else {
                arg1 = 0;
            }
        }
    } else {
        if (p->unk_046[arg2] != 0) {
            arg1 = arg1 * D_002B1BB8[p->unk_2BB][arg3] / 100;
            if (arg1 > p->unk_046[arg2]) {
                arg1 -= p->unk_046[arg2];
            } else {
                arg1 = 0;
            }
        }
    }
    arg1 = arg1 * D_002B1BB8[p->unk_2BB][arg3] / 100;
    if (arg1 != 0 && p->unk_026 == D_000E6D46) {
        D_000E6CC0 = 1;
    }
    if ((u32)(p->unk_080 + arg1) >= 0xff) {
        p->unk_080 = 0xff;
    } else {
        p->unk_080 += arg1;
        if (flag == 0) {
            func_0005FC20(p);
        }
    }
}

INCLUDE_ASM(func_00060080);
INCLUDE_ASM(func_000608A0);

 /* size: 0x49C */

 /* size: 0x30 */

 /* size: 0x12 */

 /* size: 0xA */
