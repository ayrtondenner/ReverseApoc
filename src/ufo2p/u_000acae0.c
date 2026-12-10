/*
 * src/ufo2p/u_000acae0.c: translation unit u_000acae0 of UFO2P.EXE, 0x000ACAE0..0x000AD4E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000acae0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000ACAE0);
INCLUDE_ASM(func_000ACB00);
INCLUDE_ASM(func_000ACDC0);
INCLUDE_ASM(func_000AD240);

/* The three data operands are addresses (mov reg, D_X with no brackets), so they are arrays. */
extern char D_000D3F18[];
extern char D_00241D98[];
extern char D_000D3F2C[];
extern char D_002390F8[];
extern char D_000D3F40[];
extern char D_0016EC28[];

/* Callee takes three register arguments (eax, edx, ebx); its result is never used here. */
extern int func_000140C0(char *, char *, int);

void func_000ACD70(void)
{
    func_000140C0(D_000D3F18, D_00241D98, 0x2238);
    func_000140C0(D_000D3F2C, D_002390F8, 0x8CA0);
    func_000140C0(D_000D3F40, D_0016EC28, 0x310);
}
