/*
 * src/tacp/u_0003a780.c: translation unit u_0003a780 of TACP.EXE, 0x0003A780..0x0003A830 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003a780`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0003A7C0);

extern unsigned char D_00284BD9[];

int func_0003A780(unsigned char c)
{
    if (c == 0xe1)
        c = 0x9e;
    if (c == 0 || c == 10 || c == 1 || c == 2)
        return 0;
    if (c < 0x20)
        return 0;
    return D_00284BD9[c];
}
