/*
 * src/ufo2p/u_0002e540.c: translation unit u_0002e540 of UFO2P.EXE, 0x0002E540..0x0002E710 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002e540`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0034 {
    /* 0x00 */ void (*cb)(void);
    /* 0x04 */ s32 e;
    /* 0x08 */ s32 f;
    /* 0x0C */ s32 a;
    /* 0x10 */ s32 b;
    /* 0x14 */ s32 c;
    /* 0x18 */ s32 d;
    /* 0x1C */ s32 unk_1C;
    /* 0x20 */ s32 unk_20;
    /* 0x24 */ s8 g;
    /* 0x25 */ u8 pad_25;
    /* 0x26 */ s16 unk_26;
    /* 0x28 */ s16 unk_28;
    /* 0x2A */ s32 unk_2A;
    /* 0x2E */ s32 unk_2E;
    /* 0x32 */ u8 unk_32;
    /* 0x33 */ u8 pad_33;
}; /* size: 0x34 */

extern struct unk_0034 D_00141CA8[];
extern struct unk_0034 D_00142668[];
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern volatile short D_00183B00;
extern volatile short D_00183B02;
extern volatile unsigned short D_00183AF2;

int func_00011430(void);
int func_0002E710(struct unk_0034 *p, int x, int y, int z);
struct unk_0034 *func_0002E640(int a, int b, int c, int d, int e, int f, signed char g,
                               void (*h)(void), int i);

struct unk_0034 *func_0002E600(int a, int b, int c, int d, int e, int f, signed char g,
                               void (*h)(void), int i)
{
    struct unk_0034 *p;

    p = func_0002E640(a, b, c, d, 0, 0, g, h, i);
    if (p != 0) {
        p->unk_32 = 1;
        p->unk_1C = 0;
    }
    return p;
}

void func_0002EC30(s32 a, s32 b, s32 c, s32 d, s32 e);

void func_0002E540(void)
{
    s32 sv[3];
    struct unk_0034 *p;
    s32 d8;
    s32 busy;

    sv[0] = D_000D4CD6;
    sv[1] = D_000D4CDA;
    sv[2] = D_000D4CDC;
    d8 = D_000D4CD8;
    for (p = D_00141CA8; p < D_00142668; p++) {
        busy = p->unk_20 != 0;
        if (busy && p->unk_1C == 0) {
            if (p->unk_20 == 2 || p->unk_20 == 3) {
                func_0002EC30(p->a, p->b, p->c, p->d, p->f);
            } else {
                func_0002EC30(p->a, p->b, p->c, p->d, p->e);
            }
        }
    }
    D_000D4CD6 = sv[0];
    D_000D4CDA = sv[1];
    D_000D4CD8 = d8;
    D_000D4CDC = sv[2];
}

struct unk_0034 *func_0002E640(int a, int b, int c, int d, int e, int f, signed char g,
                               void (*h)(void), int i)
{
    struct unk_0034 *q;
    struct unk_0034 *p;
    struct unk_0034 *result;
    int fl;

    q = D_00141CA8;
    p = 0;
    if (q < D_00142668) {
        do {
            if (q->unk_20 == 0) {
                p = q;
                break;
            }
            q++;
        } while (q < D_00142668);
    }
    result = p;
    if (p != 0) {
        p->a = a;
        p->b = b;
        p->c = c;
        p->d = d;
        p->g = g;
        p->unk_26 = D_00183B02;
        p->unk_28 = D_00183B00;
        p->unk_2A = func_00011430();
        p->unk_2E = i;
        p->unk_20 = func_0002E710(p, D_00183B02, D_00183B00, D_00183AF2);
        p->e = e;
        p->f = f;
        if (e == 0 && f == 0) {
            fl = 1;
        } else {
            fl = 0;
        }
        result->unk_32 = 0;
        result->unk_1C = fl;
        result->cb = h;
    }
    return result;
}
