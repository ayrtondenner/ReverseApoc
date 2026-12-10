/*
 * src/tacp/u_00033cd0.c: translation unit u_00033cd0 of TACP.EXE, 0x00033CD0..0x00036DE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00033cd0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00033CD0);
INCLUDE_ASM(func_000340F0);
INCLUDE_ASM(func_00034450);
INCLUDE_ASM(func_00034C40);
INCLUDE_ASM(func_00034CE0);
INCLUDE_ASM(func_00034D90);
INCLUDE_ASM(func_00034DD0);
INCLUDE_ASM(func_00034E20);
INCLUDE_ASM(func_00035740);
extern int D_002CCA88;

void func_00035C10(void)
{
    D_002CCA88 = 1;
}
INCLUDE_ASM(func_00035C40);
INCLUDE_ASM(func_00036590);
INCLUDE_ASM(func_000366B0);
INCLUDE_ASM(func_000369A0);

/* Callee of the tail jump: takes its one argument in eax (__watcall). */
int func_000C23D2(const char *file_path);

/* Original: mov eax, 0xe; jmp func_000C23D2. The Ghidra draft calls the thunk with 0xe. */
int func_00034DC0(void)
{
    return func_000C23D2((const char *)0xe);
}
