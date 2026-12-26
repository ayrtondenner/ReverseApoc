/*
 * src/ufo2p/u_0006eb10.c: translation unit u_0006eb10 of UFO2P.EXE, 0x0006EB10..0x0006EE50 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0006eb10`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0006EB10);

extern unsigned char D_000DE62A;
extern short D_000E0E7C;
extern short D_000F396C[10];
extern short D_000F3980[16][10];
extern short D_00143D40[10];

/* void or int: EAX is not set at ret, so void. */
void func_0006EDD0(void)
{
    short row;
    short col;

    if (D_000DE62A == 0) {
        row = D_000E0E7C - 1;
        if (row > 15) {
            row = 15;
        }
        if (row < 0) {
            row = 0;
        }
        for (col = 0; col < 10; col++) {
            D_00143D40[col] += D_000F3980[row][col];
            if (D_00143D40[col] > D_000F396C[col]) {
                D_00143D40[col] = D_000F396C[col];
            }
        }
    }
}
