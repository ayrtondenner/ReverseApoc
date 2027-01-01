/*
 * src/tacp/u_00019240.c: translation unit u_00019240 of TACP.EXE, 0x00019240..0x0001CF70 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00019240`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00019240);
INCLUDE_ASM(func_00019650);
INCLUDE_ASM(func_00019C60);
INCLUDE_ASM(func_00019FA0);

struct unk_021E {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ u8 pad_002[0xBE];
    /* 0x0C0 */ s16 unk_0C0;
    /* 0x0C2 */ s16 unk_0C2;
    /* 0x0C4 */ u8 pad_0C4[0x2A];
    /* 0x0EE */ s16 unk_0EE;
    /* 0x0F0 */ u8 pad_0F0[0x12C];
    /* 0x21C */ s16 unk_21C;
};

int func_0001B8F0(struct unk_021E *p)
{
    int result;

    result = 0;
    if (p->unk_21C == 2 || p->unk_000 == 3) {
        if (p->unk_0EE == 0 || p->unk_0EE == 1 || p->unk_0EE == 7 || p->unk_0EE == 6) {
            if (p->unk_0C0 > 1 || p->unk_0C2 > 1) {
                result = 24;
                if (p->unk_0EE == 7)
                    result = 48;
            }
        }
    }
    if (p->unk_000 == 5)
        result = (p->unk_0C0 - 1) * 24 + (p->unk_0C2 - 1) * 24;
    if (p->unk_000 == 10 || p->unk_000 == 11)
        result = (p->unk_0C0 - 1) * 24 + (p->unk_0C2 - 1) * 24;
    if (p->unk_000 == 12)
        result = 48;
    return result;
}

INCLUDE_ASM(func_0001BBA0);
INCLUDE_ASM(func_0001BD30);
INCLUDE_ASM(func_0001BED0);
INCLUDE_ASM(func_0001C100);
INCLUDE_ASM(func_0001C250);
INCLUDE_ASM(func_0001C410);
INCLUDE_ASM(func_0001C6A0);

struct unk_049C {
    /* 0x000 */ u8 pad_000[0xAE];
    /* 0x0AE */ s16 unk_0AE;
    /* 0x0B0 */ u8 pad_0B0[0x0A];
    /* 0x0BA */ s16 unk_0BA;
    /* 0x0BC */ s16 unk_0BC;
    /* 0x0BE */ s16 unk_0BE;
    /* 0x0C0 */ u8 pad_0C0[0x06];
    /* 0x0C6 */ u16 unk_0C6;
    /* 0x0C8 */ u16 unk_0C8;
    /* 0x0CA */ u8 pad_0CA[0x26];
    /* 0x0F0 */ s16 unk_0F0;
    /* 0x0F2 */ u8 pad_0F2[0x3AA];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern short D_001B24AC[];
extern short D_000E6D44;
extern short D_000E4D6E;
extern int D_000E6BF8;
extern int D_000E6BFC;
extern short D_000E6C18;
extern unsigned char D_000E9E3E;
extern unsigned char D_0027A804;

void func_000A73D0(void);
void func_000A72F0(void);
void func_0001CF70(void);

short func_0001CC80(void)
{
    struct unk_049C *p;
    short x;
    short y;
    short dx;
    short dy;
    short dz;
    short dir;
    short result;

    result = dx = 0;
    dy = 0;
    p =&tacrec_table[D_001B24AC[D_000E6D44]];
    x = p->unk_0BA - p->unk_0BC;
    y = (p->unk_0BA + p->unk_0BC) / 2 - p->unk_0BE;
    y += D_000E4D6E * 0x28;
    y -= p->unk_0C8 / 2;
    if (x < D_000E6BF8 + p->unk_0C6)
        dx = -1;
    if (x > D_000E6BF8 + 0x280 - p->unk_0C6)
        dx = 1;
    if (y < D_000E6BFC + p->unk_0C8)
        dy = -1;
    if (y > D_000E6BFC + 0x160 - p->unk_0C8)
        dy = 1;
    dz = D_000E4D6E - p->unk_0AE;
    if (dy != 0 || dx != 0 || dz != 0) {
        dir = p->unk_0F0;
        if (dir == 0 || dir == 6 || dir == 7 || dy == -1) {
            if (dy != 0 || y - (D_000E6BFC + p->unk_0C8) < 0x23)
                D_000E6BFC = y - 0x160 + p->unk_0C8;
        }
        if ((dir >= 2 && dir <= 4) || dy == 1) {
            if (dy != 0 || D_000E6BFC + 0x160 - p->unk_0C8 - y < 0x23)
                D_000E6BFC = y - p->unk_0C8;
        }
        if ((dir >= 0 && dir <= 2) || dx == 1) {
            if (dx != 0 || D_000E6BF8 + 0x280 - p->unk_0C6 - x < 0x40)
                D_000E6BF8 = x - p->unk_0C6;
        }
        if ((dir >= 4 && dir <= 6) || dx == -1) {
            if (dx != 0 || x - (D_000E6BF8 + p->unk_0C6) < 0x40)
                D_000E6BF8 = x - 0x280 + p->unk_0C6;
        }
        if (dz != 0) {
            if (dz == 1)
                D_000E6BFC -= 0x28;
            if (dz == -1)
                D_000E6BFC += 0x28;
            D_000E4D6E = p->unk_0AE;
            func_000A73D0();
            func_000A72F0();
        }
        if (D_0027A804 != 0 && D_000E9E3E != 0) {
            D_000E6C18 = -1;
            D_000E9E3E = 0;
        }
        func_0001CF70();
        result = 1;
    }
    return result;
}

 /* size: at least 0x21E */

struct unk_0014 {
    /* 0x00 */ s32 unk_00;
    /* 0x04 */ s32 unk_04;
    /* 0x08 */ s32 unk_08;
    /* 0x0C */ s32 unk_0C;
    /* 0x10 */ s32 *unk_10;
}; /* size: 0x14 */

extern struct unk_0014 D_000F2F60[];
extern short *D_000E6C1C;
extern int D_000E6C20;
extern s32 *D_000E6C00;
extern s32 *D_000E6D30;
extern s32 *D_000E6080;

/* void or int: EAX is not set before ret, so void */
void func_0002712A(s32 *a, s32 *b, short c, short d);

void func_0001B9F0(void)
{
    struct unk_0014 *p;
    int x1;
    int y1;
    int x2;
    int y2;
    short i;
    short width;
    short height;

    p =D_000F2F60;
    D_000E6D30 = D_000E6C00;
    for (i = 0; i < D_000E6C18; i++) {
        s32 *src;

        x2 = p->unk_04;
        y2 = p->unk_0C;
        x1 = p->unk_00;
        y1 = p->unk_08;
        width = x2 - x1;
        height = y2 - y1;
        p->unk_10 = D_000E6D30;
        D_000E6C1C[D_000E6C20++] = x1 - D_000E6BF8;
        D_000E6C1C[D_000E6C20++] = y1 - D_000E6BFC;
        D_000E6C1C[D_000E6C20++] = x2 - D_000E6BF8;
        D_000E6C1C[D_000E6C20++] = y2 - D_000E6BFC;
        src = D_000E6080 + (y1 - D_000E6BFC) * 640 / 4 + (x1 - D_000E6BF8) / 4;
        func_0002712A(D_000E6D30, src, height, width / 4);
        D_000E6D30 += height * width / 4;
        p++;
    }
}
