/*
 * src/ufo2p/u_000a99d0.c: translation unit u_000a99d0 of UFO2P.EXE, 0x000A99D0..0x000AA5F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a99d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int list_screen_is_closed;
extern unsigned short hover_info_changed;
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern char D_000D336C[];
extern int D_0012F4CC;
void func_000A96B0(int);
void func_000134C0(void);
void func_0002EA00(void);
void func_0002FAF0(void);
void func_000A9AF0(void);
void func_000181A6(int, int, int, int);
void func_000AA690(int);
void func_0002E540(void);
void func_0002EEB0(void);
void func_00016864(void);
void func_000B5E30(void);
void func_000B5FD0(void);
signed char func_000B7800(char *);
int func_000B76F0(int);

int func_000A99D0(void)
{
    int last;

    func_000A96B0(1);
    list_screen_is_closed = 0;
    hover_info_changed = 0;
    last = 0;
    do {
        func_000134C0();
        func_0002EA00();
        func_0002FAF0();
        func_000A9AF0();
        if (hover_info_changed != last) {
            hover_info_changed = 0;
            D_000D4CD6 = 0;
            D_000D4CD8 = 0;
            D_000D4CDA = 0x280;
            D_000D4CDC = 0x1e0;
            func_000181A6(0, 0, 0x280, 0x1e0);
            func_000AA690(0);
            func_0002E540();
            D_000D4CD6 = 0;
            D_000D4CDA = 0x280;
            D_000D4CD8 = 0;
            D_000D4CDC = 0x1e0;
            func_0002EEB0();
            func_00016864();
            last = hover_info_changed;
        }
        hover_info_changed = 0;
        func_000B5E30();
        func_000B5FD0();
    } while (list_screen_is_closed == 0 && func_000B76F0(func_000B7800(D_000D336C)) == 0);
    return D_0012F4CC;
}

INCLUDE_ASM(func_000A9AF0);
INCLUDE_ASM(func_000A9ED0);
INCLUDE_ASM(func_000AA140);
INCLUDE_ASM(func_000AA2A0);
