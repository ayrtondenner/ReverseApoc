/*
 * src/ufo2p/u_00063480.c: translation unit u_00063480 of UFO2P.EXE, 0x00063480..0x00063B90 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00063480`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00063480);

struct unk_0006 {
    /* 0x00 */ s16 pad_00;
    /* 0x02 */ s16 x;
    /* 0x04 */ s16 y;
};
struct unk_0276 {
    /* 0x000 */ s16 pad_000;
    /* 0x002 */ s16 kind;
    /* 0x004 */ u8 pad_004[0x110];
    /* 0x114 */ s16 x;
    /* 0x116 */ s16 y;
    /* 0x118 */ u8 pad_118[0x159];
    /* 0x271 */ u8 active;
    /* 0x272 */ u8 pad_272[4];
};
extern struct unk_0276 D_00160FD8[];

int func_000634D0(struct unk_0006 *a)
{
    struct unk_0276 *p;
    int found;
    int i;

    p = D_00160FD8;
    found = 0;
    for (i = 0; i < 0x50; i++, p++) {
        if (p->kind != 1 || p->active == 0 || p->x != a->x || p->y != a->y) {
            continue;
        }
        found = 1;
        break;
    }
    return found;
}

INCLUDE_ASM(func_00063530);
INCLUDE_ASM(func_000636D0);
INCLUDE_ASM(func_00063800);
INCLUDE_ASM(func_00063970);

 /* size: not known, 0x06 read here */

 /* size: 0x276 */


char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)

int func_0005CD00(int a);

extern char D_000E7902[];
extern char D_000D2494[];
extern char D_000E7362[];

void func_00063A10(s16 a, s16 b, u16 c, char *dst)
{
    s16 idx;
    s16 n;

    if (b != 0) {
        idx = func_0005CD00(0x13) + a * 20;
        switch (c) {
        case 0:
            n = func_0005CD00(5) * 20 + func_0005CD00(0xe);
            break;
        case 1:
            n = func_0005CD00(4);
            n = n + 0xf + func_0005CD00(5) * 20;
            break;
        case 2:
            n = func_0005CD00(5) * 20 + func_0005CD00(0x13);
            break;
        }
    } else {
        idx = func_0005CD00(0x13) + a * 20;
        switch (c) {
        case 0:
            n = func_0005CD00(0xe) + a * 20;
            break;
        case 1:
            n = func_0005CD00(4) + 0xf + a * 20;
            break;
        case 2:
            n = func_0005CD00(0x13) + a * 20;
            break;
        }
    }
    strcpy(dst, D_000E7902 + n * 11);
    strcat(dst, D_000D2494);
    strcat(dst, D_000E7362 + idx * 12);
}
