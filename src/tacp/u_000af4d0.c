/*
 * src/tacp/u_000af4d0.c: translation unit u_000af4d0 of TACP.EXE, 0x000AF4D0..0x000AF6F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000af4d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

void *memcpy(void *dst, const void *src, unsigned int n);
#pragma intrinsic(memcpy)
extern short D_000E4D74;
extern short D_000E4D76;
extern short D_000E4D78;
extern short D_000E4D7A;
extern unsigned char D_000E4D7C[];
extern unsigned char D_000E597C[];
extern int D_000E6C24;
extern short D_000E6CC0;
extern int D_001B7BAC;
extern int D_001EBDDC;
extern unsigned char D_0027A0EA;
void func_00011DA0(unsigned char *src, int scale);
void func_00011E00(unsigned char *src);
void func_00011E40(unsigned char *src);
void func_000260A0(void);
void func_0002673F(void);
void func_0003D0B0(void);
void func_00056D70(void);
int func_00077DF0(int);
void func_000A7490(void);

/* The bytes do not show a result: EAX holds func_00011E00's at the ret. */
void func_000AF4D0(void)
{
    memcpy(D_000E597C, D_000E4D7C, 0x300);
    if (D_001B7BAC == 0 && D_0027A0EA == 0) {
        D_000E6C24 = 0;
    }
    func_00011E40(D_000E4D7C);
    func_0002673F();
    func_000260A0();
    func_00077DF0(0);
    func_0002673F();
    func_000260A0();
    memcpy(D_000E4D7C, D_000E597C, 0x300);
    D_000E6CC0 = 1;
    func_00056D70();
    func_000A7490();
    D_000E4D74 = 0;
    D_000E4D78 = 640;
    D_000E4D76 = 0;
    D_000E4D7A = 480;
    if (D_001EBDDC == 0) {
        func_0003D0B0();
    } else {
        D_001EBDDC = 2;
        func_00011DA0(D_000E4D7C, 0);
        func_0002673F();
        func_000260A0();
    }
    func_00011E00(D_000E4D7C);
}

/* func_000AF4D0 with mode 1. The bytes do not show a result here either. */
void func_000AF5E0(void)
{
    memcpy(D_000E597C, D_000E4D7C, 0x300);
    if (D_001B7BAC == 0 && D_0027A0EA == 0) {
        D_000E6C24 = 0;
    }
    func_00011E40(D_000E4D7C);
    func_0002673F();
    func_000260A0();
    func_00077DF0(1);
    func_0002673F();
    func_000260A0();
    memcpy(D_000E4D7C, D_000E597C, 0x300);
    D_000E6CC0 = 1;
    func_00056D70();
    func_000A7490();
    D_000E4D74 = 0;
    D_000E4D78 = 640;
    D_000E4D76 = 0;
    D_000E4D7A = 480;
    if (D_001EBDDC == 0) {
        func_0003D0B0();
    } else {
        D_001EBDDC = 2;
        func_00011DA0(D_000E4D7C, 0);
        func_0002673F();
        func_000260A0();
    }
    func_00011E00(D_000E4D7C);
}
