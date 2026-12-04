/*
 * src/tacp/u_000a1340.c: translation unit u_000a1340 of TACP.EXE, 0x000A1340..0x000A1610 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a1340`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A1340);
INCLUDE_ASM(func_000A1480);
INCLUDE_ASM(func_000A1580);

struct unk_0012 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x11];
}; /* size: 0x12 */

struct unk_000C {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x0B];
}; /* size: 0x0C */

extern struct unk_0012 D_002B2854[];
extern struct unk_0012 D_002B2855[];
extern struct unk_000C D_002B2E7A[];

int func_000A1530(short arg0)
{
    int index;
    unsigned int other;
    int result;

    index = arg0;
    result = 0;
    if (index != -1) {
        if (D_002B2854[index].value == 2) {
            other = D_002B2855[index].value;
            if (D_002B2E7A[other].value == 4) {
                result = 1;
            }
        }
    }
    return result;
}
