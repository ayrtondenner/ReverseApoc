/*
 * src/ufo2p/u_00072f80.c: translation unit u_00072f80 of UFO2P.EXE, 0x00072F80..0x00073000 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00072f80`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0276 {
    /* 0x000 */ u8 pad_000[0x18D];
    /* 0x18D */ u8 slots[0x2D];
    /* 0x1BA */ u8 pad_1BA[0xBC];
}; /* size: 0x276 */

struct unk_0018 {
    /* 0x00 */ u8 kind;
    /* 0x01 */ u8 index;
    /* 0x02 */ u8 pad_02[0x16];
}; /* size: 0x18 */

struct unk_0012 {
    /* 0x00 */ s16 value;
    /* 0x02 */ u8 pad_02[0x10];
}; /* size: 0x12 */

extern struct unk_0276 D_00160FD8[];
extern struct unk_0018 D_001296A4[];
extern u8 D_001296A5[][0x18]; /* the index byte of each D_001296A4 entry */
extern struct unk_0012 D_00129ED8[];

s16 func_00072F80(struct unk_0276 *record, s16 idx)
{
    s16 sum;
    s16 i;

    if (record == 0) {
        record = &D_00160FD8[idx];
    }
    sum = 0;
    for (i = 0; i < 0x2D; i++) {
        if (record->slots[i] != 0 && D_001296A4[record->slots[i]].kind == 2) {
            sum += D_00129ED8[D_001296A5[record->slots[i]][0]].value;
        }
    }
    return sum;
}
