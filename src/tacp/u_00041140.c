/*
 * src/tacp/u_00041140.c: translation unit u_00041140 of TACP.EXE, 0x00041140..0x00041270 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00041140`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00041140);

struct unk_049C {
    /* 0x00 */ s16 id;
    /* 0x02 */ u8 pad_02[0x22];
    /* 0x24 */ s16 f_24;
    /* 0x26 */ s16 f_26;
    /* 0x28 */ u8 pad_28[0x3C];
    /* 0x64 */ s16 f_64;
    /* 0x66 */ u8 pad_66[0x436];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern struct unk_049C D_0011AEC4[];
extern int D_0027EFD8;
extern int D_001EBDDC;
extern s16 D_00284CEE;
extern s16 D_000E6CC0;
extern s16 D_000E6D42;
extern s16 D_000E6D44;
extern s16 D_000E6D62;
extern s16 D_001B24AC[];

void func_00010DB0(int a);
s16 func_0003CF60(int v);
void func_000412D0(struct unk_049C *rec);
void func_000404E0(int v);

/* Nothing in the function sets a result, so it is written void; the callers decide. */
void func_000411B0(int arg)
{
    struct unk_049C *rec;

    if (D_0027EFD8 != 0) {
        func_00010DB0(arg);
        D_00284CEE = 1;
        D_000E6CC0 = 1;
        D_0027EFD8 = 0;
        return;
    }
    if (func_0003CF60((s16)arg) != 0) {
        if (D_001EBDDC != 0) {
            D_001EBDDC = -1;
        }
    } else {
        for (rec = D_0011AEC4; rec >= tacrec_table; rec--) {
            if (rec->id != -1 && rec->f_64 != 0 &&
                rec->f_24 == D_000E6D62 && rec->f_26 == arg) {
                func_000412D0(rec);
            }
        }
        if (D_000E6D42 == 0) {
            return;
        }
    }
    func_000404E0(D_001B24AC[D_000E6D44]);
}
