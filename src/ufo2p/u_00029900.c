/*
 * src/ufo2p/u_00029900.c: translation unit u_00029900 of UFO2P.EXE, 0x00029900..0x0002B810 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00029900`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"


int sys_delay(int);

int func_00029900(void)
{
    return sys_delay(12);
}

INCLUDE_ASM(func_00029910);

extern int ui_screen_exit_requested;

/* ui_request_screen_exit: button callback requesting the screen exit
 * Sets the exit flag ui_screen_exit_requested; the screen loop in func_0002A250 clears it on entry and
 * leaves the loop once it is nonzero. void: EAX is not set before ret.
 * Address: UFO2P.EXE 0x0002A220
 * Evidence: call: 0x0002A250 pushes it as a callback to 0x0002E640 at 0x0002A3B7 and 0x0002A404
 * Evidence: call: 0x0002A250 tests the flag at 0x0002AD13 to end its loop
 */
void ui_request_screen_exit(void)
{
    ui_screen_exit_requested = 1;
}

INCLUDE_ASM(func_0002A250);

struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xCE];
    /* 0xCE */ u16 unk_CE;
    /* 0xD0 */ u8 pad_D0[0x12];
};
extern char D_000D211C[];
extern unsigned int D_000D5090;
extern unsigned int D_000DD4C0;
extern unsigned char D_000E65F4;
extern unsigned int D_000E6A20;
extern signed char D_000E6A24;
extern unsigned int D_000E6A28;
extern struct unk_00E2 *D_0018276C;
extern unsigned int D_00182770;
extern unsigned short D_00183A68;
extern unsigned int D_001A1134;
unsigned int func_00011430(void);
unsigned int sys_clock(void);
int func_0002B320(char *, int, int, int, int);
void func_0002AF40(unsigned int);

/* void: EAX holds no deliberate result at ret. */
void func_0002AD90(void)
{
    unsigned int now;
    unsigned int i;
    unsigned int left;
    unsigned int step;

    now = func_00011430();
    if (D_000E65F4 == 0 && sys_clock() > D_001A1134 + 2000) {
        func_0002B320(D_000D211C, -1, -1, -1, 0);
        D_000E65F4 = 1;
    }
    if (now > D_000E6A28) {
        for (i = 0; i < D_00183A68; i++) {
            if (D_0018276C[i].unk_CE != 0) {
                D_0018276C[i].unk_CE--;
            }
        }
        left = D_000DD4C0 - D_000D5090;
        if (D_000D5090 < D_000DD4C0 - 120 && D_000DD4C0 > 120 && D_000D5090 > 120) {
            D_000D5090 = D_000DD4C0 - 105;
        }
        step = left * 8 / 120 + 1;
        if (step > 5) {
            step = 5;
        }
        if (D_000D5090 == D_000DD4C0 - 1 && D_000E6A24 >= 16) {
            step = 0;
        }
        if (D_000E6A24 >= 16 && D_000D5090 < D_000DD4C0 - 1) {
            D_000D5090++;
            D_000E6A24 = 0;
            D_000E6A20 = step + 16;
        } else if (D_000D5090 < D_000DD4C0 && D_000E6A24 < 16) {
            D_000E6A24 += step;
        }
        if (D_000D5090 < D_000DD4C0) {
            D_00182770 = D_000D5090;
            func_0002AF40(step);
        }
        D_000E6A28 = now;
    }
}

INCLUDE_ASM(func_0002AF40);
INCLUDE_ASM(func_0002B320);

 /* size: 0xE2 */
