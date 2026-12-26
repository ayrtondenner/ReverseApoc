/*
 * src/tacp/u_00058be0.c: translation unit u_00058be0 of TACP.EXE, 0x00058BE0..0x000594D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00058be0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00058BE0);

struct unk_0016 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 b04;
    /* 0x05 */ u8 b05;
    /* 0x06 */ u8 b06;
    /* 0x07 */ u8 pad_07;
    /* 0x08 */ s16 w08;
    /* 0x0a */ s16 w0a;
    /* 0x0c */ s16 w0c;
    /* 0x0e */ s16 w0e;
    /* 0x10 */ s16 w10;
    /* 0x12 */ s16 w12;
    /* 0x14 */ s16 w14;
};
struct unk_0024 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ s16 w04;
    /* 0x06 */ u8 pad_06[0x1a];
    /* 0x20 */ s16 w20;
    /* 0x22 */ s16 w22;
};
extern u8 D_0027A0EA;
extern struct unk_0016 *func_00021180(void);

/* void: EAX only holds a field's value at ret; the callers decide. */
void func_00058CA0(s16 a, int b, int c, struct unk_0024 *d, s16 e, s16 f, s16 g)
{
    struct unk_0016 *out;
    struct unk_0016 *res;

    out = func_00021180();
    out->b04 = 0x13;
    res = out;
    out->w0e = d->w20;
    out->b06 = d->w04;
    out->w08 = a;
    out->b05 = g;
    out->w0a = b;
    out->w0c = c;
    if (!D_0027A0EA) {
        if (e != -1)
            out->w12 = (d->w04 / g) / 2 * 2 + 10 + e;
        else
            out->w12 = -1;
    } else {
        if (e != -1)
            out->w12 = e;
        else
            out->w12 = 1;
    }
    res->w10 = -1;
    res->w14 = f;
    if (d->w22 == 2)
        res->w10 = 30;
}

INCLUDE_ASM(func_00058D60);
INCLUDE_ASM(func_00058DD0);
INCLUDE_ASM(func_000591F0);
INCLUDE_ASM(func_00059310);

/* Record returned by func_00021180 (a free entry of the 0x16-byte table at D_0011F118). */
 /* size: 0x16 */

/* The fourth argument: only +4, +0x20 and +0x22 are read here. */
 /* size: 0x24 */
