/*
 * src/tacp/u_00087270.c: translation unit u_00087270 of TACP.EXE, 0x00087270..0x00087FF0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00087270`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_049C {
    /* 0x000 */ s16 kind;
    /* 0x002 */ u8 pad_002[0x1E];
    /* 0x020 */ s16 unk_020;
    /* 0x022 */ u8 pad_022[0x98];
    /* 0x0BA */ s16 x;
    /* 0x0BC */ s16 y;
    /* 0x0BE */ s16 z;
    /* 0x0C0 */ u8 pad_0C0[0x19E];
    /* 0x25E */ u8 unk_25E[0x23E];
};
struct unk_001E {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ s16 unk_02;
    /* 0x04 */ s16 unk_04;
    /* 0x06 */ s16 unk_06;
    /* 0x08 */ s16 unk_08;
    /* 0x0A */ s16 unk_0A;
    /* 0x0C */ s16 unk_0C;
    /* 0x0E */ s16 unk_0E;
    /* 0x10 */ s16 unk_10;
    /* 0x12 */ s16 unk_12;
    /* 0x14 */ s16 unk_14;
    /* 0x16 */ s16 unk_16;
    /* 0x18 */ s16 unk_18;
    /* 0x1A */ u8 unk_1A;
    /* 0x1B */ u8 pad_1B[3];
};
extern struct unk_049C tacrec_table[];
extern struct unk_001E D_001C9810[];
extern struct unk_001E D_001CA968[];
extern s16 D_000E6D60;
extern u8 D_00109EF0[];
extern u8 D_0010A12E[];

int func_00087270(s16 a, s16 b, s16 c, s16 d)
{
    struct unk_049C *t;
    struct unk_001E *p;
    s16 found;

    t = &tacrec_table[a];
    p = D_001C9810;
    found = 0;
    while (p < D_001CA968) {
        if (p->unk_00 == -1) {
            found = 1;
            break;
        }
        p++;
    }
    if (found) {
        p->unk_00 = 5;
        p->unk_02 = a;
        p->unk_04 = t->x;
        p->unk_06 = t->y;
        p->unk_08 = t->z;
        if (t->kind == 10 || t->kind == 11) {
            p->unk_04 -= 12;
            p->unk_06 -= 12;
        }
        p->unk_10 = 0;
        p->unk_1A = 1;
        p->unk_0A = b;
        p->unk_0C = c;
        p->unk_0E = d;
        p->unk_12 = p->unk_04;
        p->unk_14 = p->unk_06;
        p->unk_16 = p->unk_08;
        p->unk_18 = a;
        if (a != -1 && D_0010A12E[a * 0x49C + D_000E6D60] == 0 &&
            D_000E6D60 != *(s16 *)(D_00109EF0 + a * 0x49C)) {
            p->unk_1A = 0;
        }
    }
    return found;
}

INCLUDE_ASM(func_00087390);
INCLUDE_ASM(func_000873F0);
INCLUDE_ASM(func_00087450);
INCLUDE_ASM(func_000874F0);
INCLUDE_ASM(func_00087C60);

/* One 0x49C-byte record of tacrec_table; only the fields func_00087270 reads. */
 /* size: 0x49C */

/* One 0x1E-byte record of the array D_001C9810..D_001CA968; unk_00 is -1 when free. */
 /* size: 0x1E */

/* tacrec_table + 0x20 and + 0x25E: fields 0x20 and 0x25E of the first record. */

/* The first two arguments (eax, edx) are unused; the third (ebx) is a byte pointer. */
int func_00087F50(int a, int b, u8 *p)
{
    return p[1];
}

INCLUDE_ASM(func_00087F80);
