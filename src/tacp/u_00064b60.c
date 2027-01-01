/*
 * src/tacp/u_00064b60.c: translation unit u_00064b60 of TACP.EXE, 0x00064B60..0x00065C90 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00064b60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00064B60);

struct unk_0030 {
    /* 0x00 */ s8 f00;
    /* 0x01 */ u8 pad_01[0x2F];
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 f00;
    /* 0x01 */ u8 f01;
    /* 0x02 */ u8 pad_02[0x10];
}; /* size: 0x12 */

struct unk_000C {
    /* 0x00 */ u8 f00;
    /* 0x01 */ u8 pad_01[0xB];
}; /* size: 0xC */

struct unk_049C {
    /* 0x000 */ s16 f000;
    /* 0x002 */ u8 pad_002[0x1E];
    /* 0x020 */ s16 f020;
    /* 0x022 */ u8 pad_022[2];
    /* 0x024 */ s16 f024;
    /* 0x026 */ s16 f026;
    /* 0x028 */ u8 pad_028[0x3C];
    /* 0x064 */ s16 f064;
    /* 0x066 */ u8 pad_066[2];
    /* 0x068 */ u8 f068;
    /* 0x069 */ u8 f069;
    /* 0x06A */ u8 pad_06A[2];
    /* 0x06C */ u8 f06C;
    /* 0x06D */ u8 f06D;
    /* 0x06E */ u8 pad_06E[6];
    /* 0x074 */ u8 f074;
    /* 0x075 */ u8 f075;
    /* 0x076 */ u8 pad_076[0xA];
    /* 0x080 */ s16 f080;
    /* 0x082 */ u8 pad_082[7];
    /* 0x089 */ u8 f089;
    /* 0x08A */ u8 f08A;
    /* 0x08B */ u8 pad_08B[0x191];
    /* 0x21C */ u16 f21C;
    /* 0x21E */ u8 pad_21E[0x36];
    /* 0x254 */ s16 f254;
    /* 0x256 */ s16 f256;
    /* 0x258 */ u8 pad_258[0x58];
    /* 0x2B0 */ s16 f2B0;
    /* 0x2B2 */ u8 pad_2B2[2];
    /* 0x2B4 */ s16 f2B4;
    /* 0x2B6 */ u8 pad_2B6[0x1B6];
    /* 0x46C */ u8 f46C;
    /* 0x46D */ u8 pad_46D[0x2F];
}; /* size: 0x49C */

extern s16 D_000E4C20;
extern s16 D_000E6CC0;
extern s16 D_000E6CC2;
extern s16 D_000E6D46;
extern s16 D_000E6D60;
extern s16 D_000E6D64;
extern u8 D_000E6D66;
extern struct unk_0030 D_000EA2C0[];
extern int D_001ED2CC;
extern int D_001ED2F0;
extern int D_001ED2F4;
extern struct unk_0012 D_002B2854[];
extern struct unk_0012 D_002B2855[]; /* byte 1 of the D_002B2854 elements, its own symbol */
extern struct unk_000C D_002B2E7A[];

int func_000259B0(void);
void func_0004D220(struct unk_049C *p);
void func_0004D270(struct unk_049C *p);
void func_0004D2D0(struct unk_049C *p);
void func_000646F0(struct unk_049C *p);
void func_00065C90(struct unk_049C *p);
void func_0008E420(struct unk_049C *p);

void func_00065A10(struct unk_049C *p)
{
    int enabled;
    int value;
    u8 kind;

    if (p->f080 != 0 && D_000E4C20 == 0) {
        enabled = 1;
        if (D_001ED2F4 == 1 && D_001ED2CC == 1 && D_001ED2F0 == 1
            && (p->f000 == 1 || p->f000 == 12)) {
            if (func_000259B0()) {
                enabled = 0;
            }
        }
        if (enabled) {
            if (p->f064 == p->f080) {
                func_00065C90(p);
                if (--p->f080 < p->f064) {
                    switch (p->f21C) {
                    case 0:
                        func_0004D220(p);
                        break;
                    case 1:
                        func_0004D2D0(p);
                        break;
                    case 2:
                        func_0004D270(p);
                        break;
                    }
                    if ((p->f024 == D_000E6D64 || D_000E6D66 != 0) && p->f46C == 0) {
                        func_0008E420(p);
                    }
                }
            } else {
                p->f080--;
            }
            if (p->f026 == D_000E6D46) {
                D_000E6CC2 = 1;
            }
        }
    }
    if (p->f075 < p->f074) {
        p->f075++;
    }
    if (p->f089 > p->f08A) {
        p->f089--;
    }
    if (p->f069 > p->f068) {
        p->f069--;
    }
    if (p->f06D > p->f06C) {
        p->f06D--;
    }
    if (p->f254 < p->f256) {
        p->f254++;
        func_000646F0(p);
        if (p->f020 == D_000E6D60 && p->f026 == D_000E6D46) {
            D_000E6CC0 = 1;
        }
    }
    if (p->f2B0 != 0 && D_002B2854[D_000EA2C0[p->f2B0].f00].f00 == 2) {
        kind = D_002B2E7A[D_002B2855[D_000EA2C0[p->f2B0].f00].f00].f00;
        if (kind == 5) {
            value = p->f08A + 30;
            if (value > 200) {
                value = 200;
            }
            p->f089 = value;
        }
    }
    if (p->f2B4 != 0 && D_002B2854[D_000EA2C0[p->f2B4].f00].f00 == 2) {
        kind = D_002B2E7A[D_002B2855[D_000EA2C0[p->f2B4].f00].f00].f00;
        if (kind == 5) {
            value = p->f08A + 30;
            if (value > 200) {
                value = 200;
            }
            p->f089 = value;
        }
    }
}
