/*
 * src/ufo2p/u_000b58d0.c: translation unit u_000b58d0 of UFO2P.EXE, 0x000B58D0..0x000B5FB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b58d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B58D0);
INCLUDE_ASM(func_000B5950);
INCLUDE_ASM(func_000B5B70);
INCLUDE_ASM(func_000B5C60);
INCLUDE_ASM(func_000B5E30);

extern unsigned char D_00135814; /* cmp byte ptr; a one-byte "open" flag */
extern int D_00248630;           /* fclose_'s argument: a FILE pointer */
extern int D_00248650;
extern int D_002486C4;

extern void func_000C33BA(int a);
extern void func_000C2FFB(int a);
extern void func_000C2A65(int a, int b, int c);
extern void func_000C2165(void);
extern int fclose(int f); /* links as fclose_ */

/* void: EAX only holds fclose_'s result at ret, no caller reads it (not read). */
void func_000B5DE0(void)
{
    int one;
    unsigned char c;

    if (D_00135814 != 0) {
        func_000C33BA(D_00248650);
        one = 1;
        func_000C2FFB(0);
        func_000C2A65(D_002486C4, one, one);
        func_000C2165();
        c = 0;
        fclose(D_00248630);
        D_00135814 = c;
    }
}
