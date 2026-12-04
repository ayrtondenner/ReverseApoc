/*
 * src/tacp/u_00063100.c: translation unit u_00063100 of TACP.EXE, 0x00063100..0x000642E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00063100`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00063100);
INCLUDE_ASM(func_000631E0);
INCLUDE_ASM(func_000635E0);
INCLUDE_ASM(func_00063C90);
INCLUDE_ASM(func_00064050);

extern char tacrec_table[];
extern int D_000E6C24;

struct unk_0036 {
    /* 0x00 */ u8 pad_00[0x32];
    /* 0x32 */ s16 idx_a;
    /* 0x34 */ s16 idx_b;
}; /* size: 0x36 */

struct unk_0030 {
    /* 0x00 */ s8 kind;
    /* 0x01 */ u8 pad_01[0x2F];
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 pad_00[0x08];
    /* 0x08 */ u8 w;
    /* 0x09 */ u8 h;
    /* 0x0A */ u8 pad_0A[0x08];
}; /* size: 0x12 */

extern struct unk_0030 D_000EA2C0[];
extern struct unk_0012 D_002B2852[];


/* void: EAX holds only the record pointer at ret, which no caller reads. */
void func_00063560(short idx)
{
    char *rec;

    rec = tacrec_table + idx * 0x49C;
    if (*(short *)(rec + 0x250) != 0) {
        if (D_000E6C24 >= *(short *)(rec + 0x250)) {
            *(short *)(rec + 0x250) = 0;
        } else {
            *(short *)(rec + 0x250) -= D_000E6C24;
        }
    }
    if (*(short *)(rec + 0x252) != 0) {
        if (*(short *)(rec + 0x252) <= D_000E6C24) {
            *(short *)(rec + 0x252) = 0;
        } else {
            *(short *)(rec + 0x252) -= D_000E6C24;
        }
    }
}

int func_00063FB0(struct unk_0036 *p)
{
    int flag;
    struct unk_0012 *q;

    flag = 0;
    if (p->idx_a != -1) {
        q = &D_002B2852[D_000EA2C0[p->idx_a].kind];
        if (q->w * q->h > 4) {
            flag = 1;
        }
    }
    if (p->idx_b != -1) {
        q = &D_002B2852[D_000EA2C0[p->idx_b].kind];
        if (q->w * q->h > 4) {
            flag = 1;
        }
    }
    return flag;
}
