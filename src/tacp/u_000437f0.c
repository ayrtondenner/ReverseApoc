/*
 * src/tacp/u_000437f0.c: translation unit u_000437f0 of TACP.EXE, 0x000437F0..0x000443F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000437f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00043800);
INCLUDE_ASM(func_00043BE8);
INCLUDE_ASM(func_00043C00);
INCLUDE_ASM(func_00043F60);

/* An address and the dword saved from it. */
struct unk_0008 {
    /* 0x00 */ s32 *addr;
    /* 0x04 */ s32 value;
}; /* size: 0x8 */

extern s32 *D_000E6080;
extern struct unk_0008 *D_000E6D00;

int func_00017000(int, int, int, int, int);
void func_00026767(void *, u16, u16);

/* void: EAX is unused after the call; the callers decide. */
void func_00043FE0(void *arg0, s16 arg1, s16 arg2)
{
    s32 *src;
    s16 count;
    s16 row;
    s16 i;

    src = D_000E6080 + (arg1 >> 2) + arg2 * 160;
    count = 3;
    if (arg1 > 0x270) {
        if (arg1 >= 0x278)
            count = 1;
        else
            count = 2;
    }
    for (row = 0; row < 8; row++) {
        for (i = 0; i < count; i++) {
            D_000E6D00->addr = src;
            D_000E6D00->value = *src;
            D_000E6D00++;
            src++;
        }
        src += 160 - count;
    }
    func_00026767(arg0, arg1, arg2);
}

void func_000440B0(void)
{
    func_00017000(209, 172, 316, 65, 9);
    func_00017000(316, 65, 432, 181, 9);
    func_00017000(432, 181, 325, 288, 9);
    func_00017000(325, 288, 209, 172, 9);
    return;
}

INCLUDE_ASM(func_00044130);
