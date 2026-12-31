/*
 * src/ufo2p/u_00033bd0.c: translation unit u_00033bd0 of UFO2P.EXE, 0x00033BD0..0x00034FE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00033bd0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_00CE {
    /* 0x00 */ u8 pad_00[0x76];
    /* 0x76 */ s16 x;
    /* 0x78 */ s16 y;
    /* 0x7A */ s16 z;
    /* 0x7C */ u8 owner;
    /* 0x7D */ s8 state;
    /* 0x7E */ u8 pad_7E[4];
    /* 0x82 */ s16 path[11];
    /* 0x98 */ s16 path_idx;
    /* 0x9A */ s16 x2;
    /* 0x9C */ s16 y2;
    /* 0x9E */ s16 z2;
    /* 0xA0 */ u8 pad_A0[0x2E];
};
extern struct unk_00CE slot_table_records[];
extern u8 D_000D5060;
int func_0007AED0(struct unk_00CE *p);

/* void: EAX at ret holds only a callee's result or a loop temporary */
void func_00033BD0(short x, short y, short z)
{
    struct unk_00CE *p;
    short i;

    for (i = 0, p = slot_table_records; i < 0xB4; i++, p++) {
        if (p->state != -1 && p->state != 3
            && ((p->x >> 5) == x || ((p->x2 >> 5) == x && p->path[p->path_idx] != -1))
            && ((p->y >> 5) == y || ((p->y2 >> 5) == y && p->path[p->path_idx] != -1))
            && ((p->z >> 5) == z || ((p->z2 >> 5) == z && p->path[p->path_idx] != -1))
            && p->owner == D_000D5060) {
            func_0007AED0(p);
        }
    }
}

INCLUDE_ASM(func_00033CF0);
INCLUDE_ASM(func_00034220);
INCLUDE_ASM(func_00034350);
INCLUDE_ASM(func_000349C0);
INCLUDE_ASM(func_00034B90);
INCLUDE_ASM(func_00034CD0);
INCLUDE_ASM(func_00034F70);

 /* size: 0xCE */
