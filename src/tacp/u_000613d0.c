/*
 * src/tacp/u_000613d0.c: translation unit u_000613d0 of TACP.EXE, 0x000613D0..0x00061520 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000613d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000613D0);
struct unk_0022;

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 type;
    /* 0x03 */ u8 pad_03[7];
    /* 0x0A */ s16 s_0a;
    /* 0x0C */ s8 c_0c;
    /* 0x0D */ u8 pad_0d[0x23];
}; /* size: 0x30 */

extern struct unk_0030 D_000EA2BE[];
struct unk_0012 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 b_02;
    /* 0x03 */ u8 pad_03[0x0F];
}; /* size: 0x12 */

extern struct unk_0012 D_002B2852[];
extern int func_00023BB0(int index, struct unk_0022 *p);

int func_000614C0(s16 idx, struct unk_0022 *p)
{
    s32 t;
    int result;
    struct unk_0030 *e;
    struct unk_0012 *q;

    result = 0;
    if (idx != -1) {
        e = D_000EA2BE + idx;
        t = e->type;
        q = D_002B2852 + t;
        if (q->b_02 == 1) {
            if (func_00023BB0(t, p)) {
                if (e->c_0c >= 0 && e->s_0a != 0) {
                    result = 1;
                }
            }
        }
    }
    return result;
}
