/*
 * src/ufo2p/u_00041ef0.c: translation unit u_00041ef0 of UFO2P.EXE, 0x00041EF0..0x000477B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00041ef0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern char D_000D4CD8[];
extern char D_000D4CD6[];
extern char D_000D4CDC[];
extern char D_000D4CDA[];
int func_00046F30(void);

int func_00041EF0(void)
{
    int r_eax;

    *(short *)((D_000D4CD8)) = 0;
    *(short *)((D_000D4CD6)) = 0;
    *(short *)((D_000D4CDC)) = 352;
    *(short *)((D_000D4CDA)) = 640;
    r_eax = func_00046F30();
    return r_eax;
}

INCLUDE_ASM(func_00042120);
INCLUDE_ASM(func_000425F0);
INCLUDE_ASM(func_00042790);
INCLUDE_ASM(func_00042C10);
INCLUDE_ASM(func_00043A20);
INCLUDE_ASM(func_00046400);
INCLUDE_ASM(func_00046F30);
INCLUDE_ASM(func_00047340);

struct unk_011A {
    /* 0x000 */ u8 pad_00[0x02];
    /* 0x002 */ s16 unk_02;
    /* 0x004 */ u8 pad_04[0x110];
    /* 0x114 */ s16 unk_114;
    /* 0x116 */ s16 unk_116;
    /* 0x118 */ s16 unk_118;
}; /* size: 0x11A, as far as it is read here */

int abs(int);
#pragma intrinsic(abs)

extern int D_000D5054, D_000D4D44, D_00182CDC, D_00182CE0;
extern short D_00183A40, D_00183A4A, D_00183A56, D_00183A60;
extern short D_00183AD2, D_00183AD4, D_00183B04, D_00183B06;
extern short D_000D4CD2, D_000D4CD4, D_000D4D42;
extern struct unk_011A *D_00182AD4[], *D_00182BD8[];
void func_0001695B(void);
void func_00017D6D(int);
void func_00017DAB(int);
void func_00017E01(int);
void func_00017E3C(int);
void func_00017E91(int, int);
void func_00017EF3(int, int);
void func_00017F57(int, int);
void func_00017FA1(int, int);
void func_00030D60(void);
void func_000311F0(void);
void func_00031E90(int);
void func_00032B50(struct unk_011A *);
void func_00036670(void);
void func_000368A0(void);
void func_00036B40(void);
void func_00037B90(void);
void func_00054720(void);
struct unk_0008 *func_0005F3E0(void);

/* void: EAX just holds a scratch zero or a callee's result at ret; the callers decide. */
void func_000469C0(void)
{
    struct unk_011A *p;
    short ox, oy, tx, ty, dy, dx, ay, ax;

    ox = D_00182CDC;
    oy = D_00182CE0;
    p = 0;
    if (D_000D5054 == 2 && D_00183A56) p = D_00182AD4[D_00183A40];
    if (D_000D5054 == 7 && D_00183A60) p = D_00182BD8[D_00183A4A];
    if (D_00183AD2 == -1) {
        *(short *)D_000D4CD8 = 0;
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
        D_000D4D44 = 0;
        func_0005F3E0();
    } else {
        func_00036670();
        func_000368A0();
    }
    if (p->unk_02 == 0) func_00032B50(p);
    D_00182CDC = p->unk_114 - p->unk_116 - 320;
    D_00182CE0 = (p->unk_114 + p->unk_116) / 2 - p->unk_118 - 176;
    ty = D_00182CE0 - D_00182CDC / 2 - 480;
    tx = D_00182CDC + ty + 320;
    D_00183B06 = tx / 32;
    D_000D4CD2 = tx % 32;
    D_00183B04 = ty / 32;
    D_000D4CD4 = ty % 32;
    D_000D4D42 = D_00182CDC % 2;
    dx = D_00182CDC - ox;
    dy = D_00182CE0 - oy;
    ay = abs(dy);
    ax = abs(dx);
    if (ay > 240 || ax > 300) {
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 0;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
    } else if (dy == 0 && dx < 0) {
        func_00017E3C(ax);
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 0;
        if (ax < 4) *(short *)D_000D4CDA = 4;
        else *(short *)D_000D4CDA = ax;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
    } else if (dy == 0 && dx > 0) {
        func_00017E01(ax);
        if (ax < 4) *(short *)D_000D4CD6 = 636;
        else *(short *)D_000D4CD6 = 640 - ax;
        *(short *)D_000D4CD8 = 0;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
    } else if (dy < 0 && dx == 0) {
        func_00017DAB(ay);
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 0;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = ay;
        func_00046F30();
    } else if (dy > 0 && dx == 0) {
        func_00017D6D(ay);
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 352 - ay;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
    } else if (dy < 0 && dx > 0) {
        func_00017E91(ax, ay);
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 0;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = ay;
        func_00046F30();
        if (ax < 4) *(short *)D_000D4CD6 = 636;
        else *(short *)D_000D4CD6 = 640 - ax;
        *(short *)D_000D4CD8 = ay;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
    } else if (dy < 0 && dx < 0) {
        func_00017EF3(ax, ay);
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 0;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = ay;
        func_00046F30();
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 0;
        if (ax < 4) *(short *)D_000D4CDA = 4;
        else *(short *)D_000D4CDA = ax;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
    } else if (dy > 0 && dx > 0) {
        func_00017F57(ax, ay);
        if (ax < 4) *(short *)D_000D4CD6 = 636;
        else *(short *)D_000D4CD6 = 640 - ax;
        *(short *)D_000D4CD8 = 0;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 352 - ay;
        *(short *)D_000D4CDA = 640 - ax;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
    } else if (dy > 0 && dx < 0) {
        func_00017FA1(ax, ay);
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 352 - ay;
        *(short *)D_000D4CDA = 640;
        *(short *)D_000D4CDC = 352;
        func_00046F30();
        *(short *)D_000D4CD6 = 0;
        *(short *)D_000D4CD8 = 0;
        if (ax < 4) *(short *)D_000D4CDA = 4;
        else *(short *)D_000D4CDA = ax;
        *(short *)D_000D4CDC = 352 - ay;
        func_00046F30();
    }
    func_00030D60();
    func_00054720();
    func_00036B40();
    if (D_00183AD2 > 0) func_00037B90();
    func_00031E90(D_00183AD4);
    func_000311F0();
    *(short *)D_000D4CD6 = 0;
    *(short *)D_000D4CD8 = 0;
    *(short *)D_000D4CDA = 640;
    *(short *)D_000D4CDC = 352;
    func_0001695B();
}

extern float D_000D227E, D_000D228A, D_000D2296, D_000D229A;
extern double D_000D2282, D_000D228E;
extern int D_001A3C70, D_001A3C74;
void func_000425F0(int, int, int, int, int);

/* No return value is consumed here; callers decide the return type. */
void func_00046840(float x0, float y0, float x1, float y1,
                   float x2, float y2, float x3, float y3,
                   signed char colour, int skip)
{
    float bx, dx, cx, cy, ax, ay, by, dy;
    float t, px, py;
    int y, x, i;

    ax = ((x1 - x2) * D_000D227E - x0 + x3) * D_000D2282;
    ay = ((y1 - y2) * D_000D227E - y0 + y3) * D_000D2282;
    bx = (x0 - x1 * D_000D228A + x2) * D_000D228E;
    by = (y0 - y1 * D_000D228A + y2) * D_000D228E;
    cx = (x2 - x0) * D_000D228E;
    cy = (y2 - y0) * D_000D228E;
    dx = (x0 + x1 * D_000D2296 + x2) * D_000D2282;
    dy = (y0 + y1 * D_000D2296 + y2) * D_000D2282;
    for (i = 0; i <= 30; i++) {
        t = i / D_000D229A;
        px = ((ax * t + bx) * t + cx) * t + dx;
        py = ((ay * t + by) * t + cy) * t + dy;
        x = px;
        y = py;
        if (skip) skip = 0;
        else func_000425F0(D_001A3C74, D_001A3C70, x, y, colour);
        D_001A3C74 = x;
        D_001A3C70 = y;
    }
}

extern volatile short D_00183AF2;
extern short D_000D4CE0, D_000D4CE2;
extern int D_000E0E80;
extern char D_000D2264[], D_000D2268[], D_000D2270[], D_000D2278[];
signed char func_000B7800(char *);
int func_000B76D0(int);

struct unk_0006 {
    /* 0x00 */ u8 * volatile ptr;
    /* 0x04 */ u8 value;
    /* 0x05 */ u8 pad_05;
}; /* size: 0x06 */

extern int D_000D4D4C;
extern struct unk_0006 *D_00182CC0;

/* void: EAX just holds a scratch pointer at ret; the callers decide. */
void func_00046800(void)
{
    int n;

    D_00182CC0--;
    while ((n = (int)D_00182CC0->ptr) != 0) {
        *D_00182CC0->ptr = D_00182CC0->value;
        D_00182CC0--;
    }
    D_000D4D4C = n;
    D_00182CC0++;
}

int func_00041F30(void)
{
    int direction, a, b, c, d;
    direction = 0;
    a = 0;
    b = 0;
    c = 0;
    d = 0;
    if (D_00183AF2 || D_000E0E80) {
        if (D_000D4CE2 < 1) {
            if (D_000D4CE0 < 480) direction |= 8;
            if (D_000D4CE0 >= 160) direction |= 1;
        } else if (D_000D4CE2 >= 479) {
            if (D_000D4CE0 < 480) direction |= 4;
            if (D_000D4CE0 >= 160) direction |= 2;
        } else if (D_000D4CE0 < 1) {
            if (D_000D4CE2 < 264) direction |= 8;
            if (D_000D4CE2 >= 88) direction |= 4;
        } else if (D_000D4CE0 >= 639) {
            if (D_000D4CE2 < 264) direction |= 1;
            if (D_000D4CE2 >= 88) direction |= 2;
        }
    }
    if (!direction) {
        if (func_000B76D0(func_000B7800(D_000D2264))) a = 1;
        if (func_000B76D0(func_000B7800(D_000D2268))) b = 1;
        if (func_000B76D0(func_000B7800(D_000D2270))) c = 1;
        if (func_000B76D0(func_000B7800(D_000D2278))) d = 1;
        if (a && b) { a = 0; b = 0; }
        if (c && d) { c = 0; d = 0; }
        if (a) {
            if (d) direction = 1;
            if (c) direction = 8;
            if (!direction) direction = 9;
        }
        if (b) {
            if (d) direction = 2;
            if (c) direction = 4;
            if (!direction) direction = 6;
        }
        if (!a && !b) {
            if (d) direction = 3;
            if (c) direction = 12;
        }
    }
    return direction;
}
