/*
 * src/ufo2p/u_0004d390.c: translation unit u_0004d390 of UFO2P.EXE, 0x0004D390..0x0004DB40 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0004d390`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004D390);

struct unk_0008 {
    /* 0x00 */ s16 x;
    /* 0x02 */ s16 y;
    /* 0x04 */ s16 z;
    /* 0x06 */ s16 valid;
}; /* size: 0x8 */

struct unk_00E2 {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ s16 x1;
    /* 0x04 */ s16 x2;
    /* 0x06 */ s16 y1;
    /* 0x08 */ s16 y2;
    /* 0x0A */ u8 unk_0A[0xD8];
}; /* size: 0xE2 */

struct unk_0034 {
    /* 0x00 */ u8 unk_00[0xE];
    /* 0x0E */ u8 f_0E;
    /* 0x0F */ u8 unk_0F[0x25];
}; /* size: 0x34 */

extern struct unk_00E2 *D_0018276C;

struct unk_0034 *func_0005C940(s32 x, s32 y, s32 z);
short func_00038A50(int a, int b, int c, int d, int e, int f);

struct unk_0008 func_0004D9B0(short a, short b, short c, short d)
{
    struct unk_0008 pos;
    struct unk_00E2 *p;
    short by;
    short best;
    short bz;
    short dist;
    short bx;

    p = &D_0018276C[a];
    bz = -1;
    for (pos.z = 0; pos.z < 10; pos.z++) {
        for (pos.x = p->x1; pos.x <= p->x2; pos.x++) {
            for (pos.y = p->y1; pos.y <= p->y2; pos.y++) {
                if (func_0005C940(pos.x, pos.y, pos.z)->f_0E) {
                    dist = func_00038A50(pos.x, pos.y, pos.z, b, c, d);
                    if (bz == -1 || dist < best) {
                        best = dist;
                        bx = pos.x;
                        by = pos.y;
                        bz = pos.z;
                    }
                }
            }
        }
    }
    if (bz == -1) {
        pos.valid = 0;
    } else {
        pos.x = bx;
        pos.y = by;
        pos.valid = 1;
        pos.z = bz + 1;
    }
    return pos;
}
