/*
 * src/tacp/u_00075ef0.c: translation unit u_00075ef0 of TACP.EXE, 0x00075EF0..0x000765A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00075ef0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00075EF0);

struct unk_0036 {
    /* 0x00 */ u8 pad_00[0x32];
    /* 0x32 */ s16 field_32;
    /* 0x34 */ s16 field_34;
};
struct unk_0030 {
    /* 0x00 */ s8 slot;
    /* 0x01 */ u8 pad_01[0x2F];
};
struct unk_0012 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x11];
};
extern struct unk_0030 D_000EA2C0[];
extern struct unk_0012 D_002B2854[];
extern struct unk_0012 D_002B2855[];
int func_00023BB0(int index, struct unk_0036 *p);

int func_00075FA0(struct unk_0036 *p)
{
    s16 flag;

    flag = 0;
    if (D_000EA2C0[p->field_34].slot != -1
        && D_002B2854[D_000EA2C0[p->field_34].slot].value == 2
        && func_00023BB0(D_000EA2C0[p->field_34].slot, p)) {
        switch (D_002B2855[D_000EA2C0[p->field_34].slot].value) {
        case 0x1a:
            flag = 1;
            break;
        }
    }
    if (D_000EA2C0[p->field_32].slot != -1
        && D_002B2854[D_000EA2C0[p->field_32].slot].value == 2
        && func_00023BB0(D_000EA2C0[p->field_32].slot, p)) {
        switch (D_002B2855[D_000EA2C0[p->field_32].slot].value) {
        case 0x1a:
            flag = 1;
            break;
        }
    }
    return flag;
}

INCLUDE_ASM(func_000760A0);
INCLUDE_ASM(func_00076480);

 /* size: 0x36 at least */

 /* size: 0x30 */

 /* size: 0x12 */
