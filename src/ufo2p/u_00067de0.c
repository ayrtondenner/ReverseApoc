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
void func_000670B0(void);
void func_00067DE0(void);
void func_00068B10(void);
void func_000692D0(void);
void func_000695A0(void);
void func_0006AB60(void);
void func_0006BB70(void);
extern short D_0016EF3A, D_0016EF3C, D_0016EF3E, D_0016EF40;
extern void (*D_0016EF42)(void);
extern char D_0016EF46, D_0016EF47;
extern short D_0016EF58, D_0016EF5A, D_0016EF5C, D_0016EF5E, D_0016EF60;
extern void (*D_0016EF62)(void);
extern char D_0016EF66, D_0016EF67;
extern short D_0016EF68, D_0016EF6A, D_0016EF6C, D_0016EF6E, D_0016EF70;
extern void (*D_0016EF72)(void);
extern char D_0016EF76, D_0016EF77;
extern short D_0016EF78, D_0016EF7A, D_0016EF7C, D_0016EF7E, D_0016EF80;
extern void (*D_0016EF82)(void);
extern char D_0016EF86, D_0016EF87;
extern short D_0016EF88, D_0016EF8A, D_0016EF8C, D_0016EF8E, D_0016EF90;
extern void (*D_0016EF92)(void);
extern char D_0016EF96, D_0016EF97;
extern short D_0016EF98, D_0016EF9A, D_0016EF9C, D_0016EF9E, D_0016EFA0;
extern void (*D_0016EFA2)(void);
extern char D_0016EFA6, D_0016EFA7;
extern short D_0016EFA8, D_0016EFAA, D_0016EFAC, D_0016EFAE, D_0016EFB0;
extern void (*D_0016EFB2)(void);
extern char D_0016EFB6, D_0016EFB7;
extern short D_0016EFB8, D_0016EFBA, D_0016EFBC, D_0016EFBE, D_0016EFC0;
extern void (*D_0016EFC2)(void);
extern char D_0016EFC6, D_0016EFC7;
extern short D_0016EFC8, D_0016EFCA, D_0016EFCC, D_0016EFCE, D_0016EFD0;
extern void (*D_0016EFD2)(void);
extern char D_0016EFD6, D_0016EFD7;
extern short D_0016EFD8, D_0016EFDA, D_0016EFDC, D_0016EFDE, D_0016EFE0;
extern void (*D_0016EFE2)(void);
extern char D_0016EFE6, D_0016EFE7;
extern short D_0016EFE8, D_0016EFEA, D_0016EFEC, D_0016EFEE, D_0016EFF0;
extern void (*D_0016EFF2)(void);
extern char D_0016EFF6, D_0016EFF7;
extern short D_0016EFF8, D_0016EFFA, D_0016EFFC, D_0016EFFE, D_0016F000;
extern void (*D_0016F002)(void);
extern char D_0016F006, D_0016F007;

void func_0006AEB0(void)
{
    D_0016EF38[0].x0 = 0;
    D_0016EF3A = 0;
    D_0016EF3C = 0x280;
    D_0016EF3E = 0x1e0;
    D_0016EF40 = -1;
    D_0016EF42 = func_0006BB70;
    D_0016EF46 = 1;
    D_0016EF47 = 1;

    D_0016EF58 = 0x16;
    D_0016EF5A = 0x33;
    D_0016EF5C = 0xa6;
    D_0016EF5E = 0x8c;
    D_0016EF60 = -1;
    D_0016EF62 = func_00068C70;
    D_0016EF66 = 1;
    D_0016EF67 = 1;

    D_0016EF68 = 0x1e2;
    D_0016EF6A = 0x38;
    D_0016EF6C = 0x246;
    D_0016EF6E = 0x9c;
    D_0016EF70 = -1;
    D_0016EF72 = func_000670B0;
    D_0016EF76 = 1;
    D_0016EF77 = 0;

    D_0016EF78 = 0x13;
    D_0016EF7A = 0xba;
    D_0016EF7C = 0xa7;
    D_0016EF7E = 0x152;
    D_0016EF80 = -1;
    D_0016EF82 = func_00068B10;
    D_0016EF86 = 1;
    D_0016EF87 = 1;

    D_0016EF88 = 0xc6;
    D_0016EF8A = 0x4e;
    D_0016EF8C = 0x1ca;
    D_0016EF8E = 0x152;
    D_0016EF90 = -1;
    D_0016EF92 = func_00067DE0;
    D_0016EF96 = 1;
    D_0016EF97 = 1;

    D_0016EF98 = 0x13;
    D_0016EF9A = 0xba;
    D_0016EF9C = 0xa7;
    D_0016EF9E = 0x152;
    D_0016EFA0 = -1;
    D_0016EFA2 = func_000692D0;
    D_0016EFA6 = 1;
    D_0016EFA7 = 1;

    D_0016EFA8 = 0xa;
    D_0016EFAA = 0x17a;
    D_0016EFAC = 0x24b;
    D_0016EFAE = 0x1bc;
    D_0016EFB0 = -1;
    D_0016EFB2 = func_00068EF0;
    D_0016EFB6 = 1;
    D_0016EFB7 = 1;

    D_0016EFB8 = 0x1e0;
    D_0016EFBA = 0x104;
    D_0016EFBC = 0x244;
    D_0016EFBE = 0x15c;
    D_0016EFC0 = -1;
    D_0016EFC2 = 0;
    D_0016EFC6 = 0;
    D_0016EFC7 = 1;

    D_0016EFC8 = 0;
    D_0016EFCA = 0;
    D_0016EFCC = 2;
    D_0016EFCE = 2;
    D_0016EFD0 = -1;
    D_0016EFD2 = func_000695A0;
    D_0016EFD6 = 0;
    D_0016EFD7 = 0;

    D_0016EFD8 = 0;
    D_0016EFDA = 0;
    D_0016EFDC = 2;
    D_0016EFDE = 2;
    D_0016EFE0 = -1;
    D_0016EFE2 = 0;
    D_0016EFE6 = 0;
    D_0016EFE7 = 0;

    D_0016EFE8 = 0xf8;
    D_0016EFEA = 0x39;
    D_0016EFEC = 0x196;
    D_0016EFEE = 0x48;
    D_0016EFF0 = -1;
    D_0016EFF2 = func_0006AB60;
    D_0016EFF6 = 1;
    D_0016EFF7 = 1;

    D_0016EFF8 = 0x23c;
    D_0016EFFA = 9;
    D_0016EFFC = 0x280;
    D_0016EFFE = 0x18;
    D_0016F000 = -1;
    D_0016F002 = func_0006AB60;
    D_0016F006 = 1;
    D_0016F007 = 1;
}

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
