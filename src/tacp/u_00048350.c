/*
 * src/tacp/u_00048350.c: translation unit u_00048350 of TACP.EXE, 0x00048350..0x00049E00 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00048350`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00048350);
INCLUDE_ASM(func_00049C30);

s16 func_00049A10(s16 a, s16 b, s16 c, s16 d, s16 e, s16 f)
{
    s16 dx;
    s16 dy;
    s16 dz;
    s16 r;

    r = 0;
    dx = d - a;
    dy = e - b;
    dz = f - c;
    if (dx == 0 && dy == -1) {
        r = 0;
    } else if (dx == 1 && dy == -1) {
        r = 1;
    } else if (dx == 1 && dy == 0) {
        r = 2;
    } else if (dx == 1 && dy == 1) {
        r = 3;
    } else if (dx == 0 && dy == 1) {
        r = 4;
    } else if (dx == -1 && dy == 1) {
        r = 5;
    } else if (dx == -1 && dy == 0) {
        r = 6;
    } else if (dx == -1 && dy == -1) {
        r = 7;
    } else if (dz == -1) {
        r = 8;
    } else if (dz == 1) {
        r = 9;
    }
    return r;
}

int func_00049B00(int a, int b, int c)
{
    int hi;
    int mid;
    int lo;

    if (a < 0) {
        a = -a;
    }
    if (b < 0) {
        b = -b;
    }
    if (c < 0) {
        c = -c;
    }
    if (a > b) {
        if (b > c) {
            hi = a;
            mid = b;
            lo = c;
        } else if (c > a) {
            hi = c;
            mid = a;
            lo = b;
        } else {
            hi = a;
            mid = c;
            lo = b;
        }
    } else {
        if (a > c) {
            hi = b;
            mid = a;
            lo = c;
        } else if (c > b) {
            hi = c;
            mid = b;
            lo = a;
        } else {
            hi = b;
            mid = c;
            lo = a;
        }
    }
    return lo * 4 + (mid - lo) * 3 + (hi - mid) * 2;
}

extern s8 D_0010491F[];
extern s8 D_000F471F[];
u8 *func_0001EB80(int a, int b, int c);
s16 func_00049E10(int a, int b, int c, int d);

int func_00049B80(s16 a, s16 b, s16 c, s16 d)
{
    u8 *p;
    int r;

    p = func_0001EB80(a, b, c);
    if (p[3] == 0) {
        if (p[0] != 0) {
            r = D_000F471F[p[0] * 0x56];
        } else {
            r = 4;
        }
    } else {
        r = D_0010491F[p[3] * 0x56];
        if (r <= 0 && p[0] != 0) {
            r = D_000F471F[p[0] * 0x56];
        }
    }
    if (r <= 0) {
        r = 4;
    }
    if (d != -1) {
        r += func_00049E10(a, b, c, d) / 2;
    }
    return r;
}
