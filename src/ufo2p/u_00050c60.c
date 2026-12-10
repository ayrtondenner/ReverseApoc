/*
 * src/ufo2p/u_00050c60.c: translation unit u_00050c60 of UFO2P.EXE, 0x00050C60..0x00050D30 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00050c60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern short D_000D4D3C;
extern int D_000E12F8;
void func_00067930(void);
void func_0005EDF0(void);

void func_00050C60(void)
{
    register int one;

    if (D_000D4D3C != 0) {
        func_00067930();
        one = 1;
        func_0005EDF0();
        D_000E12F8 = one;
    }
}

extern char D_00160FDA[];
extern char D_00161104[];
extern short D_00183A56;
extern short D_00183A40;
extern short D_00183952[];
extern int D_000E12F8;

void func_00016F03(void);
void func_00016864(void);
void func_000738E0(short r_eax);
void func_000738F0(void);
void func_0005EDF0(void);

void func_00050C90(void)
{
    int i;
    register int one;

    i = 0;
    do {
        if (*(short *)(D_00160FDA + i) != -1 && *(short *)(D_00161104 + i) == 0) {
            func_00016F03();
            func_00016864();
            if (D_00183A56 != 0) {
                func_000738E0(D_00183952[D_00183A40]);
            }
            func_000738F0();
            one = 1;
            func_0005EDF0();
            D_000E12F8 = one;
            return;
        }
        i += 0x276;
    } while (i < 0xc4e0);
}

extern int D_000D5054;
struct unk_0004 {
    /* 0x00 */ s32 value;
}; /* size: 0x04 */

extern struct unk_0004 D_00182A20[];
extern short hover_info_changed;

/* void: EAX only holds a scaled index at ret, the bytes cannot tell. */
void func_00050D00(void)
{
    if (D_00182A20[D_000D5054].value > 0) {
        D_00182A20[D_000D5054].value--;
    }
    hover_info_changed = 1;
}
