/*
 * src/tacp/u_00053bc0.c: translation unit u_00053bc0 of TACP.EXE, 0x00053BC0..0x00054BB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00053bc0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00053BC0);
INCLUDE_ASM(func_00053CF0);
INCLUDE_ASM(func_00053E20);
INCLUDE_ASM(func_00054390);
INCLUDE_ASM(func_00054480);
INCLUDE_ASM(func_00054570);
INCLUDE_ASM(func_00054800);

struct unk_0030 {
    /* 0x00 */ u8 unk_00[2];
    /* 0x02 */ s8 field_02;
    /* 0x03 */ u8 field_03;
    /* 0x04 */ u8 field_04;
    /* 0x05 */ u8 field_05;
    /* 0x06 */ u8 unk_06[0x2A];
}; /* size: 0x30 */

extern struct unk_0030 D_000EA2BE[];
extern struct unk_0030 D_000F2F5E[];
extern int D_0028DF1C;
extern int D_0028DF20;
extern struct unk_0030 *D_002D136C[]; /* D_002D1370 - 4: the list seen from index 1 */
extern struct unk_0030 *D_002D1370[];

void *memset(void *dst, int value, unsigned int size);

int func_00054AE0(short a, short b)
{
    struct unk_0030 *p;
    int i;

    if (b != D_0028DF1C) {
        D_0028DF20 = 0;
        memset(D_002D1370, 0, 200);
        for (p = D_000EA2BE; p < D_000F2F5E; p++) {
            if (p->field_02 > -1 && p->field_03 == b && p->field_04 == 0) {
                D_002D136C[1 + D_0028DF20++] = p;
            }
        }
        D_0028DF1C = b;
    }
    i = 0;
    while (D_002D1370[i] != 0) {
        p = D_002D1370[i++];
        if (p->field_05 == a && p->field_04 == 0) {
            return p - D_000EA2BE;
        }
    }
    return -1;
}
