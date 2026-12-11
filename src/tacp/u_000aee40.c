/*
 * src/tacp/u_000aee40.c: translation unit u_000aee40 of TACP.EXE, 0x000AEE40..0x000AF4D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000aee40`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000AEF50);
INCLUDE_ASM(func_000AF030);
INCLUDE_ASM(func_000AF110);
INCLUDE_ASM(func_000AF140);
INCLUDE_ASM(func_000AF170);
extern int D_002A813C;

void func_000AF180(void)
{
    D_002A813C = 1;
}
INCLUDE_ASM(func_000AF190);
INCLUDE_ASM(func_000AF340);
INCLUDE_ASM(func_000AF4A0);

extern int D_002A813C;
extern short D_000E6CC0;
extern short D_000E6D42;
extern short D_000E6D44;
extern short D_001B24AC[];
int func_00077DF0(int);
void func_000AE470(void);
void func_00011EE0(void);
void func_000404E0(int);
void func_0002673F(void);
void func_000260A0(void);

void func_000AEE40(void)
{
    D_002A813C = func_00077DF0(0);
    if (D_002A813C == 0) {
        func_000AE470();
        return;
    }
    if (D_000E6D42 != 0) {
        func_000404E0(D_001B24AC[D_000E6D44]);
    } else {
        func_00011EE0();
    }
    D_000E6CC0 = 0;
    func_0002673F();
    func_000260A0();
}

void func_000AEEA0(void)
{
    /* Set the flag from the call's result; zero means the early-out path. */
    D_002A813C = func_00077DF0(1);
    if (D_002A813C == 0) {
        func_000AE470();
        return;
    }
    if (D_000E6D42 != 0) {
        func_000404E0(D_001B24AC[D_000E6D44]);
    } else {
        func_00011EE0();
    }
    D_000E6CC0 = 0;
    func_0002673F();
    func_000260A0();
}

void func_000AEF00(void)
{
    D_002A813C = func_00077DF0(2);
    if (D_002A813C == 0) {
        func_000AE470();
        return;
    }
    if (D_000E6D42 != 0) {
        func_000404E0(D_001B24AC[D_000E6D44]);
    } else {
        func_00011EE0();
    }
    D_000E6CC0 = 0;
}
