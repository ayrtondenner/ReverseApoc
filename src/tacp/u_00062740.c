/*
 * src/tacp/u_00062740.c: translation unit u_00062740 of TACP.EXE, 0x00062740..0x00063100 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00062740`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00062740);
INCLUDE_ASM(func_000627C0);
INCLUDE_ASM(func_00062B80);

/* One record of tacrec_table; only the fields func_00062F50 uses are named. */
struct unk_049C {
    /* 0x000 */ s16 unk_000;             /* -1 when the record is free */
    /* 0x002 */ u8 pad_002[0x62];
    /* 0x064 */ s16 unk_064;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 unk_080;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 unk_0AA;
    /* 0x0AC */ s16 unk_0AC;
    /* 0x0AE */ s16 unk_0AE;
    /* 0x0B0 */ u8 pad_0B0[0x28];
    /* 0x0D8 */ s16 unk_0D8;
    /* 0x0DA */ s16 unk_0DA;
    /* 0x0DC */ s16 unk_0DC;
    /* 0x0DE */ u8 pad_0DE[0x0E];
    /* 0x0EC */ s16 unk_0EC;
    /* 0x0EE */ u8 pad_0EE[0x02];
    /* 0x0F0 */ s16 unk_0F0;
    /* 0x0F2 */ u8 pad_0F2[0x04];
    /* 0x0F6 */ s16 unk_0F6;
    /* 0x0F8 */ s16 unk_0F8;
    /* 0x0FA */ u8 pad_0FA[0x08];
    /* 0x102 */ s16 unk_102;
    /* 0x104 */ u8 pad_104[0x02];
    /* 0x106 */ u8 unk_106;
    /* 0x107 */ u8 pad_107[0x104];
    /* 0x20B */ u8 unk_20B;
    /* 0x20C */ u8 pad_20C[0x06];
    /* 0x212 */ s16 unk_212;
    /* 0x214 */ s16 unk_214;
    /* 0x216 */ s16 unk_216;
    /* 0x218 */ s16 unk_218;
    /* 0x21A */ u8 pad_21A[0x8C];
    /* 0x2A6 */ u8 unk_2A6;
    /* 0x2A7 */ u8 pad_2A7;
    /* 0x2A8 */ u8 unk_2A8;
    /* 0x2A9 */ u8 unk_2A9;
    /* 0x2AA */ u8 pad_2AA[0x12];
    /* 0x2BC */ u8 unk_2BC;
    /* 0x2BD */ u8 unk_2BD;
    /* 0x2BE */ u8 pad_2BE[0x1DE];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];

void func_0004DAA0(struct unk_049C *p);
int func_000B4D10(struct unk_049C *p);
int func_00087270(s16 a, s16 b, s16 c, s16 d);
void func_00087090(s16 a, s16 b, s16 c, s16 d);

void func_00062F50(s16 x, s16 y, s16 z, s16 arg3)
{
    struct unk_049C *p;
    s16 i;

    p = tacrec_table;
    for (i = 0; i < 60; i++, p++) {
        if (p->unk_000 != -1 && p->unk_0AA == x && p->unk_0AC == y && p->unk_0AE == z
            && (!(p->unk_2BC & 2) || p->unk_080 >= p->unk_064)) {
            p->unk_102 = 0;
            p->unk_0F8 = 0;
            p->unk_0EC = 0;
            p->unk_0F0 = 8;
            p->unk_212 = 1;
            p->unk_2A6 = 0;
            p->unk_2A8 = 0;
            p->unk_2A9 = 0;
            p->unk_214 = p->unk_0AA;
            p->unk_20B = 0;
            p->unk_216 = p->unk_0AC;
            p->unk_218 = p->unk_0AE;
            p->unk_0D8 = p->unk_0AA;
            p->unk_0DA = p->unk_0AC;
            p->unk_0DC = p->unk_0AE;
            p->unk_0F6 = 0;
            func_0004DAA0(p);
            func_000B4D10(p);
            if (func_00087270((s16)(p - tacrec_table), 0, 0, 0)) {
                p->unk_106 = 0xFF;
                p->unk_2BD = 2;
            }
        }
    }
    func_00087090(x, y, z, arg3);
}
