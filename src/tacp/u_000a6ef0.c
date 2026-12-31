/*
 * src/tacp/u_000a6ef0.c: translation unit u_000a6ef0 of TACP.EXE, 0x000A6EF0..0x000A87C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a6ef0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A6EF0);
INCLUDE_ASM(func_000A6F20);

extern char D_001EBDE0[];

void func_000A6FD0(void)
{
    *(signed char *)((D_001EBDE0)) = 1;
    return;
}


extern char D_001EBDE2[];

void func_000A6FE0(void)
{
    *(signed char *)((D_001EBDE2)) = 1;
    return;
}


extern char D_001EBDE1[];

void func_000A6FF0(void)
{
    *(signed char *)((D_001EBDE1)) = 1;
    return;
}

struct unk_00C0 {
    /* 0x00 */ u8 pad_00[0xB0];
    /* 0xB0 */ s32 b0;
    /* 0xB4 */ u8 pad_b4[0x8];
    /* 0xBC */ s32 bc;
}; /* size: 0xC0 */

void *memcpy(void *, const void *, unsigned int);
#pragma intrinsic(memcpy)

extern int D_001B7BAC;
extern int D_001EBDDC;
extern unsigned char D_0027A0EA;
extern int D_000E6C24;
extern short D_00284CEE;
extern short D_000E6CC0;
extern char D_000E4D7C[];
extern char D_000E597C[];
extern char D_000E3678[];
extern char D_000E3680[];
extern int D_000E6080;
extern int D_000E6C00;
extern int *D_000E6134;
extern struct unk_00C0 *D_000E6138;
extern int D_002CCA94;

void func_000113C0(void);
void func_00011E40(char *);
void func_000B2B20(int);
void func_0002712A(int, int, int, int);
void func_00039E40(void);
void func_00039E80(int);
signed char func_000A5CD0(char *);
void func_0003A050(int, int, int, int, int *, int *, int, int, int);
void func_00039F50(void);
void func_000260A0(void);
int key_take_released(int);
int func_00011E00(char *);
void func_00013AB0(void);
void func_0003A430(void);
void func_000AFDF0(void);
void func_0002673F(void);
void func_00011DA0(char *, int);
void func_0003D0B0(void);

void func_000A7000(void)
{
    if (D_001B7BAC != 0) {
        return;
    }
    if (D_001EBDDC != 0) {
        D_001EBDDC = -1;
    }
    if (D_0027A0EA == 0) {
        D_000E6C24 = 0;
        D_00284CEE = 1;
        func_000113C0();
    }
    func_00011E40(D_000E4D7C);
    func_000B2B20(0);
    func_0002712A(D_000E6C00, D_000E6080, 0x1e0, 0xa0);
    func_00039E40();
    func_00039E80(D_000E6C00);
    func_0003A050(0x231, 0x1b0, 0x262, 0x1e1,
                  D_000E6134 + D_000E6138->b0, D_000E6134 + D_000E6138->bc,
                  func_000A5CD0(D_000E3678), 0, 0);
    func_00039F50();
    func_000260A0();
    key_take_released(func_000A5CD0(D_000E3680));
    func_00011E00(D_000E4D7C);
    while (D_002CCA94 == 0) {
        if (key_take_released(func_000A5CD0(D_000E3680)) != 0) {
            break;
        }
        func_00013AB0();
        func_0003A430();
        func_000AFDF0();
    }
    func_00011E40(D_000E4D7C);
    func_0002673F();
    func_000260A0();
    memcpy(D_000E4D7C, D_000E597C, 0x300);
    func_00011DA0(D_000E4D7C, 0);
    D_00284CEE = 1;
    D_000E6CC0 = 1;
    func_0003D0B0();
    func_00011E00(D_000E4D7C);
}

int func_00041140(int);

int func_000A71A0(void)
{
    return func_00041140(0);
}

int func_000A71B0(void)
{
    return func_00041140(1);
}

int func_000A71C0(void)
{
    return func_00041140(2);
}

int func_000A71D0(void)
{
    return func_00041140(3);
}

int func_000A71E0(void)
{
    return func_00041140(4);
}

int func_000A71F0(void)
{
    return func_00041140(5);
}

INCLUDE_ASM(func_000A7200);
INCLUDE_ASM(func_000A72F0);
INCLUDE_ASM(func_000A73D0);
extern char D_000E4D7C[];

void func_00035C40(void);
void func_000A7490(void);
void func_0003D0B0(void);
int func_00011E00(char *);

int func_000A7440(void)
{
    func_00035C40();
    func_000A7490();
    func_0003D0B0();
    return func_00011E00(D_000E4D7C);
}

extern int D_0027EFD8;
extern short D_00284CEE;
extern short D_000E6CC0;

int func_000A7460(void)
{
    int flag;
    int one;

    flag = D_0027EFD8 == 0;
    one = 1;
    D_0027EFD8 = flag;
    D_00284CEE = one;
    D_000E6CC0 = one;
    return flag;
}

INCLUDE_ASM(func_000A7490);
