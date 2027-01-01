/*
 * src/ufo2p/u_00027a00.c: translation unit u_00027a00 of UFO2P.EXE, 0x00027A00..0x00028F80 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00027a00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00027A00);
INCLUDE_ASM(func_00027B60);
INCLUDE_ASM(func_00027DF0);
INCLUDE_ASM(func_00028100);

extern int D_00182DD0;
extern unsigned char D_000E6A14;

void func_00027A00(unsigned char ch, unsigned char color, int position);
void func_00027B60(unsigned char ch, unsigned char color, int position);
void func_00027DF0(unsigned char ch, unsigned char color, int position);

void func_00027FB0(int value, unsigned char color, int position, short mode)
{
    unsigned char ch;
    short count;
    short digit;
    short started;
    int divisor;

    D_00182DD0 = position;
    if (value < 0) {
        if (mode == 1)
            func_00027A00('-', color, D_00182DD0);
        else if (mode == 0)
            func_00027B60('-', color, D_00182DD0);
        else if (mode == 2)
            func_00027DF0('-', color, D_00182DD0);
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
                func_00027A00(ch, color, D_00182DD0);
            else if (mode == 0)
                func_00027B60(ch, color, D_00182DD0);
            else if (mode == 2)
                func_00027DF0(ch, color, D_00182DD0);
            if (count % 3 == 1 && D_000E6A14 != 0)
                D_00182DD0 += 2;
        }
        divisor /= 10;
    }
}

extern char D_000E6A15[];
int itoa(int, int, int);

int func_00028160(int r_eax)
{
    itoa(r_eax, (int)D_000E6A15, 10);
    return (int)D_000E6A15;
}

INCLUDE_ASM(func_00028180);
INCLUDE_ASM(func_000281A0);
INCLUDE_ASM(func_00028320);
INCLUDE_ASM(func_000286A0);
INCLUDE_ASM(func_00028AC0);
INCLUDE_ASM(func_00028E20);

extern unsigned char D_000E69CD[];
extern unsigned char *D_00170EB0;
extern unsigned char *D_00170EB8;
extern short D_001A1154;

short func_00027AA0(unsigned char c)
{
    short result = 0;
    short i;
    unsigned char *p;
    unsigned char *q;

    if (c == 0xe1) c = 0x9e;
    if (c < 0x20 || c >= 0xac) c = 0x23;
    p = D_00170EB8 + (c - 0x20) * 30;
    q = D_000E69CD;
    for (i = 0; i < 15; i++) {
        if (*q - *p > result) result = *q - *p;
        p++;
        q++;
    }
    D_001A1154 = 0;
    q = D_000E69CD;
    for (i = 0; i < 15; i++) {
        *q = *p;
        if (*q > D_001A1154) D_001A1154 = *q;
        p++;
        q++;
    }
    return result;
}

short func_00027D30(unsigned char c)
{
    short result = 0;
    short i;
    unsigned char *p;
    unsigned char *q;

    if (c == 0xe1) c = 0x9e;
    if (c < 0x20 || c >= 0xac) c = 0x23;
    p = D_00170EB0 + (c - 0x20) * 24;
    q = D_000E69CD;
    for (i = 0; i < 12; i++) {
        if (*q - *p > result) result = *q - *p;
        p++;
        q++;
    }
    D_001A1154 = 0;
    q = D_000E69CD;
    for (i = 0; i < 12; i++) {
        *q = *p;
        if (*q > D_001A1154) D_001A1154 = *q;
        p++;
        q++;
    }
    return result;
}
