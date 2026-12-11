/*
 * src/ufo2p/u_000629e0.c: translation unit u_000629e0 of UFO2P.EXE, 0x000629E0..0x00063480 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000629e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000629E0);
INCLUDE_ASM(func_00062D00);
INCLUDE_ASM(func_00062DB0);
INCLUDE_ASM(func_00062FD0);
INCLUDE_ASM(func_000633D0);
INCLUDE_ASM(func_00063440);

extern int D_000D4D58;
extern int D_000E7328;
extern int D_000E732C;

int func_00062FD0(int r_eax);
int func_0005CD00(int r_eax);

void func_00062F00(void)
{
    D_000E7328 = D_000E7328 - D_000D4D58;
    if (D_000E7328 <= 0) {
        func_00062FD0(1);
        D_000E7328 = (func_0005CD00(5000) & 0xffff) + 0x1d4c;
    }
    D_000E732C = D_000E732C - D_000D4D58;
    if (D_000E732C <= 0) {
        func_00062FD0(0);
        D_000E732C = (func_0005CD00(5000) & 0xffff) + 0x1d4c;
    }
}

void func_00062F80(void)
{
    D_000E7328 = func_0005CD00(10000) & 0xffff;
    D_000E732C = func_0005CD00(10000) & 0xffff;
}
