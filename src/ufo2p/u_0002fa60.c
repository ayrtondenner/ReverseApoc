/*
 * src/ufo2p/u_0002fa60.c: translation unit u_0002fa60 of UFO2P.EXE, 0x0002FA60..0x0002FAF0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002fa60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_002E {
    /* 0x00 */ u8 pad_00[0x0C];
    /* 0x0C */ int *value;
    /* 0x10 */ int lower;
    /* 0x14 */ int upper;
    /* 0x18 */ u8 pad_18[0x05];
    /* 0x1D */ u8 direction;
    /* 0x1E */ u8 pad_1E[0x10];
}; /* size: 0x2E */

extern struct unk_002E D_00170CD0[];
extern int D_000E69EC;

void func_0002F5E0(struct unk_002E *p);
void func_0002F510(struct unk_002E *p);
void func_000B5B70(int a, int b, int c, int d, int e);

void func_0002FA60(struct unk_002E *p)
{
    int index;
    int changed;
    u8 direction;

    changed = 0;
    index = p - D_00170CD0;
    direction = p->direction;
    index++;
    if (direction == 0) {
        if (p->upper > *p->value) {
            D_000E69EC = index;
            func_0002F5E0(p);
            changed = 1;
            *p->value += changed;
            func_0002F510(p);
        }
    } else {
        if (p->lower < *p->value) {
            D_000E69EC = index;
            func_0002F5E0(p);
            changed = 1;
            *p->value -= changed;
            func_0002F510(p);
        }
    }
    if (!changed)
        func_000B5B70(185, -11, -1, -1, 0);
}
