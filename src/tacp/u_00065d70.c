/*
 * src/tacp/u_00065d70.c: translation unit u_00065d70 of TACP.EXE, 0x00065D70..0x00067110 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00065d70`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00065D70);
INCLUDE_ASM(func_000668C0);
INCLUDE_ASM(func_00066BA0);
INCLUDE_ASM(func_00066C40);
INCLUDE_ASM(func_00066D30);
INCLUDE_ASM(func_00066E10);
INCLUDE_ASM(func_00066FD0);

/* Record of 0x49C bytes; only the slot tables are read here. */
struct unk_049C {
    /* 0x000 */ u8 pad_000[0x27A];
    /* 0x27A */ u8 unk_27A[6];
    /* 0x280 */ u8 unk_280[6];
    /* 0x286 */ u8 pad_286[0x216];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];

/* Returns 1 when a slot with a nonzero count at 0x280 has id val at 0x27A. */
int func_00066BF0(short idx, unsigned short val)
{
    struct unk_049C *p;
    short i;
    int result;

    p = &tacrec_table[idx];
    result = 0;
    i = 0;
    do {
        if (p->unk_280[i] > 0 && (unsigned short)p->unk_27A[i] == val) {
            result = 1;
            break;
        }
        i++;
    } while (i < 6);
    return result;
}
