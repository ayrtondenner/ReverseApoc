/*
 * src/ufo2p/u_000362b0.c: translation unit u_000362b0 of UFO2P.EXE, 0x000362B0..0x000381F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000362b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000362B0);
INCLUDE_ASM(func_000365C0);
INCLUDE_ASM(func_00036670);
INCLUDE_ASM(func_000368A0);
INCLUDE_ASM(func_00036B40);
INCLUDE_ASM(func_00037B90);
INCLUDE_ASM(func_00037D40);
INCLUDE_ASM(func_00037ED0);

struct unk_0130 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u16 type;
    /* 0x04 */ s16 index;
    /* 0x06 */ u8 pad_06[0x2A];
    /* 0x30 */ u16 x;
    /* 0x32 */ u16 y;
    /* 0x34 */ u8 pad_34[0x30];
    /* 0x64 */ u16 angle;
    /* 0x66 */ u16 state;
    /* 0x68 */ s16 fallback;
    /* 0x6A */ u8 pad_6a[4];
    /* 0x6E */ u16 field_6e;
    /* 0x70 */ u8 pad_70[0x7C];
    /* 0xEC */ u16 old_x;
    /* 0xEE */ u16 old_y;
    /* 0xF0 */ u8 pad_f0[2];
    /* 0xF2 */ u16 base;
    /* 0xF4 */ u16 extra;
    /* 0xF6 */ u8 pad_f6[2];
    /* 0xF8 */ s16 frame;
    /* 0xFA */ u8 pad_fa[0x32];
    /* 0x12C */ u16 mode;
    /* 0x12E */ s16 value;
}; /* size: 0x130 */

/* three fields (0x00, 0x2C, 0x3D) of one 126-byte record array */
extern u16 D_001285EC[][63];
extern s16 D_00128618[][63];
extern u8 D_00128629[][126];
extern int D_000D6B80[];

int func_00038070(struct unk_0130 *p)
{
    int result;
    int v;
    int i;
    u16 m;

    result = 0;
    switch (p->type) {
    case 0:
        result = p->fallback;
        v = p->base;
        break;
    case 1:
        i = p->index;
        if (D_001285EC[i][0] == 0) {
            m = p->mode;
            result = p->base;
            if (m == 1) {
                if (p->value < D_00128618[i][0]) {
                    return result + D_00128629[i][0];
                }
                return result + p->extra;
            }
            goto done;
        }
        result = -1;
        if (p->frame > result && p->frame < 0x40 && p->angle < 0x168) {
            result = p->angle / 40;
            if (D_000D6B80[p->frame * 10 + result] == -1) {
                result = -1;
            }
            if (p->state == 8 && p->field_6e == 0) {
                result = -1;
            }
            if (p->old_x == p->x && p->old_y == p->y) {
                result = -1;
            }
            if (p->index == 15) {
                result = -1;
            }
        }
        if (result == -1) {
            return p->base + p->fallback;
        }
        result += p->frame * 10;
        v = D_000D6B80[result];
        result = p->base;
        break;
    case 2:
    default:
        goto done;
    }
    result += v;
done:
    return result;
}
