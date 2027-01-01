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
struct unk_0014 {
    /* 0x000 */ s32 unk_00;
    /* 0x004 */ s32 unk_04;
    /* 0x008 */ s32 unk_08;
    /* 0x00C */ s32 unk_0C;
    /* 0x010 */ s32 *unk_10;
};
extern struct unk_0014 D_000F2F60[];
extern struct unk_0014 D_000F2F64[];
extern struct unk_0014 D_000F2F68[];
extern struct unk_0014 D_000F2F6C[];
extern struct unk_0014 D_000F2F74[];
extern int D_000E6C14;
extern short D_000E6C18;

void func_0001BD30(void)
{
    short i;
    short j;
    short count;
    short y1;
    short x2;
    short y2;
    short x1;
    short dy2;
    short dy1;
    short dx2;
    short dx1;
    short w;
    short h;
    struct unk_0014 *src;
    struct unk_0014 *dst;

    if (D_000E6C18 > 0) {
        count = 1;
        src = D_000F2F74;
        for (i = 1; i < D_000E6C18; i++, src++) {
            x1 = src->unk_00;
            y1 = src->unk_08;
            x2 = src->unk_04;
            y2 = src->unk_0C;
            dst = D_000F2F60;
            for (j = 0; j < count; j++, dst++) {
                dx1 = dst->unk_00;
                dy1 = dst->unk_08;
                dx2 = dst->unk_04;
                dy2 = dst->unk_0C;
                if (x1 < dx2 && dx1 < x2 && dy2 > y1 && dy1 < y2) {
                    if (dx1 > x1)
                        dst->unk_00 = x1;
                    if (dy1 > y1)
                        dst->unk_08 = y1;
                    if (x2 > dx2)
                        dst->unk_04 = x2;
                    if (dy2 < y2)
                        dst->unk_0C = y2;
                    break;
                }
            }
            if (j == count) {
                D_000F2F60[count].unk_00 = x1;
                D_000F2F68[count].unk_00 = y1;
                D_000F2F64[count].unk_00 = x2;
                D_000F2F6C[count].unk_00 = y2;
                count++;
            }
        }
        D_000E6C18 = count;
        D_000E6C14 = 0;
        dst = D_000F2F60;
        for (i = 0; i < D_000E6C18; i++, dst++) {
            w = dst->unk_04 - dst->unk_00;
            h = dst->unk_0C - dst->unk_08;
            D_000E6C14 += w * h;
        }
    }
}

INCLUDE_ASM(func_0001BED0);
INCLUDE_ASM(func_0001C100);
INCLUDE_ASM(func_0001C250);
INCLUDE_ASM(func_0001C410);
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
};
extern struct unk_049C tacrec_table[];
extern short D_001B24AC[];
extern short D_000E6D44;
extern short D_000E4D6E;
extern int D_000E6BF8;
extern int D_000E6BFC;
extern unsigned char D_000E9E3E;
extern unsigned char D_0027A804;
void func_000A73D0(void);
void func_000A72F0(void);
extern short D_000E4D70;
extern short D_000E4D72;
extern short D_000E4D74;
extern short D_000E4D76;
extern short D_000E4D78;
extern short D_000E4D7A;
extern short D_000E6BF6;
extern short D_000E6C1A;
extern int D_000E6C20;
extern short D_002B6F68;
extern short D_002B6F6A;
void func_00016820(void);
void func_00017630(void);
void func_00019FA0(void);
void func_0001B9F0(void);
void func_0001BED0(void);
void func_0001C100(short a);
void func_0001C250(void);
void func_0001D5F0(void);
void func_00026197(void);
void func_000275A9(short h);
void func_000275E7(short h);
void func_0002763D(short w);
void func_00027678(short w);
void func_000276CD(short w, short h);
void func_0002772F(short w, short h);
void func_00027793(short w, short h);
void func_000277DD(short w, short h);
void func_0005CA80(void);
int abs(int);
#pragma intrinsic(abs)

void func_0001C6A0(void)
{
    struct unk_049C *p;
    short oldy;
    short oldx;
    short dy;
    short dx;
    short ax;
    short ay;
    short w;
    short changed;
    short sx;
    short sy;

    oldx = D_000E6BF8;
    oldy = D_000E6BFC;
    changed = 0;
    p = &tacrec_table[D_001B24AC[D_000E6D44]];
    if (D_0027A804 != 0 && D_000E9E3E != 0) {
        D_000E6C18 = -1;
        D_000E9E3E = 0;
    }
    if (D_000E6C18 == -1) {
        D_000E4D76 = 0;
        D_000E4D74 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
        D_000E6C20 = 0;
    } else {
        func_0001BED0();
        func_0001D5F0();
    }
    D_000E6BF8 = p->unk_0BA - p->unk_0BC - 320;
    D_000E6BFC = (p->unk_0BA + p->unk_0BC) / 2 - p->unk_0BE - 176;
    D_000E6BFC += p->unk_0AE * 40;
    D_000E6BFC -= p->unk_0C8 / 2;
    sy = D_000E6BFC - D_000E6BF8 / 2 - 680;
    sx = D_000E6BF8 + sy + 320;
    D_002B6F6A = sx / 24;
    D_000E4D70 = sx % 24;
    D_002B6F68 = sy / 24;
    D_000E4D72 = sy % 24;
    D_000E6BF6 = D_000E6BF8 % 2;
    if (D_000E4D6E != p->unk_0AE) {
        D_000E4D6E = p->unk_0AE;
        changed = 1;
    }
    dx = D_000E6BF8 - oldx;
    dy = D_000E6BFC - oldy;
    ay = abs(dy);
    ax = w = abs(dx);
    if (ay > 240 || ax > 300 || changed != 0) {
        func_000A73D0();
        func_000A72F0();
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
    } else if (dy == 0 && dx < 0) {
        func_00027678(w);
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        if (w < 4)
            D_000E4D78 = 4;
        else
            D_000E4D78 = w;
        D_000E4D7A = 352;
        func_00016820();
    } else if (dy == 0 && dx > 0) {
        func_0002763D(ax);
        if (ax < 4)
            D_000E4D74 = 636;
        else
            D_000E4D74 = 640 - ax;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
    } else if (dy < 0 && dx == 0) {
        func_000275E7(ay);
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = ay;
        func_00016820();
    } else if (dy > 0 && dx == 0) {
        func_000275A9(ay);
        D_000E4D74 = 0;
        D_000E4D76 = 352 - ay;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
    } else if (dy < 0 && dx > 0) {
        func_000276CD(ax, ay);
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = ay;
        func_00016820();
        if (ax < 4)
            D_000E4D74 = 636;
        else
            D_000E4D74 = 640 - ax;
        D_000E4D76 = ay;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
    } else if (dy < 0 && dx < 0) {
        func_0002772F(ax, ay);
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = ay;
        func_00016820();
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        if (ax < 4)
            D_000E4D78 = 4;
        else
            D_000E4D78 = ax;
        D_000E4D7A = 352;
        func_00016820();
    } else if (dy > 0 && dx > 0) {
        func_00027793(ax, ay);
        if (ax < 4)
            D_000E4D74 = 636;
        else
            D_000E4D74 = 640 - ax;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
        D_000E4D74 = 0;
        D_000E4D76 = 352 - ay;
        D_000E4D78 = 640 - ax;
        D_000E4D7A = 352;
        func_00016820();
    } else if (dy > 0 && dx < 0) {
        func_000277DD(ax, ay);
        D_000E4D74 = 0;
        D_000E4D76 = 352 - ay;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        if (ax < 4)
            D_000E4D78 = 4;
        else
            D_000E4D78 = ax;
        D_000E4D7A = 352 - ay;
        func_00016820();
    }
    func_0001C250();
    func_0005CA80();
    func_00019FA0();
    if (D_000E6C18 > 0)
        func_0001B9F0();
    else
        D_000E6C20 = 0;
    func_0001C100(D_000E6C1A);
    func_00017630();
    D_000E4D74 = 0;
    D_000E4D76 = 0;
    D_000E4D78 = 640;
    D_000E4D7A = 352;
    func_00026197();
}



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



extern short *D_000E6C1C;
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
