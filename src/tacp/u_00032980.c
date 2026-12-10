/*
 * src/tacp/u_00032980.c: translation unit u_00032980 of TACP.EXE, 0x00032980..0x000334E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00032980`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00032980);
INCLUDE_ASM(func_000329D0);
INCLUDE_ASM(func_00032B60);
void *memset(void *dst, int c, unsigned n);
extern char D_00284C85[];
extern short D_002CCE0A;

/* movsx eax, word ptr [D_002CCE0A]; ret: the 16-bit global widened to int. */
int func_00032B70(void)
{
    return D_002CCE0A;
}

void func_00032B80(void)
{
    memset(D_00284C85, 0, 30);
}
INCLUDE_ASM(func_00032BA0);
