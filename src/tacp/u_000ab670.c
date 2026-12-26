/*
 * src/tacp/u_000ab670.c: translation unit u_000ab670 of TACP.EXE, 0x000AB670..0x000AB720 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000ab670`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_00F0 {
    /* 0x00 */ u8 pad_00[0xB0];
    /* 0xB0 */ s32 x;
    /* 0xB4 */ s32 y;
    /* 0xB8 */ s16 z;
    /* 0xBA */ u8 pad_BA[0x34];
    /* 0xEE */ s16 dir;
};
extern s32 D_000E6BF8;
extern s32 D_000E6BFC;
extern char *D_003357C8;
extern s32 *D_003357D0;
void func_000281D7(char *sprite, u16 x, u16 y);

void func_000AB670(struct unk_00F0 *self)
{
    char *sprite;
    s32 x;
    s32 y;

    sprite = D_003357D0[(self->dir + 4) % 8] + D_003357C8;
    x = self->x - D_000E6BF8;
    y = self->y - self->z - D_000E6BFC;
    func_000281D7(sprite, x, y);
}

INCLUDE_ASM(func_000AB6E0);

 /* size: 0xF0 */
