/*
 * src/tacp/u_00095630.c: translation unit u_00095630 of TACP.EXE, 0x00095630..0x00095780 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00095630`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_049C {
    /* 0x000 */ s16 field_00;
    /* 0x002 */ s16 field_02;
    /* 0x004 */ u8 unk_004[0x42E];
    /* 0x432 */ s16 field_432[2];
    /* 0x436 */ s16 field_436[20];
    /* 0x45E */ u8 unk_45E[0x17];
    /* 0x475 */ u8 field_475;
    /* 0x476 */ u8 unk_476[0x26];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern struct unk_049C D_0011B360[];
extern int D_001B7BAC;
extern int D_001B2D6C;

void func_00095780(int who, int index, short a, short b);
void func_00095800(int who, int index, short value);
void func_0009F5E0(int i);

void func_00095630(int value)
{
    struct unk_049C *p;
    s16 *q;
    int i;

    if (value == -1) {
        return;
    }
    for (p = tacrec_table; p < D_0011B360; p++) {
        if (p->field_00 != -1 || p->field_02 != -1) {
            for (i = 0; i < 2; i++) {
                if (p->field_432[i] == value) {
                    func_00095780(p - tacrec_table, i, -1, -1);
                    if (i == 0 && p->field_475 == 2) {
                        p->field_475 = 0;
                    }
                }
            }
            for (q = p->field_436; q < &p->field_436[20]; q++) {
                if (*q == value) {
                    func_00095800(p - tacrec_table, q - p->field_436, -1);
                }
            }
        }
    }
    if (D_001B7BAC == 0 || D_001B2D6C != 0) {
        func_0009F5E0(value);
    }
}
