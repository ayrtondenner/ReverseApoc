/*
 * src/ufo2p/u_00071310.c: translation unit u_00071310 of UFO2P.EXE, 0x00071310..0x00071740 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00071310`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00071310);
INCLUDE_ASM(func_000713E0);
extern int D_001A44D4;

void func_00071450(void)
{
    D_001A44D4 = 1;
}

struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xbc];
    /* 0xBC */ s16 f_bc;
    /* 0xBE */ u8 pad_BE[0x0a];
    /* 0xC8 */ u8 f_c8;
    /* 0xC9 */ u8 pad_C9[0x19];
}; /* size: 0xE2 */

struct unk_001C {
    /* 0x00 */ s8 f_00;
    /* 0x01 */ u8 pad_01[0x1b];
}; /* size: 0x1C */

extern short D_000D4D7C;
extern u8 D_000D5060;
extern char D_000D26CC[];
extern int D_000D4CBC;
extern struct unk_00E2 *D_0018276C;
extern struct unk_00E2 *D_001A44D8;
extern struct unk_001C D_0016EC28[];
extern int D_001A44CC;

short func_000731D0(void);
char *func_00063800(int a, int b);
int func_00088CD0(char *a, char *b, char *c, int d, int e);
int func_00070B70(int index);
void func_00071CB0(void);
void func_000724B0(void);
void func_000B8770(void);
void func_000B8BE0(int a);
void func_000B87F0(int a, int b, int c, int d);
void func_00072AA0(void);
void func_000B9340(int a);
void func_00016864(void);
short func_000940E0(signed char v);
void func_000ACB00(int a, int b, int c, int d);
void func_00073210(struct unk_00E2 *p);

void func_00071460(void)
{
    int a;
    int b;

    if (!func_000731D0()) {
        func_00088CD0(func_00063800(0x13, 0xa), func_00063800(0x14, 0xa), func_00063800(0x26, 1), 0x140, 0xf0);
        func_00071CB0();
        func_000724B0();
        func_000B8770();
        func_000B8BE0(D_000D4D7C);
        func_000B87F0(0x34, 0x75, 0x212, 0x1cd);
        func_00072AA0();
        func_000B9340(D_001A44CC);
        func_00016864();
    } else if (func_00070B70(D_000D4D7C) && !D_000D5060) {
        func_00088CD0(func_00063800(0x25, 0x173), D_000D26CC, func_00063800(0x26, 1), 0x140, 0xf0);
        D_001A44D8->f_bc = 0;
        func_00071CB0();
        func_000724B0();
        func_000B8770();
        func_000B8BE0(D_000D4D7C);
        func_000B87F0(0x34, 0x75, 0x212, 0x1cd);
        func_00072AA0();
        func_000B9340(D_001A44CC);
        func_00016864();
    } else {
        a = func_000940E0(D_0016EC28[D_0018276C[D_000D4D7C].f_c8].f_00);
        func_000ACB00(D_000D4D7C, 0, -1, -1);
        b = func_000940E0(D_0016EC28[D_0018276C[D_000D4D7C].f_c8].f_00);
        if (D_000D4CBC) {
            D_001A44D4 = 1;
            return;
        }
        if (D_0018276C[D_000D4D7C].f_c8) {
            if (b < 4 || b == a) {
                func_00088CD0(func_00063800(0x25, 0x14c), func_00063800(0x1d, 0x1f), func_00063800(0x26, 1), 0x140, 0xf0);
            } else if (a == 3 && b == 4) {
                func_00088CD0(func_00063800(0x25, 0x14c), func_00063800(0x1d, 0x20), func_00063800(0x26, 1), 0x140, 0xf0);
            } else {
                func_00088CD0(func_00063800(0x25, 0x14c), func_00063800(0x1d, 0x21), func_00063800(0x26, 1), 0x140, 0xf0);
            }
        } else {
            func_00073210(D_001A44D8);
        }
        func_00071CB0();
        func_000724B0();
        func_000B8770();
        func_000B8BE0(D_000D4D7C);
        func_000B87F0(0x34, 0x75, 0x212, 0x1cd);
        func_00072AA0();
        func_000B9340(D_001A44CC);
        func_00016864();
    }
}
