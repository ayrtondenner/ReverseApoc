/*
 * src/tacp/u_0004b6a0.c: translation unit u_0004b6a0 of TACP.EXE, 0x0004B6A0..0x0004B8B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004b6a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0056 {
    /* 0x00 */ u8 pad_00[0x47];
    /* 0x47 */ u8 unk_47;
    /* 0x48 */ u8 pad_48[0x09];
    /* 0x51 */ s8 unk_51;
    /* 0x52 */ u8 pad_52[0x04];
};
extern struct unk_0056 D_000F46D0[];
extern struct unk_0056 D_001048D0[];
u8 *func_0001EB80(short a, short b, short c);
short func_0004FA50(short a, short b, short c, short d, short e);
int abs(int x);
#pragma intrinsic(abs)

short func_0004B6A0(short a, short b, short c, short d, short e)
{
    u8 *cell;
    struct unk_0056 *rec;
    struct unk_0056 *top;
    short h;
    short result;

    cell = func_0001EB80(a, b, c);
    rec = &D_000F46D0[cell[0]];
    result = 0;
    if (rec->unk_47 != 0) {
        if (cell[3] != 0) {
            top = &D_001048D0[cell[3]];
            h = top->unk_51;
        } else {
            h = rec->unk_51;
        }
        h += c * 0x28;
        if (abs((short)(h - d)) > 0x15) {
            result = 1;
            if (d > h && result == e && d - h <= 0x28) {
                result = 0;
                if (func_0004FA50(a, b, c, d % 0x28, e) == 0) {
                    result = 1;
                }
            }
        }
    }
    return result;
}

INCLUDE_ASM(func_0004B770);

 /* size: 0x56 */
