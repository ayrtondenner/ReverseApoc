/*
 * src/tacp/u_0004ae20.c: translation unit u_0004ae20 of TACP.EXE, 0x0004AE20..0x0004B6A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004ae20`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004AE20);
INCLUDE_ASM(func_0004AFA0);
INCLUDE_ASM(func_0004B0E0);
INCLUDE_ASM(func_0004B140);

struct unk_0056 {
    /* 0x00 */ u8 pad_00[0x47];
    /* 0x47 */ u8 unk_47;
    /* 0x48 */ u8 pad_48[0x07];
    /* 0x4F */ s8 unk_4f;
    /* 0x50 */ u8 pad_50;
    /* 0x51 */ s8 unk_51;
    /* 0x52 */ u8 pad_52[0x04];
}; /* size: 0x56 */

extern struct unk_0056 D_000F46D0[];
extern struct unk_0056 D_001048D0[];
extern int D_000E4C18;

u8 *func_0001EB80(int x, int y, int z);
s16 func_0004C530(s16 a, s16 b, s16 c, s16 d);
s16 func_0004F970(s16 x, s16 y, s16 z, s16 flags);

s16 func_0004B4F0(s16 x, s16 y, s16 z, s16 flags)
{
    s16 result;
    u8 *p;
    struct unk_0056 *a;
    struct unk_0056 *b;

    p = func_0001EB80(x, y, z);
    result = 0;
    a = &D_000F46D0[p[0]];
    if (a->unk_4f == -1) {
        result = 1;
    }
    if (!result) {
        b = &D_001048D0[p[3]];
        if (p[3] != 0) {
            if (b->unk_4f == -1) {
                result = 1;
            }
        } else if (a->unk_47 == 0) {
            result = 1;
            if (z - 1 >= 0 && func_0004C530(x, y, z, z - 1)) {
                result = 0;
            }
            if (z + 1 < D_000E4C18 && func_0004C530(x, y, z, z + 1)) {
                result = 0;
            }
            if (flags & 2) {
                result = 0;
            }
            if (result && z > 0) {
                b = &D_001048D0[func_0001EB80(x, y, (s16)(z - 1))[3]];
                if (b->unk_51 >= 0x27 && b->unk_4f != -1) {
                    result = 0;
                }
            }
            if ((flags & 4) && z > 0) {
                result = 0;
                p = func_0001EB80(x, y, (s16)(z - 1));
                b = &D_000F46D0[p[0]];
                if (b->unk_4f == -1) {
                    result = 1;
                }
                if (!result) {
                    b = &D_001048D0[p[3]];
                    if (p[3] != 0 && b->unk_4f == -1) {
                        result = 1;
                    }
                }
            }
        }
        if (!result) {
            if (!func_0004F970(x, y, z, flags)) {
                result = 1;
            }
        }
    }
    return result;
}
