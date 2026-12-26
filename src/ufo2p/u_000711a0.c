/*
 * src/ufo2p/u_000711a0.c: translation unit u_000711a0 of UFO2P.EXE, 0x000711A0..0x00071310 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000711a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000711A0);

extern s16 *D_00182CB0;
extern unsigned int D_00182DF0;

int func_00013E30(void *dst, char *name);
void func_0005EDF0(void);
void *_inline_memcpy(void *dst, const void *src, unsigned n);

/* Reads a file into D_00182CB0, then unpacks it to dst, or copies it when it has no 0x77F3 mark.
   The bytes do not tell a void result from an int one. */
void func_00071280(s16 *dst, char *name)
{
    s16 *src;
    s16 *out;
    int count;
    int i;
    s16 value;

    src = D_00182CB0;
    out = dst;
    func_00013E30(src, name);
    count = (D_00182DF0 >> 1) - 1;
    if (*src == 0x77F3) {
        src++;
        while (count > 0) {
            value = *src;
            if (value >= 0) {
                *out++ = value;
            } else {
                value *= -1;
                value--;
                src++;
                for (i = 0; i < *src; i++) {
                    *out++ = value;
                }
                count--;
            }
            count--;
            src++;
        }
        func_0005EDF0();
    } else {
        _inline_memcpy(dst, D_00182CB0, 200000);
    }
}
