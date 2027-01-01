/*
 * src/ufo2p/u_000ac510.c: translation unit u_000ac510 of UFO2P.EXE, 0x000AC510..0x000AC9B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000ac510`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_02BE {
    /* 0x000 */ u8 pad_000[0x16];
    /* 0x016 */ u8 kind[8][8];
    /* 0x056 */ u8 used[8][8];
    /* 0x096 */ u8 pad_096[0x228];
};
extern struct unk_02BE D_000D942E[];
extern signed char D_0012EFEE[];

/* The return value is unused in the listing. */
void func_000AC510(int n, unsigned int type)
{
    int a, b, i, x, y;
    struct unk_02BE *p;
    u8 *used, *kind;

    switch (type) {
    case 1:
        a = 0x1a;
        b = 0x1b;
        break;
    case 2:
        a = 0x20;
        b = 0x21;
        break;
    case 3:
        a = 0x1c;
        b = 0x1d;
        break;
    }
    p = &D_000D942E[n];
    i = D_0012EFEE[n];
    if (i != -1) {
        y = i / 8;
        x = i % 8;
        if (p->used[y][x] == 0 && (p->kind[y][x] == a || p->kind[y][x] == b))
            return;
    }
    used = &p->used[0][0];
    kind = &p->kind[0][0];
    for (i = 0; i < 64; i++, used++, kind++) {
        if (*used == 0 && (*kind == a || *kind == b)) {
            D_0012EFEE[n] = i;
            return;
        }
    }
    D_0012EFEE[n] = -1;
}

INCLUDE_ASM(func_000AC610);

 /* size: 0x2BE */
