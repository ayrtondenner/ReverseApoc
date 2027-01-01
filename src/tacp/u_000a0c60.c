/*
 * src/tacp/u_000a0c60.c: translation unit u_000a0c60 of TACP.EXE, 0x000A0C60..0x000A1340 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a0c60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_002A17A0;
void func_000A0F50(void);
struct unk_02B6 {
    /* 0x000 */ u8 pad_000[0x64];
    /* 0x064 */ s16 limit;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 count;
    /* 0x082 */ u8 pad_082[0x22E];
    /* 0x2B0 */ s16 slot0;
    /* 0x2B2 */ s16 pad_2B2;
    /* 0x2B4 */ s16 slot1;
};
int func_000A10A0(struct unk_02B6 *p);
extern s16 D_000E6D42;
extern s16 D_000E6D44;
extern s16 D_001B24AC[];
extern u8 tacrec_table[];
extern s32 *D_000E6D1C;
extern s32 *D_000E6D18;
extern u8 D_00109FBE[];
void func_00019C60(s16 a, int b, int c, int d);
void func_000281D7(s32 *sprite, u16 x, u16 y);

void func_000A0E60(int a)
{
    if (D_000E6D42 != 0) {
        if (func_000A10A0((struct unk_02B6 *)(tacrec_table + D_001B24AC[D_000E6D44] * 0x49c)) != 0) {
            if (a == 0) {
                func_00019C60(D_002A17A0 * 0x21e, a, 0x62, 0x62);
            } else {
                func_000A0F50();
                func_000281D7(D_000E6D18 + D_000E6D1C[0x57], D_002A17A0 * 0x21e, 0);
                func_000281D7(D_000E6D18 + D_000E6D1C[*(s16 *)(D_00109FBE + D_001B24AC[D_000E6D44] * 0x49c) + 0x58],
                              D_002A17A0 * 0x21e + 0x2b, 0x2b);
            }
        }
    }
}

/* A record of tacrec_table; only the fields func_000A0C60 reads are known (partial). */
struct unk_049C {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[0x5F];
    /* 0x061 */ u8 unk_61;
    /* 0x062 */ u8 pad_062[0x48];
    /* 0x0AA */ s16 x;
    /* 0x0AC */ s16 y;
    /* 0x0AE */ u8 pad_0AE[0x12];
    /* 0x0C0 */ s16 w;
    /* 0x0C2 */ s16 h;
    /* 0x0C4 */ u8 pad_0C4[0x3D8];
}; /* size: 0x49C */

extern struct unk_049C D_0011AEC4[];
extern int D_00333F20;
extern int D_00333F24;
extern int D_00333F28;
extern int D_000E4C10;
extern int D_000E4C14;
extern u8 D_000F470A[][86];
extern u8 D_000F9D0A[][86];
extern u8 D_000FF30A[][86];
extern u8 D_0010490A[][86];
extern void *memset(void *dst, int c, unsigned int n);
extern u8 *func_0001EB80(short x, short y, short z);

/* Fills the 41 x 41 byte map around (D_00333F20, D_00333F24): 10 per record cell, then the
 * four table bytes of each map cell of the layer D_00333F28. */
void func_000A0C60(u8 *p)
{
    int left;
    int top;
    int right;
    int bottom;
    int layer;
    int x;
    int y;
    int extra;
    int skip;
    struct unk_049C *rec;
    u8 *src;

    memset(p, 0, 0x691);
    left = D_00333F20 - 20;
    top = D_00333F24 - 20;
    right = D_00333F20 + 21;
    bottom = D_00333F24 + 21;
    for (rec = D_0011AEC4; rec >= tacrec_table; rec--) {
        if (rec->id != -1 && rec->x >= left && rec->x + rec->w < right
            && rec->y >= top && rec->y + rec->h < bottom) {
            for (x = 0; x < rec->w; x++) {
                for (y = 0; y < rec->h; y++) {
                    *((rec->y - top + y) * 41 + (rec->x - left + x + p)) += 10;
                }
            }
        }
    }
    if (top < 0) {
        p += -top * 41;
        top = 0;
    }
    if (bottom > D_000E4C14) {
        bottom = D_000E4C14;
    }
    if (left < 0) {
        skip = -left;
        left = 0;
    } else {
        skip = 0;
    }
    if (right > D_000E4C10) {
        extra = right;
        extra -= D_000E4C10;
        right = D_000E4C10;
    } else {
        extra = 0;
    }
    layer = D_00333F28;
    for (y = top; y < bottom; y++) {
        src = func_0001EB80(left, y, layer);
        p += skip;
        for (x = left; x < right; x++) {
            *p += D_000F470A[src[0]][0];
            *p += D_0010490A[src[3]][0];
            *p += D_000F9D0A[src[1]][0];
            *p += D_000FF30A[src[2]][0];
            src += 4;
            p++;
        }
        p += extra;
    }
}

extern u8 *D_000E6080;
extern signed char D_003345BD[];

void func_000A0F50(void)
{
    u8 *dst;
    signed char *src;
    int x;
    int y;
    u16 v;

    dst = D_000E6080 + (D_002A17A0 * 0x21e + 8) + 0x1400;
    src = D_003345BD;
    for (y = 0; y < 0x29; y++) {
        for (x = 0; x < 0x29; x++) {
            v = 0xf4 - *src;
            if (v < 0xe6) {
                v = 0xe6;
            }
            *(u16 *)dst = v + (v << 8);
            *(u16 *)(dst + 0x280) = v + (v << 8);
            src++;
            dst += 2;
        }
        dst += 0x4ae;
    }
}

int abs(int n);
#pragma intrinsic(abs)
extern signed char D_00334C4E[];
extern signed char D_00333F2C[];

void func_000A0FF0(void)
{
    signed char *a;
    signed char *b;
    int i;
    signed char *c;

    a = D_003345BD;
    b = D_00334C4E;
    i = 0;
    c = D_00333F2C;
    do {
        *a += abs(*b - *c);
        if (*a > 14) {
            *a = 14;
        } else if (*a != 0) {
            *a = *a - 1;
        }
        b++;
        c++;
        i++;
        a++;
    } while (i < 0x691);
}

extern unsigned char D_002B2854[][18];
extern unsigned char D_002B2855[][18];
extern unsigned char D_002B2E7A[][12];

int func_000A1050(short a)
{
    int i;
    int result;

    i = a;
    result = 0;
    if (i != -1) {
        if (D_002B2854[i][0] == 2) {
            if (D_002B2E7A[D_002B2855[i][0]][0] == 1) {
                result = 1;
            }
        }
    }
    return result;
}

struct unk_0030 {
    /* 0x00 */ s8 kind;
    /* 0x01 */ u8 pad_01[0x2F];
};
extern struct unk_0030 D_000EA2C0[];

/* Returns 1 and sets D_002A17A0 to the index (0 or 1) of the first slot whose record passes
 * func_000A1050, 0 otherwise; nothing happens once count has reached limit. */
int func_000A10A0(struct unk_02B6 *p)
{
    int r;

    r = 0;
    if (p->count < p->limit) {
        if (p->slot0 != -1 && func_000A1050(D_000EA2C0[p->slot0].kind)) {
            r = 1;
            D_002A17A0 = 0;
        } else if (p->slot1 != -1 && func_000A1050(D_000EA2C0[p->slot1].kind)) {
            r = 1;
            D_002A17A0 = r;
        }
    }
    return r;
}

INCLUDE_ASM(func_000A1150);
extern struct unk_049C D_0011B360[];
extern signed char D_0033492F[][0x29];

void func_000A1280(struct unk_049C *self)
{
    struct unk_049C *rec;
    signed char *cell;
    int dx;
    int dy;
    int v;

    if (func_000A10A0((struct unk_02B6 *)self)) {
        memset(D_003345BD, 0, 0x691);
        for (rec = tacrec_table; rec < D_0011B360; rec++) {
            if (rec->id != -1) {
                dx = rec->x;
                dx -= self->x;
                dy = self->y;
                dy = rec->y - dy;
                if (abs(dx) <= 0x14 && abs(dy) <= 0x14) {
                    cell = &D_0033492F[dy][dx];
                    v = *cell + rec->unk_61 / 2;
                    if (v >= 0xe) {
                        v = 0xe;
                    }
                    *cell = v;
                }
            }
        }
    }
}


/* 18-byte records indexed by the short argument: byte 0x00 compared with 2, byte 0x01 an index. */
/* 12-byte records indexed by that byte: this byte compared with 1. */

/*
 * flags merge F-0112: func_000A10A0's hit declared "int func_000A1050(int kind);", which
 * conflicts with the definition above (short a). The prototype is dropped and the call uses
 * the definition above; the bytes of the call site under both prototypes are compared in the
 * repair report.
 */

/* A 0x30-byte record of the table D_000EA2C0; only the signed kind byte at +0 is read here. */

/* The object func_000A10A0 reads; only the fields it touches are known (partial). */
