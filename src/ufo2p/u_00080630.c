/*
 * src/ufo2p/u_00080630.c: translation unit u_00080630 of UFO2P.EXE, 0x00080630..0x00080A10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00080630`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_000A {
    /* 0x00 */ s16 field_00;
    /* 0x02 */ s16 field_02;
    /* 0x04 */ s16 field_04;
    /* 0x06 */ s16 field_06;
    /* 0x08 */ s16 field_08;
};
void func_0007F8D0(s8 x, s8 y, s8 z);
struct unk_000A *func_0005CD90(void);
s16 *func_0005C910(int x, int y, int z);
void func_00080730(int x, int y, int z);
char *func_00063800(int a, int b);
void func_0002B320(char *text, s8 x, s8 y, int a, s8 b);

/* void: EAX only holds func_0002B320's leftover at ret. */
void func_00080630(s16 x, s16 y, s16 z)
{
    struct unk_000A *p;
    s16 i;
    s16 j;

    func_0007F8D0(x, y, z);
    p = func_0005CD90();
    if (p != 0) {
        p->field_00 = 3;
        p->field_02 = x << 5;
        p->field_04 = y << 5;
        p->field_06 = z << 4;
        p->field_08 = 0;
    }
    for (i = x - 1; i <= x + 1; i++) {
        for (j = y - 1; j <= y + 1; j++) {
            if (*func_0005C910(i, j, z) == 0)
                func_00080730(i, j, z);
        }
    }
    func_0002B320(func_00063800(0x18, 6), x, y, -1, 0);
}

INCLUDE_ASM(func_00080730);
INCLUDE_ASM(func_000808E0);
INCLUDE_ASM(func_00080910);
INCLUDE_ASM(func_00080950);
INCLUDE_ASM(func_000809B0);

 /* size: 0x0A */
