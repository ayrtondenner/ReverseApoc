/*
 * src/ufo2p/u_00048d30.c: translation unit u_00048d30 of UFO2P.EXE, 0x00048D30..0x00049A80 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00048d30`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00048D30);
INCLUDE_ASM(func_00049070);

struct unk_0276 {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ s16 unk_002;
    /* 0x004 */ u8 pad_004[0x106];
    /* 0x10A */ s16 unk_10A;
    /* 0x10C */ u8 pad_10C[0x20];
    /* 0x12C */ s16 unk_12C;
    /* 0x12E */ u8 pad_12E[0x46];
    /* 0x174 */ u8 unk_174;
    /* 0x175 */ u8 pad_175[0x101];
};
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern s16 D_000D4E28;
extern u8 D_000D5051;
extern u8 D_000D5060;
extern struct unk_0276 D_00160FD8[];
extern struct unk_0276 *D_00182AD4[];
extern s16 D_00183A40;
extern s16 D_00183A56;
void func_000494E0(struct unk_0276 *rec);

/* Returns nothing as far as the bytes tell: EAX is unused at ret. */
void func_00049400(void)
{
    struct unk_0276 *rec;
    struct unk_0276 *sel;
    s16 i;

    rec = D_00160FD8;
    D_000D4CD6 = 0;
    D_000D4CD8 = 0;
    D_000D4CDA = 0x280;
    D_000D4CDC = 0x160;
    if (D_000D5051 != 0 || D_000D4E28 == 0xb) {
        sel = D_00182AD4[D_00183A40];
        if (D_00183A56 != 0 && sel->unk_174 == D_000D5060) {
            func_000494E0(sel);
        }
    } else {
        for (i = 0; i < 0x50; i++, rec++) {
            if (rec->unk_002 != -1 && rec->unk_174 == D_000D5060
                && rec->unk_12C == 0 && rec->unk_10A == -1) {
                func_000494E0(rec);
            }
        }
    }
}

INCLUDE_ASM(func_000494E0);
INCLUDE_ASM(func_000496F0);
INCLUDE_ASM(func_000498C0);
INCLUDE_ASM(func_00049A10);

 /* size: 0x276 */
