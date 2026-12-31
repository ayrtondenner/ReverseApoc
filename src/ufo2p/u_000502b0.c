/*
 * src/ufo2p/u_000502b0.c: translation unit u_000502b0 of UFO2P.EXE, 0x000502B0..0x00050C60 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000502b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000502B0);
INCLUDE_ASM(func_000504E0);
INCLUDE_ASM(func_000505A0);
extern short hover_info_changed;
extern short D_00183A80;
extern int D_000D4D58;
extern int D_000D4D5C;
extern unsigned short D_000D5064;
extern int D_000E12F8;
void func_0005EDF0(void);

void func_00050920(void)
{
    register int one;
    int zero;
    short wide;

    if (D_000D4D58 == 600) {
        one = 1;
        func_0005EDF0();
        D_000E12F8 = one;
    }
    zero = 0;
    wide = 1;
    D_000D4D58 = zero;
    D_000D4D5C = zero;
    hover_info_changed = wide;
    D_00183A80 = wide;
}

void func_00050970(void)
{
    register int one;
    int two;
    short zero;
    short wide;

    if (D_000D4D58 == 600) {
        one = 1;
        func_0005EDF0();
        D_000E12F8 = one;
    }
    two = 1;
    zero = 0;
    wide = 1;
    D_000D4D58 = two;
    D_000D4D5C = two;
    D_000D5064 = zero;
    hover_info_changed = wide;
    D_00183A80 = wide;
}

void func_000509C0(void)
{
    register int one;
    int two;
    int other;
    short zero;
    short wide;

    if (D_000D4D58 == 600) {
        one = 1;
        func_0005EDF0();
        D_000E12F8 = one;
    }
    two = 2;
    other = 1;
    zero = 0;
    wide = 1;
    D_000D4D58 = two;
    D_000D4D5C = other;
    D_000D5064 = zero;
    hover_info_changed = wide;
    D_00183A80 = wide;
}

void func_00050A20(void)
{
    register int one;
    int four;
    int other;
    short zero;
    short wide;

    if (D_000D4D58 == 600) {
        one = 1;
        func_0005EDF0();
        D_000E12F8 = one;
    }
    four = 4;
    other = 1;
    zero = 0;
    wide = 1;
    D_000D4D58 = four;
    D_000D4D5C = other;
    D_000D5064 = zero;
    hover_info_changed = wide;
    D_00183A80 = wide;
}
void func_00050A80(void)
{
    register int one;
    int six;
    int other;
    short zero;
    short wide;

    if (D_000D4D58 == 600) {
        one = 1;
        func_0005EDF0();
        D_000E12F8 = one;
    }
    six = 6;
    other = 1;
    zero = 0;
    wide = 1;
    D_000D4D58 = six;
    D_000D4D5C = other;
    D_000D5064 = zero;
    hover_info_changed = wide;
    D_00183A80 = wide;
}

extern short D_000D504C;
extern short D_000D4D70;
extern short D_000D4D72;
extern short D_000D4D74;
extern short D_00183B04;
extern short D_00183B06;

extern short D_000D4E28;
extern unsigned char D_000D5060;
extern short D_000D505E;
extern short D_000D505C;
extern int D_000E72D0;

short func_0005E550(short arg0);
short func_0005E500(short arg0);
short func_000602E0(void);
void func_0004E0C0(void);
void func_00012310(void);

void func_00050AE0(void)
{
    short one;

    if (D_000D4E28 != 9) {
        if (D_000D5060 == 0) {
            if (D_000D505E == 0 && D_000D505C == 0 && !func_0005E550(D_000D5060) && !func_000602E0()) {
                D_000D4D58 = 600;
                D_000D4D5C = 600;
                hover_info_changed = 1;
                D_00183A80 = 1;
                D_000D5064 = 1;
                func_0004E0C0();
                func_00012310();
            }
        } else if (D_000D505E == 0 && !func_0005E500(D_000D5060)) {
            D_000E72D0 = 1;
        }
    }
    one = 1;
    hover_info_changed = one;
    D_00183A80 = one;
}

void func_00050BB0(void)
{
    register int one;

    if (D_000D4D70) {
        D_00183B06 = D_000D4D72 + 25;
        D_00183B04 = D_000D4D74 + 7;
    } else {
        D_000D4D72 = D_00183B06 - 25;
        D_000D4D74 = D_00183B04 - 7;
    }
    D_000D4D70 = D_000D4D70 == 0;
    one = 1;
    func_0005EDF0();
    D_000E12F8 = one;
}

short func_00050C30(void)
{
    short flag;
    short one;
    short wide;
    unsigned char zero;

    flag = D_000D504C;
    one = 1;
    zero = flag == 0;
    hover_info_changed = one;
    wide = zero;
    D_00183A80 = one;
    D_000D504C = wide + (flag - flag);
    return wide;
}
