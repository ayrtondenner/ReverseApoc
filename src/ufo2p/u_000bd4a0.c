/*
 * src/ufo2p/u_000bd4a0.c: translation unit u_000bd4a0 of UFO2P.EXE, 0x000BD4A0..0x000BFF90 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000bd4a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_02BE {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ char text[0x13];
    /* 0x015 */ u8 active;
    /* 0x016 */ u8 pad_16[0x2A8];
}; /* size: 0x2BE */

struct unk_0018 {
    /* 0x000 */ u8 pad_000[0x14];
    /* 0x014 */ s32 unk_14;
    /* 0x018 */ u8 pad_018[0x114];
    /* 0x12C */ s32 unk_12C;
    /* 0x130 */ s32 unk_130;
}; /* size: 0x18 */

struct unk_000C {
    /* 0x00 */ u8 pad_00[8];
    /* 0x08 */ s32 unk_08;
}; /* size: 0x0C */

extern struct unk_02BE D_000D942E[];
extern struct unk_0018 *D_00182D78;
extern struct unk_000C *D_0017FB4C;
extern int *D_00182D5C;
extern int D_00182CB0;
extern int D_00182DEC;
extern char D_000D46CC[];
extern char D_000D46E4[];
extern char D_000D46E8[];
extern char D_000D46F0[];
extern char D_00249778[];
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern s16 D_000D4D14;
extern s32 D_0013B3AC;
extern s32 D_0013B3B0[];
extern s32 D_0013B3D0[];
extern s32 D_0013B3F0[];
extern s32 D_0013B8C4;

int sprintf(char *s, const char *fmt, ...);
void func_00016864(void);
void func_0001695B(void);
void func_000178EE(int a, int b, int c, int d);
void func_00018A00(char *name);
/* No parameter list: func_000BD4A0 passes the text as an int, func_000BE130 as a char *. */
void func_00027020();
void func_0002E430(void);
void func_0002E470(int a);
void func_0002E640(int x0, int y0, int x1, int y1, int a, int *b, int c,
                   void (*fn)(void), int d);
void func_0002F220(void);
void func_0005E430(s16 arg0);
s32 func_0005F110(s16 a, s16 kind);
s32 func_0005F290(s16 a);
s32 func_0005F320(s16 a);
int func_00063800(int a, int b);
void func_00091730(struct unk_02BE *p, int x, int y);
signed char func_000B7800(char *name);
void func_000BE0E0(void);
void func_000BE130(void);
void func_000BE270(void);
void func_000BE280(int a);
void func_000BEFB0(void);

void func_000BD4A0(int arg0)
{
    int i;
    struct unk_02BE *p;
    int x;
    int y;

    func_0002E430();
    func_0002F220();
    func_0002E470(D_00182CB0);
    func_00018A00(D_000D46CC);
    func_0005E430(3);
    D_000D4CD6 = 0;
    D_000D4CDA = 640;
    D_000D4CD8 = 0;
    D_000D4CDC = 480;
    D_000D4D14 = 320;
    func_00027020(func_00063800(0x25, 0x2a), 0xe6, 0x140, 6, 2);
    for (i = 0, p = D_000D942E; i < 8; i++, p++) {
        if (p->active) {
            x = (i % 4) * 36 + 24;
            y = (i / 4) * 36 + 53;
            func_00091730(p, x, y);
            func_0002E640(x, y, x + 32, y + 32, 0, 0, 0, func_000BE0E0, 0);
        }
    }
    D_000D4CD6 = 572;
    D_000D4CDA = 640;
    D_000D4CD8 = 9;
    D_000D4CDC = 25;
    sprintf(D_00249778, D_000D46E4, D_0017FB4C->unk_08);
    func_00027020((int)D_00249778, 0, 572, 9, 0);
    func_0001695B();
    func_000178EE(D_00182CB0, D_00182DEC, 480, 160);
    if (arg0) {
        for (i = 0, p = D_000D942E; i < 8; i++, p++) {
            if (p->active) {
                D_0013B3F0[i] = func_0005F110(i, 30) + func_0005F110(i, 31);
                D_0013B3D0[i] = D_0013B3B0[i] =
                    D_0013B3F0[i] - func_0005F290(i) - func_0005F320(i);
            }
        }
        D_0013B3AC = D_0013B8C4 = 0;
    }
    func_00016864();
    func_000BE130();
    func_000BEFB0();
    func_0002E640(602, 443, 636, 477, 0, D_00182D5C + D_00182D78->unk_14,
                  func_000B7800(D_000D46E8), func_000BE270, 0);
    func_0002E640(602, 443, 636, 477, 0, D_00182D5C + D_00182D78->unk_14,
                  func_000B7800(D_000D46F0), func_000BE270, 0);
    func_000BE280(2);
}

INCLUDE_ASM(func_000BDA80);
INCLUDE_ASM(func_000BDDC0);
INCLUDE_ASM(func_000BE0E0);

struct unk_002E {
    /* 0x00 */ u8 pad_00[0x2E];
}; /* size: 0x2E */

extern int D_0013B8C0;
extern int D_0013B8C8;
extern int D_0013B8CC;
extern int D_0013B8D0;
extern int D_0013B8D4;
extern int D_0013B8D8[];
extern struct unk_002E *D_0013B900[];
extern struct unk_002E D_00170CD0[];
extern int D_002497C8[];
extern char D_000D46F8[];
extern u16 hover_info_changed;
extern s16 D_00183A80;

void *memcpy(void *dst, const void *src, unsigned int n);
#pragma intrinsic(memcpy)
void func_000134C0(void);
void func_000181A6(short x, short y, short w, short h);
void func_0002E540(void);
void func_0002EA00(void);
void func_0002EEB0(void);
void func_0002F510(struct unk_002E *p);
int func_0002FAF0(void);
void func_0005EDF0(void);
s16 func_00088720(int a, char *b, int c, int d, int e, int f);
void func_000B5E30(void);
void func_000B5FD0(void);
void func_000BDA80(int a);
void func_000BDDC0(void);
void func_000BEAC0(int a);
void func_000BF230(void);

void func_000BD760(int arg0)
{
    int i;
    int hit;
    int last;

    for (;;) {
        D_0013B8C0 = arg0;
        func_000BDDC0();
        func_000BD4A0(1);
        D_0013B8C8 = 0;
        D_0013B8CC = 0;
        last = 0;
        hover_info_changed = 0;
        do {
            int old;

            old = D_0013B8C4;
            memcpy(D_002497C8, D_0013B8D8, 40);
            func_000134C0();
            func_0002EA00();
            hit = func_0002FAF0();
            for (i = 0; i < D_0013B8D4; i++) {
                if (D_0013B900[i] - D_00170CD0 == hit - 1 || D_0013B8D8[i] != D_002497C8[i]) {
                    func_000BEAC0(i);
                }
            }
            if (D_0013B8C4 != old) {
                func_000BE280(1);
            } else if (hit == 1) {
                func_0002F510(D_00170CD0);
                D_000D4CD6 = 562;
                D_000D4CDA = 592;
                D_000D4CD8 = 181;
                D_000D4CDC = 465;
                func_0001695B();
            }
            func_000BDA80(0);
            if (hover_info_changed != last) {
                hover_info_changed = 0;
                D_000D4CD6 = 0;
                D_000D4CDA = 640;
                D_000D4CD8 = 0;
                D_000D4CDC = 480;
                func_000181A6(0, 0, 640, 181);
                func_000181A6(0, 181, 213, 465);
                func_000181A6(562, 181, 640, 465);
                func_000181A6(0, 465, 640, 480);
                func_000BE130();
                func_000BEFB0();
                func_000BE280(0);
                func_000BDA80(1);
                func_0002E540();
                D_000D4CD6 = 0;
                D_000D4CDA = 640;
                D_000D4CD8 = 0;
                D_000D4CDC = 480;
                func_0002EEB0();
                func_00016864();
                last = hover_info_changed;
            }
            hover_info_changed = 0;
            func_000B5E30();
            func_000B5FD0();
        } while (!D_0013B8CC);
        if (D_0013B8D0) {
            if (func_00088720(func_00063800(0x25, 0x17E), D_000D46F8, func_00063800(0x26, 0xB),
                              func_00063800(0x26, 0xC), 320, 240) == 1) {
                func_000BF230();
                break;
            }
        } else {
            if (D_0013B8C8) {
                if (func_00088720(func_00063800(0x25, 0x17E), D_000D46F8, func_00063800(0x26, 0xB),
                                  func_00063800(0x26, 0xC), 320, 240) == 1) {
                    func_000BF230();
                }
            }
            break;
        }
    }
    func_0005EDF0();
    func_0005E430(1);
    hover_info_changed = 1;
    D_00183A80 = 1;
}

void func_0006B8B0(short x, short y, int w, int h, int e);

void func_000BE130(void)
{
    D_000D4CD6 = 0x16;
    D_000D4CDA = 0xA6;
    D_000D4CD8 = 0x33;
    D_000D4CDC = 0x7B;
    func_000181A6(0x16, 0x33, 0xA6, 0x7B);
    func_0006B8B0(D_0013B8C0 % 4 * 36 + 0x16, D_0013B8C0 / 4 * 36 + 0x33, 0x24, 0x24, -4);
    func_0001695B();
    D_000D4CD6 = 0xF;
    D_000D4CDA = 0xAD;
    D_000D4CD8 = 0x7D;
    D_000D4CDC = 0x8C;
    func_000181A6(0xF, 0x7D, 0xAD, 0x8C);
    D_000D4D14 = 0x5E;
    func_00027020(D_000D942E[D_0013B8C0].text, 0, 0x5E, 0x7D, 0);
    func_0001695B();
}

extern int D_0013B8CC;

void func_000BE270(void)
{
    D_0013B8CC = 1;
}

INCLUDE_ASM(func_000BE280);
struct unk_0017 {
    /* 0x00 */ u8 pad_00[0xA];
    /* 0x0A */ s32 unk_0A;
    /* 0x0E */ s32 unk_0E;
    /* 0x12 */ s32 unk_12;
    /* 0x16 */ s8 unk_16;
};
extern char D_002497F0[];
extern char D_000D4708[];
extern s16 D_000D4D18;
char *itoa(int value, char *buf, int radix);
void func_0007B2E7(int *a, int x, u16 y);

void func_000BE960(struct unk_0017 *arg0, int arg1)
{
    int a;
    int b;

    a = arg0->unk_0E / arg0->unk_16;
    b = arg0->unk_12 / arg0->unk_16;
    itoa(a, D_002497F0, 10);
    D_000D4D18 = 0x100;
    func_00027020(D_002497F0, 0, 0x100, (s16)(arg1 + 0x17), 0);
    if (a == b) {
        func_0007B2E7(D_00182D5C + D_00182D78->unk_12C, 0x112, arg1 + 0x16);
    } else {
        sprintf(D_002497F0, D_000D4708, a - b);
        D_000D4D18 = 0x121;
        func_00027020(D_002497F0, 0, 0x121, (s16)(arg1 + 0x17), 0);
    }
    itoa(arg0->unk_0A, D_002497F0, 10);
    D_000D4D18 = 0x224;
    func_00027020(D_002497F0, 0, 0x224, (s16)(arg1 + 0x18), 0);
    func_0007B2E7(D_00182D5C + D_00182D78->unk_130, 0x1E3, arg1 + 0x17);
}

INCLUDE_ASM(func_000BEAC0);
INCLUDE_ASM(func_000BEFB0);
INCLUDE_ASM(func_000BF230);
INCLUDE_ASM(func_000BF344);
INCLUDE_ASM(func_000BF370);
INCLUDE_ASM(func_000BF3F0);
INCLUDE_ASM(func_000BF460);
INCLUDE_ASM(func_000BF520);
INCLUDE_ASM(func_000BF630);
INCLUDE_ASM(func_000BF780);
INCLUDE_ASM(func_000BF850);
INCLUDE_ASM(func_000BF890);
INCLUDE_ASM(func_000BF8E0);
INCLUDE_ASM(func_000BFA20);
INCLUDE_ASM(func_000BFBA0);
INCLUDE_ASM(func_000BFDC0);
INCLUDE_ASM(func_000BFEF0);
