/*
 * src/tacp/u_00067930.c: translation unit u_00067930 of TACP.EXE, 0x00067930..0x00069750 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00067930`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00067930);
INCLUDE_ASM(func_00067B60);
INCLUDE_ASM(func_00068570);
INCLUDE_ASM(func_00068BD0);
INCLUDE_ASM(func_00068F50);
INCLUDE_ASM(func_00069070);
INCLUDE_ASM(func_000691B0);
INCLUDE_ASM(func_00069330);
INCLUDE_ASM(func_00069420);
INCLUDE_ASM(func_00069580);

struct unk_049C {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[0x62];
    /* 0x064 */ s16 hp;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 cur;
    /* 0x082 */ u8 pad_082[0x192];
    /* 0x214 */ s16 a_x;
    /* 0x216 */ s16 a_y;
    /* 0x218 */ s16 a_z;
    /* 0x21A */ u8 pad_21A[0x86];
    /* 0x2A0 */ s16 b_x;
    /* 0x2A2 */ s16 b_y;
    /* 0x2A4 */ s16 b_z;
    /* 0x2A6 */ u8 pad_2A6[0x1F6];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];

s16 func_00067AB0(int x, int y, int z, int skip)
{
    s16 i;
    s16 found;
    struct unk_049C *p;

    i = 0;
    p = tacrec_table;
    found = 0;
    do {
        if (i != (s16)skip && p->id != -1 && p->hp != 0 && p->cur < p->hp) {
            if ((s16)z == p->b_z && (s16)y == p->b_y && (s16)x == p->b_x) {
                found = 1;
                break;
            }
            if ((s16)z == p->a_z && (s16)y == p->a_y && (s16)x == p->a_x) {
                found = 1;
                break;
            }
        }
        i++;
        p++;
    } while (i < 60);
    return found;
}
