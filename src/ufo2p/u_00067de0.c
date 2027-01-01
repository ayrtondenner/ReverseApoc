/*
 * src/ufo2p/u_00067de0.c: translation unit u_00067de0 of UFO2P.EXE, 0x00067DE0..0x0006B680 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00067de0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00067DE0);
INCLUDE_ASM(func_00068B10);

void func_00068C90(int, int);

/* Result is not read by the caller: EAX is the callee's result at ret, so void. */
void func_00068C70(void)
{
    func_00068C90(24, 53);
}

INCLUDE_ASM(func_00068C90);

struct unk_0010 {
    /* 0x00 */ u8 unk_00[4];
    /* 0x04 */ u8 unk_04;
    /* 0x05 */ u8 unk_05;
    /* 0x06 */ u8 unk_06[7];
    /* 0x0D */ u8 unk_0D;
    /* 0x0E */ u8 unk_0E[2];
}; /* size: 0x10 */

extern struct unk_0010 D_000DC120[];
extern struct unk_0010 D_000DC230[];
extern short D_000D4CD6;
extern short D_000D4CDA;
extern volatile short D_000D4CE0;
extern volatile short D_000D4CE2;
extern unsigned char D_000D4CEA;
extern unsigned char D_000D4CF8;
extern int D_00170EA8;
extern int *D_00182D5C;
extern int *D_00182D78;
extern int *D_00182D80;
extern int *D_00182D8C;
extern int D_001A3EF4;

void func_000690F0(struct unk_0010 *, int, int);
void func_0006B8B0(short, short, short, short, int);
void func_0007B2E7(int *, unsigned short, unsigned short);

/* EAX holds a callee's result at ret, so void. */
void func_00068EF0(void)
{
    struct unk_0010 *p;
    int pos;
    int scroll;
    int size;
    int x;

    D_000D4CD6 = 0xb;
    D_000D4CDA = 0x24a;
    pos = 0;
    scroll = D_001A3EF4 * 16;
    for (p = D_000DC120; p < D_000DC230; p++) {
        if (p->unk_0D) {
            size = p->unk_05 * 32 + 4;
            if (pos + size > scroll && pos < scroll + 0x23f) {
                x = pos + 0x10 - scroll;
                func_0007B2E7(D_00182D8C + D_00182D80[p->unk_04], x, 0x17b);
                if (D_000D4CE0 >= D_000D4CD6 && D_000D4CE0 < D_000D4CDA &&
                    D_000D4CE0 >= x && D_000D4CE0 < x + p->unk_05 * 32 &&
                    D_000D4CE2 >= 0x17b && D_000D4CE2 < p->unk_05 * 32 + 0x17b &&
                    !D_000D4CF8 && !D_00170EA8) {
                    func_0006B8B0(x - 1, 0x17a, p->unk_05 * 32 + 2, p->unk_05 * 32 + 2, 1);
                    if (D_000D4CEA && x >= D_000D4CD6 &&
                        x + p->unk_05 * 32 < D_000D4CDA) {
                        func_000690F0(p, x, 0x17b);
                    }
                }
            }
            pos += size;
        }
    }
    func_0007B2E7(D_00182D5C + D_00182D78[0x31], 0xb, 0x177);
    func_0007B2E7(D_00182D5C + D_00182D78[0x33], 0x242, 0x177);
}

INCLUDE_ASM(func_000690F0);
INCLUDE_ASM(func_000692D0);
INCLUDE_ASM(func_000695A0);
INCLUDE_ASM(func_00069890);
INCLUDE_ASM(func_00069BB0);
INCLUDE_ASM(func_00069C80);

/* The byte at +0x05 of each 0x10-byte record (struct unk_0010), seen from its own address. */
struct unk_0010_at_05 {
    /* 0x00 */ u8 kind;
    /* 0x01 */ u8 pad_01[0xF];
}; /* size: 0x10 */

/* The 8x8 grid of one 0x2BE-byte record, seen from the grid's own address. */
struct unk_02BE {
    /* 0x000 */ u8 tiles[8][8];
    /* 0x040 */ u8 pad_040[0x27E];
}; /* size: 0x2BE */

extern short D_00183ADA;
extern struct unk_02BE D_000D9444[];
extern struct unk_0010_at_05 D_000DC015[];

/* Callee of func_00069F80, still INCLUDE_ASM: two register arguments (eax, edx), result not read. */
void func_0006A090(unsigned short, unsigned short);

/* Result is not read here: EAX is the callee's result at ret, so void. */
void func_00069F80(unsigned short x, unsigned short y)
{
    if (D_000D9444[D_00183ADA].tiles[y][x] > 0xC8) {
        switch (D_000D9444[D_00183ADA].tiles[y][x]) {
        case 0xC9:
            func_0006A090(x, y);
            func_0006A090(x - 1, y);
            func_0006A090(x - 1, y + 1);
            func_0006A090(x, y + 1);
            break;
        case 0xCA:
            func_0006A090(x, y);
            func_0006A090(x - 1, y);
            func_0006A090(x - 1, y - 1);
            func_0006A090(x, y - 1);
            break;
        case 0xCB:
            func_0006A090(x, y);
            func_0006A090(x + 1, y);
            func_0006A090(x + 1, y - 1);
            func_0006A090(x, y - 1);
            break;
        }
    } else {
        if (D_000DC015[D_000D9444[D_00183ADA].tiles[y][x]].kind == 2) {
            func_0006A090(x, y);
            func_0006A090(x + 1, y);
            func_0006A090(x + 1, y + 1);
            func_0006A090(x, y + 1);
        } else {
            func_0006A090(x, y);
        }
    }
}

INCLUDE_ASM(func_0006A090);
struct unk_0010_rect {
    /* 0x000 */ u16 x0;
    /* 0x002 */ u16 y0;
    /* 0x004 */ u16 x1;
    /* 0x006 */ u16 y1;
    /* 0x008 */ s16 colour;
    /* 0x00A */ u8 draw[4];
    /* 0x00E */ u8 active;
    /* 0x00F */ u8 fill;
};
extern struct unk_0010_rect D_0016EF38[];
extern u16 D_000D4CD8;
extern u16 D_000D4CDC;
void func_0001695B(void);

void func_0006A410(void)
{
    struct unk_0010_rect *p;
    u16 i;
    u16 a;
    u16 b;
    u16 c;
    u16 d;

    p = D_0016EF38;
    for (i = 0; i < 20; i++) {
        if (p->active == 3) {
            a = D_000D4CD6;
            b = D_000D4CD8;
            c = D_000D4CDA;
            d = D_000D4CDC;
            D_000D4CD6 = (p->x0 > 0 ? p->x0 : 0) < 640 ? (p->x0 > 0 ? p->x0 : 0) : 640;
            D_000D4CD8 = (p->y0 > 0 ? p->y0 : 0) < 480 ? (p->y0 > 0 ? p->y0 : 0) : 480;
            D_000D4CDA = (p->x1 > 0 ? p->x1 : 0) < 640 ? (p->x1 > 0 ? p->x1 : 0) : 640;
            D_000D4CDC = (p->y1 > 0 ? p->y1 : 0) < 480 ? (p->y1 > 0 ? p->y1 : 0) : 480;
            func_0001695B();
            D_000D4CD6 = a;
            D_000D4CD8 = b;
            D_000D4CDA = c;
            D_000D4CDC = d;
            if (p->active == 3) {
                p->active = 0;
            }
        }
        p++;
    }
}

INCLUDE_ASM(func_0006A580);
INCLUDE_ASM(func_0006AB60);
INCLUDE_ASM(func_0006ABE0);
INCLUDE_ASM(func_0006AEB0);
INCLUDE_ASM(func_0006B270);

/* One 0x10-byte record of D_0016EF38: a screen rectangle with an optional draw callback. */


void func_00018005(int, int, int, int, int);
void func_000181A6(int, int, int, int);

/* Result is not read: EAX holds a stored bound at ret, so void. */
void func_0006A230(void)
{
    struct unk_0010_rect *p;
    u16 i;
    u16 left;
    u16 top;
    u16 right;
    u16 bottom;

    p = D_0016EF38;
    for (i = 0; i < 20; i++) {
        if (p->active) {
            if (p->fill) {
                if (p->colour != -1) {
                    func_00018005(p->x0, p->y0, p->x1, p->y1, (u8)p->colour);
                } else {
                    func_000181A6(p->x0, p->y0, p->x1, p->y1);
                }
            }
            if (*(void (**)(void))p->draw) {
                left = D_000D4CD6;
                top = D_000D4CD8;
                right = D_000D4CDA;
                bottom = D_000D4CDC;
                D_000D4CD6 = (p->x0 > 0 ? p->x0 : 0) < 640 ? (p->x0 > 0 ? p->x0 : 0) : 640;
                D_000D4CD8 = (p->y0 > 0 ? p->y0 : 0) < 480 ? (p->y0 > 0 ? p->y0 : 0) : 480;
                D_000D4CDA = (p->x1 > 0 ? p->x1 : 0) < 640 ? (p->x1 > 0 ? p->x1 : 0) : 640;
                D_000D4CDC = (p->y1 > 0 ? p->y1 : 0) < 480 ? (p->y1 > 0 ? p->y1 : 0) : 480;
                (*(void (**)(void))p->draw)();
                D_000D4CD6 = left;
                D_000D4CD8 = top;
                D_000D4CDA = right;
                D_000D4CDC = bottom;
            }
            if (p->active) {
                p->active = 3;
            }
        }
        p++;
    }
    D_000D4CD6 = 0;
    D_000D4CD8 = 0;
    D_000D4CDA = 640;
    D_000D4CDC = 480;
}

/* Callee of func_00068C70, still INCLUDE_ASM: two register arguments (eax, edx), result not read. */
