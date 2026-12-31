/*
 * src/tacp/u_000b2040.c: translation unit u_000b2040 of TACP.EXE, 0x000B2040..0x000B2A20 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b2040`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B2040);
extern int D_002AFFE8;

void func_000B20A0(void)
{
    D_002AFFE8 = 1;
}

extern char D_000E4480[];
extern char D_000E4494[];
extern char D_000E44AC[];
extern char D_000E44C0[];
extern char D_000E44C8[];
extern char D_000E44D0[];
extern short D_000E4D74, D_000E4D76, D_000E4D78, D_000E4D7A;
extern char D_000E4D7C[];
extern int D_000E6080;
extern int D_000E6134;
extern int *D_000E6138;
extern int D_000E6C00;
extern short D_000E6D60;
extern char D_000E6D66;
extern int D_001B7BAC;
extern int type_hide_enabled;
extern int D_001ED2CC;
extern char D_001EF058[];
extern int D_0027985C;
extern char D_0027A805;
void func_00013AB0(void);
void func_00013BB0(void);
void func_00013E40(char *a, char *b);
void func_00013FF0(char *a, char *b, int c);
void func_00023190(int a);
void func_000260A0(void);
void func_000267BB(char *a);
void func_0002712A(int a, int b, int c, int d);
void func_000279E2(int a, int b, int c, int d);
void func_0002C540(char *a, int b);
void func_00039C40(void);
void func_00039E40(void);
void func_00039E80(int a);
void func_0003A050(int a, int b, int c, int d, int e, int f, int g, void (*h)(void), int i);
void func_0003A430(void);
int func_0005B360(u16 idx, u16 count);
void func_00088210(void);
void func_0009F700(void);
void func_0009FA40(void);
int key_take_released(int flag);
signed char func_000A5CD0(char *s);
void func_000AFDF0(void);
void func_000B0650(void);
void func_000B22F0(void);
void func_000B26F0(void);
void func_000B2D90(void);

/* The result type is not known from the bytes: EAX is unused at ret. */
void func_000B20B0(void)
{
    int index;
    int base;
    int index2;
    int base2;

    func_00088210();
    func_00023190(D_000E6D60);
    D_000E4D74 = 0;
    D_000E4D78 = 640;
    D_000E4D76 = 0;
    D_000E4D7A = 480;
    func_0002C540(D_000E4480, D_000E6C00);
    func_00013E40(D_000E4D7C, D_000E4494);
    func_000267BB(D_000E4D7C);
    func_000B22F0();
    if (type_hide_enabled != 0 && D_001ED2CC == 2) {
        func_000B2D90();
    }
    if (type_hide_enabled == 1) {
        func_000B26F0();
    }
    func_0002712A(D_000E6C00, D_000E6080, 480, 160);
    func_000260A0();
    if (D_0027A805 == 0 && D_001B7BAC == 0 && D_0027985C != 0) {
        func_000B0650();
        func_0005B360(0x23, 0x11);
        func_00039C40();
        func_0009F700();
        func_0009FA40();
        func_00013FF0(D_000E44AC, D_001EF058, 0x87b7c);
    }
    func_00039E40();
    func_00039E80(D_000E6C00);
    func_000279E2(0, 0, 640, 480);
    func_000260A0();
    func_00013AB0();
    func_00013BB0();
    key_take_released(func_000A5CD0(D_000E44C0));
    key_take_released(func_000A5CD0(D_000E44C8));
    func_0003A050(0x25a, 0x1bb, 640, 480, 0,
                  (index = D_000E6138[5], base = D_000E6134, index * 4 + base),
                  func_000A5CD0(D_000E44D0), func_000B20A0, func_0005B360(0x26, 1));
    func_0003A050(0x25a, 0x1bb, 640, 480, 0,
                  (index2 = D_000E6138[5], base2 = D_000E6134, index2 *= 4, index2 += base2),
                  func_000A5CD0(D_000E44C0), func_000B20A0, func_0005B360(0x26, 1));
    while (D_002AFFE8 == 0 && D_000E6D66 == 0) {
        func_00013AB0();
        func_0003A430();
        func_000AFDF0();
    }
}

INCLUDE_ASM(func_000B22F0);
INCLUDE_ASM(func_000B2510);
INCLUDE_ASM(func_000B26F0);
