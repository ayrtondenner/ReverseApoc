/*
 * src/tacp/u_00044df0.c: translation unit u_00044df0 of TACP.EXE, 0x00044DF0..0x00045260 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00044df0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_02AA {
    /* 0x000 */ s16 kind;
    /* 0x002 */ u8 pad_002[0xA8];
    /* 0x0AA */ s16 x;
    /* 0x0AC */ s16 y;
    /* 0x0AE */ s16 z;
    /* 0x0B0 */ u8 pad_0B0[0xE];
    /* 0x0BE */ s16 time;
    /* 0x0C0 */ s16 a;
    /* 0x0C2 */ s16 b;
    /* 0x0C4 */ u8 pad_0C4[0x14];
    /* 0x0D8 */ s16 tx;
    /* 0x0DA */ s16 ty;
    /* 0x0DC */ s16 tz;
    /* 0x0DE */ u8 pad_0DE[0xE];
    /* 0x0EC */ s16 active;
    /* 0x0EE */ s16 fallback;
    /* 0x0F0 */ s16 mode;
    /* 0x0F2 */ s16 frame;
    /* 0x0F4 */ u8 pad_0F4[0x4];
    /* 0x0F8 */ s16 moving;
    /* 0x0FA */ u8 pad_0FA[0x122];
    /* 0x21C */ s16 state;
    /* 0x21E */ u8 pad_21E[0x8A];
    /* 0x2A8 */ u8 special;
    /* 0x2A9 */ u8 pad_2A9;
}; /* size: 0x2AA (at least) */

short func_0004F190(int, int, int, int);
void func_00045700(short, short, short, short);

/* The result type is not visible in the bytes: EAX holds func_00045700's result at ret. */
void func_00044DF0(struct unk_02AA *p)
{
    int frame;
    short result;

    frame = p->frame;
    if (frame < 0 && frame >= 8) frame = p->fallback;
    if ((p->state == 2 || p->kind == 3 || p->kind == 5) &&
        (p->a > 1 || p->b > 1)) frame = p->fallback;
    if (p->state == 2 || p->kind == 5) {
        if (p->kind == 5) {
            frame = frame / 2 + frame / 2;
            result = frame + 37;
        } else if (!p->active || !p->moving ||
                 (p->x == p->tx && p->y == p->ty && p->z == p->tz)) result = frame + 37;
        else result = frame + 29;
    } else if (p->kind == 3) {
        if (p->a == 1 && p->b == 1) {
            if (!p->active || !p->moving ||
                (p->x == p->tx && p->y == p->ty && p->z == p->tz)) {
                if (p->time % 40 > 12) result = 18;
                else result = 0;
            } else if (p->mode == 8 && p->tz != p->z) {
                if (p->tz < p->z) result = 19;
                else result = 18;
            } else if (p->tz < p->z) result = frame + 20;
            else if (p->tz > p->z || p->time % 40 > 16) result = frame + 10;
            else result = frame + 2;
        } else if (!p->active || !p->moving ||
                   (p->x == p->tx && p->y == p->ty && p->z == p->tz)) result = frame + 37;
        else result = frame + 29;
    } else if (p->kind == 10 || p->kind == 11 || p->kind == 12) {
        if (p->kind == 12) result = 72;
        else if (!p->active || !p->moving ||
                 (p->x == p->tx && p->y == p->ty && p->z == p->tz)) result = 45;
        else if (p->tz == p->z) result = frame + 46;
        else if (p->tz > p->z) {
            if (p->ty == p->y && p->tx == p->x) result = 54;
            else result = frame + 55;
        } else {
            if (p->ty == p->y && p->tx == p->x) result = 63;
            else result = frame + 64;
        }
    } else if (p->special) result = func_0004F190(p->x, p->y, p->tx, p->ty) + 2;
    else if (!p->active || !p->moving ||
             (p->x == p->tx && p->y == p->ty && p->z == p->tz)) {
        if (p->time % 40 > 12) result = 18;
        else result = 0;
    } else if (p->mode == 8 && p->tz != p->z) {
        if (p->tz < p->z) result = 19;
        else result = 18;
    } else if (p->tz < p->z) result = frame + 20;
    else if (p->tz > p->z || p->time % 40 > 16) result = frame + 10;
    else result = frame + 2;
    func_00045700(result, p->x, p->y, p->z);
}
