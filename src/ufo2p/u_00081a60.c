/*
 * src/ufo2p/u_00081a60.c: translation unit u_00081a60 of UFO2P.EXE, 0x00081A60..0x00085350 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00081a60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00081A60);
INCLUDE_ASM(func_00081E10);
INCLUDE_ASM(func_00082070);
INCLUDE_ASM(func_000820C0);
INCLUDE_ASM(func_00082160);
INCLUDE_ASM(func_00082720);

void func_00082160(void);
void func_0002E480(void);
extern short D_000F5AC0;
extern int D_000F5ABC;
extern signed char D_0016EF76;
extern signed char D_0016EF86;

void func_00082780(void)
{
    D_000F5AC0 = 1;
    D_000F5ABC = 0;
    func_00082160();
    D_0016EF76 = 1;
    D_0016EF86 = 1;
    func_0002E480();
}

/* Callees of func_00082780, declared here because the headers do not carry them. */


void func_000827B0(void)
{
    D_000F5AC0 = 0;
    D_000F5ABC = 0;
    func_00082160();
    D_0016EF76 = 1;
    D_0016EF86 = 1;
    func_0002E480();
}

INCLUDE_ASM(func_000827E0);
INCLUDE_ASM(func_00082AC0);
INCLUDE_ASM(func_00082C10);
INCLUDE_ASM(func_000838F0);
INCLUDE_ASM(func_000841F0);
INCLUDE_ASM(func_00084270);
INCLUDE_ASM(func_00084800);
INCLUDE_ASM(func_00084880);
INCLUDE_ASM(func_00084A70);
INCLUDE_ASM(func_00084BE0);
INCLUDE_ASM(func_00084F20);
INCLUDE_ASM(func_00084F70);
