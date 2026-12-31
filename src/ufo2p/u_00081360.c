/*
 * src/ufo2p/u_00081360.c: translation unit u_00081360 of UFO2P.EXE, 0x00081360..0x00081A00 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00081360`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00081360);
INCLUDE_ASM(func_00081430);

struct unk_02BE {
    /* 0x000 */ u8 pad_000[0xf8];
    /* 0x0F8 */ s16 counts[0x57];
    /* 0x1A6 */ u8 pad_1a6[0x118];
}; /* size: 0x2BE */

struct unk_0012 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 kind;
    /* 0x03 */ u8 index;
    /* 0x04 */ u8 pad_04[4];
    /* 0x08 */ u8 lines;
    /* 0x09 */ u8 pad_09[9];
}; /* size: 0x12 */

struct unk_000C {
    /* 0x00 */ s16 value;
    /* 0x02 */ u8 pad_02[0xa];
}; /* size: 0x0C */

extern struct unk_02BE D_000D942E[];
extern struct unk_02BE D_000F5DE8;
extern struct unk_0012 D_0013A006[];
extern struct unk_000C D_0013A62A[];
extern s16 D_000F5AC0;
extern s16 D_001A697A;
extern signed char D_001A697C;

int func_00081A00(int i, struct unk_02BE *p);

void func_00081870(void)
{
    struct unk_0012 *r;
    struct unk_02BE *p;
    short i;

    r = D_0013A006;
    D_001A697A = 5;
    if (D_001A697C != -1)
        p = &D_000D942E[D_001A697C];
    else
        p = &D_000F5DE8;
    if (D_001A697C != -1) {
        for (i = 0; i < 0x57; i++, r++) {
            if (r->kind == D_000F5AC0 || (r->kind == 2 && D_000F5AC0 == 1)) {
                short n;

                n = p->counts[i];
                if (r->kind == 2 && D_0013A62A[r->index].value > -1)
                    n = func_00081A00(i, p);
                if (n != 0) {
                    D_001A697A += r->lines * 16;
                    D_001A697A += 5;
                }
            }
        }
    } else {
        for (i = 0; i < 0x57; i++, r++) {
            if (r->kind == D_000F5AC0 || (r->kind == 2 && D_000F5AC0 == 1)) {
                short n;

                n = p->counts[i];
                if (r->kind == 2 && D_0013A62A[r->index].value > -1)
                    n = func_00081A00(i, p);
                if (n != 0) {
                    D_001A697A += r->lines * 16;
                    D_001A697A += 5;
                }
            }
        }
    }
}
