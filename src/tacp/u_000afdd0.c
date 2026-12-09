/*
 * src/tacp/u_000afdd0.c: translation unit u_000afdd0 of TACP.EXE, 0x000AFDD0..0x000B04C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000afdd0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_002AC9F8;

void func_000AFDD0(void)
{
    D_002AC9F8 = 1;
}
void func_000AFDE0(void)
{
    D_002AC9F8 = 0;
}
INCLUDE_ASM(func_000AFDF0);
extern char D_002AC9FC[];
extern char D_002ACA00[];
extern char D_002A8EB4[];

void func_000B01D0(void)
{
    *(int *)((D_002AC9FC)) = -1;
    *(int *)((D_002ACA00)) = 1;
    *(int *)((D_002A8EB4)) = 200;
    return;
}
INCLUDE_ASM(func_000B0200);
INCLUDE_ASM(func_000B0470);
