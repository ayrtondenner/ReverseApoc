/*
 * src/ufo2p/u_0002f220.c: translation unit u_0002f220 of UFO2P.EXE, 0x0002F220..0x0002F460 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002f220`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0002F250);

struct unk_002E {
    /* 0x00 */ u8 pad_00[0x0C];
    /* 0x0C */ s32 field_0C;
    /* 0x10 */ u8 pad_10[0x1E];
}; /* size: 0x2E */

extern struct unk_002E D_00170CD0[];
extern struct unk_002E D_00170E9C[];
extern int D_00170EA8;

void func_0002F220(int a)
{
    struct unk_002E *p;
    int zero;

    zero ^= zero;
    p = D_00170CD0;
    D_00170EA8 = zero;
    if (p < D_00170E9C) {
        do {
            p++;
            p[-1].field_0C = 0;
        } while (p < D_00170E9C);
    }
}

int func_0002F3C0(char *p)
{
    int result;
    float f;

    if ((int)p != D_00170EA8)
        *(float *)(p + 0x2a) = (float)**(int **)(p + 0x0c);
    f = *(short *)(p + 0x1e) * *(float *)(p + 0x2a);
    f = f / (*(int *)(p + 0x14) - *(int *)(p + 0x10));
    if (*(signed char *)(p + 0x1d) == 1) {
        result = (int)(*(int *)(*(char **)(p + 4) + 0x14) - *(short *)(p + 0x22) + f);
    } else {
        result = (int)(*(int *)(*(char **)p + 0x0c) - f);
        result += ((*(int *)(*(char **)p + 0x14) - *(int *)(*(char **)p + 0x0c)) - (*(short *)(p + 0x26) - *(short *)(p + 0x22))) / 2;
    }
    return result;
}
