/*
 * src/tacp/u_0004d220.c: translation unit u_0004d220 of TACP.EXE, 0x0004D220..0x0004E690 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0004d220`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"


struct unk_047D;
void func_0004DAA0(struct unk_047D *);
int func_000B4D10(int);
void func_0004F470(int);
int func_0001C410(int);

int func_0004D220(int r_eax)
{
    *(short *)((char *)r_eax + 540) = 0;
    *(short *)((char *)r_eax + 40) = (*(unsigned short *)((char *)r_eax)) << 4;
    func_0004DAA0((struct unk_047D *)r_eax);
    func_000B4D10(r_eax);
    *(unsigned short *)((char *)r_eax + 206) = *(unsigned short *)((char *)r_eax + 208);
    func_0004F470(r_eax);
    r_eax = func_0001C410(r_eax);
    return r_eax;
}

/* Return value not read: the function ends in a call whose eax is left as it is. */
void func_0004D270(int r_eax)
{
    *(short *)((char *)r_eax + 540) = 2;
    func_0004DAA0((struct unk_047D *)r_eax);
    *(short *)((char *)r_eax + 206) = (short)((*(short *)((char *)r_eax + 208)) * 6 / 32);
    *(short *)((char *)r_eax + 40) = (short)(((*(unsigned short *)((char *)r_eax)) << 4) + 8);
    func_0004F470(r_eax);
    func_0001C410(r_eax);
}

INCLUDE_ASM(func_0004D2D0);
INCLUDE_ASM(func_0004D360);
INCLUDE_ASM(func_0004D570);
INCLUDE_ASM(func_0004D870);

struct unk_047D {
    /* 0x000 */ s16 type;
    /* 0x002 */ u8 pad_002[0xbe];
    /* 0x0c0 */ s16 a, b, c, d, e, f, g;
    /* 0x0ce */ u8 pad_0ce[0x20];
    /* 0x0ee */ s16 direction;
    /* 0x0f0 */ u8 pad_0f0[2];
    /* 0x0f2 */ s16 previous, state;
    /* 0x0f6 */ u8 pad_0f6[0x126];
    /* 0x21c */ s16 mode;
    /* 0x21e */ u8 pad_21e[0x25c];
    /* 0x47a */ u8 x, pad_47b, y;
}; /* size: 0x47e */

extern short D_0028DE38, D_0028DE3C, D_0028DE40, D_0028DE44;
extern short D_0028DE48, D_0028DE4C, D_0028DE50, D_0028DE54;
short func_0004D160(struct unk_047D *);

/* The return value is unused by the observed caller. */
void func_0004DAA0(struct unk_047D *p)
{
    if (p->type == 0 || p->type == 6 || p->type == 7 || p->type >= 14) {
        p->a = 1; p->b = 1; p->c = 1; p->d = 24;
        p->e = 52; p->f = 48;
        if ((p->g = 64, p->mode) == 2) {
            if (p->direction % 2) { p->a = 2; p->b = 2; }
            else if (p->direction == 0 || p->direction == 4) { p->a = 1; p->b = 2; }
            else { p->a = 2; p->b = 1; }
        }
    } else {
        if (p->type == 3) {
            if (p->direction == p->previous && func_0004D160(p)) {
                if (p->a == 1 && p->b == 1) { p->y = 2; p->x = 0; p->state = 2; }
                if (p->direction % 2) {
                    p->a = 2; p->d = D_0028DE48; p->b = 2;
                    p->e = D_0028DE4C; p->f = D_0028DE50; p->g = D_0028DE54;
                } else if (p->direction == 0 || p->direction == 4) {
                    p->a = 1; p->d = D_0028DE38; p->b = 2;
                    p->e = D_0028DE3C; p->f = D_0028DE40; p->g = D_0028DE44;
                } else {
                    p->a = 2; p->d = D_0028DE38; p->b = 1;
                    p->e = D_0028DE3C; p->f = D_0028DE40; p->g = D_0028DE44;
                }
            } else {
                p->a = 1; p->b = 1; p->c = 1; p->d = 24;
                p->e = 52; p->f = 48; p->g = 64;
            }
        }
        if (p->type == 2 || p->type == 4 || p->type == 8 || p->type == 9 || p->type == 13) {
            p->a = 1; p->b = 1; p->c = 1; p->d = 24;
            p->e = 52; p->f = 48; p->g = 64;
        }
    }
}

INCLUDE_ASM(func_0004DD90);
INCLUDE_ASM(func_0004E1A0);
INCLUDE_ASM(func_0004E320);
