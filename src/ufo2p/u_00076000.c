/*
 * src/ufo2p/u_00076000.c: translation unit u_00076000 of UFO2P.EXE, 0x00076000..0x00076240 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00076000`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00076000);

void func_000170A5(int a, int b, int c, int d);

/* void or int: eax only holds the callee's result at ret, so void */
void func_00076070(s16 a, u8 b, u8 c, u8 d, u8 e, u8 f, u8 g, u8 h, u8 i)
{
    s16 x;
    s16 y;
    s16 z;

    x = (b - e) / i * h + e;
    y = (c - f) / i * h + f;
    z = (d - g) / i * h + g;
    func_000170A5(a, x, y, z);
}

INCLUDE_ASM(func_00076100);
