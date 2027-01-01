/*
 * src/tacp/u_000ac450.c: translation unit u_000ac450 of TACP.EXE, 0x000AC450..0x000AD040 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000ac450`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_047C {
    /* 0x000 */ u8 pad_000[0x64];
    /* 0x064 */ s16 unk_064;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 unk_080;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 unk_0AA;
    /* 0x0AC */ s16 unk_0AC;
    /* 0x0AE */ s16 unk_0AE;
    /* 0x0B0 */ s32 x;
    /* 0x0B4 */ s32 y;
    /* 0x0B8 */ s16 z;
    /* 0x0BA */ u8 pad_0BA[0x22];
    /* 0x0DC */ s16 unk_0DC;
    /* 0x0DE */ u8 pad_0DE[0x10];
    /* 0x0EE */ s16 unk_0EE;
    /* 0x0F0 */ u8 pad_0F0[4];
    /* 0x0F4 */ s16 unk_0F4;
    /* 0x0F6 */ s16 pad_0F6;
    /* 0x0F8 */ s16 unk_0F8;
    /* 0x0FA */ u8 pad_0FA[0xC];
    /* 0x106 */ u8 unk_106;
    /* 0x107 */ u8 unk_107;
    /* 0x108 */ u8 pad_108[0x1B5];
    /* 0x2BD */ u8 unk_2BD;
    /* 0x2BE */ u8 pad_2BE[0x1BC];
    /* 0x47A */ u8 unk_47A;
    /* 0x47B */ u8 pad_47B;
};
extern s32 D_000E6BF8;
extern s32 D_000E6BFC;
extern s32 D_002A809C[];
extern s32 D_002A80BC[];
extern s32 D_002A80DC[];
extern s32 D_002A80FC[];
extern s32 D_002A811C[];
extern char *D_00335754;
extern s32 *D_00335770;
extern s32 *D_00335774;
extern char *D_00335798;
s16 func_0004C530(s16 a, s16 b, s16 c, s16 d);
void func_00026D06(char *sprite, s16 x, s16 y);
void func_000281D7(char *sprite, u16 x, u16 y);

void func_000AC450(struct unk_047C *self)
{
    char *sprite;
    char *shadow;
    s32 index;
    s32 x;
    s32 y;
    int flag;
    int cond;

    flag = 0;
    if (self->unk_0DC != self->unk_0AE) {
        if (func_0004C530(self->unk_0AA, self->unk_0AC, self->unk_0AE, self->unk_0DC))
            flag = 1;
    }
    if (self->unk_064 > self->unk_080) {
        cond = (self->unk_0F8 == 0 || self->unk_0F4 != 0 || (self->unk_106 != 0 && self->unk_107 == 0));
        if (!cond && !flag) {
            index = D_002A809C[self->unk_0EE] + self->unk_47A;
            sprite = D_00335798 + D_00335774[index];
            shadow = D_00335754 + D_00335770[index];
        } else {
            index = D_002A80DC[self->unk_0EE];
            sprite = D_00335798 + D_00335774[index];
            index = D_002A80BC[self->unk_0EE];
            shadow = D_00335754 + D_00335770[index];
        }
    } else {
        index = D_002A80FC[self->unk_0EE];
        sprite = D_00335798 + D_00335774[index];
        index = D_002A811C[self->unk_0EE];
        shadow = D_00335754 + D_00335770[index];
    }
    x =self->x - D_000E6BF8;
    y = self->y - self->z - D_000E6BFC;
    if (!self->unk_2BD)
        func_00026D06(shadow, x, y);
    func_000281D7(sprite, x, y);
}

INCLUDE_ASM(func_000AC5E0);
INCLUDE_ASM(func_000AC6C0);
INCLUDE_ASM(func_000AC950);
INCLUDE_ASM(func_000AC9D0);
INCLUDE_ASM(func_000ACC00);
INCLUDE_ASM(func_000ACDD0);
INCLUDE_ASM(func_000ACE60);
INCLUDE_ASM(func_000AD020);

 /* size: at least 0x47C, the end is not known */
