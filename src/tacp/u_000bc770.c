/*
 * src/tacp/u_000bc770.c: translation unit u_000bc770 of TACP.EXE, 0x000BC770..0x000BD160 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000bc770`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000BC770);

struct unk_02B8 {
    /* 0x000 */ u8 pad_000[0x32];
    /* 0x032 */ s16 unk_32;
    /* 0x034 */ s16 unk_34;
    /* 0x036 */ u8 pad_036[0x27A];
    /* 0x2B0 */ s16 unk_2B0;
    /* 0x2B2 */ s16 pad_2B2;
    /* 0x2B4 */ s16 unk_2B4;
    /* 0x2B6 */ s16 pad_2B6;
};
struct unk_0030 {
    /* 0x00 */ s8 unk_00;
    /* 0x01 */ u8 pad_01[0x2F];
};
extern struct unk_0030 D_000EA2CA[];
s16 func_000614C0(int idx,struct unk_02B8 *p);

int func_000BCBB0(struct unk_02B8 *p)
{
    int v = -1;

    if (func_000614C0(p->unk_32, p) && (p->unk_2B0 != -1 || !func_000614C0(p->unk_34, p))) {
        v = D_000EA2CA[p->unk_32].unk_00;
    } else if (func_000614C0(p->unk_34, p)
               && ((p->unk_2B0 == -1 && p->unk_2B4 != -1) || !func_000614C0(p->unk_32, p))) {
        v = D_000EA2CA[p->unk_34].unk_00;
    }
    return v;
}

INCLUDE_ASM(func_000BCC40);
INCLUDE_ASM(func_000BCD00);
INCLUDE_ASM(func_000BCDC0);

 /* size: at least 0x2B6, not known */

/* One byte field of a table of 0x30-byte entries. */
 /* size: 0x30 */
