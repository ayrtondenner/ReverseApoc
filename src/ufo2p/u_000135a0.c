/*
 * src/ufo2p/u_000135a0.c: translation unit u_000135a0 of UFO2P.EXE, 0x000135A0..0x00013730 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000135a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000135A0);

/* 16-bit flag, reloaded on every test (cmp word ptr in the loop) */
extern volatile unsigned short D_00183AF2;

/* void: EAX is not set before ret */
void func_00013710(void)
{
    if (D_00183AF2 != 0) {
        do {
        } while (D_00183AF2 != 0);
    }
}
