/*
 * src/tacp/u_0007e3c0.c: translation unit u_0007e3c0 of TACP.EXE, 0x0007E3C0..0x00080490 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0007e3c0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0007E3C0);
INCLUDE_ASM(func_0007E4E0);

int func_0007FCD0(int a, int x, int b, int n, int c)
{
    int half;

    if (x <= 0) {
        if (b <= a + 5) {
            return -0x7FFFFFFF;
        }
        return 0x7FFFFFFE;
    }
    if (x >= n) {
        if (b <= c + 5) {
            return -0x7FFFFFFF;
        }
        return 0x7FFFFFFE;
    }
    half = n / 2;
    return (half - x) * (half - n) * a / (x * n)
         + (half - n) * half * b / (x * (x - n))
         + (half - x) * half * c / (n * (n - x));
}

INCLUDE_ASM(func_0007FD90);
INCLUDE_ASM(func_00080110);
INCLUDE_ASM(func_00080310);
INCLUDE_ASM(func_000803A0);
INCLUDE_ASM(func_00080440);
