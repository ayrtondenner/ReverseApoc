/*
 * src/ufo2p/u_000ac4a0.c: translation unit u_000ac4a0 of UFO2P.EXE, 0x000AC4A0..0x000AC510 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000ac4a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0032 {
    /* 0x00 */ u8 pad_00[0x2C];
    /* 0x2C */ u16 kind;
    /* 0x2E */ s16 index;
    /* 0x30 */ u8 pad_30[2];
}; /* size: 0x32 */

struct unk_0018 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x17];
}; /* size: 0x18 */

struct unk_0012 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x11];
}; /* size: 0x12 */

extern struct unk_0032 D_000DE690[];
extern struct unk_0018 D_001296BA[];
extern struct unk_0012 D_0013A012[];
extern u16 D_000DD53C[];

u16 func_000AC4A0(u16 id)
{
    struct unk_0032 *entry;
    u16 kind;
    u16 result;

    entry = &D_000DE690[id];
    kind = entry->kind;
    result = 0;
    switch (kind) {
    case 0:
        result = D_001296BA[entry->index].value;
        break;
    case 1:
        result = D_0013A012[entry->index].value;
        break;
    case 2:
        result = D_000DD53C[entry->index];
        break;
    }
    return result;
}
