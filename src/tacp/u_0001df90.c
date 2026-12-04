/*
 * src/tacp/u_0001df90.c: translation unit u_0001df90 of TACP.EXE, 0x0001DF90..0x0001EB30 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0001df90`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0001E000);

struct unk_049C {
    /* 0x00 */ char pad_00[0x20];
    /* 0x20 */ short f_20;
    /* 0x22 */ char pad_22[2];
    /* 0x24 */ short f_24;
}; /* size: at least 0x26 */

extern struct unk_049C *func_0001DEF0(int, int, int);
extern char func_00021B30(int, int);
extern short D_000E4D6E;
extern short D_000E6D60;
extern short D_000E6D62;

typedef struct {
    short type;
    char pad2[184];
    short x;
    short y;
    short z;
} Obj0001E860;

extern int D_000E6BF8;
extern int D_000E6BFC;

void func_0001E860(Obj0001E860 *p, int *sx, int *sy)
{
    int x;
    int y;
    int z;

    x = p->x - p->y;
    y = (p->x + p->y) / 2;
    z = p->z;
    switch (p->type) {
    case 5:
        x -= 36;
        y -= 48;
        break;
    case 10:
        x -= 48;
        y -= 104;
        break;
    case 11:
        x -= 48;
        y -= 84;
        break;
    case 12:
        x -= 84;
        y -= 72;
        break;
    }
    y += D_000E4D6E * 40;
    *sx = x - D_000E6BF8;
    *sy = y - D_000E6BFC - z;
}

extern short D_000E4D74, D_000E4D76, D_000E4D78, D_000E4D7A;
extern void func_00027841(int, int, int, int, unsigned char);

/* The return value is not used by the listing. */
void func_0001E5D0(short x, short y, short w, short h, unsigned char color)
{
    int right;
    int bottom;

    bottom = h;
    right = x + w;
    bottom += y;
    if (x < D_000E4D78 && right > D_000E4D74 &&
        y < D_000E4D7A && bottom > D_000E4D76) {
        if (x < D_000E4D74) x = D_000E4D74;
        if (right > D_000E4D78) right = D_000E4D78;
        if (y < D_000E4D76) y = D_000E4D76;
        if (bottom > D_000E4D7A) bottom = D_000E4D7A;
        func_00027841(x, y, right, bottom, color);
    }
}

int func_0001DF90(int a1, int a2)
{
    struct unk_049C *p;
    int r;

    r = 0;
    p = func_0001DEF0(a1, a2, D_000E4D6E);
    if (p != 0) {
        if (D_000E6D62 == p->f_24) {
            r = 2;
        }
        if (*((char *)p + D_000E6D60 + 0x25e) != 0) {
            if (func_00021B30(p->f_20, D_000E6D60) != 0 ||
                func_00021B30(D_000E6D60, p->f_20) != 0) {
                r = 4;
            }
        }
    }
    return r;
}

typedef struct {
    /* 0x00 */ unsigned short type;
    /* 0x02 */ char pad2[184];
    /* 0xBA */ short x;
    /* 0xBC */ short y;
    /* 0xBE */ short z;
} Obj0001E7B0; /* size: 0xC0 at least */

/*
 * Sets the dirty rectangle D_000E4D74/76/78/7A (left, top, right, bottom) from a map
 * object's screen position. The right and bottom bounds are the globals themselves,
 * which the compiler keeps in registers from entry to exit (-oa).
 * The return value is not used by the listing.
 */
void func_0001E660(Obj0001E7B0 *p)
{
    int x;
    int y;
    int z;

    x = p->x - p->y;
    y = (p->x + p->y) / 2;
    z = p->z;
    switch (p->type) {
    case 5:
        x -= 36;
        y -= 54;
        break;
    case 10:
    case 11:
        x -= 48;
        y -= 104;
        break;
    case 12:
        x -= 84;
        y -= 84;
        break;
    }
    y += D_000E4D6E * 40;
    D_000E4D74 = x - D_000E6BF8;
    D_000E4D76 = y - D_000E6BFC - z;
    switch (p->type) {
    case 5:
        D_000E4D78 = D_000E4D74 + 72;
        D_000E4D7A = D_000E4D76 + 64;
        break;
    case 10:
    case 11:
        D_000E4D78 = D_000E4D74 + 96;
        D_000E4D7A = D_000E4D76 + 124;
        break;
    case 12:
        D_000E4D78 = D_000E4D74 + 168;
        D_000E4D7A = D_000E4D76 + 126;
        break;
    }
    if (D_000E4D74 < 0) D_000E4D74 = 0;
    if (D_000E4D76 < 0) D_000E4D76 = 0;
    if (D_000E4D78 > 640) D_000E4D78 = 640;
    if (D_000E4D7A > 352) D_000E4D7A = 352;
    if (D_000E4D78 < D_000E4D74) D_000E4D78 = D_000E4D74;
    if (D_000E4D7A < D_000E4D76) D_000E4D7A = D_000E4D76;
}

void func_0001E7B0(Obj0001E7B0 *p, int *sx, int *sy)
{
    int x;
    int y;
    int z;

    x = p->x - p->y;
    y = (p->x + p->y) / 2;
    z = p->z;
    switch (p->type) {
    case 5:
        x -= 36;
        y -= 78;
        break;
    case 10:
    case 11:
        x -= 48;
        y -= 104;
        break;
    case 12:
        x -= 84;
        y -= 122;
        break;
    }
    y += D_000E4D6E * 40;
    *sx = x;
    *sy = y - z;
}

INCLUDE_ASM(func_0001E900);
