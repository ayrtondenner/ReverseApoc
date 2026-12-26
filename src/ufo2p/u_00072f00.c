/*
 * src/ufo2p/u_00072f00.c: translation unit u_00072f00 of UFO2P.EXE, 0x00072F00..0x00072F80 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00072f00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0276 {
    /* 0x000 */ u8 pad_000[0x18D];
    /* 0x18D */ u8 items[0x2D];
    /* 0x1BA */ u8 pad_1BA[0xBC];
}; /* size: 0x276 */

struct unk_0012 {
    /* 0x00 */ s16 value;
    /* 0x02 */ u8 pad_02[0x10];
}; /* size: 0x12 */

extern struct unk_0276 D_00160FD8[];
extern u8 D_001296A4[];
extern u8 D_001296A5[];
extern struct unk_0012 D_00129ED4[];

s16 func_00072F00(struct unk_0276 *p, s16 n)
{
    s16 sum;
    s16 i;

    sum = 0;
    if (p == 0) {
        p = &D_00160FD8[n];
    }
    for (i = 0; i < 0x2D; i++) {
        if (p->items[i] != 0 && D_001296A4[p->items[i] * 0x18] == 2) {
            sum += D_00129ED4[D_001296A5[p->items[i] * 0x18]].value;
        }
    }
    return sum;
}
