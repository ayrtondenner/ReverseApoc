/*
 * src/ufo2p/u_00071740.c: translation unit u_00071740 of UFO2P.EXE, 0x00071740..0x00072DF0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00071740`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern char D_00160FDA[];
extern char D_00161104[];
extern char D_0016114C[];
extern u8 D_000D5060;
extern void (*D_001392B4)(void);
extern void func_000738F0(void);

void func_00071940(void)
{
    u8 mode;
    u8 cur;
    s32 i;

    mode = D_000D5060;
    for (i = 0; i < 0xC4E0; i += 0x276) {
        if (*(s16 *)(D_00160FDA + i) != -1 && *(s16 *)(D_00161104 + i) == 0) {
            cur = *(u8 *)(D_0016114C + i);
            if (cur == mode) {
                D_001392B4 = func_000738F0;
                break;
            }
        }
    }
    D_000D5060 = mode;
}

INCLUDE_ASM(func_00071CB0);
INCLUDE_ASM(func_00071CE0);
extern char D_00170998[];
extern s32 D_001A44CC;
extern s32 D_001A44D0;
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
void func_000880F0(char *p, s32 a);
void func_00088150(char *p);
void func_000881C0(char *p);
void func_00016F03(void);
void func_00016864(void);
void func_00071CE0(void);
void func_00072360(void);
void func_00072850(void);
void func_000B8770(void);
void func_000B8B00(s32 a, s32 b);
void func_000B87F0(s32 a, s32 b, s32 c, s32 d);
s32 func_000B9340(s32 a);
void func_000181A6(s32 a, s32 b, s32 c, s32 d);
void func_0002E540(void);
void func_0001695B(void);
void func_00071990(s32 a);
void func_0002F720();
extern s32 D_001392B0;
extern u8 D_001392B8;
extern s32 D_00248DAC;
void func_0002EA00(void);
s32 func_0002FAF0(void);
void func_000B87C0(void);

void func_00071E80(void)
{
    s32 old;
    s32 redraw;
    s32 busy;

    old = D_001A44CC;
    redraw = 0;
    busy = func_000B9340(old);
    func_0001695B();
    if (busy == 0) {
        func_0002EA00();
        redraw = func_0002FAF0();
    }
    if (D_001392B0 != 0) {
        D_001A44CC += D_001392B0;
        if (D_001A44CC < 0) {
            D_001A44CC = 0;
        }
        if (D_001A44CC > D_00248DAC) {
            D_001A44CC = D_00248DAC;
        }
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_000181A6(0x221, 0x7B, 0x237, 0x1BD);
        func_0002E540();
        func_0002F720();
    }
    if (old != D_001A44CC || redraw != 0) {
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_0001695B();
    }
    if (D_001392B8 != 0) {
        func_000B87C0();
        func_000B8770();
        func_000B8B00(D_001A44D0, 1);
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_000181A6(0x221, 0x7B, 0x237, 0x1BD);
        func_000B87F0(0x34, 0x75, 0x212, 0x1CD);
        func_00072850();
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_0001695B();
        D_001392B8 = 0;
    }
    if (D_001392B4 != 0 && D_001392B4 != (void (*)(void))func_00071990) {
        func_000881C0(D_00170998);
        func_000B87C0();
        D_001392B4();
        D_001392B4 = 0;
        func_000880F0(D_00170998, 0);
        func_00016F03();
        func_00016864();
        func_00071CE0();
        func_00072360();
        func_00072850();
        func_000B8770();
        func_000B8B00(D_001A44D0, 1);
        func_000B87F0(0x34, 0x75, 0x212, 0x1CD);
        func_000B9340(D_001A44CC);
        func_00016864();
        func_00088150(D_00170998);
    }
}

extern s16 D_000D4D7C;
void func_00071CB0(void);
void func_000724B0(void);
void func_00072AA0(void);
void func_000B8BE0(s32 a);
void func_00071AF0(void);

void func_000720F0(void)
{
    s32 old;
    s32 changed;
    s32 busy;

    old = D_001A44CC;
    changed = 0;
    busy = func_000B9340(old);
    func_0001695B();
    if (busy == 0) {
        func_0002EA00();
        changed = func_0002FAF0();
    }
    if (D_001392B0 != 0) {
        D_001A44CC += D_001392B0;
        if (D_001A44CC < 0) {
            D_001A44CC = 0;
        }
        if (D_001A44CC > D_00248DAC) {
            D_001A44CC = D_00248DAC;
        }
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_000181A6(0x221, 0x7B, 0x237, 0x1BD);
        func_0002E540();
        func_0002F720();
    }
    if (old != D_001A44CC || changed != 0) {
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_0001695B();
    }
    if (D_001392B8 != 0) {
        func_000B87C0();
        func_000B8770();
        func_000B8BE0(D_000D4D7C);
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_000181A6(0x221, 0x7B, 0x237, 0x1BD);
        func_000B87F0(0x34, 0x75, 0x212, 0x1CD);
        func_00072AA0();
        D_000D4CD6 = 0x221;
        D_000D4CDA = 0x237;
        D_000D4CD8 = 0x7B;
        D_000D4CDC = 0x1BD;
        func_0001695B();
        D_001392B8 = 0;
    }
    if (D_001392B4 != 0 && D_001392B4 != func_00071AF0) {
        func_000881C0(D_00170998);
        func_000B87C0();
        D_001392B4();
        D_001392B4 = 0;
        func_000880F0(D_00170998, 0);
        func_00016F03();
        func_00016864();
        func_00071CB0();
        func_000724B0();
        func_000B8770();
        func_000B8BE0(D_000D4D7C);
        func_000B87F0(0x34, 0x75, 0x212, 0x1CD);
        func_00072AA0();
        func_000B9340(D_001A44CC);
        func_00016864();
        func_00088150(D_00170998);
    }
}

INCLUDE_ASM(func_00072360);
INCLUDE_ASM(func_000724B0);
void func_00071900(void);
struct unk_007C {
    /* 0x000 */ s32 field_00;
    /* 0x004 */ s32 field_04;
    /* 0x008 */ u8 pad_008[0x8];
    /* 0x010 */ s32 field_10;
    /* 0x014 */ s32 field_14;
    /* 0x018 */ u8 pad_018[0x18];
    /* 0x030 */ s32 unk_30;
    /* 0x034 */ s32 unk_34;
    /* 0x038 */ u8 pad_038[0x3C];
    /* 0x074 */ s32 field_74;
    /* 0x078 */ s32 field_78;
};
extern char D_000D26E8[];
extern char D_000D26F0[];
extern char D_000D26F8[];
extern char D_000D26FC[];
extern s32 D_00182CB0;
extern s32 *D_00182D5C;
extern struct unk_007C *D_00182D78;
void func_0002E430(void);
void func_0002F220(void);
void func_0002E470(s32 a);
s32 func_0002E640(s32 x1, s32 y1, s32 x2, s32 y2, s32 *a5, s32 *a6, s32 a7, void (*a8)(void), s32 a9);
void func_0002F7F0(s32 a, s32 b, s32 *c, s32 d, s32 e, s32 *f);
char *func_00063800(s32 a, s32 b);
s8 func_000B7800(char *s);
void func_00071450(void);

void func_00072850(void)
{
    s32 a;
    s32 b;

    D_000D4CD6 = 0x221;
    D_000D4CDA = 0x237;
    D_000D4CD8 = 0x7B;
    D_000D4CDC = 0x1BD;
    func_000181A6(0x221, 0x7B, 0x237, 0x1BD);
    func_0002E430();
    func_0002F220();
    func_0002E470(D_00182CB0);
    func_0002E640(0x25A, 0x1BB, 0x280, 0x1E0, 0, D_00182D5C + D_00182D78->field_14,
                  func_000B7800(D_000D26E8), func_00071450, 0);
    func_0002E640(0x25A, 0x1BB, 0x280, 0x1E0, 0, D_00182D5C + D_00182D78->field_14,
                  func_000B7800(D_000D26F0), func_00071450, 0);
    func_0002E640(0x25A, 0x28, 0x280, 0x4F, 0, D_00182D5C + D_00182D78->field_74,
                  0, func_00071900, (int)func_00063800(0x26, 0x4B));
    func_0002E640(0x25A, 0x50, 0x280, 0x77, 0, D_00182D5C + D_00182D78->field_78,
                  0, func_00071940, (int)func_00063800(0x26, 0x42));
    a = func_0002E640(0x21E, 0x63, 0x234, 0x7B, 0, D_00182D5C + D_00182D78->field_04,
                      func_000B7800(D_000D26F8), 0, 0);
    b = func_0002E640(0x21E, 0x1BD, 0x234, 0x1D3, 0, D_00182D5C + D_00182D78->field_00,
                      func_000B7800(D_000D26FC), 0, 0);
    func_0002F7F0(a, b, D_00182D5C + D_00182D78->field_10, 0, D_00248DAC, &D_001A44CC);
}

void func_00071460(void);
void func_00071740(void);

void func_00072AA0(void)
{
    s32 a;
    s32 b;

    D_000D4CD6 = 0x221;
    D_000D4CDA = 0x237;
    D_000D4CD8 = 0x7B;
    D_000D4CDC = 0x1BD;
    func_000181A6(0x221, 0x7B, 0x237, 0x1BD);
    func_0002E430();
    func_0002F220();
    func_0002E470(D_00182CB0);
    func_0002E640(0x25A, 0x28, 0x280, 0x50, 0, D_00182D5C + D_00182D78->unk_34, 0, func_00071460, (int)func_00063800(0x26, 0x75));
    func_0002E640(0x25A, 0x50, 0x280, 0x78, 0, D_00182D5C + D_00182D78->unk_30, 0, func_00071740, (int)func_00063800(0x26, 0x76));
    func_0002E640(0x25A, 0x78, 0x280, 0x9F, 0, D_00182D5C + D_00182D78->field_74, 0, func_00071900, (int)func_00063800(0x26, 0x4B));
    func_0002E640(0x25A, 0xA0, 0x280, 0xC7, 0, D_00182D5C + D_00182D78->field_78, 0, func_00071940, (int)func_00063800(0x26, 0x42));
    func_0002E640(0x25A, 0x1BB, 0x280, 0x1E0, 0, D_00182D5C + D_00182D78->field_14, func_000B7800(D_000D26E8), func_00071450, 0);
    func_0002E640(0x25A, 0x1BB, 0x280, 0x1E0, 0, D_00182D5C + D_00182D78->field_14, func_000B7800(D_000D26F0), func_00071450, 0);
    a = func_0002E640(0x21E, 0x63, 0x234, 0x7B, 0, D_00182D5C + D_00182D78->field_04, func_000B7800(D_000D26F8), 0, 0);
    b = func_0002E640(0x21E, 0x1BD, 0x234, 0x1D3, 0, D_00182D5C + D_00182D78->field_00, func_000B7800(D_000D26FC), 0, 0);
    func_0002F7F0(a, b, D_00182D5C + D_00182D78->field_10, 0, D_00248DAC, &D_001A44CC);
}

INCLUDE_ASM(func_00072DB0);

extern s32 D_001A44D4;
extern volatile s16 D_00183AF2;
extern s16 hover_info_changed;
extern s16 D_00183A80;
extern s32 D_000D4D5C;
void func_000B7F30(void);
void func_000B5E30(void);
void func_000B5FD0(void);
void func_000135A0(void);
void func_000134C0(void);
void func_00071E80(void);
void func_0002EEB0(void);

void func_00071990(s32 a)
{
    D_001A44D0 = a;
    func_000880F0(D_00170998, 0);
    func_000B7F30();
    func_00016F03();
    func_00016864();
    func_00071CE0();
    func_00072360();
    func_00072850();
    func_000B8770();
    func_000B8B00(D_001A44D0, 1);
    func_000B87F0(0x34, 0x75, 0x212, 0x1cd);
    func_000B9340(D_001A44CC);
    func_00016864();
    func_00088150(D_00170998);
    D_001A44D4 = 0;
    while (D_00183AF2 != 0) {
        func_000B5E30();
        func_000B5FD0();
    }
    func_000135A0();
    do {
        func_000134C0();
        func_00071E80();
        if (hover_info_changed != 0) {
            hover_info_changed = 0;
            D_000D4CD6 = 0;
            D_000D4CDA = 0x280;
            D_000D4CD8 = 0x17c;
            D_000D4CDC = 0x1e0;
            func_000181A6(0, 0x17c, 0x280, 0x1e0);
            func_0002E540();
            func_0002EEB0();
            func_0001695B();
        }
        func_000B5E30();
        func_000B5FD0();
    } while (D_001A44D4 == 0);
    func_000881C0(D_00170998);
    func_00016F03();
    func_00016864();
    hover_info_changed = 1;
    D_00183A80 = 1;
    D_000D4D5C = 0;
}

extern char D_001715FC[];
extern char *D_0018276C;
extern char *D_001A44D8;
void *memset();
void func_000720F0(void);

void func_00071AF0(void)
{
    D_001A44D8 = D_0018276C + D_000D4D7C * 0xE2;
    D_001A44CC = 0;
    memset(D_001715FC, 0, 0xB4);
    func_000B7F30();
    func_000880F0(D_00170998, 0);
    func_00016F03();
    func_00016864();
    func_00071CB0();
    func_000724B0();
    func_000B8770();
    func_000B8BE0(D_000D4D7C);
    func_000B87F0(0x34, 0x75, 0x212, 0x1CD);
    func_00072AA0();
    func_000B9340(D_001A44CC);
    func_00016864();
    func_00088150(D_00170998);
    D_001A44D4 = 0;
    while (D_00183AF2 != 0) {
        func_000B5E30();
        func_000B5FD0();
    }
    func_000135A0();
    do {
        func_000134C0();
        func_000720F0();
        if (hover_info_changed != 0) {
            hover_info_changed = 0;
            D_000D4CD6 = 0x21C;
            D_000D4CDA = 0x280;
            D_000D4CD8 = 0x24;
            D_000D4CDC = 0xE6;
            func_000181A6(0x21C, 0x24, 0x280, 0xE6);
            func_0002E540();
            func_0002F720();
            D_000D4CD6 = 0x21C;
            D_000D4CDA = 0x280;
            D_000D4CD8 = 0x24;
            D_000D4CDC = 0xE6;
            func_0002EEB0();
            func_0001695B();
        }
        func_000B5E30();
        func_000B5FD0();
    } while (D_001A44D4 == 0);
    func_000881C0(D_00170998);
    func_00016F03();
    func_00016864();
    hover_info_changed = 1;
    D_00183A80 = 1;
    D_000D4D5C = 0;
}

/* 20 records of 0x10 bytes: a dword at 0x0016EF42 and a byte at 0x0016EF46 each. */
extern u8 D_0016EF46[];
extern s32 D_0016EF42[];

/* 180 records of 0xCE bytes; the flag fields are read at +0x21, +0x23 and +0x7D. */
extern u8 slot_table_records[];
void func_00080A10(void);

void func_00071900(void)
{
    s16 i;
    u8 *rec;

    i = 0;
    rec = slot_table_records;
    do {
        if (rec[0x21] == 0 && rec[0x23] < 4 && (s8)rec[0x7D] != -1) {
            D_001392B4 = func_00080A10;
            return;
        }
        i++;
        rec += 0xCE;
    } while (i < 0xB4);
}

void func_00072D80(void)
{
    s16 i;

    i = 0;
    do {
        D_0016EF46[i * 16] = 0;
        D_0016EF42[i * 4] = 0;
        i++;
    } while (i < 20);
}

extern char D_000D26CC[];
extern s32 D_000D4CBC;
s16 func_000731D0(void);
void func_00088CD0(char *a, char *b, char *c, s32 d, s32 e);
int func_00070B70(int index);
void func_000ACB00(s32 a, s32 b, s32 c, s32 d);

/* The bytes do not show a result: EAX holds whatever the last callee left. */
void func_00071740(void)
{
    if (func_000731D0() == 0) {
        func_00088CD0(func_00063800(0x13, 0xA), func_00063800(0x14, 0xA),
                      func_00063800(0x26, 1), 0x140, 0xF0);
        func_00071CB0();
        func_000724B0();
        func_000B8770();
        func_000B8BE0(D_000D4D7C);
        func_000B87F0(0x34, 0x75, 0x212, 0x1CD);
        func_00072AA0();
        func_000B9340(D_001A44CC);
        func_00016864();
        return;
    }
    if (func_00070B70(D_000D4D7C) != 0 && D_000D5060 == 0) {
        func_00088CD0(func_00063800(0x25, 0x174), D_000D26CC,
                      func_00063800(0x26, 1), 0x140, 0xF0);
        *(s16 *)(D_001A44D8 + 0xBC) = 0;
        func_00071CB0();
        func_000724B0();
        func_000B8770();
        func_000B8BE0(D_000D4D7C);
        func_000B87F0(0x34, 0x75, 0x212, 0x1CD);
        func_00072AA0();
        func_000B9340(D_001A44CC);
        func_00016864();
        return;
    }
    if (*(D_0018276C + D_000D4D7C * 0xE2 + 0xC8) != 0) {
        if (D_000D5060 != 0) {
            func_000ACB00(D_000D4D7C, 0, -1, -1);
        } else {
            func_000ACB00(D_000D4D7C, 3, -1, -1);
        }
        if (D_000D4CBC != 0) {
            D_001A44D4 = 1;
        }
    }
}
