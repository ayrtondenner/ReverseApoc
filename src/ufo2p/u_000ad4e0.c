/*
 * src/ufo2p/u_000ad4e0.c: translation unit u_000ad4e0 of UFO2P.EXE, 0x000AD4E0..0x000AE260 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000ad4e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_00CE {
    /* 0x00 */ u8 pad_00[0x1A];
    /* 0x1A */ u16 unk_1A;
    /* 0x1C */ u8 pad_1C[5];
    /* 0x21 */ u8 unk_21;
    /* 0x22 */ u8 pad_22;
    /* 0x23 */ u8 unk_23;
    /* 0x24 */ u8 pad_24[0x58];
    /* 0x7C */ u8 unk_7C;
    /* 0x7D */ u8 unk_7D;
    /* 0x7E */ s16 unk_7E;
    /* 0x80 */ u8 pad_80[0x4A];
    /* 0xCA */ s16 unk_CA;
    /* 0xCC */ u8 pad_CC[2];
};
struct unk_0276 {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ u8 pad_002[0x274];
};
struct unk_000A {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 pad_01;
    /* 0x02 */ u8 unk_02[4];
    /* 0x06 */ u8 pad_06[4];
};
extern struct unk_00CE slot_table_records[];
extern struct unk_0276 D_001610E2[];
extern struct unk_000A *D_00170EBC;
extern u8 D_001715FC[];
extern u8 D_000D5060;
s16 func_000AD630(struct unk_00CE *arg0, s16 arg1);

/* The bytes do not show a result: EAX is unused at the ret. */
void func_000AD4E0(s16 arg0, s16 arg1)
{
    struct unk_00CE *p;
    s16 i;
    s16 hit;

    for (p = slot_table_records, i = 0; i < 0xB4; i++, p++) {
        hit = 0;
        if (arg1 == 1) {
            if (p->unk_7D == 3 && p->unk_7E == arg0 && p->unk_23 == 0) {
                hit = 1;
            }
        } else if (p->unk_7C == D_000D5060) {
            if (p->unk_7D == 3 && p->unk_23 == 0 && D_001610E2[p->unk_7E].unk_000 == arg0
                && (D_001715FC[i] != 0 || p->unk_CA == arg0)) {
                hit = 1;
                if (p->unk_CA != -1) {
                    p->unk_CA = -1;
                }
            }
            if (p->unk_7D == 1 && p->unk_7E == arg0
                && (D_001715FC[i] != 0 || p->unk_CA == arg0)) {
                hit = 1;
                if (p->unk_CA != -1) {
                    p->unk_CA = -1;
                }
            }
        }
        if (arg1 == 2 && hit != 0) {
            /* BUG(original): the same comparison is made twice (je, then jne, on one cmp). */
            if (D_00170EBC[arg0].unk_00 == 4
                && (p->unk_1A == *(s32 *)D_00170EBC[arg0].unk_02
                    || p->unk_1A == *(s32 *)D_00170EBC[arg0].unk_02)) {
                hit = 0;
            }
        }
        if (hit != 0 && p->unk_21 == 0) {
            func_000AD630(p, 0);
        }
    }
}

INCLUDE_ASM(func_000AD630);
INCLUDE_ASM(func_000AD6D0);
INCLUDE_ASM(func_000ADA30);
INCLUDE_ASM(func_000ADBF0);
INCLUDE_ASM(func_000ADE30);
INCLUDE_ASM(func_000AE050);

 /* size: 0xCE */

 /* size: 0x276 */

/* unk_02 is a 32-bit value; bytes keep the size at 0xA whatever the packing. */
 /* size: 0xA */
