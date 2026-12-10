/*
 * src/ufo2p/u_000ae260.c: translation unit u_000ae260 of UFO2P.EXE, 0x000AE260..0x000B0150 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000ae260`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000AE260);
INCLUDE_ASM(func_000AE3B0);
INCLUDE_ASM(func_000AE410);
INCLUDE_ASM(func_000AEAB0);
INCLUDE_ASM(func_000AECF0);
INCLUDE_ASM(func_000AF130);
INCLUDE_ASM(func_000AF450);
INCLUDE_ASM(func_000AF700);
INCLUDE_ASM(func_000AF7A0);
INCLUDE_ASM(func_000AF8F0);
INCLUDE_ASM(func_000AFB10);
INCLUDE_ASM(func_000AFF10);
struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 tag;
    /* 0x03 */ u8 id;
    /* 0x04 */ u8 data[0x2C];
};
extern struct unk_0030 D_002390F8[];

int func_000AFF70(int a)
{
    struct unk_0030 *p;
    int i;
    int found;

    p = D_002390F8;
    found = 0;
    i = 0;
    do {
        if (p->tag == 0x33 && p->id == a) {
            found = 1;
            break;
        }
        i++;
        p++;
    } while (i < 0x2EE);
    return found;
}
INCLUDE_ASM(func_000AFFB0);
INCLUDE_ASM(func_000B0040);

extern int func_000636D0(int, int);

int func_000AECA0(void)
{
    int v;

    v = func_000636D0(0x10, 4);
    if (v < 5) {
        return 0;
    }
    if (v < 9) {
        return 1;
    }
    if (v < 0xc) {
        return 2;
    }
    if (v < 0xe) {
        return 3;
    }
    return 4;
}
