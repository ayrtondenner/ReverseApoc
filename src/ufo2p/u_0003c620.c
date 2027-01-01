/*
 * src/ufo2p/u_0003c620.c: translation unit u_0003c620 of UFO2P.EXE, 0x0003C620..0x0003DFA0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0003c620`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0003C620);
INCLUDE_ASM(func_0003C930);

struct unk_01C0 {
    /* 0x000 */ u8 pad_000[0x110];
    /* 0x110 */ s16 unk_110;
    /* 0x112 */ s16 unk_112;
    /* 0x114 */ s16 unk_114;
    /* 0x116 */ s16 unk_116;
    /* 0x118 */ s16 unk_118;
    /* 0x11A */ s16 unk_11A[6];
    /* 0x126 */ s16 unk_126[3];
    /* 0x12C */ u8 pad_12C[0x61];
    /* 0x18D */ u8 unk_18D[0x2D];
    /* 0x1BA */ s16 unk_1BA[3];
}; /* size: at least 0x1C0 */

/* Two fields of one table with 0x18-byte rows; each extern starts at its field. */
struct unk_0018_a5 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x17];
}; /* size: 0x18 */

struct unk_0018_ac {
    /* 0x00 */ s16 value;
    /* 0x02 */ u8 pad_02[0x16];
}; /* size: 0x18 */

extern struct unk_0018_a5 D_001296A5[];
extern struct unk_0018_ac D_001296AC[];

short func_0005B900(short x1, short y1, short z1, short x2, short y2, short z2, short type,
                    struct unk_01C0 *self);

int func_0003DE60(struct unk_01C0 *self, struct unk_01C0 *target)
{
    int result;
    int i;
    int empty;
    int type;
    int x1;
    int y1;
    int z1;
    int x2;
    int y2;
    int z2;

    result = 0;
    for (i = 0; i < 3; i++) {
        if (self->unk_11A[i] != -1 && self->unk_126[i] != 0) {
            empty = D_001296AC[self->unk_18D[self->unk_11A[i]]].value == -1;
            if (self->unk_1BA[self->unk_11A[i]] != 0 || empty) {
                type = D_001296A5[self->unk_18D[self->unk_11A[i]]].value;
                x1 = self->unk_114;
                y1 = self->unk_116;
                z1 = self->unk_118 + self->unk_110 / 2;
                x2 = target->unk_114;
                y2 = target->unk_116;
                z2 = target->unk_118 + target->unk_110 / 2;
                if (func_0005B900(x1, y1, z1, x2, y2, z2, type, self)) {
                    result = 0;
                    break;
                }
                result = 1;
            }
        }
    }
    return result;
}
