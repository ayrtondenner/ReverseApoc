/*
 * src/tacp/u_000a0c60.c: translation unit u_000a0c60 of TACP.EXE, 0x000A0C60..0x000A1340 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a0c60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A0C60);
INCLUDE_ASM(func_000A0E60);

extern u8 *D_000E6080;
extern signed char D_003345BD[];
extern int D_002A17A0;
extern int D_002A17A0;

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

INCLUDE_ASM(func_000A0FF0);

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
INCLUDE_ASM(func_000A1280);


/* 18-byte records indexed by the short argument: byte 0x00 compared with 2, byte 0x01 an index. */
/* 12-byte records indexed by that byte: this byte compared with 1. */

/*
 * flags merge F-0112: func_000A10A0's hit declared "int func_000A1050(int kind);", which
 * conflicts with the definition above (short a). The prototype is dropped and the call uses
 * the definition above; the bytes of the call site under both prototypes are compared in the
 * repair report.
 */

/* A 0x30-byte record of the table D_000EA2C0; only the signed kind byte at +0 is read here. */
 /* size: 0x30 */

/* The object func_000A10A0 reads; only the fields it touches are known (partial). */
 /* size: 0x2B6 (partial) */
