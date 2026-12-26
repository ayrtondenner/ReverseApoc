/*
 * src/tacp/u_0003d8a0.c: translation unit u_0003d8a0 of TACP.EXE, 0x0003D8A0..0x00040B40 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003d8a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0003D8A0);
INCLUDE_ASM(func_0003DD80);
INCLUDE_ASM(func_000401C0);

struct unk_000E {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 kind;
    /* 0x05 */ u8 unit;
    /* 0x06 */ u8 pad_06[2];
    /* 0x08 */ s16 field_08;
    /* 0x0A */ s16 field_0a;
    /* 0x0C */ s16 field_0c;
};
extern s16 D_000E6D42;
extern u8 D_001B24AC[];
extern s16 D_002CCE70;
extern s16 D_002CCE72;
extern s16 D_002CCE74;
extern struct unk_000E *func_00021180(void);

void func_000403C0(void)
{
    s16 i;
    struct unk_000E *p;
    u8 unit;

    if (D_002CCE72 != -1 && D_000E6D42 != 0) {
        for (i = 0; i < D_000E6D42; i++) {
            p = func_00021180();
            if (p != 0) {
                unit = D_001B24AC[i * 2];
                p->kind = 5;
                p->unit = unit;
                p->field_08 = D_002CCE74;
                p->field_0a = D_002CCE70;
                p->field_0c = D_002CCE72;
            }
        }
    }
}

INCLUDE_ASM(func_00040440);
INCLUDE_ASM(func_000404E0);
INCLUDE_ASM(func_000406E0);
INCLUDE_ASM(func_000408A0);

 /* size: 0x0E */
