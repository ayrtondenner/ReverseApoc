/*
 * src/tacp/u_00086330.c: translation unit u_00086330 of TACP.EXE, 0x00086330..0x00087270 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00086330`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00086330);
INCLUDE_ASM(func_000864A0);
INCLUDE_ASM(func_00086660);
INCLUDE_ASM(func_00086760);
INCLUDE_ASM(func_00086830);
INCLUDE_ASM(func_00086870);
INCLUDE_ASM(func_00086960);
INCLUDE_ASM(func_00086A50);
INCLUDE_ASM(func_00086A90);
INCLUDE_ASM(func_00086B50);
INCLUDE_ASM(func_00086BF0);
INCLUDE_ASM(func_00086C20);
INCLUDE_ASM(func_00086C60);
INCLUDE_ASM(func_00086CA0);
INCLUDE_ASM(func_00087100);

extern char D_000EA2BE[];
extern char D_000F2F5E[];

void func_00057DE0(u8 *rec, s32 v);

void func_00087090(u32 a, s32 b, s32 c, s32 d)
{
    u8 *rec;

    rec = (u8 *)D_000EA2BE;
    if (rec >= (u8 *)D_000F2F5E) {
        return;
    }
    do {
        if ((s8)rec[2] != -1 && rec[3] == 0xff && rec[6] == c && rec[5] == b && rec[4] == a) {
            func_00057DE0(rec, -1);
        }
        rec += 0x30;
    } while (rec < (u8 *)D_000F2F5E);
}
