/*
 * src/ufo2p/u_00051a90.c: translation unit u_00051a90 of UFO2P.EXE, 0x00051A90..0x00051BE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00051a90`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00051A90);

struct unk_00C8 {
    /* 0x00 */ u8 pad_00[0xC6];
    /* 0xC6 */ s16 unk_C6;
}; /* size: 0xC8 (at least) */

extern int D_000D5054;
extern int D_000E12F8;
extern struct unk_00C8 *D_00182A6C[][13];
extern short D_00183A3C[];
extern short D_00183ADA;

void func_0005EDF0(void);
void func_000A6360(unsigned char a, unsigned char b);
void func_000AC510(int a, int b);

/* void: nothing sets eax for the return. */
void func_00051B40(void)
{
    struct unk_00C8 *p;
    int one;

    p = D_00182A6C[D_000D5054][D_00183A3C[D_000D5054]];
    if (p != 0 && p->unk_C6 != -1) {
        func_000A6360(p->unk_C6, D_00183ADA);
    } else {
        switch (D_000D5054) {
        case 4:
            func_000AC510(D_00183ADA, 1);
            break;
        case 5:
            func_000AC510(D_00183ADA, 2);
            break;
        case 6:
            func_000AC510(D_00183ADA, 3);
            break;
        }
        func_000A6360(0xFF, D_00183ADA);
    }
    one = 1;
    func_0005EDF0();
    D_000E12F8 = one;
}
