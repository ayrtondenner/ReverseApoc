/*
 * src/ufo2p/u_00072e70.c: translation unit u_00072e70 of UFO2P.EXE, 0x00072E70..0x00072F00 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00072e70`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0276 {
    /* 0x000 */ u8 pad_000[4];
    /* 0x004 */ s16 type;
    /* 0x006 */ u8 pad_006[0x187];
    /* 0x18D */ u8 items[0x2D];
    /* 0x1BA */ u8 pad_1BA[0xBC];
}; /* size: 0x276 */

struct unk_007E {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x7D];
}; /* size: 0x7E */

struct unk_0012 {
    /* 0x00 */ s16 value;
    /* 0x02 */ u8 pad_02[0x10];
}; /* size: 0x12 */

extern struct unk_0276 D_00160FD8[];
extern struct unk_007E D_00128628[];
extern u8 D_001296A4[];
extern u8 D_001296A5[];
extern struct unk_0012 D_00129ED6[];

s16 func_00072E70(struct unk_0276 *p, s16 n)
{
    s16 sum;
    s16 i;

    if (p == 0) {
        p = &D_00160FD8[n];
    }
    sum = D_00128628[p->type].value;
    for (i = 0; i < 0x2D; i++) {
        if (p->items[i] != 0 && D_001296A4[p->items[i] * 0x18] == 2) {
            sum += D_00129ED6[D_001296A5[p->items[i] * 0x18]].value;
        }
    }
    return sum;
}
