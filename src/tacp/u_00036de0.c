/*
 * src/tacp/u_00036de0.c: translation unit u_00036de0 of TACP.EXE, 0x00036DE0..0x00036F10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00036de0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern char D_000E17EC[];
extern u32 D_001B8E40;
extern u32 D_001B8E44;
extern s8 D_002848A8;
extern s32 D_00284CD8;
extern s8 D_00284CDC;
extern u32 D_00284CE0;
extern u32 D_002CCA90;

u32 clock_read_ticks(void);
u32 func_000C3A68(void);
void func_00037400(char *text, int a, int b, int c, int d, int e);
void func_00036F50(u32 index, u32 step);

/* The bytes do not show a result: eax is unused at the return. */
void func_00036DE0(void)
{
    u32 now;
    u32 depth;
    u32 step;

    now = clock_read_ticks();
    if (D_002848A8 == 0) {
        if (func_000C3A68() > D_002CCA90 + 2000) {
            func_00037400(D_000E17EC, -1, -1, -1, -1, 0);
            D_002848A8 = 1;
        }
    }
    if (now > D_00284CE0) {
        depth = D_001B8E40 - D_001B8E44;
        if (D_001B8E44 < D_001B8E40 - 60 && D_001B8E40 > 60 && D_001B8E44 > 60) {
            D_001B8E44 = D_001B8E40 - 45;
        }
        step = depth * 8 / 60 + 1;
        if (step > 5) {
            step = 5;
        }
        if (D_001B8E44 == D_001B8E40 - 1 && D_00284CDC >= 16) {
            step = 0;
        }
        if (D_00284CDC >= 16 && D_001B8E44 < D_001B8E40 - 1) {
            D_00284CDC = 0;
            D_00284CD8 = step + 16;
            D_001B8E44++;
        } else if (D_001B8E44 < D_001B8E40 && D_00284CDC < 16) {
            D_00284CDC += step;
        }
        if (D_001B8E44 < D_001B8E40) {
            func_00036F50(D_001B8E44, step);
        }
        D_00284CE0 = now;
    }
}
