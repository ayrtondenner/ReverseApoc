/*
 * src/tacp/u_00010010.c: translation unit u_00010010 of TACP.EXE, 0x00010010..0x00010E50 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00010010`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00010010);
INCLUDE_ASM(func_00010060);
INCLUDE_ASM(func_000100B0);
INCLUDE_ASM(func_00010100);
INCLUDE_ASM(func_00010268);
INCLUDE_ASM(func_0001028C);
INCLUDE_ASM(func_0001028F);
INCLUDE_ASM(func_000102A0);
INCLUDE_ASM(func_00010AF0);
extern int D_002B726C;

void func_00010D80(void)
{
    D_002B726C = 1;
}
INCLUDE_ASM(func_00010D90);
INCLUDE_ASM(func_00010DA0);
struct unk_049C {
    /* 0x000 */ s16 kind;
    /* 0x002 */ u8 pad_002[0x22];
    /* 0x024 */ s16 field_24;
    /* 0x026 */ s16 field_26;
    /* 0x028 */ u8 pad_028[0x474];
}; /* size: 0x49C */

struct unk_0016 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 kind;
    /* 0x05 */ u8 unit;
    /* 0x06 */ u8 pad_06[0x0A];
    /* 0x10 */ s16 field_10;
    /* 0x12 */ s16 field_12;
    /* 0x14 */ u8 pad_14[2];
}; /* size: 0x16 */

extern struct unk_049C tacrec_table[];
extern struct unk_049C D_0011B360[];
extern short D_000E6D62;
extern short D_000E6D42;
extern char D_001B24AC[];
extern char D_00109EF4[];
extern struct unk_0016 *func_00021180(void);

void func_00010DB0(int a)
{
    struct unk_049C *p;
    struct unk_0016 *q;
    int count, i, j;
    s16 field;
    u8 unit;

    count = 0;
    p = tacrec_table;
    if (p < D_0011B360) {
        field = D_000E6D62;
        do {
            if (p->kind != -1 && p->field_24 == field && p->field_26 == a)
                count++;
            p++;
        } while (p < D_0011B360);
    }
    if (D_000E6D42 != 0) {
        for (i = 0, j = 0; i < D_000E6D42; j += 2, i++) {
            if (count < 6) {
                q = func_00021180();
                if (q != 0) {
                    unit = D_001B24AC[j];
                    q->kind = 0x10;
                    q->unit = unit;
                    q->field_10 = *(s16 *)(D_00109EF4 + *(s16 *)(D_001B24AC + j) * 0x49c);
                    q->field_12 = a;
                }
                count++;
            }
        }
    }
}
