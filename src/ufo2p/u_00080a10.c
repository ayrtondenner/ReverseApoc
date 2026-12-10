/*
 * src/ufo2p/u_00080a10.c: translation unit u_00080a10 of UFO2P.EXE, 0x00080A10..0x00081360 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00080a10`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00080A10);
INCLUDE_ASM(func_00081010);
INCLUDE_ASM(func_00081060);
INCLUDE_ASM(func_000810F0);
extern s16 D_000F5AC2;
extern s8 D_00144995[];
extern s8 D_00144939[];
extern s8 D_0014493B[];
extern s8 D_0014496C[];

s32 func_00081310(void)
{
    s32 i;

    if (D_000F5AC2 != -1) {
        i = D_000F5AC2 * 0xce;
        if (D_00144995[i] == -1 || D_00144939[i] != 0 || D_0014493B[i] != 0 || *(s16 *)(D_0014496C + i) == -1) {
            D_000F5AC2 = -1;
        }
    }
    return D_000F5AC2;
}
