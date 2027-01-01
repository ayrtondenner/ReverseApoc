/*
 * src/ufo2p/u_000a8e10.c: translation unit u_000a8e10 of UFO2P.EXE, 0x000A8E10..0x000A96B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a8e10`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A8E10);
INCLUDE_ASM(func_000A9100);

extern u16 D_0016EF38[];
extern u16 D_0016EF3A[];
extern u16 D_0016EF3C[];
extern u16 D_0016EF3E[];
extern u32 D_0016EF42[];
extern u8 D_0016EF46[];
extern volatile s16 D_000D4CE0;
extern volatile s16 D_000D4CE2;
extern u8 D_0012EFEC;
extern u8 D_0012F4D4[];
extern u8 D_0016EF66;
extern u8 D_0016EF96;
extern void func_000A7190(void);

/* void: EAX at ret holds only a scratch value; the callers decide. */
void func_000A9300(void)
{
    s8 i;

    for (i = 1; i < 5; i++) {
        if (D_0016EF42[i * 4] != (u32)func_000A7190) {
            if (D_000D4CE0 > D_0016EF38[i * 8] && D_000D4CE0 < D_0016EF3C[i * 8]
                && D_000D4CE2 > D_0016EF3A[i * 8] && D_000D4CE2 < D_0016EF3E[i * 8]) {
                D_0012F4D4[i] = 1;
                D_0016EF46[i * 16] = 1;
            } else if (D_0012F4D4[i] == 1) {
                D_0012F4D4[i] = 0;
                D_0016EF46[i * 16] = 1;
            }
        }
    }
    if (D_0012EFEC == 2) {
        D_0016EF66 = 1;
        D_0016EF96 = 1;
    }
}

INCLUDE_ASM(func_000A93D0);

/* 16-byte region records: u16 bounds x0, y0, x1, y1 at +0, +2, +4, +6; handler at +0x0A; byte at +0x0E. */
/* The point tested: reloaded before every compare in the original, so volatile. */
