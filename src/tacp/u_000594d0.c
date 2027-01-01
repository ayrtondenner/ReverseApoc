/*
 * src/tacp/u_000594d0.c: translation unit u_000594d0 of TACP.EXE, 0x000594D0..0x00059970 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000594d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern short D_000E6CC0;
extern short D_000E6D44;
extern short D_000E9E40;
extern short D_001B24AC[];
struct unk_049C {
    /* 0x000 */ s16 w000;
    /* 0x002 */ u8 pad_002[0x49A];
};
extern struct unk_049C D_00109F02[];
extern struct unk_049C D_0010A180[];
extern struct unk_049C D_0010A184[];

/* void: no caller is known, so the bytes do not tell the return type */
void func_000594D0(void)
{
    int i;

    if (D_000E9E40 != -1) {
        i = D_001B24AC[D_000E6D44];
        if (D_00109F02[i].w000 == D_000E9E40) {
            D_0010A180[i].w000 = -1;
        } else {
            D_0010A184[i].w000 = -1;
        }
        D_000E9E40 = -1;
        D_000E6CC0 = 1;
    }
}

INCLUDE_ASM(func_00059540);


 /* size: 0x49C */
