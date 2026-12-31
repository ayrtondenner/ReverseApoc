/*
 * src/tacp/u_000aa940.c: translation unit u_000aa940 of TACP.EXE, 0x000AA940..0x000AB670 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000aa940`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000AA940);
INCLUDE_ASM(func_000AB060);

struct unk_00C0 {
    /* 0x00 */ u8 pad_00[0xAA];
    /* 0xAA */ s16 x;
    /* 0xAC */ s16 y;
    /* 0xAE */ u8 pad_AE[0x10];
    /* 0xBE */ s16 be;
}; /* size: 0xC0 */

s16 func_0004C1D0(int a, int b, int c);

int func_000AB600(struct unk_00C0 *p, int n)
{
    return p->be - (func_0004C1D0(p->x, p->y, (s16)n) + n * 40);
}

/* Returns a pointer to a byte array (a map tile) for (x, y, z). */
u8 *func_0001EB80(short x, short y, short z);

int func_000AB5B0(char *p)
{
    int x;
    int z;
    int y;
    u8 *c;

    x = *(short *)(p + 0xAA);
    z = *(short *)(p + 0xAE);
    y = *(short *)(p + 0xAC);
    if (z > 0) {
        do {
            c = func_0001EB80(x, y, z);
            if (c[0] != 0 || c[3] != 0) {
                break;
            }
            z--;
        } while (z > 0);
    }
    return z;
}

extern char D_000E39C0[];
extern char D_000E39D8[];
extern int D_003357C8;
extern int D_003357D0;

int func_00013C20(char *s);

void func_000AB650(void)
{
    D_003357C8 = func_00013C20(D_000E39C0);
    D_003357D0 = func_00013C20(D_000E39D8);
}
