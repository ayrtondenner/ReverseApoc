/*
 * src/tacp/u_00012f00.c: translation unit u_00012f00 of TACP.EXE, 0x00012F00..0x00013540 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00012f00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00012F00);
INCLUDE_ASM(func_00013160);

extern short D_000E608C;
extern unsigned char D_000E4D7C[];
extern void func_00027E7A(void);
extern void func_00011DA0(unsigned char *, int);

/* The return value is not used by the caller. */
void func_00013520(void)
{
    int percent;

    if (D_000E608C == 6) {
        func_00027E7A();
        percent = 0;
        func_00011DA0(D_000E4D7C, percent);
    }
}
