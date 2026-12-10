/*
 * src/ufo2p/u_000b63c0.c: translation unit u_000b63c0 of UFO2P.EXE, 0x000B63C0..0x000B66B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b63c0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern char D_0013581C[];
extern char D_00135820[];
extern char D_00131CD4[];

void func_000B63C0(void)
{
    *(int *)((D_0013581C)) = -1;
    *(int *)((D_00135820)) = 1;
    *(int *)((D_00131CD4)) = 200;
    return;
}

INCLUDE_ASM(func_000B63F0);
extern char D_000D4C83[];
extern char D_000D4CB2[];
extern char D_00135814[];
extern int is_level_update_enabled;
extern char D_002486C4[];
extern char D_002486C8[];

void func_000C3756(int a, int b, int c);

void func_000B6660(int pct)
{
    int scaled;

    if (*(char *)(D_000D4C83) == 0 || *(char *)(D_000D4CB2) == 0 ||
        *(char *)(D_00135814) == 0 || is_level_update_enabled == 0) {
        return;
    }
    scaled = pct * 100 / 85;
    func_000C3756(*(int *)(D_002486C4), *(int *)(D_002486C8), scaled);
}
