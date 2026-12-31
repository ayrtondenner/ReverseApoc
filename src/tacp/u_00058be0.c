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
INCLUDE_ASM(func_00059310);

struct unk_0030 {
    /* 0x00 */ s8 b00;
    /* 0x01 */ u8 pad_01[0x2f];
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 b00;
    /* 0x01 */ u8 pad_01[0x11];
}; /* size: 0x12 */

struct unk_0010 {
    /* 0x00 */ s16 w00;
    /* 0x02 */ u8 pad_02[0xe];
}; /* size: 0x10 */

/* One 0x26-byte record seen from three of its fields' symbols. */
struct unk_0026 {
    /* 0x00 */ s16 w00;
    /* 0x02 */ u8 pad_02[0x24];
}; /* size: 0x26 */

struct unk_0026b {
    /* 0x00 */ s8 b00;
    /* 0x01 */ u8 pad_01[0x25];
}; /* size: 0x26 */

extern s16 D_000E9E40;
extern char D_000E9E44[];
extern s16 D_000EA084;
extern struct unk_0030 D_000EA2C0[];
extern s16 D_0028E10A;
extern s16 D_0028E10C;
extern struct unk_0026 D_002B1EF8[];
extern struct unk_0026b D_002B1F16[];
extern struct unk_0026 D_002B1F18[];
extern struct unk_0010 D_002B2620[];
extern struct unk_0012 D_002B2855[];
extern u8 D_002D1568;
extern s8 D_002D1569;
extern void func_00038C20(int, int, int, int, int, int, int, char *);
extern int func_00038CF0(void (*)(void), char *);
extern void func_00058DD0(void);

void func_000591F0(void)
{
    int i;
    s16 n;

    D_000EA084 = 0;
    if (!D_0027A0EA)
        func_00038C20(0x108, 0x1ae, 0x70, D_0028E10A, 1, 0x1e, 1, D_000E9E44);
    else
        func_00038C20(0x108, 0x1ae, 0x70, D_0028E10A, 1, 6, 1, D_000E9E44);
    func_00038CF0(func_00058DD0, D_000E9E44);
    i = D_002B2620[D_002B2855[D_000EA2C0[D_000E9E40].b00].b00].w00;
    D_002D1569 = D_002B1F16[i].b00;
    n = D_002B1EF8[i].w00;
    n /= D_002B1F18[i].w00;
    if (D_002D1569 != -1) {
        D_0028E10C = n / 2;
        func_00038C20(0x108, 0x1cc, 0x70, D_0028E10C, 1, n, 1, D_000E9E44);
        func_00038CF0(func_00058DD0, D_000E9E44);
    }
    D_002D1568 = 0;
    func_00058DD0();
}

/* Record returned by func_00021180 (a free entry of the 0x16-byte table at D_0011F118). */
 /* size: 0x16 */

/* The fourth argument: only +4, +0x20 and +0x22 are read here. */
 /* size: 0x24 */
