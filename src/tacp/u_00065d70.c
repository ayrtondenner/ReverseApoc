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
INCLUDE_ASM(func_00066E10);
INCLUDE_ASM(func_00066FD0);

/* Record of 0x49C bytes; the fields read by func_00066D30 and func_00066BF0 are named. */
struct unk_049C {
    /* 0x000 */ u8 pad_000[0xAA];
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
    /* 0x22C */ u8 pad_22C[0x4E];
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
