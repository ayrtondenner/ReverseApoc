/*
 * src/ufo2p/u_0002da30.c: translation unit u_0002da30 of UFO2P.EXE, 0x0002DA30..0x0002E430 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002da30`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0002DA30);
INCLUDE_ASM(func_0002DCE0);
INCLUDE_ASM(func_0002DDF0);
INCLUDE_ASM(func_0002DFA0);
INCLUDE_ASM(func_0002E020);
INCLUDE_ASM(func_0002E030);
INCLUDE_ASM(func_0002E100);
INCLUDE_ASM(func_0002E280);

struct unk_0009 {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ s16 unk_02;
    /* 0x04 */ s16 unk_04;
    /* 0x06 */ s16 unk_06;
    /* 0x08 */ u8 unk_08;
};
void func_00018005(int a, int b, int c, int d, int e);

/* void or int: EAX only holds the callee's result at ret, so void. */
void func_0002E310(short a, short b, short c, short d, unsigned char e, struct unk_0009 *p)
{
    p->unk_00 = a;
    p->unk_02 = c;
    p->unk_04 = b;
    p->unk_06 = d;
    p->unk_08 = e;
    func_00018005(a, b, c, d, e);
}

INCLUDE_ASM(func_0002E350);

 /* size: 0x9 */
