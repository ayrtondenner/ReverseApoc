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
INCLUDE_ASM(func_00066E10);
INCLUDE_ASM(func_00066FD0);

/* Record of 0x49C bytes; the fields read by func_00066D30 and func_00066BF0 are named. */
struct unk_049C {
    /* 0x000 */ s16 unk_00;
    /* 0x002 */ u8 pad_002[0x1E];
    /* 0x020 */ s16 unk_20;
    /* 0x022 */ u8 pad_022[0x42];
    /* 0x064 */ s16 unk_64;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 unk_80;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 unk_AA;
    /* 0x0AC */ s16 unk_AC;
    /* 0x0AE */ s16 unk_AE;
    /* 0x0B0 */ u8 pad_0B0[0x48];
    /* 0x0F8 */ s16 unk_F8;
    /* 0x0FA */ u8 pad_0FA[0x11A];
    /* 0x214 */ s16 unk_214;
    /* 0x216 */ s16 unk_216;
    /* 0x218 */ s16 unk_218;
    /* 0x21A */ u8 pad_21A[0x0A];
    /* 0x224 */ s16 unk_224;
    /* 0x226 */ u8 pad_226[2];
    /* 0x228 */ s16 unk_228;
    /* 0x22A */ s16 unk_22A;
    /* 0x22C */ u8 pad_22C[0x32];
    /* 0x25E */ u8 unk_25E[0x1C];
    /* 0x27A */ u8 unk_27A[6];
    /* 0x280 */ u8 unk_280[6];
    /* 0x286 */ u8 pad_286[4];
    /* 0x28A */ u8 unk_28A;
    /* 0x28B */ u8 pad_28B[0x1B];
    /* 0x2A6 */ u8 unk_2A6;
    /* 0x2A7 */ u8 pad_2A7;
    /* 0x2A8 */ u8 unk_2A8;
    /* 0x2A9 */ u8 unk_2A9;
    /* 0x2AA */ u8 pad_2AA[0x1F2];
}; /* size: 0x49C */

u8 func_00021B30(short a, short b);
int func_00066E10(short idx);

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

/* Index of the record with the highest unk_280 value for id idx, or -1. */
short func_00066C40(short idx)
{
    struct unk_049C *sel;
    struct unk_049C *p;
    short i;
    short j;
    short best;
    short ret;

    ret = -1;
    best = 0;
    p = tacrec_table;
    sel = p + idx;
    for (i = 0; i < 60; i++, p++) {
        if (p->unk_00 != -1 && p->unk_64 != 0 && p->unk_64 > p->unk_80
            && p->unk_25E[sel->unk_20] != 0
            && (func_00021B30(sel->unk_20, p->unk_20) || func_00021B30(p->unk_20, sel->unk_20))) {
            for (j = 0; j < 6; j++) {
                if ((short)p->unk_280[j] > best && (short)p->unk_27A[j] == idx) {
                    ret = i;
                    best = (short)p->unk_280[j];
                }
            }
        }
    }
    return ret;
}

int func_00066D30(short idx)
{
    struct unk_049C *p;
    int ret;

    ret = 0;
    p = &tacrec_table[idx];
    if (p->unk_2A6 != 0 && p->unk_F8 == 0) {
        p->unk_2A6--;
        if (p->unk_28A != 0 && p->unk_2A8 == 0) {
            p->unk_2A6 = 0;
        }
        if (p->unk_2A6 == 0) {
            p->unk_2A8 = 0;
            p->unk_2A9 = 0;
            if (p->unk_AA != p->unk_214 || p->unk_AC != p->unk_216 || p->unk_AE != p->unk_218) {
                ret = 1;
                func_00066E10(idx);
            } else if (p->unk_224 != 0) {
                if (p->unk_22A != 0) {
                    p->unk_228 = 1;
                } else {
                    p->unk_228 = 0;
                }
            }
        }
    }
    return ret;
}
