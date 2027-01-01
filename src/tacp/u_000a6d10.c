/*
 * src/tacp/u_000a6d10.c: translation unit u_000a6d10 of TACP.EXE, 0x000A6D10..0x000A6EF0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a6d10`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A6D10);
INCLUDE_ASM(func_000A6E20);

extern short D_00284CF0;
extern short D_000E6CC0;
extern short D_00284CEE;

void func_000A6EA0(void)
{
    D_00284CF0 = 0;
    D_000E6CC0 = 1;
    D_00284CEE = 1;
}

void func_000A6ED0(void)
{
    D_00284CF0 = 1;
    D_000E6CC0 = 1;
    D_00284CEE = 1;
}
