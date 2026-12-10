/*
 * src/ufo2p/u_00040820.c: translation unit u_00040820 of UFO2P.EXE, 0x00040820..0x00041C00 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00040820`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00040860);
INCLUDE_ASM(func_000409C0);
INCLUDE_ASM(func_00040D20);
INCLUDE_ASM(func_00040DD0);
INCLUDE_ASM(func_00041110);
INCLUDE_ASM(func_000411D0);
INCLUDE_ASM(func_000414E0);
INCLUDE_ASM(func_00041580);

/* Callee: the lookup at 0x0005C910, returns a pointer in eax (name from the draft). */
extern short *func_0005C910(void);

/* Returns 1 when the three arguments are in range and the looked-up word is nonzero. */
int func_00040820(int a, int b, int c)
{
    short *p;
    int r;

    r = 0;
    if (a >= 0 && a < 100 && b >= 0 && b < 100 && c >= 0 && c < 10) {
        p = func_0005C910();
        if (*p != 0) {
            r = 1;
        }
    }
    return r;
}
