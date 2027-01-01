/*
 * src/ufo2p/u_00032700.c: translation unit u_00032700 of UFO2P.EXE, 0x00032700..0x00033BD0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00032700`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00032700);
INCLUDE_ASM(func_000329D0);

struct unk_0008 {
    /* 0x00 */ s16 x;
    /* 0x02 */ s16 y;
    /* 0x04 */ s16 z;
    /* 0x06 */ s16 unk_06;
};
struct unk_0008_tab {
    /* 0x00 */ struct unk_0008 *frames;
    /* 0x04 */ s16 count;
    /* 0x06 */ s16 pad_06;
};
struct unk_011C {
    /* 0x000 */ u8 pad_000[0x30];
    /* 0x030 */ s16 x;
    /* 0x032 */ s16 y;
    /* 0x034 */ s16 z;
    /* 0x036 */ u8 pad_036[0x2C];
    /* 0x062 */ u16 unk_062;
    /* 0x064 */ u16 unk_064;
    /* 0x066 */ u8 pad_066[0x02];
    /* 0x068 */ s16 unk_068;
    /* 0x06A */ u8 pad_06A[0x9C];
    /* 0x106 */ s8 unk_106;
    /* 0x107 */ u8 pad_107[0x0D];
    /* 0x114 */ s16 unk_114;
    /* 0x116 */ s16 unk_116;
    /* 0x118 */ s16 unk_118;
    /* 0x11A */ s16 pad_11A;
};
struct unk_0008_count {
    /* 0x00 */ s16 count;
    /* 0x02 */ s16 pad_02[3];
};
extern struct unk_0008_tab D_000D6A00[];
extern struct unk_0008_count D_000D6A04[];
short func_00035F60(short a);

void func_00032B50(struct unk_011C *p)
{
    struct unk_0008 *f;

    p->unk_114 = p->x << 5;
    p->unk_116 = p->y << 5;
    p->unk_118 = p->z << 4;
    f = D_000D6A00[p->unk_062].frames;
    if (p->unk_106) {
        f += D_000D6A04[p->unk_062].count - p->unk_064 / 4 - 1;
    } else {
        f += p->unk_064 / 4;
    }
    p->unk_114 += f->x;
    p->unk_116 += f->y;
    p->unk_118 += f->z;
    if (p->unk_106) {
        p->unk_068 = func_00035F60(f->unk_06);
    } else {
        p->unk_068 = f->unk_06;
    }
}

extern unsigned short D_000D4CD6;
extern unsigned short D_000D4CD8;
extern unsigned short D_000D4CDA;
extern unsigned short D_000D4CDC;
extern int *D_00182D98;
extern int *D_00182DAC;
void func_0007B2E7(int *, unsigned short, unsigned short);

void func_00032C40(unsigned char arg0)
{
    signed char i;

    switch (arg0) {
    case 0xdd:
        i = 0x4c;
        break;
    case 0xd2:
        i = 0x48;
        break;
    case 0:
        i = 0x50;
        break;
    }
    func_0007B2E7(D_00182DAC + D_00182D98[i], D_000D4CD6, D_000D4CD8);
    func_0007B2E7(D_00182DAC + D_00182D98[i + 1], D_000D4CDA - 5, D_000D4CD8);
    func_0007B2E7(D_00182DAC + D_00182D98[i + 2], D_000D4CD6, D_000D4CDC - 5);
    func_0007B2E7(D_00182DAC + D_00182D98[i + 3], D_000D4CDA - 5, D_000D4CDC - 5);
}
INCLUDE_ASM(func_00032D40);
INCLUDE_ASM(func_00032DD0);

/* One animation frame. */
 /* size: 0x08 */

/* An entry of the table at D_000D6A00. */
 /* size: 0x08 */

 /* size: at least 0x11A */

/* The count field of a table entry, with the entry's stride. */
 /* size: 0x08 */

 /* D_000D6A00[0].count */
