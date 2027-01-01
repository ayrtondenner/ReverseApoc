/*
 * src/tacp/u_00079c40.c: translation unit u_00079c40 of TACP.EXE, 0x00079C40..0x00079E00 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00079c40`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_0029304C;
extern unsigned char D_000FF2DB[];

unsigned char func_00079C40(int i)
{
    return D_000FF2DB[i * 0x56 + D_0029304C];
}

extern unsigned char D_000F9CDB[];

unsigned char func_00079C50(int i)
{
    return D_000F9CDB[i * 0x56 + D_0029304C];
}

extern unsigned char D_000F46DB[];

unsigned char func_00079C60(int i)
{
    return D_000F46DB[i * 0x56 + D_0029304C];
}

extern unsigned char D_001048DB[];

unsigned char func_00079C70(int i)
{
    return D_001048DB[i * 0x56 + D_0029304C];
}

INCLUDE_ASM(func_00079C80);





extern int D_00293030[];

/* Returns a map cell; only the bytes at +1 and +2 are read here. */
extern unsigned char *func_0001EB80(short x, short y, short z);

unsigned char func_00079CF0(int x0, int y0, int z, int x1, int y1, int kind)
{
    unsigned char result;
    unsigned char part;

    result = 0;
    D_0029304C = D_00293030[kind];
    if (x1 != x0) {
        if (x1 - x0 == 1) {
            part = func_0001EB80(x1, y1, z)[1];
            if (part != 0) {
                result = func_00079C50(part);
            }
        } else {
            part = func_0001EB80(x0, y0, z)[1];
            if (part != 0) {
                result = func_00079C50(part);
            }
        }
    } else if (y1 != y0) {
        if (y1 - y0 == 1) {
            part = func_0001EB80(x1, y1, z)[2];
            if (part != 0) {
                result = func_00079C40(part);
            }
        } else {
            part = func_0001EB80(x0, y0, z)[2];
            if (part != 0) {
                result = func_00079C40(part);
            }
        }
    }
    return result;
}
