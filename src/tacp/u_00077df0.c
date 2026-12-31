/*
 * src/tacp/u_00077df0.c: translation unit u_00077df0 of TACP.EXE, 0x00077DF0..0x00078130 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00077df0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_00293020, D_00293024;
void func_00077F60(void);
extern int D_0029301C, D_001B7BAC;
extern unsigned char D_0027A0EA, D_0027A0F4;
extern unsigned short D_000E6CC0;
extern short D_000E4D74, D_000E4D76, D_000E4D78, D_000E4D7A;
extern char D_000E308C[];
extern unsigned char D_000E4D7C[];
void func_00077CD0(void);
void func_00077D90(void);
void func_000785E0(void);
void func_000260A0(void);
void func_00013BB0(void);
void func_0003A430(void);
void func_000780C0(void);
void func_000279E2(int, int, int, int);
void func_00039F50(void);
void func_0003A900(void);
void func_000116B0(void);
void func_00013AB0(void);
void func_000AFC50(void);
void func_000AFDF0(void);
signed char func_000A5CD0(char *name);
int key_take_released(int key);
void func_00011DA0(unsigned char *src, int scale);

int func_00077DF0(int mode)
{
    int result;
    int prev;

    D_00293020 = -1;
    D_00293024 = mode;
    result = 0;
    func_00077CD0();
    func_00077D90();
    func_000785E0();
    func_00077F60();
    func_000260A0();
    func_00013BB0();
    D_0029301C = 0;
    D_0027A0F4 = D_0027A0EA;
    D_000E6CC0 = 0;
    prev = 0;
    do {
        func_0003A430();
        func_00077F60();
        func_000780C0();
        if (D_000E6CC0 != prev) {
            D_000E6CC0 = 0;
            D_000E4D74 = 0;
            D_000E4D76 = 0;
            D_000E4D78 = 0x280;
            D_000E4D7A = 0x1e0;
            func_000279E2(0, 0, 0x280, 0x1e0);
            func_00077F60();
            func_00039F50();
            D_000E4D74 = 0;
            D_000E4D76 = 0;
            D_000E4D78 = 0x280;
            D_000E4D7A = 0x1e0;
            func_0003A900();
            func_000260A0();
            prev = D_000E6CC0;
        }
        D_000E6CC0 = 0;
        if (D_001B7BAC != 0)
            func_000116B0();
        else
            func_00013AB0();
        func_000AFC50();
        func_000AFDF0();
        if (D_0027A0EA != D_0027A0F4 || D_0029301C != 0)
            break;
    } while (key_take_released(func_000A5CD0(D_000E308C)) == 0);
    func_00013BB0();
    if (D_0029301C == 2)
        result = 1;
    func_00011DA0(D_000E4D7C, 0);
    return result;
}

INCLUDE_ASM(func_00077F60);
extern unsigned char mouse_left_pressed;
extern volatile short D_001B25A4, D_001B25A6;
extern unsigned char D_002FF12E[];
void func_00078130(void);


void func_000780C0(void)
{
    int index;

    if (mouse_left_pressed && D_001B25A4 >= 0x26 && D_001B25A4 < 0x224 &&
        D_001B25A6 >= 0x5f && D_001B25A6 < 0x19f) {
        index = (D_001B25A6 - 0x5f) / 32;
        if (D_00293024 == 0 || D_002FF12E[index] != 0)
            D_00293020 = index;
        func_00077F60();
        func_00078130();
    }
}
