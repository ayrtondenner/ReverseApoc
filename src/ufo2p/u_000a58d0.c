/*
 * src/ufo2p/u_000a58d0.c: translation unit u_000a58d0 of UFO2P.EXE, 0x000A58D0..0x000A59F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a58d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A58D0);

struct unk_0008 {
    /* 0x00 */ s32 ref;
    /* 0x04 */ s32 unk_04;
}; /* size: 0x08 */

extern struct unk_0008 D_00140C68[];
extern u8 D_00160FD8[];

/* void or int: EAX is not set at ret, so void. */
void func_000A5980(unsigned char to_index)
{
    struct unk_0008 *entry;
    unsigned int i;

    entry = D_00140C68;
    if (to_index) {
        for (i = 0; i < 0x40; i++) {
            if (entry->ref != 0) {
                entry->ref = (entry->ref - (int)D_00160FD8) / 0x276 + 1;
            }
            entry++;
        }
    } else {
        for (i = 0; i < 0x40; i++) {
            if (entry->ref != 0) {
                entry->ref = (int)D_00160FD8 + (entry->ref - 1) * 0x276;
            }
            entry++;
        }
    }
}
