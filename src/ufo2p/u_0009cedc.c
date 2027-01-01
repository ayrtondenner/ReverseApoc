/*
 * src/ufo2p/u_0009cedc.c: translation unit u_0009cedc of UFO2P.EXE, 0x0009CEDC..0x000A2BC0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0009cedc`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0009CEDC);
INCLUDE_ASM(func_0009D1DB);
INCLUDE_ASM(func_0009D1FC);
INCLUDE_ASM(func_0009D21D);
INCLUDE_ASM(func_0009D23E);
INCLUDE_ASM(func_0009D25F);
INCLUDE_ASM(func_0009D280);
INCLUDE_ASM(func_0009D2A1);
INCLUDE_ASM(func_0009D2C2);
INCLUDE_ASM(func_0009D2E3);
INCLUDE_ASM(func_0009D304);
INCLUDE_ASM(func_0009D325);
INCLUDE_ASM(func_0009D346);
INCLUDE_ASM(func_0009D367);
INCLUDE_ASM(func_0009D388);
INCLUDE_ASM(func_0009D397);
INCLUDE_ASM(func_0009D3AC);
INCLUDE_ASM(func_0009D3DB);
INCLUDE_ASM(func_0009E0C0);
INCLUDE_ASM(func_0009E3A0);
INCLUDE_ASM(func_0009E890);
INCLUDE_ASM(func_0009F630);
INCLUDE_ASM(func_0009F820);
INCLUDE_ASM(func_0009F880);
struct unk_02BE {
    /* 0x000 */ s16 index;
    /* 0x002 */ u8 pad_002[0x13];
    /* 0x015 */ s8 active;
    /* 0x016 */ u8 pad_016[0x2A8];
};
extern struct unk_02BE D_000D942E[];
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern s16 D_000D4D14;
extern s32 D_0012ED84;
void func_0001695B(void);
void func_000181A6(s16 x, s16 y, s16 w, s16 h);
void func_00027020(int text, int color, int x, int y, int font);
void func_0006B8B0(s16 x, s16 y, s32 w, s32 h, s32 e);

void func_0009F8E0(void)
{
    D_000D4CD6 = 0x16;
    D_000D4CDA = 0xA6;
    D_000D4CD8 = 0x33;
    D_000D4CDC = 0x7B;
    func_000181A6(0x16, 0x33, 0xA6, 0x7B);
    func_0006B8B0(D_0012ED84 % 4 * 36 + 0x16, D_0012ED84 / 4 * 36 + 0x33, 0x24, 0x24, -4);
    func_0001695B();
    D_000D4CD6 = 0xF;
    D_000D4CDA = 0xAD;
    D_000D4CD8 = 0x7D;
    D_000D4CDC = 0x8C;
    func_000181A6(0xF, 0x7D, 0xAD, 0x8C);
    D_000D4D14 = 0x5E;
    func_00027020((int)D_000D942E[D_0012ED84].pad_002, 0, 0x5E, 0x7D, 0);
    func_0001695B();
}

extern s32 D_0012ED88;

void func_0009FA20(void)
{
    D_000D4CD6 = 0x1AD;
    D_000D4CDA = 0x23D;
    D_000D4CD8 = 0x33;
    D_000D4CDC = 0x7B;
    func_000181A6(0x1AD, 0x33, 0x23D, 0x7B);
    func_0006B8B0(D_0012ED88 % 4 * 36 + 0x1AD, D_0012ED88 / 4 * 36 + 0x33, 0x24, 0x24, -4);
    func_0001695B();
    D_000D4CD6 = 0x1A6;
    D_000D4CDA = 0x244;
    D_000D4CD8 = 0x7D;
    D_000D4CDC = 0x8C;
    func_000181A6(0x1A6, 0x7D, 0x244, 0x8C);
    D_000D4D14 = 0x1F5;
    func_00027020((int)(char *)D_000D942E[D_0012ED88].pad_002, 0, 0x1F5, 0x7D, 0);
    func_0001695B();
}

INCLUDE_ASM(func_0009FB60);
INCLUDE_ASM(func_0009FDF0);
extern int D_0012ED98;

void func_000A0160(void)
{
    D_0012ED98 = 1;
}

INCLUDE_ASM(func_000A0170);
struct unk_0017 {
    /* 0x00 */ u8 pad_00[0xE];
    /* 0x0E */ s32 unk_0E;
    /* 0x12 */ s32 unk_12;
    /* 0x16 */ s8 unk_16;
};
struct unk_0018 {
    /* 0x000 */ u8 pad_000[0x14];
    /* 0x014 */ s32 unk_14;
    /* 0x018 */ u8 pad_018[0xA8];
    /* 0x0C0 */ s32 unk_C0;
    /* 0x0C4 */ u8 pad_0C4[0x34];
    /* 0x0F8 */ s32 unk_F8;
};
extern char D_000D3138[];
extern s16 D_000D4D18;
extern int *D_00182D5C;
extern struct unk_0018 *D_00182D78;
extern char D_001A9DC8[];
char *itoa(int, char *, int);
int sprintf(char *s, const char *fmt, ...);
void func_0007B2E7(s32 *, s32, u16);

void func_000A0880(struct unk_0017 *a, struct unk_0017 *b, s32 y)
{
    s32 a0;
    s32 b0;
    s32 a1;
    s32 b1;

    a0 = a->unk_0E / a->unk_16;
    b0 = b->unk_0E / b->unk_16;
    a1 = a->unk_12 / a->unk_16;
    b1 = b->unk_12 / b->unk_16;
    itoa(a0, D_001A9DC8, 10);
    D_000D4D18 = 0x100;
    func_00027020((int)D_001A9DC8, 0, (s16)(0x100), (s16)(y + 0x17), 0);
    if (a0 == a1) {
        func_0007B2E7(&D_00182D5C[D_00182D78->unk_C0], 0x111, y + 0x18);
    } else {
        sprintf(D_001A9DC8, D_000D3138, a0 - a1);
        D_000D4D18 = 0x129;
        func_00027020((int)D_001A9DC8, 0, (s16)(0x129), (s16)(y + 0x17), 0);
    }
    itoa(b0, D_001A9DC8, 10);
    D_000D4D18 = 0x224;
    func_00027020((int)D_001A9DC8, 0, (s16)(0x224), (s16)(y + 0x17), 0);
    if (b0 == b1) {
        func_0007B2E7(&D_00182D5C[D_00182D78->unk_C0], 0x1E3, y + 0x18);
    } else {
        sprintf(D_001A9DC8, D_000D3138, b0 - b1);
        D_000D4D18 = 0x1FB;
        func_00027020((int)D_001A9DC8, 0, (s16)(0x1FB), (s16)(y + 0x17), 0);
    }
}

INCLUDE_ASM(func_000A0A40);
extern char D_000D313C[];
extern s32 D_0012E7B0[][4];
extern s32 D_0012E830[][4];
extern s32 D_0012E8B0[];
extern s32 D_0012ED8C;
extern char D_001A9E18[];
void func_00018005(int x1, int y1, int x2, int y2, int color);
#define SET_CLIP(x1, y1, x2, y2) \
    D_000D4CD6 = (x1);           \
    D_000D4CDA = (x2);           \
    D_000D4CD8 = (y1);           \
    D_000D4CDC = (y2)

void func_000A12B0(void)
{
    s32 used;
    s32 used2;
    s32 total;
    s32 total2;
    s32 left;
    s32 left2;

    if (D_0012E8B0[D_0012ED8C] == 0) {
        SET_CLIP(0xd6, 0x3c, 0xdc, 0x6e);
        func_000181A6(0xd6, 0x3c, 0xdc, 0x6e);
        func_0001695B();
        SET_CLIP(0xda, 0x3c, 0xdc, 0x6e);
        func_000181A6(0xda, 0x3c, 0xdc, 0x6e);
        func_0001695B();
        SET_CLIP(0xc8, 0x78, 0xec, 0x88);
        func_000181A6(0xc8, 0x78, 0xec, 0x88);
        func_0001695B();
        SET_CLIP(0x177, 0x3c, 0x17d, 0x6e);
        func_000181A6(0x177, 0x3c, 0x17d, 0x6e);
        func_0001695B();
        SET_CLIP(0x17b, 0x3c, 0x17d, 0x6e);
        func_000181A6(0x17b, 0x3c, 0x17d, 0x6e);
        func_0001695B();
        SET_CLIP(0x174, 0x78, 0x198, 0x88);
        func_000181A6(0x174, 0x78, 0x198, 0x88);
        func_0001695B();
    } else {
        SET_CLIP(0xd6, 0x3c, 0xdc, 0x6e);
        func_000181A6(0xd6, 0x3c, 0xdc, 0x6e);
        SET_CLIP(0xda, 0x3c, 0xdc, 0x6e);
        func_000181A6(0xda, 0x3c, 0xdc, 0x6e);
        SET_CLIP(0xd6, 0x3c, 0xdc, 0x6e);
        func_0007B2E7(&D_00182D5C[D_00182D78->unk_F8], 0xd6, 0x3c);
        SET_CLIP(0xda, 0x3c, 0xdc, 0x6e);
        total = D_0012E830[D_0012ED84][D_0012E8B0[D_0012ED8C]];
        used = D_0012E7B0[D_0012ED84][D_0012E8B0[D_0012ED8C]] > 0
                   ? D_0012E7B0[D_0012ED84][D_0012E8B0[D_0012ED8C]] : 0;
        left = total - used;
        if (total > 0) {
            func_00018005(D_000D4CD6, D_000D4CDC - (left * 100 + total) / (total * 2),
                          D_000D4CDA, (u32)D_000D4CDC, 0xfc);
        }
        SET_CLIP(0xd6, 0x3c, 0xdc, 0x6e);
        func_0001695B();
        SET_CLIP(0xda, 0x3c, 0xdc, 0x6e);
        func_0001695B();
        SET_CLIP(0xc8, 0x78, 0xec, 0x88);
        func_000181A6(0xc8, 0x78, 0xec, 0x88);
        if (total > 0) {
            sprintf(D_001A9E18, D_000D313C, (left * 200 + total) / (total * 2));
            func_00027020((int)D_001A9E18, 0, 0xc8, 0x78, 0);
        }
        func_0001695B();
        SET_CLIP(0x177, 0x3c, 0x17d, 0x6e);
        func_000181A6(0x177, 0x3c, 0x17d, 0x6e);
        SET_CLIP(0x17b, 0x3c, 0x17d, 0x6e);
        func_000181A6(0x17b, 0x3c, 0x17d, 0x6e);
        SET_CLIP(0x177, 0x3c, 0x17d, 0x6e);
        func_0007B2E7(&D_00182D5C[D_00182D78->unk_F8], 0x177, 0x3c);
        SET_CLIP(0x17b, 0x3c, 0x17d, 0x6e);
        total2 = D_0012E830[D_0012ED88][D_0012E8B0[D_0012ED8C]];
        used2 = D_0012E7B0[D_0012ED88][D_0012E8B0[D_0012ED8C]] > 0
                    ? D_0012E7B0[D_0012ED88][D_0012E8B0[D_0012ED8C]] : 0;
        left2 = total2 - used2;
        if (total2 > 0) {
            func_00018005(D_000D4CD6, D_000D4CDC - (left2 * 100 + total2) / (total2 * 2),
                          D_000D4CDA, (u32)D_000D4CDC, 0xfc);
        }
        SET_CLIP(0x177, 0x3c, 0x17d, 0x6e);
        func_0001695B();
        SET_CLIP(0x17b, 0x3c, 0x17d, 0x6e);
        func_0001695B();
        SET_CLIP(0x174, 0x78, 0x198, 0x88);
        func_000181A6(0x174, 0x78, 0x198, 0x88);
        if (total2 > 0) {
            sprintf(D_001A9E18, D_000D313C, (left2 * 200 + total2) / (total2 * 2));
            func_00027020((int)D_001A9E18, 0, 0x174, 0x78, 0);
        }
        func_0001695B();
    }
}

int func_00063800(int, int);
struct unk_000C {
    /* 0x00 */ s32 pad_00[2];
    /* 0x08 */ s32 key;
};
struct unk_00E2 {
    /* 0x00 */ s16 pad_00;
    /* 0x02 */ s16 unk_02;
    /* 0x04 */ s16 unk_04;
    /* 0x06 */ s16 unk_06;
    /* 0x08 */ s16 unk_08;
    /* 0x0A */ u8 pad_0A[0xD8];
};
extern s32 D_0012ED9C;
extern struct unk_000C D_0012EDA0[];
extern struct unk_00E2 *D_0018276C;
void func_00013710(void);
void func_00088CD0(s32, s32, s32, s32, s32);
s32 func_000A1B30(struct unk_000C *a, struct unk_000C *b);
void func_000A1B60(s32, s32);
void qsort(void *, u32, u32, s32 (*)(struct unk_000C *, struct unk_000C *));

extern s8 D_000D9443[][0x2BE]; /* the active byte (+0x15) of each D_000D942E record */
extern struct unk_02BE D_000DAA1E[]; /* the end of the 8 D_000D942E records */
extern char D_00170998[];
extern char D_000D3104[];
extern char D_000D311C[];
extern char D_000D3120[];
extern char D_001A9D50[];
extern char D_0012E3E8[];
extern s16 D_00183ADA;
extern int D_00182CB0;
extern int D_00182DEC;
extern struct unk_000C *D_0017FB4C;
extern s32 D_0012E730[][4];
extern s32 D_0012ED90;
void *memset(void *s, int c, u32 n);
void func_00016864(void);
void func_00016F03(void);
void func_000178EE(int a, int b, int c, int d);
void func_00018A00(char *name);
void func_0002E430(void);
void func_0002E470(int a);
void func_0002E640(int x0, int y0, int x1, int y1, int a, int *b, int c,
                   void (*fn)(void), int d);
void func_0002F220(void);
s32 func_0005EEA0(s16 a);
s32 func_0005F110(s16 a, s16 kind);
s16 func_0005F180(s16 a);
s32 func_0005F290(s16 a);
s32 func_0005F320(s16 a);
void func_000880F0(char *p, s32 a);
void func_00088150(char *p);
void func_00091730(struct unk_02BE *p, int x, int y);
void func_0009F630(void);
void func_0009F820(void);
void func_0009F880(void);
void func_0009F8E0(void);
void func_0009FA20(void);
void func_0009FB60(void);
void func_0009FDF0(int a);
void func_000A0170(int a);
void func_000A12B0(void);
signed char func_000B7800(char *name);

/* void: EAX at ret holds only the last callee's result; the callers decide. */
void func_0009DA90(int arg0)
{
    int i;
    int j;
    struct unk_02BE *p;
    int x;
    int x2;
    int y;

    func_00016F03();
    func_00016864();
    func_000880F0(D_00170998, 0);
    func_0002E430();
    func_0002F220();
    func_0002E470(D_00182CB0);
    func_00018A00(D_000D3104);
    D_000D4CD6 = 0;
    D_000D4CDA = 640;
    D_000D4CD8 = 0;
    D_000D4CDC = 480;
    D_000D4D14 = 320;
    func_00027020(func_00063800(0x19, 0), 0xe6, 0x140, 6, 2);
    for (i = 0, p = D_000D942E; i < 8; i++, p++) {
        if (p->active) {
            x = (i % 4) * 36 + 24;
            y = (i / 4) * 36 + 53;
            x2 = (i % 4) * 36 + 431;
            func_00091730(p, x, y);
            func_0002E640(x, y, x + 32, y + 32, 0, 0, 0, func_0009F820, 0);
            func_00091730(p, x2, y);
            func_0002E640(x2, y, x2 + 32, y + 32, 0, 0, 0, func_0009F880, 0);
        }
    }
    D_000D4CD6 = 572;
    D_000D4CDA = 640;
    D_000D4CD8 = 9;
    D_000D4CDC = 25;
    sprintf(D_001A9D50, D_000D311C, D_0017FB4C->key);
    func_00027020((int)D_001A9D50, 0, 572, 9, 0);
    func_0001695B();
    func_000178EE(D_00182CB0, D_00182DEC, 480, 160);
    if (arg0) {
        for (i = 0, p = D_000D942E; i < 8; i++, p++) {
            if (p->active) {
                for (j = 0; j < 4; j++) {
                    switch (j) {
                    case 1:
                        D_0012E830[i][j] = func_0005F110(i, 0x12);
                        D_0012E7B0[i][j] = D_0012E730[i][j] =
                            D_0012E830[i][j] - func_0005EEA0(i);
                        break;
                    case 2:
                        D_0012E830[i][j] = func_0005F110(i, 0x11);
                        D_0012E7B0[i][j] = D_0012E730[i][j] =
                            D_0012E830[i][j] - func_0005F180(i);
                        break;
                    case 3:
                        D_0012E830[i][j] = func_0005F110(i, 0x1e) + func_0005F110(i, 0x1f);
                        D_0012E7B0[i][j] = D_0012E730[i][j] =
                            D_0012E830[i][j] - (func_0005F290(i) + func_0005F320(i));
                        break;
                    }
                }
            }
        }
        D_0012ED84 = D_00183ADA;
        if (!D_000D9443[D_0012ED84][0]) {
            D_0012ED84 = -1;
            for (p = D_000D942E; p < D_000DAA1E; p++) {
                if (p->active) {
                    D_0012ED84 = p - D_000D942E;
                    break;
                }
            }
        }
        if (D_0012ED88 == D_0012ED84 || !D_000D9443[D_0012ED88][0]) {
            D_0012ED88 = -1;
            for (p = D_000D942E; p < D_000DAA1E; p++) {
                if (p->active && p - D_000D942E != D_0012ED84) {
                    D_0012ED88 = p - D_000D942E;
                    break;
                }
            }
        }
        D_0012ED90 = 0;
        memset(D_0012E3E8, 0, 0x24);
    }
    func_00016864();
    func_0009FDF0(1);
    func_0009F8E0();
    func_0009FA20();
    func_000A12B0();
    func_0009F630();
    func_0002E640(602, 200, 636, 234, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x89));
    func_0002E640(602, 240, 636, 274, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x8a));
    func_0002E640(602, 280, 636, 314, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x8b));
    func_0002E640(602, 320, 636, 354, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x8c));
    func_0002E640(602, 40, 636, 74, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x8d));
    func_0002E640(602, 80, 636, 114, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x8e));
    func_0002E640(602, 120, 636, 154, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x8f));
    func_0002E640(602, 160, 636, 194, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x90));
    func_0002E640(602, 360, 636, 394, 0, 0, 0, func_0009FB60, func_00063800(0x26, 0x91));
    func_0002E640(602, 443, 636, 477, 0, D_00182D5C + D_00182D78->unk_14,
                  func_000B7800(D_000D3120), func_000A0160, 0);
    func_000A0170(2);
    func_00088150(D_00170998);
}

void func_000A1990(void)
{
    struct unk_02BE *a;
    struct unk_02BE *b;
    struct unk_00E2 *pa;
    struct unk_00E2 *pb;
    struct unk_000C *pair;
    s32 count;
    s32 i;
    s32 j;
    s32 dx;
    s32 dy;

    D_0012ED9C = 0;
    count = 0;
    pair = D_0012EDA0;
    for (i = 0, a = D_000D942E; i < 8; i++, a++) {
        if (a->active) {
            for (j = i + 1, b = a + 1; j < 8; j++, b++) {
                if (b->active) {
                    pa = &D_0018276C[a->index];
                    pb = &D_0018276C[b->index];
                    dx = pa->unk_02 + pa->unk_04 - pb->unk_02 - pb->unk_04;
                    dy = pa->unk_06 + pa->unk_08 - pb->unk_06 - pb->unk_08;
                    dy = dy * dy + dx * dx;
                    pair->pad_00[0] = i;
                    pair->pad_00[1] = j;
                    pair->key = dy;
                    pair++;
                    count++;
                }
            }
        }
    }
    qsort(D_0012EDA0, count, sizeof(struct unk_000C), func_000A1B30);
    for (pair = D_0012EDA0; pair < D_0012EDA0 + count; pair++) {
        func_000A1B60(pair->pad_00[0], pair->pad_00[1]);
    }
    if (D_0012ED9C) {
        func_00013710();
        func_00088CD0(func_00063800(0x19, 0x16), func_00063800(0x19, 0x17),
                      func_00063800(0x26, 1), 0x140, 0xF0);
        func_00013710();
    }
}

/* Compares the key at +8 of both arguments: -1 if a < b, 0 if equal, else 1. */
s32 func_000A1B30(struct unk_000C *a, struct unk_000C *b)
{
    if (a->key < b->key) {
        return -1;
    }
    if (a->key == b->key) {
        return 0;
    }
    return 1;
}

INCLUDE_ASM(func_000A1B60);
INCLUDE_ASM(func_000A28C0);
INCLUDE_ASM(func_000A2B80);
