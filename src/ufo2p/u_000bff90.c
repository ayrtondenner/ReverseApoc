/*
 * src/ufo2p/u_000bff90.c: translation unit u_000bff90 of UFO2P.EXE, 0x000BFF90..0x000C0080 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000bff90`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000BFF90);
extern u8 D_000D4CA8;
extern s32 D_0024989C;
extern s32 D_002498A0;

void func_000BF3F0(s32 a, ...);

void func_000C0020(void)
{
    s32 z;

    if (D_000D4CA8 != 0) {
        if (D_0024989C != 0 || *(s16 *)&D_002498A0 != 0) {
            z = 0;
            func_000BF3F0(D_0024989C, D_002498A0);
            *(s16 *)&D_002498A0 = 0;
            D_0024989C = z;
        }
    }
    D_000D4CA8 = 0;
}
