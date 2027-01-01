/*
 * src/tacp/u_0004b8b0.c: translation unit u_0004b8b0 of TACP.EXE, 0x0004B8B0..0x0004C350 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004b8b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004B8D0);

struct unk_049C {
    /* 0x000 */ s16 type;
    /* 0x002 */ u8 pad_002[0x62];
    /* 0x064 */ s16 unk_064;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 unk_080;
    /* 0x082 */ u8 pad_082[0x5E];
    /* 0x0E0 */ s16 unk_0E0;
    /* 0x0E2 */ s16 unk_0E2;
    /* 0x0E4 */ s16 unk_0E4;
    /* 0x0E6 */ s16 unk_0E6;
    /* 0x0E8 */ s16 unk_0E8;
    /* 0x0EA */ s16 unk_0EA;
    /* 0x0EC */ u8 pad_0EC[0x1CB];
    /* 0x2B7 */ u8 unk_2B7;
    /* 0x2B8 */ u8 pad_2B8[0x1E4];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern struct unk_049C D_0011B360[];
extern short D_00284DFE;
extern short D_00284E00;
extern short D_00284E02;
extern short D_00284E04;
extern short D_00284E06;
extern short D_00284E08;

short func_0004D870(short a, short b, short c, short d, short e, short f, short g, short i);
void func_0004D360(short a, short b, short c, short d, short e, short f, short v, short i,
                   struct unk_049C *rec);

short func_0004C060(short a, short b, short c, short d, short e, short f, short g, short h, short i,
                  short j)
{
    short result;
    short v;
    struct unk_049C *rec;
    struct unk_049C *p;

    result = 0;
    v = 0;
    rec = &tacrec_table[j];
    if ((h == 0 && rec->unk_2B7 != 0) || rec->type == 3) {
        v = func_0004D870(a, b, c, d, e, f, g, i);
    }
    func_0004D360(a, b, c, d, e, f, v, i, rec);
    for (p = tacrec_table; p < D_0011B360; p++) {
        if (p->type != -1 && p->unk_064 != 0 && p->unk_064 > p->unk_080 && p != rec &&
            D_00284DFE < p->unk_0E6 && D_00284E00 > p->unk_0E0 &&
            D_00284E02 < p->unk_0E8 && D_00284E04 > p->unk_0E2 &&
            D_00284E06 < p->unk_0EA && D_00284E08 > p->unk_0E4) {
            result = (short)(p - tacrec_table) + 1;
            break;
        }
    }
    return result;
}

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
