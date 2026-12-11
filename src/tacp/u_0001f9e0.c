/*
 * src/tacp/u_0001f9e0.c: translation unit u_0001f9e0 of TACP.EXE, 0x0001F9E0..0x00021A90 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0001f9e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0001F9E0);
INCLUDE_ASM(func_00020420);
INCLUDE_ASM(func_00021180);

/* 14-byte record of D_00127D90; the first word is 0 when the slot is free. */
struct unk_000E {
    /* 0x00 */ s16 used;
    /* 0x02 */ s16 f_02;
    /* 0x04 */ s16 f_04;
    /* 0x06 */ s16 f_06;
    /* 0x08 */ s16 f_08;
    /* 0x0A */ s16 f_0A;
    /* 0x0C */ u8 f_0C;
    /* 0x0D */ u8 pad_0D;
}; /* size: 0x0E */

extern struct unk_000E D_00127D90[];

struct unk_000E *func_00021370(void)
{
    struct unk_000E *p;
    s16 i;

    p = D_00127D90;
    i = 0;
    do {
        if (p->used == 0) {
            break;
        }
        i++;
        p++;
    } while (i < 0x960);
    if (i == 0x960) {
        p = 0;
    }
    return p;
}

u8 func_00016EF0(s16 a, s16 b, s16 c);

int func_000213A0(s16 a, s16 b, s16 c, s16 d, int e)
{
    struct unk_000E *p;

    p = func_00021370();
    if (p == 0) {
        return 0;
    }
    p->used = a;
    p->f_02 = b * 0x18 + 0xC;
    p->f_04 = c * 0x18 + 0xC;
    p->f_06 = d * 0x28 + 0x14;
    p->f_0A = e;
    p->f_08 = 0;
    p->f_0C = func_00016EF0(b, c, d);
    return 1;
}

/* 8-byte record of D_001B2BB2; the first word is 0 when the slot is free. */
struct unk_0008 {
    /* 0x00 */ s16 f_00;
    /* 0x02 */ u8 data[0x06];
}; /* size: 0x08 */

extern struct unk_0008 D_001B2BB2[];

/* Returns the first free record of D_001B2BB2 (50 records), or 0 when all are used. */
struct unk_0008 *func_00021410(void)
{
    struct unk_0008 *p;
    s16 i;

    p = D_001B2BB2;
    i = 0;
    do {
        if (p->f_00 == 0) {
            break;
        }
        i++;
        p++;
    } while (i < 50);
    if (i == 50) {
        p = 0;
    }
    return p;
}

INCLUDE_ASM(func_00021440);
INCLUDE_ASM(func_000214E0);
INCLUDE_ASM(func_000217E0);
