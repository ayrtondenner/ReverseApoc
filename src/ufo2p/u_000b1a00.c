/*
 * src/ufo2p/u_000b1a00.c: translation unit u_000b1a00 of UFO2P.EXE, 0x000B1A00..0x000B2280 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b1a00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B1A00);

struct unk_0014 {
    /* 0x00 */ s32 v;
    /* 0x04 */ s32 pad_04[4];
};
extern int D_002440C8;
extern int D_002440CC;
extern int D_002440D0;
extern struct unk_0014 D_002440D8[];
extern struct unk_0014 D_002440DC[];
extern struct unk_0014 D_002440E0[];
unsigned short func_0005CD00(int a);
int func_000B2280(int a, int b, int x, int y, int z);
void func_000B1C60(int a, int b, int x, int y, int z);
void func_000B2170(int a, int b, int x, int y, int z);

int func_000B1AE0(int a, int b, int c)
{
    int result;
    int x;
    int y;
    int z;

    result = 0;
    x = func_0005CD00((short)(D_002440C8 - D_002440D8[a].v));
    y = func_0005CD00((short)(D_002440CC - D_002440DC[a].v));
    z = func_0005CD00((short)(D_002440D0 - D_002440E0[a].v));
    if (func_000B2280(a, c, x, y, z)) {
        func_000B1C60(a, b, x, y, z);
        func_000B2170(a, c, x, y, z);
        result = 1;
    } else {
        for (x = 0; x <= D_002440C8 - D_002440D8[a].v; x++) {
            for (y = 0; y <= D_002440CC - D_002440DC[a].v; y++) {
                for (z = 0; z <= D_002440D0 - D_002440E0[a].v; z++) {
                    if (func_000B2280(a, c, x, y, z)) {
                        func_000B1C60(a, b, x, y, z);
                        func_000B2170(a, c, x, y, z);
                        result = 1;
                        goto done;
                    }
                }
            }
        }
    }
done:
    return result;
}

INCLUDE_ASM(func_000B1C60);
INCLUDE_ASM(func_000B2170);

 /* size: 0x14 */
