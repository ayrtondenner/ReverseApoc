/*
 * src/tacp/u_00011af0.c: translation unit u_00011af0 of TACP.EXE, 0x00011AF0..0x000127F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00011af0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00011AF0);
INCLUDE_ASM(func_00011B40);
INCLUDE_ASM(func_00011BB0);
INCLUDE_ASM(func_00011CD0);

extern unsigned char D_002B6F6B[];
extern unsigned char D_002B6F6C[];
void func_000267BB(unsigned char *arg0);

/* void or int: EAX only holds func_000267BB's result at ret, so void. */
void func_00011DA0(unsigned char *src, int scale)
{
    int i;
    int v;

    i = 0;
    do {
        v = *src;
        if (v > 63) {
            do {
                v -= 64;
            } while (v > 63);
        }
        v *= scale;
        v /= 100;
        D_002B6F6B[++i] = v;
        src++;
    } while (i < 0x300);
    func_000267BB(D_002B6F6C);
}

INCLUDE_ASM(func_00011E00);
INCLUDE_ASM(func_00011E40);
INCLUDE_ASM(func_00011EE0);
