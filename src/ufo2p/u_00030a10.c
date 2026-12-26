/*
 * src/ufo2p/u_00030a10.c: translation unit u_00030a10 of UFO2P.EXE, 0x00030A10..0x000324B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00030a10`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00030A10);
INCLUDE_ASM(func_00030B70);

struct unk_0034 {
    /* 0x00 */ u8 field_00;
    /* 0x01 */ u8 field_01;
    /* 0x02 */ u8 field_02[4];
    /* 0x06 */ u8 field_06[4];
    /* 0x0A */ u8 pad_0A[0x2A];
};
struct unk_00FC {
    /* 0x00 */ u8 pad_00[0x30];
    /* 0x30 */ s16 x;
    /* 0x32 */ s16 y;
    /* 0x34 */ s16 z;
    /* 0x36 */ u8 pad_36[0x30];
    /* 0x66 */ s16 direction;
    /* 0x68 */ u8 pad_68[0x0B];
    /* 0x73 */ u8 field_73[0x5B];
    /* 0xCE */ u8 field_CE;
    /* 0xCF */ u8 pad_CF[0x1D];
    /* 0xEC */ s16 next_x;
    /* 0xEE */ s16 next_y;
    /* 0xF0 */ s16 next_z;
    /* 0xF2 */ u8 pad_F2[6];
    /* 0xF8 */ s16 field_F8;
    /* 0xFA */ s16 field_FA;
};
extern s16 D_000D4D28[];
extern s16 D_000D4D30[];
extern struct unk_0034 D_00153068[];
u16 *func_0005C910(s32 x, s32 y, s32 z);

void func_00030BD0(struct unk_00FC *p)
{
    struct unk_0034 *from;
    struct unk_0034 *tile;
    u16 index;
    s16 dir;
    s16 result;
    s16 i;

    result = 0;
    dir = p->direction;
    p->next_x = p->x + D_000D4D28[dir];
    p->next_y = p->y + D_000D4D30[dir];
    p->next_z = p->z;
    index = *func_0005C910(p->x, p->y, p->z);
    from = D_00153068;
    from += index;
    if (from->field_06[p->direction] == 1) {
        result = 1;
        p->next_z += result;
    }
    index = *func_0005C910(p->next_x, p->next_y, p->next_z);
    tile = D_00153068;
    tile += index;
    if (tile->field_06[p->direction] == 1)
        result = 1;
    if (tile->field_00 == 0 && result == 0) {
        if (p->next_z > 0)
            p->next_z--;
        index = *func_0005C910(p->next_x, p->next_y, p->next_z);
        tile = D_00153068;
        tile += index;
    }
    result = p->direction;
    result += 2;
    if (result > 3)
        result -= 4;
    p->field_F8 = -1;
    p->field_FA = -1;
    if (tile->field_01 != 0 && tile->field_00 == 1) {
        i = p->field_73[p->field_CE];
        if (i != 0xFF) {
            result += i * 4;
            p->field_FA = i;
            p->field_F8 = result;
        }
    } else {
        i = 0;
        do {
            if (tile->field_02[i] != 0 && i != result)
                break;
            i++;
        } while (i < 4);
        p->field_FA = i;
        result += i * 4;
        p->field_F8 = result;
    }
}

INCLUDE_ASM(func_00030D60);
INCLUDE_ASM(func_000311F0);
INCLUDE_ASM(func_00031E90);
INCLUDE_ASM(func_00031FD0);
INCLUDE_ASM(func_00032000);
INCLUDE_ASM(func_00032190);

 /* size: 0x34 */

 /* size: 0xFC */
