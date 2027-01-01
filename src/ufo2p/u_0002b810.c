/*
 * src/ufo2p/u_0002b810.c: translation unit u_0002b810 of UFO2P.EXE, 0x0002B810..0x0002C2C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002b810`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0002B810);
extern char D_001A115A[];

void func_0002B9A0(void)
{
    *(short *)((D_001A115A)) = 1;
    return;
}
INCLUDE_ASM(func_0002B9B0);
INCLUDE_ASM(func_0002B9F0);
INCLUDE_ASM(func_0002BA30);

struct unk_02A2 {
    /* 0x000 */ s16 count;
    /* 0x002 */ s16 unk_002;
    /* 0x004 */ u16 x[40];
    /* 0x054 */ u16 w[40];
    /* 0x0A4 */ u16 y[40];
    /* 0x0F4 */ u16 h[40];
    /* 0x144 */ u16 a[40];
    /* 0x194 */ s32 b[40];
    /* 0x234 */ s16 c[40];
    /* 0x284 */ u8 flags[30];
};
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
void func_0002BE80(u16 x, u16 y, u16 w, u16 h, u16 a, int flag, int b);

void func_0002BA50(u16 x, u16 y, u16 w, u16 h, u16 a, int b,
                   struct unk_02A2 *p, s16 c)
{
    s16 x2, x1, y2, y1;
    s16 i;

    i = p->count;
    x1 = D_000D4CD6;
    x2 = D_000D4CDA;
    y1 = D_000D4CD8;
    y2 = D_000D4CDC;
    D_000D4CD6 = x;
    D_000D4CDA = x + w;
    D_000D4CD8 = y;
    D_000D4CDC = y + h;
    if (i < 30) {
        p->x[i] = x;
        p->y[i] = y;
        p->w[i] = w;
        p->h[i] = h;
        p->a[i] = a;
        p->c[i] = c;
        p->b[i] = b;
        if (p->flags[i] == 0)
            func_0002BE80(x, y, w, h, a, 0, b);
        else
            func_0002BE80(x, y, w, h, a, 1, b);
        p->count++;
    }
    D_000D4CD6 = x1;
    D_000D4CDA = x2;
    D_000D4CD8 = y1;
    D_000D4CDC = y2;
}

INCLUDE_ASM(func_0002BB70);
INCLUDE_ASM(func_0002BE80);

 /* size: 0x2A2 */
