/*
 * src/tacp/u_000a9720.c: translation unit u_000a9720 of TACP.EXE, 0x000A9720..0x000A9930 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a9720`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A9720);

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 type;
    /* 0x03 */ u8 pad_03[7];
    /* 0x0A */ s16 count;
    /* 0x0C */ s8 unk_0C;
    /* 0x0D */ u8 pad_0D[0x23];
};
struct unk_0012 {
    /* 0x00 */ u8 kind;
    /* 0x01 */ u8 pad_01[0x11];
};
struct unk_049C {
    /* 0x000 */ u8 pad_000[0x2B0];
    /* 0x2B0 */ s16 unk_2B0;
    /* 0x2B2 */ s16 pad_2B2;
    /* 0x2B4 */ s16 unk_2B4;
    /* 0x2B6 */ u8 pad_2B6[0x1E6];
};
extern struct unk_049C tacrec_table[];
extern struct unk_0030 D_000EA2BE[];
extern struct unk_0012 D_002B2854[];

extern unsigned char D_000E4D54;
extern short D_000E4D56;
extern short D_000E6CC0;

/* void: the bytes cannot tell, EAX holds no result at ret; the callers decide. */
void func_000A9760(void)
{
    D_000E4D54 = 0;
    D_000E4D56 = 0;
    D_000E6CC0 = 1;
}

int func_000A9790(int index)
{
    struct unk_049C *rec;
    struct unk_0030 *row;

    rec = &tacrec_table[index];
    if (rec->unk_2B0 != -1) {
        row = &D_000EA2BE[rec->unk_2B0];
        if (D_002B2854[row->type].kind == 1 && row->unk_0C != -1
            && (row->count > 0 || row->count == -1)) {
            return 1;
        }
    }
    if (rec->unk_2B4 != -1) {
        row = &D_000EA2BE[rec->unk_2B4];
        if (D_002B2854[row->type].kind == 1 && row->unk_0C != -1
            && (row->count > 0 || row->count == -1)) {
            return 1;
        }
    }
    return 0;
}

INCLUDE_ASM(func_000A9860);

 /* size: 0x30 */

 /* size: 0x12 */

 /* size: 0x49C */
