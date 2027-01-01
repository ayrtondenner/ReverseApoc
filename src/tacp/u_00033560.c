/*
 * src/tacp/u_00033560.c: translation unit u_00033560 of TACP.EXE, 0x00033560..0x00033CD0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00033560`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00033560);
INCLUDE_ASM(func_00033620);
INCLUDE_ASM(func_000337F0);
INCLUDE_ASM(func_000338B0);

extern int D_000E60B4;
extern unsigned char D_00284CCA;

void func_000334E0(unsigned char ch, unsigned char color, int position);
void func_00033620(unsigned char ch, unsigned char color, int position);
void func_000338B0(unsigned char ch, unsigned char color, int position);

/* Prints a signed number in decimal; no caller evidence for a result, so void. */
void func_00033A60(int value, unsigned char color, int position, short mode)
{
    int divisor;
    short count;
    short started;
    short digit;
    unsigned char ch;

    D_000E60B4 = position;
    if (value < 0) {
        if (mode == 1)
            func_000334E0('-', color, D_000E60B4);
        else if (mode == 0)
            func_00033620('-', color, D_000E60B4);
        else if (mode == 2)
            func_000338B0('-', color, D_000E60B4);
        value = -value;
    }
    divisor = 1000000000;
    started = 0;
    for (count = 10; count > 0; count--) {
        digit = 0;
        while (value >= divisor) {
            value -= divisor;
            digit++;
            started = 1;
        }
        if (digit != 0 || started != 0 || count == 1) {
            ch = digit + '0';
            if (mode == 1)
                func_000334E0(ch, color, D_000E60B4);
            else if (mode == 0)
                func_00033620(ch, color, D_000E60B4);
            else if (mode == 2)
                func_000338B0(ch, color, D_000E60B4);
            if (count % 3 == 1 && D_00284CCA != 0)
                D_000E60B4 += 2;
        }
        divisor /= 10;
    }
}

extern char (*D_000E6080)[0x280];
extern char D_00284C85[];

void *memset(void *dst, int val, unsigned int n);

/* void or int: EAX only holds the callee's result at ret, so void */
void func_00033BB0(s32 p1, u8 c, s16 x, s16 y, s16 z)
{
    char *addr;

    addr = &D_000E6080[y][x];
    memset(D_00284C85, 0, 0x18);
    func_00033A60(p1, c, (int)addr, z);
}

INCLUDE_ASM(func_00033C10);
