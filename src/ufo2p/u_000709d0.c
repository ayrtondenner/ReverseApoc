/*
 * src/ufo2p/u_000709d0.c: translation unit u_000709d0 of UFO2P.EXE, 0x000709D0..0x000711A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000709d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000709D0);
INCLUDE_ASM(func_00070AD0);

struct unk_00E2 {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ s16 x0;
    /* 0x04 */ s16 x1;
    /* 0x06 */ s16 y0;
    /* 0x08 */ s16 y1;
    /* 0x0A */ s16 unk_0A;
    /* 0x0C */ s16 limit;
    /* 0x0E */ u8 unk_0E[0xC6];
    /* 0xD4 */ u8 unk_D4[14];
};
struct unk_0034 {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 unk_01[0xB];
    /* 0x0C */ u8 unk_0C;
    /* 0x0D */ u8 unk_0D[0x27];
};
extern struct unk_00E2 *D_0018276C;
extern struct unk_0034 D_00153068[];
u16 *func_0005C910(int x, int y, int z);

int func_00070B70(int index)
{
    struct unk_00E2 *rec;
    struct unk_0034 *cell;
    int result;
    int sum;
    int x;
    int y;
    int z;
    int i;

    result = 0;
    sum = 0;
    rec = &D_0018276C[index];
    for (z = 0; z < 10; z++) {
        for (y = rec->y0; y <= rec->y1; y++) {
            for (x = rec->x0; x <= rec->x1; x++) {
                cell = &D_00153068[*func_0005C910(x, y, z)];
                if (cell->unk_00 == 0) {
                    sum += cell->unk_0C;
                }
            }
        }
    }
    if (sum * 10 < rec->limit) {
        result = 1;
        for (i = 0; i < 14; i++) {
            rec->unk_D4[i] = 0;
        }
    }
    return result;
}

INCLUDE_ASM(func_00070D50);
INCLUDE_ASM(func_00070F00);

 /* size: 0xE2 */

 /* size: 0x34 */
