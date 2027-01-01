/*
 * src/ufo2p/u_000784a0.c: translation unit u_000784a0 of UFO2P.EXE, 0x000784A0..0x0007A4F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000784a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000784A0);
INCLUDE_ASM(func_000784B0);
INCLUDE_ASM(func_00078540);
INCLUDE_ASM(func_00078618);
INCLUDE_ASM(func_00078681);
INCLUDE_ASM(func_000787C3);
INCLUDE_ASM(func_00078893);
INCLUDE_ASM(func_000789E8);
INCLUDE_ASM(func_00078AB3);
INCLUDE_ASM(func_00078BC1);
INCLUDE_ASM(func_00078BC8);
INCLUDE_ASM(func_00078C21);
INCLUDE_ASM(func_00078E1A);
INCLUDE_ASM(func_00078EE7);
INCLUDE_ASM(func_00078FB7);
INCLUDE_ASM(func_00079082);
INCLUDE_ASM(func_00079117);
INCLUDE_ASM(func_00079120);

struct unk_00CE {
    /* 0x00 */ s8 unk_00;
    /* 0x01 */ u8 pad_01[0xCD];
};
struct unk_00CE_b {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 pad_01[0xCD];
};
struct unk_0054 {
    /* 0x00 */ u8 pad_00[0x50];
    /* 0x50 */ s8 unk_50;
    /* 0x51 */ s8 unk_51;
    /* 0x52 */ s8 unk_52;
    /* 0x53 */ s8 unk_53;
};
extern struct unk_00CE D_00144995[];
extern struct unk_00CE_b D_001449CD[];
int func_0005CD00(short range);

/* Picks a free number for the record: marks the ones in use, then draws in [first, last]. */
void func_00079240(struct unk_0054 *arg0, int arg1)
{
    int used[88];
    int i;
    int first;
    int last;
    int has_free;

    for (i = 0; i < 88; i++) {
        used[i] = 0;
    }
    for (i = 0; i < 180; i++) {
        if (D_00144995[i].unk_00 != -1) {
            used[D_001449CD[i].unk_00 % 75] = 1;
        }
    }
    if (arg0->unk_50 == 2) {
        first = 70;
        last = 74;
    } else if (arg0->unk_51 == 4) {
        if (arg0->unk_50 == 0) {
            first = 65;
            last = 69;
        } else {
            first = 30;
            last = 34;
        }
    } else if (arg0->unk_50 == 0) {
        first = 35;
        last = 64;
    } else {
        first = 0;
        last = 29;
    }
    if (arg1 > 33) {
        first = arg1 + 41;
        last = first;
    }
    has_free = 0;
    for (i = first; i < last + 1; i++) {
        if (used[i] == 0) {
            has_free = 1;
            break;
        }
    }
    do {
        arg0->unk_53 = first + func_0005CD00(last - first);
    } while (used[arg0->unk_53] != 0 && has_free != 0);
}

INCLUDE_ASM(func_00079350);
INCLUDE_ASM(func_00079B30);

/* One record of the 180-entry table whose first known byte is D_00144995. */
 /* size: 0xCE */

/* The same records, seen from the byte at D_001449CD (0x38 further on). */
 /* size: 0xCE */

/* The argument; its full size is not known. */
 /* size: 0x54 */
