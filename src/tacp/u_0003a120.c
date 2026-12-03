/*
 * src/tacp/u_0003a120.c: translation unit u_0003a120 of TACP.EXE, 0x0003A120..0x0003A780 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003a120`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0003A2B0);
INCLUDE_ASM(func_0003A430);
INCLUDE_ASM(func_0003A680);
struct hover_info {
    /* 0x00 */ s16 x;          /* pointer x, copied from 0x000D4CE0 */
    /* 0x02 */ s16 y;          /* pointer y, copied from 0x000D4CE2 */
    /* 0x04 */ s32 rest_time;  /* the clock (0x00011430) when the pointer stopped */
    /* 0x08 */ void *target;   /* what lies under the pointer, 0 for nothing */
};
extern short D_000E6CC0;
extern struct hover_info D_002CCA9C;

extern unsigned char D_001B25C0;
extern unsigned char D_001B25C1;
extern volatile short D_001B25C2;
extern volatile short D_001B25C4;
extern volatile short D_001B25C6;
extern volatile short D_001B25C8;
extern unsigned char D_001B25CA;
extern unsigned char D_001B25CB;

int func_000A5BA0(int key);
int func_000A5BC0(int flag);
int func_00011500(void);

struct unk_0032 {
    /* 0x00 */ u8 pad_00[0x0C];
    /* 0x0C */ s32 left;
    /* 0x10 */ s32 top;
    /* 0x14 */ s32 right;
    /* 0x18 */ s32 bottom;
    /* 0x1C */ u8 pad_1C[0x04];
    /* 0x20 */ s32 state;
    /* 0x24 */ s8 key_flag;
    /* 0x25 */ u8 pad_25;
    /* 0x26 */ s16 last_x;
    /* 0x28 */ s16 last_y;
    /* 0x2A */ u8 tick_2A[0x08];  /* tick at 0x2A, has_last at 0x2E: read by cast */
}; /* size: 0x32 */

int func_0003A120(struct unk_0032 *p, int x, int y, int pressed)
{
    int result;
    int tick;

    result = 1;
    if (p->state != 3) {
        if (func_000A5BA0(0x1d) == 0 && func_000A5BA0(0x38) == 0 &&
            func_000A5BC0(p->key_flag) != 0) {
            tick = func_00011500();
            p->state = 3;
            *(s32 *)((u8 *)p + 0x2A) = tick;
        }
        if (D_001B25C0 != 0 && D_001B25CA != 0 && D_001B25C4 >= p->left &&
            D_001B25C4 < p->right && D_001B25C2 >= p->top && D_001B25C2 < p->bottom) {
            tick = func_00011500();
            p->state = 2;
            result = 1;
            *(s32 *)((u8 *)p + 0x2A) = tick;
        }
        if (D_001B25C1 != 0 && D_001B25CB != 0 && D_001B25C8 >= p->left &&
            D_001B25C8 < p->right && D_001B25C6 >= p->top && D_001B25C6 < p->bottom) {
            tick = func_00011500();
            p->state = 2;
            result = 1;
            *(s32 *)((u8 *)p + 0x2A) = tick;
        }
    }
    if (func_000A5BA0(0x1d) == 0 && func_000A5BA0(0x38) == 0 &&
        func_000A5BA0(p->key_flag) != 0) {
        tick = func_00011500();
        result = 3;
        *(s32 *)((u8 *)p + 0x2A) = tick;
    }
    if (x >= p->left && x < p->right && y >= p->top && y < p->bottom) {
        if (pressed != 0) {
            tick = func_00011500();
            result = 2;
            goto store_tick;
        } else if (*(s32 *)((u8 *)p + 0x2E) == 0 || (p->last_x == x && p->last_y == y)) {
            return result;
        } else {
            p->last_x = x;
            p->last_y = y;
        }
    }
    tick = func_00011500();
store_tick:
    *(s32 *)((u8 *)p + 0x2A) = tick;
    return result;
}

void func_0003A760(struct hover_info *info)
{
    D_000E6CC0 = 1;
    D_002CCA9C = *info;
}
