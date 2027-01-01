/*
 * src/tacp/u_00038cf0.c: translation unit u_00038cf0 of TACP.EXE, 0x00038CF0..0x00039C40 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00038cf0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00038CF0);
INCLUDE_ASM(func_00038D20);
INCLUDE_ASM(func_00038F60);
INCLUDE_ASM(func_000393E0);
INCLUDE_ASM(func_000394F0);
INCLUDE_ASM(func_000396D0);

struct unk_1260 {
    /* 0x0000 */ s16 count;
    /* 0x0002 */ s16 unk_0002;
    /* 0x0004 */ u16 x[50];
    /* 0x0068 */ u16 width[50];
    /* 0x00CC */ u16 y[50];
    /* 0x0130 */ u16 height[50];
    /* 0x0194 */ u16 value[50];
    /* 0x01F8 */ char text[50][81];
    /* 0x11CA */ u16 other[50];
    /* 0x122E */ u8 state[50];
};
extern u16 D_000E4D74;
extern u16 D_000E4D76;
extern u16 D_000E4D78;
extern u16 D_000E4D7A;
char *strcpy(char *dst, const char *src);
#pragma intrinsic(strcpy)
void func_00033CD0(u16 x, u16 y, u16 width, u16 height, u16 value, u16 state, char *text);

/* Adds an entry to the list and draws it, keeping the current rectangle. */
void func_00039770(u16 x, u16 y, u16 width, u16 height, u16 value, char *text,
                   struct unk_1260 *list, u16 other)
{
    u16 old_width;
    u16 old_height;
    u16 old_x;
    u16 old_y;
    s16 i;

    old_x = D_000E4D74;
    old_width = D_000E4D78;
    old_y = D_000E4D76;
    old_height = D_000E4D7A;
    i = list->count;
    if (i < 50) {
        list->x[i] = x;
        list->y[i] = y;
        list->width[i] = width;
        list->height[i] = height;
        list->value[i] = value;
        list->other[i] = other;
        if (list->state[i] != 0 && list->state[i] != 1) {
            list->state[i] = 0;
        }
        strcpy(list->text[i], text);
        D_000E4D74 = x;
        D_000E4D78 = x + width;
        D_000E4D7A = y + height;
        D_000E4D76 = y;
        if (list->state[i] == 0) {
            func_00033CD0(x, y, width, height, value, 0, text);
        } else {
            func_00033CD0(x, y, width, height, value, 1, text);
        }
        list->count++;
    }
    D_000E4D74 = old_x;
    D_000E4D78 = old_width;
    D_000E4D76 = old_y;
    D_000E4D7A = old_height;
}

INCLUDE_ASM(func_000398F0);

 /* size: 0x1260 */


/* The original inlines the library copy. */
