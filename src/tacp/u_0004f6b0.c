/*
 * src/tacp/u_0004f6b0.c: translation unit u_0004f6b0 of TACP.EXE, 0x0004F6B0..0x000504E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004f6b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004F6B0);
INCLUDE_ASM(func_0004F970);
INCLUDE_ASM(func_0004FA50);
INCLUDE_ASM(func_0004FB30);
INCLUDE_ASM(func_0004FBA0);
INCLUDE_ASM(func_00050180);
INCLUDE_ASM(func_000504B0);

extern short D_00284DFE, D_00284E00, D_00284E02, D_00284E04, D_00284E06, D_00284E08;
void func_0004D360(int, int, int, int, int, int, int, int, void *);

int func_00050050(char *a, char *b)
{
    int x2, x1, y1, y3, x3, y2, result, e08;

    x1 = D_00284DFE;
    x2 = D_00284E02;
    x3 = D_00284E06;
    y1 = D_00284E00;
    y2 = D_00284E04;
    e08 = D_00284E08;
    result = 0;
    func_0004D360(*(short *)(a + 0xaa), *(short *)(a + 0xac),
                  *(short *)(a + 0xae), *(short *)(a + 0xaa),
                  *(short *)(a + 0xac), *(short *)(a + 0xae),
                  *(short *)(a + 0x21c), *(short *)(a + 0xee),
                  (y3 = e08, a));
    if (D_00284DFE < *(short *)(b + 0xe6) &&
        D_00284E00 > *(short *)(b + 0xe0) &&
        D_00284E02 < *(short *)(b + 0xe8) &&
        D_00284E04 > *(short *)(b + 0xe2) &&
        D_00284E06 < *(short *)(b + 0xea) &&
        D_00284E08 > *(short *)(b + 0xe4))
        result = 1;
    D_00284DFE = x1;
    D_00284E02 = x2;
    D_00284E06 = x3;
    D_00284E00 = y1;
    D_00284E04 = y2;
    D_00284E08 = y3;
    return result;
}
