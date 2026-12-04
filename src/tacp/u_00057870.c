/*
 * src/tacp/u_00057870.c: translation unit u_00057870 of TACP.EXE, 0x00057870..0x00058BE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00057870`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00057870);
INCLUDE_ASM(func_000578E0);
INCLUDE_ASM(func_00057C70);
INCLUDE_ASM(func_00057D20);
INCLUDE_ASM(func_00057DE0);
INCLUDE_ASM(func_00057F70);
INCLUDE_ASM(func_00058090);
INCLUDE_ASM(func_00058110);
INCLUDE_ASM(func_000581C0);
INCLUDE_ASM(func_00058830);
INCLUDE_ASM(func_00058A20);
INCLUDE_ASM(func_00058A50);
struct unk_001A {
    /* 0x00 */ s8 type;
    /* 0x01 */ u8 f_01;
    /* 0x02 */ u8 f_02;
    /* 0x03 */ u8 pad_03;
    /* 0x04 */ s16 f_04;
    /* 0x06 */ s16 f_06;
    /* 0x08 */ s16 f_08;
    /* 0x0A */ s16 f_0A;
    /* 0x0C */ s16 f_0C;
    /* 0x0E */ s8 f_0E;
    /* 0x0F */ u8 pad_0F;
    /* 0x10 */ s16 f_10;
    /* 0x12 */ u8 pad_12[4];
    /* 0x16 */ s16 f_16;
    /* 0x18 */ u8 f_18;
    /* 0x19 */ u8 f_19;
}; /* size: 0x1A */

extern struct unk_001A D_001C6F70[];

void func_00058B30(s16 a, s16 b, s16 c, s16 d, s16 e, s16 f)
{
    struct unk_001A *p;
    s16 i;

    p = D_001C6F70;
    i = 0;
    do {
        if (p->type == -1) {
            break;
        }
        i++;
        p++;
    } while (i < 400);
    if (i < 400) {
        p->type = 4;
        p->f_0A = 1;
        p->f_01 = d;
        p->f_04 = a;
        p->f_02 = e;
        p->f_06 = b;
        p->f_08 = c;
        if (p->type == 4 || p->type == 2) {
            p->f_0A += p->f_01 / p->f_02 / 2 * 2 + 10;
        }
        p->f_0C = -1;
        p->f_0E = -1;
        p->f_16 = -1;
        p->f_10 = f;
        p->f_19 = 0;
        p->f_18 = 0;
    }
}
