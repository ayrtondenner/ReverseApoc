/*
 * src/tacp/u_0004b8b0.c: translation unit u_0004b8b0 of TACP.EXE, 0x0004B8B0..0x0004C350 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004b8b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004B8D0);
INCLUDE_ASM(func_0004C060);

struct unk_0056 {
    /* 0x00 */ u8 pad_00[0x47];
    /* 0x47 */ u8 unk_47;
    /* 0x48 */ u8 pad_48[0x07];
    /* 0x4F */ s8 unk_4f;
    /* 0x50 */ u8 pad_50;
    /* 0x51 */ s8 unk_51;
    /* 0x52 */ u8 pad_52[0x04];
}; /* size: 0x56 */

extern struct unk_0056 D_000F46D0[];
extern struct unk_0056 D_001048D0[];

u8 *func_0001EB80(int a, int b, int c);
short func_0004C1D0(short a, short b, short c);

short func_0004C1D0(short a, short b, short c)
{
    u8 *p;
    struct unk_0056 *q;

    p = func_0001EB80(a, b, c);
    if (p[3] != 0) {
        q = &D_001048D0[p[3]];
    } else {
        q = &D_000F46D0[p[0]];
    }
    return q->unk_51;
}

int func_0004C210(short a, short b, short c, short d, short e, short f)
{
    int result;
    u8 *p;
    struct unk_0056 *t;
    struct unk_0056 *q;

    result = 0;
    if (func_0004C1D0(a, b, c) > 0x19) {
        p = func_0001EB80(a, b, f);
        t = &D_000F46D0[*p];
        if (t->unk_47 == 0) {
            p = func_0001EB80(d, e, f);
            t = &D_000F46D0[p[0]];
            if (t->unk_47 != 0) {
                result = 1;
            } else if (p[3] != 0) {
                q = &D_001048D0[p[3]];
                if (q->unk_4f != -1 && q->unk_51 <= 0x14) {
                    result = 1;
                }
            } else if (f > 0) {
                q = &D_001048D0[func_0001EB80(d, e, (short)(f - 1))[3]];
                if (q->unk_51 >= 0x27 && q->unk_4f != -1) {
                    result = 1;
                }
            }
        }
    }
    return result;
}

int func_0004C300(int a, int b, short c, short d, short e, short f)
{
    int result;
    struct unk_0056 *p;

    result = 0;
    p = &D_000F46D0[*func_0001EB80(d, e, c)];
    if (p->unk_47 == 0) {
        if (func_0004C1D0(d, e, f) > 0x19) {
            result = 1;
        }
    }
    return result;
}
