/*
 * src/tacp/u_0003a120.c: translation unit u_0003a120 of TACP.EXE, 0x0003A120..0x0003A780 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003a120`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0003A120);
INCLUDE_ASM(func_0003A2B0);
INCLUDE_ASM(func_0003A430);
INCLUDE_ASM(func_0003A680);
struct hover_info {
    /* 0x00 */ s16 x;          /* pointer x, copied from 0x000D4CE0 */
    /* 0x02 */ s16 y;          /* pointer y, copied from 0x000D4CE2 */
    /* 0x04 */ s32 rest_time;  /* the clock (0x00011430) when the pointer stopped */
    /* 0x08 */ void *target;   /* what lies under the pointer, 0 for nothing */
};
extern short D_000E6CC0;
extern struct hover_info D_002CCA9C;

void func_0003A760(struct hover_info *info)
{
    D_000E6CC0 = 1;
    D_002CCA9C = *info;
}
