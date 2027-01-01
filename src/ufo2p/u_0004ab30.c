/*
 * src/ufo2p/u_0004ab30.c: translation unit u_0004ab30 of UFO2P.EXE, 0x0004AB30..0x0004C110 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0004ab30`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004AB30);
INCLUDE_ASM(func_0004ADA0);

void *memcpy(void *dst, const void *src, unsigned int n);
#pragma intrinsic(memcpy)
extern char *D_00182DEC;
extern char *D_00182D60;
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern short D_000D4D68;
extern short D_000D4D6A;
extern short D_000D4D6C;
extern char D_000D22E4[];
extern char D_000D22E8[];
void func_00027020(char *s, unsigned char color, short x, short y, int font);
void func_00028100(int n, unsigned char color, short x, short y, int font);

void func_0004AF90(void)
{
    int x;
    int y;
    int i;
    short color;
    char *dst;
    char *src;

    color = 1;
    x = 0x239;
    y = 0x181;
    dst = D_00182DEC + 0x181 * 640 + 0x239;
    src = D_00182D60 + 0x21 * 640 + 0x239;
    for (i = 0x181; i < 0x191; i++, dst += 640, src += 640) {
        memcpy(dst, src, 70);
    }
    D_000D4CD6 = x;
    D_000D4CD8 = y;
    D_000D4CDA = 640;
    D_000D4CDC = y + 16;
    if (D_000D4D68 < 10) {
        func_00028100(D_000D4D68, color, x + 9, y, 0);
    } else {
        func_00028100(D_000D4D68, color, x, y, 0);
    }
    func_00027020(D_000D22E4, color, x + 18, y, 0);
    if (D_000D4D6A < 10) {
        func_00027020(D_000D22E8, color, x + 20, y, 0);
        func_00028100(D_000D4D6A, color, x + 29, y, 0);
    } else {
        func_00028100(D_000D4D6A, color, x + 20, y, 0);
    }
    func_00027020(D_000D22E4, color, x + 38, y, 0);
    if (D_000D4D6C < 10) {
        func_00027020(D_000D22E8, color, x + 40, y, 0);
        func_00028100(D_000D4D6C, color, x + 49, y, 0);
    } else {
        func_00028100(D_000D4D6C, color, x + 40, y, 0);
    }
}

INCLUDE_ASM(func_0004B1B0);
