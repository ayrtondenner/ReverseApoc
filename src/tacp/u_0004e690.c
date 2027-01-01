/*
 * src/tacp/u_0004e690.c: translation unit u_0004e690 of TACP.EXE, 0x0004E690..0x0004F6B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004e690`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0004E690);
INCLUDE_ASM(func_0004E6F0);
INCLUDE_ASM(func_0004E750);

struct unk_0016 {
    /* 0x00 */ s16 kind;
    /* 0x02 */ s16 x;
    /* 0x04 */ s16 y;
    /* 0x06 */ s16 z;
    /* 0x08 */ s16 frame;
    /* 0x0A */ s16 delay;
    /* 0x0C */ s16 unk_0C;
    /* 0x0E */ s16 count;
    /* 0x10 */ s16 reverse;
    /* 0x12 */ u8 unk_12;
    /* 0x13 */ u8 side;
    /* 0x14 */ u8 active;
    /* 0x15 */ u8 pad_15;
};
struct unk_0056 {
    /* 0x00 */ u8 unk_00[0x4C];
    /* 0x4C */ s16 value;
    /* 0x4E */ u8 unk_4E[8];
};
extern struct unk_0016 D_00279860[];
extern s16 D_00279ED2[];
extern struct unk_0056 D_000F9CD0[];
extern struct unk_0056 D_000FF2D0[];
extern int D_000E6C24;
extern short D_000E6C36;
u8 *func_0001EB80(short x, short y, short z);
int func_0004EC30(struct unk_0016 *p);
int func_000AF990(int, int, int, int, int);
int func_00086B50(u8 *q, int a);
void func_00021440(int x, int y, int z, int a);

/* The result is void: EAX holds no value of this function's own at ret. */
void func_0004E940(void)
{
    struct unk_0016 *p;
    struct unk_0056 *t;
    u8 *q;
    u8 *r;
    s16 i;

    p = D_00279860;
    for (i = 0; i < 75; i++, p++) {
        if (p->kind != 0) {
            if (p->delay != 0) {
                switch (D_000E6C24) {
                case 1:
                    if (D_000E6C36 % 2 == 0) {
                        p->delay--;
                    }
                    break;
                case 2:
                    p->delay--;
                    break;
                case 4:
                    if (p->delay <= 2) {
                        p->delay = 0;
                    } else {
                        p->delay -= 2;
                    }
                    break;
                }
                if (p->delay == 0 && p->kind == 1 && p->active != 0) {
                    q = func_0001EB80(p->x, p->y, p->z);
                    if (p->side == 1) {
                        t = &D_000F9CD0[D_00279ED2[i]];
                        if (q[1] != t->value) {
                            p->kind = 0;
                        }
                    } else {
                        t = &D_000FF2D0[D_00279ED2[i]];
                        if (q[2] != t->value) {
                            p->kind = 0;
                        }
                    }
                    if (func_0004EC30(p) == 0) {
                        p->delay = 60;
                    } else {
                        func_000AF990(156, p->x, p->y, p->z, 1);
                    }
                }
            } else if (p->reverse != 0) {
                switch (D_000E6C24) {
                case 1:
                    if (D_000E6C36 % 2 == 0) {
                        p->frame--;
                    }
                    break;
                case 2:
                    p->frame--;
                    break;
                case 4:
                    p->frame -= 2;
                    break;
                }
                if (p->frame < 0) {
                    if (p->kind != 2) {
                        if (p->kind == 1 && p->active != 0) {
                            r = func_0001EB80(p->x, p->y, p->z);
                            if (p->side == 1) {
                                r[1] = D_00279ED2[i];
                                func_00086B50(r, -1);
                            } else {
                                r[2] = D_00279ED2[i];
                                func_00086B50(r, -1);
                            }
                            func_00021440(p->x, p->y, p->z, -1);
                        }
                        p->kind = 0;
                    } else {
                        p->frame = p->count - 1;
                    }
                }
            } else {
                switch (D_000E6C24) {
                case 1:
                    if (D_000E6C36 % 2 == 0) {
                        p->frame++;
                    }
                    break;
                case 2:
                    p->frame++;
                    break;
                case 4:
                    p->frame += 2;
                    break;
                }
                if (p->frame >= p->count) {
                    if (p->kind != 2) {
                        if (p->kind == 1 && p->active == 0) {
                            p->reverse = 1;
                            p->delay = 60;
                            p->active = 1;
                            p->frame = p->count - 1;
                        } else {
                            p->kind = 0;
                        }
                    } else {
                        p->frame = 0;
                    }
                }
            }
        }
    }
}

INCLUDE_ASM(func_0004EC30);
INCLUDE_ASM(func_0004F0E0);
INCLUDE_ASM(func_0004F190);
INCLUDE_ASM(func_0004F280);
INCLUDE_ASM(func_0004F340);
INCLUDE_ASM(func_0004F470);
INCLUDE_ASM(func_0004F520);

 /* size: 0x16 */

 /* size: 0x56 */
