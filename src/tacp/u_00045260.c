/*
 * src/tacp/u_00045260.c: translation unit u_00045260 of TACP.EXE, 0x00045260..0x00045D10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00045260`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_02AC {
    /* 0x000 */ s16 type;
    /* 0x002 */ u8 pad_002[0xA8];
    /* 0x0AA */ s16 x;
    /* 0x0AC */ s16 y;
    /* 0x0AE */ s16 z;
    /* 0x0B0 */ u8 pad_0B0[0xE];
    /* 0x0BE */ s16 timer;
    /* 0x0C0 */ s16 unk_0C0;
    /* 0x0C2 */ s16 unk_0C2;
    /* 0x0C4 */ u8 pad_0C4[0x14];
    /* 0x0D8 */ s16 tx;
    /* 0x0DA */ s16 ty;
    /* 0x0DC */ s16 tz;
    /* 0x0DE */ u8 pad_0DE[0xE];
    /* 0x0EC */ s16 active;
    /* 0x0EE */ s16 facing;
    /* 0x0F0 */ s16 mode;
    /* 0x0F2 */ s16 direction;
    /* 0x0F4 */ u8 pad_0F4[0x4];
    /* 0x0F8 */ s16 moving;
    /* 0x0FA */ u8 pad_0FA[0x122];
    /* 0x21C */ s16 state;
    /* 0x21E */ u8 pad_21E[0x8A];
    /* 0x2A8 */ s8 special;
    /* 0x2A9 */ u8 pad_2A9[0x3];
}; /* size: 0x2AC (only the fields up to 0x2A8 are known) */

int func_000AB5B0(char *p);
int func_0004F190(int, int, int, int);
int func_00045700(int, int, int, int);

/* The callers cannot be read from these bytes: EAX only holds the last callee's result. */
void func_00045260(struct unk_02AC *p)
{
    int dir;
    short frame;
    short v;

    v = func_000AB5B0((char *)p);
    dir = p->direction;
    if (dir < 0 && dir >= 8) {
        dir = p->facing;
    }
    if (p->state == 2) {
        dir = p->facing;
    }
    if (p->state == 2 || p->type == 5) {
        if (p->type == 5) {
            dir = dir / 2 + dir / 2;
            frame = dir + 37;
        } else if (p->active == 0 || p->moving == 0 ||
                   (p->x == p->tx && p->y == p->ty && p->z == p->tz)) {
            frame = dir + 37;
        } else {
            frame = dir + 29;
        }
    } else if (p->type == 3) {
        if (p->unk_0C0 == 1 && p->unk_0C2 == 1) {
            if (p->active == 0 || p->moving == 0 ||
                (p->x == p->tx && p->y == p->ty && p->z == p->tz)) {
                if (p->timer % 40 > 12) {
                    frame = 18;
                } else {
                    frame = 0;
                }
            } else if (p->mode == 8 && p->tz != p->z) {
                if (p->tz < p->z) {
                    frame = 19;
                } else {
                    frame = 18;
                }
            } else if (p->tz < p->z) {
                frame = dir + 20;
            } else if (p->tz > p->z || p->timer % 40 > 16) {
                frame = dir + 10;
            } else {
                frame = dir + 2;
            }
        } else if (p->active == 0 || p->moving == 0 ||
                   (p->x == p->tx && p->y == p->ty && p->z == p->tz)) {
            frame = dir + 37;
        } else {
            frame = dir + 29;
        }
    } else if (p->type == 10 || p->type == 11 || p->type == 12) {
        if (p->type == 12) {
            frame = 72;
        } else if (p->active == 0 || p->moving == 0 ||
                   (p->x == p->tx && p->y == p->ty && p->z == p->tz)) {
            frame = 45;
        } else if (p->tz == p->z) {
            frame = dir + 46;
        } else if (p->tz > p->z) {
            if (p->ty == p->y && p->tx == p->x) {
                frame = 54;
            } else {
                frame = dir + 55;
            }
        } else {
            if (p->ty == p->y && p->tx == p->x) {
                frame = 63;
            } else {
                frame = dir + 64;
            }
        }
    } else if (p->special != 0) {
        frame = func_0004F190(p->x, p->y, p->tx, p->ty) + 2;
    } else if (p->active == 0 || p->moving == 0 ||
               (p->x == p->tx && p->y == p->ty && p->z == p->tz)) {
        if (p->timer % 40 > 12) {
            frame = 18;
        } else {
            frame = 0;
        }
    } else if (p->mode == 8 && p->tz != p->z) {
        if (p->tz < p->z) {
            frame = 19;
        } else {
            frame = 18;
        }
    } else if (p->tz < p->z) {
        frame = dir + 20;
    } else if (p->tz > p->z || p->timer % 40 > 16) {
        frame = dir + 10;
    } else {
        frame = dir + 2;
    }
    func_00045700(frame, p->x, p->y, v);
}

void func_000456D0(short r_eax, short r_edx, short r_ebx)
{
    func_00045700(1, (short)r_eax, (short)r_edx, (short)r_ebx);
    return;
}

INCLUDE_ASM(func_00045700);
