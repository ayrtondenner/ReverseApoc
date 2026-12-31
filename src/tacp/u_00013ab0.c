/*
 * src/tacp/u_00013ab0.c: translation unit u_00013ab0 of TACP.EXE, 0x00013AB0..0x00013C20 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00013ab0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern unsigned char D_001B25A0;
extern unsigned char D_001B25A1;
extern unsigned char D_001B25A2;
extern unsigned char D_001B25A3;
extern short D_001B25A4;
extern short D_001B25A6;
extern short D_001B25BC;
extern short D_001B25BE;
extern unsigned char mouse_left_pressed;
extern unsigned char mouse_right_pressed;
extern unsigned char mouse_left_released;
extern unsigned char mouse_right_released;
extern volatile int D_001B25D8;
extern volatile int D_001B25DC;

/* Return type not proven by the bytes: EAX is only scratch at ret. */
void func_00013AB0(void)
{
    if (D_001B25D8 != 0) {
        D_001B25D8++;
    }
    if (D_001B25DC != 0) {
        D_001B25DC++;
    }
    if (D_001B25A0 != 0) {
        mouse_left_pressed = 1;
        D_001B25A0 = 0;
        D_001B25D8 = 1;
    } else {
        mouse_left_pressed = 0;
    }
    if (D_001B25A1 != 0) {
        mouse_right_pressed = 1;
        D_001B25A1 = 0;
        D_001B25DC = 1;
    } else {
        mouse_right_pressed = 0;
    }
    if (D_001B25A2 != 0) {
        mouse_left_released = 1;
        D_001B25A2 = 0;
        D_001B25D8 = 0;
    } else {
        mouse_left_released = 0;
    }
    /* BUG(original): tests D_001B25A1 (the right press), but clears D_001B25A3. */
    if (D_001B25A1 != 0) {
        mouse_right_released = 1;
        D_001B25A3 = 0;
        D_001B25DC = 0;
    } else {
        mouse_right_released = 0;
    }
    D_001B25BC = D_001B25A4;
    D_001B25BE = D_001B25A6;
}

INCLUDE_ASM(func_00013BB0);
