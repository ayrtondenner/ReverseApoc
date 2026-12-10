/*
 * src/ufo2p/u_000b6f40.c: translation unit u_000b6f40 of UFO2P.EXE, 0x000B6F40..0x000B71D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b6f40`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B6F40);
INCLUDE_ASM(func_000B7010);
INCLUDE_ASM(func_000B7070);
INCLUDE_ASM(func_000B7170);
extern void func_0005CCF0(s32 arg);

void func_000B71C0(s16 arg)
{
    func_0005CCF0((s32)arg);
}

extern int func_000B7070(int arg);
extern int D_00135838;
extern short D_00135836;

void func_000B7190(int arg)
{
    /* Positive input: the callee's result goes to D_00135838; otherwise zero. */
    if (arg > 0) {
        D_00135838 = func_000B7070(0);
    } else {
        D_00135838 = 0;
    }
    D_00135836 = (short)arg;
}
