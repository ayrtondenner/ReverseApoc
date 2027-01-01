/*
 * src/tacp/u_00067930.c: translation unit u_00067930 of TACP.EXE, 0x00067930..0x00069750 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00067930`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

/* one coordinate of an x, y offset pair: D_001B2468 views the x, D_001B246A the y */
struct unk_0004 {
    /* 0x00 */ s16 val;
    /* 0x02 */ s16 pad_02;
}; /* size: 0x4 */

extern int D_000E4C10;
extern int D_000E4C14;
extern int D_000E6BC4;
extern struct unk_0004 D_001B2468[];
extern struct unk_0004 D_001B246A[];
extern u8 *func_0001EB80(s16 x, s16 y, s16 z);
extern s8 *func_0001EC20(s16 x, s16 y, s16 z);
extern s8 *func_0001EC70(s16 x, s16 y, s16 z);
extern s8 *func_0001ECC0(s16 x, s16 y, s16 z);

s16 func_00067930(int x, int y, s16 z)
{
    s16 found;
    s16 i;
    s16 nx;
    s16 ny;

    found = 0;
    if (func_0001EC20(x, y, z)[0x4F] == -1) {
        found = 1;
    }
    if (!found) {
        if (func_0001EC70(x, y, z)[0x4F] == -1) {
            found = 1;
        }
        if (!found) {
            if ((s16)x + 1 < D_000E4C10 &&func_0001EC20(x + 1, y, z)[0x4F] == -1) {
                found = 1;
            }
            if (!found) {
                if ((s16)y + 1 < D_000E4C14 && func_0001EC70(x, y, z)[0x4F] == -1) {
                    found = 1;
                }
                if (!found) {
                    for (i = 0; i < 8; i++) {
                        nx = D_001B2468[i].val;
                        ny = D_001B246A[i].val;
                        nx += x;
                        ny += y;
                        if (nx >= 0 && nx < D_000E4C10 && ny >= 0 && ny < D_000E4C14) {
                            if (func_0001ECC0(nx, ny, z)[0x51] > 5) {
                                found = 1;
                                break;
                            }
                        }
                    }
                }
            }
        }
    }
    if (found) {
        if (*func_0001EB80(x, y, z) >= (u32)(D_000E6BC4 - 4)) {
            found = 0;
        }
    }
    return found;
}

struct unk_049C {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[0x62];
    /* 0x064 */ s16 hp;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 cur;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 unk_0AA;
    /* 0x0AC */ s16 unk_0AC;
    /* 0x0AE */ s16 unk_0AE;
    /* 0x0B0 */ u8 pad_0B0[0x22];
    /* 0x0D2 */ s16 unk_0D2;
    /* 0x0D4 */ s16 unk_0D4;
    /* 0x0D6 */ s16 unk_0D6;
    /* 0x0D8 */ u8 pad_0D8[0x20];
    /* 0x0F8 */ s16 unk_0F8;
    /* 0x0FA */ u8 pad_0FA[0x8];
    /* 0x102 */ s16 unk_102;
    /* 0x104 */ u8 pad_104[0xCF];
    /* 0x1D3 */ u8 unk_1D3;
    /* 0x1D4 */ u8 pad_1D4[0x40];
    /* 0x214 */ s16 a_x;
    /* 0x216 */ s16 a_y;
    /* 0x218 */ s16 a_z;
    /* 0x21A */ u8 pad_21A[0x71];
    /* 0x28B */ u8 unk_28B;
    /* 0x28C */ u8 pad_28C[0x14];
    /* 0x2A0 */ s16 b_x;
    /* 0x2A2 */ s16 b_y;
    /* 0x2A4 */ s16 b_z;
    /* 0x2A6 */ u8 pad_2A6[0x1F6];
};
extern struct unk_049C tacrec_table[];

s16 func_00067AB0(int x, int y, int z, int skip)
{
    s16 i;
    s16 found;
    struct unk_049C *p;

    i = 0;
    p = tacrec_table;
    found = 0;
    do {
        if (i != (s16)skip && p->id != -1 && p->hp != 0 && p->cur < p->hp) {
            if ((s16)z == p->b_z && (s16)y == p->b_y && (s16)x == p->b_x) {
                found = 1;
                break;
            }
            if ((s16)z == p->a_z && (s16)y == p->a_y && (s16)x == p->a_x) {
                found = 1;
                break;
            }
        }
        i++;
        p++;
    } while (i < 60);
    return found;
}

INCLUDE_ASM(func_00067B60);
INCLUDE_ASM(func_00068570);
INCLUDE_ASM(func_00068BD0);
INCLUDE_ASM(func_00068F50);
INCLUDE_ASM(func_00069070);
INCLUDE_ASM(func_000691B0);
INCLUDE_ASM(func_00069330);

extern void func_00047A10(int);
extern void func_00048130(int, struct unk_049C *);
extern s16 func_00049E10(int, int, int, int);
extern s16 func_00049EC0(struct unk_049C *);
extern void func_0004F280(int);
extern void func_00069580(int, int);
extern s16 func_00075E40(int, int, int);

/* void: eax holds only a callee's leftover at ret */
void func_00069420(s16 id)
{
    struct unk_049C *p;
    s16 idle;
    s16 dir;

    p = &tacrec_table[id];
    idle = 0;
    if (p->unk_0F8 == 0 && p->unk_102 == 0) {
        idle = 1;
    }
    if (idle) {
        dir = func_00049EC0(p);
        if (func_00049E10(p->unk_0AA, p->unk_0AC, p->unk_0AE, dir) > 2) {
            func_00069580(id, dir);
        }
    }
    if (p->unk_28B) {
        dir = func_00049EC0(p);
        if (func_00049E10(p->a_x, p->a_y, p->a_z, dir) == 0) {
            func_00048130(func_00075E40(p->unk_0AA, p->unk_0AC, p->unk_0AE), p);
            func_0004F280(id);
            p->unk_1D3 = 1;
            p->unk_28B = 0;
        } else if (p->unk_0AA == p->unk_0D2 && p->unk_0AC == p->unk_0D4
                   && p->unk_0AE == p->unk_0D6) {
            if (func_00049E10(p->unk_0D2, p->unk_0D4, p->unk_0D6, dir) > 2) {
                func_00069580(id, dir);
                return;
            }
            func_00047A10(id);
        }
    }
}

INCLUDE_ASM(func_00069580);

 /* size: 0x49C */
