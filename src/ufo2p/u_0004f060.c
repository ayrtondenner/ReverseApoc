/*
 * src/ufo2p/u_0004f060.c: translation unit u_0004f060 of UFO2P.EXE, 0x0004F060..0x0004FAF0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0004f060`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004F100);

/* A 0x9E-byte record of the D_00173DC8 table; the function scans the 0x34 bytes at +0x02. */
struct unk_009E {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 text[0x34];
    /* 0x36 */ u8 pad_36[0x68];
}; /* size: 0x9E */

/* The argument of func_0004F060 (shape_func_0004EE50_arg0); only the fields read here are named. */
struct unk_007E {
    /* 0x00 */ u8 pad_00[0x21];
    /* 0x21 */ s8 unk_21;
    /* 0x22 */ s8 unk_22;
    /* 0x23 */ s8 unk_23;
    /* 0x24 */ u8 pad_24[0x30];
    /* 0x54 */ s16 unk_54;
    /* 0x56 */ u8 pad_56[0x27];
    /* 0x7D */ s8 unk_7D;
}; /* size: 0x7E at least */

extern u8 D_00183B6D;
extern u8 D_00173DC8[];

int func_0004F060(struct unk_007E *a)
{
    int ret;
    int i;
    int idx;
    u8 *rec;

    ret = 0;
    if (D_00183B6D == 0) {
        i = a->unk_7D;
        if (i != -1) {
            if (a->unk_21 == 0) {
                if (a->unk_23 == 0) {
                    idx = a->unk_54;
                    if (idx != -1) {
                        rec = &D_00173DC8[idx * 0x9E];
                        for (i = 0; i < 0x34; i++) {
                            if (rec[i + 2] == 0x32) {
                                ret = 1;
                                break;
                            }
                        }
                    }
                }
            }
        }
    }
    return ret;
}
