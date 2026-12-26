/*
 * src/tacp/u_00019240.c: translation unit u_00019240 of TACP.EXE, 0x00019240..0x0001CF70 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00019240`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00019240);
INCLUDE_ASM(func_00019650);
INCLUDE_ASM(func_00019C60);
INCLUDE_ASM(func_00019FA0);

struct unk_021E {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ u8 pad_002[0xBE];
    /* 0x0C0 */ s16 unk_0C0;
    /* 0x0C2 */ s16 unk_0C2;
    /* 0x0C4 */ u8 pad_0C4[0x2A];
    /* 0x0EE */ s16 unk_0EE;
    /* 0x0F0 */ u8 pad_0F0[0x12C];
    /* 0x21C */ s16 unk_21C;
};

int func_0001B8F0(struct unk_021E *p)
{
    int result;

    result = 0;
    if (p->unk_21C == 2 || p->unk_000 == 3) {
        if (p->unk_0EE == 0 || p->unk_0EE == 1 || p->unk_0EE == 7 || p->unk_0EE == 6) {
            if (p->unk_0C0 > 1 || p->unk_0C2 > 1) {
                result = 24;
                if (p->unk_0EE == 7)
                    result = 48;
            }
        }
    }
    if (p->unk_000 == 5)
        result = (p->unk_0C0 - 1) * 24 + (p->unk_0C2 - 1) * 24;
    if (p->unk_000 == 10 || p->unk_000 == 11)
        result = (p->unk_0C0 - 1) * 24 + (p->unk_0C2 - 1) * 24;
    if (p->unk_000 == 12)
        result = 48;
    return result;
}

INCLUDE_ASM(func_0001B9F0);
INCLUDE_ASM(func_0001BBA0);
INCLUDE_ASM(func_0001BD30);
INCLUDE_ASM(func_0001BED0);
INCLUDE_ASM(func_0001C100);
INCLUDE_ASM(func_0001C250);
INCLUDE_ASM(func_0001C410);
INCLUDE_ASM(func_0001C6A0);
INCLUDE_ASM(func_0001CC80);

 /* size: at least 0x21E */
