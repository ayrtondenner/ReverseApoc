/*
 * src/tacp/u_000890e0.c: translation unit u_000890e0 of TACP.EXE, 0x000890E0..0x000891A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000890e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_049C {
    /* 0x000 */ u8 data[0x49C];
}; /* size: 0x49C */

struct unk_0014 {
    /* 0x00 */ s16 kind;
    /* 0x02 */ s16 count;
    /* 0x04 */ struct unk_049C *next;
    /* 0x08 */ struct unk_049C *owner;
    /* 0x0C */ u8 pad_0C[0x08];
}; /* size: 0x14 */

extern struct unk_049C tacrec_table[];
extern struct unk_0014 D_001CA968[];
extern struct unk_0014 D_001CAE18[];

s32 func_000890E0(s32 idx)
{
    struct unk_049C *cur;
    struct unk_0014 *p;

    cur = tacrec_table + idx;
    p = D_001CA968;
    if (p < D_001CAE18) {
        do {
            if (p->kind == 6 && p->count > 0 && p->owner == cur) {
                cur = p->next;
                p = D_001CA968;
            }
            p++;
        } while (p < D_001CAE18);
    }
    return ((char *)cur - (char *)tacrec_table) / 0x49C;
}

INCLUDE_ASM(func_00089140);
