/*
 * src/ufo2p/u_00076000.c: translation unit u_00076000 of UFO2P.EXE, 0x00076000..0x00076240 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00076000`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00076000);

void func_000170A5(int a, int b, int c, int d);

/* void or int: eax only holds the callee's result at ret, so void */
void func_00076070(s16 a, u8 b, u8 c, u8 d, u8 e, u8 f, u8 g, u8 h, u8 i)
{
    s16 x;
    s16 y;
    s16 z;

    x = (b - e) / i * h + e;
    y = (c - f) / i * h + f;
    z = (d - g) / i * h + g;
    func_000170A5(a, x, y, z);
}

extern u16 D_000F3DC4;
extern u8 D_000F3E96;
extern u8 D_000F3E97;

/* void or int: eax is not set for a result at ret, so void */
void func_00076100(void)
{
    switch (D_000F3DC4) {
    case 0:
        func_00076070(0xFC, 0x40, 0x40, 10, 10, 10, 10, D_000F3E96, 10);
        func_000170A5(0xFD, 10, 10, 10);
        func_000170A5(0xFE, 10, 10, 10);
        break;
    case 1:
        func_00076070(0xFD, 0x40, 10, 10, 10, 10, 10, D_000F3E96, 10);
        func_000170A5(0xFC, 10, 10, 10);
        func_000170A5(0xFE, 10, 10, 10);
        break;
    case 2:
        func_00076070(0xFE, 0x40, 10, 0x40, 10, 10, 10, D_000F3E96, 10);
        func_000170A5(0xFC, 10, 10, 10);
        func_000170A5(0xFD, 10, 10, 10);
        break;
    }
    if (D_000F3E97) {
        D_000F3E96++;
    } else {
        D_000F3E96--;
    }
    if (D_000F3E96 > 9) {
        D_000F3E97 = 0;
    }
    if (D_000F3E96 < 2) {
        D_000F3E97 = 1;
    }
}
