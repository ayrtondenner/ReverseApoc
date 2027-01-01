/*
 * src/tacp/u_0007afb0.c: translation unit u_0007afb0 of TACP.EXE, 0x0007AFB0..0x0007C600 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0007afb0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0007AFB0);
INCLUDE_ASM(func_0007B090);
INCLUDE_ASM(func_0007B410);
INCLUDE_ASM(func_0007B4B0);
INCLUDE_ASM(func_0007B584);
INCLUDE_ASM(func_0007B5B3);
INCLUDE_ASM(func_0007BC70);
INCLUDE_ASM(func_0007BC80);
INCLUDE_ASM(func_0007BCA0);

struct unk_0004 {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 unk_01;
    /* 0x02 */ u8 unk_02;
    /* 0x03 */ u8 unk_03;
}; /* size: 0x4 */

extern int D_001C6EAC[];
extern u8 D_00293178[];
extern int D_00293194[];
extern struct unk_0004 *D_002FF15C;
extern u8 *D_002FF16C;
extern int D_002FF170;
extern int D_002FF174;
extern int D_002FF178;
extern struct unk_0004 *D_002FF17C;
extern u8 D_0030099F;
extern u8 D_003009A0;
extern u8 D_003009A1;
extern u8 D_003009A2;
extern u8 D_003009A3;
extern u8 D_003009A4;
extern u8 D_003009A5;
extern int D_003009A8;
extern int D_003009AC;
extern int D_003009B0;
extern int D_003009B4;
extern u8 D_003009B8[4]; /* the memset clears all four; the next three are its bytes 1 to 3 */
extern u8 D_003009B9[];
extern u8 D_003009BA[];
extern u8 D_003009BB[];

unsigned char func_00079C40(int i);
unsigned char func_00079C50(int i);
unsigned char func_00079C60(int i);
unsigned char func_00079C70(int i);
void *memset(void *s, int c, unsigned int n);

/* The result type is not known from the bytes: EAX is unused at the ret. */
void func_0007C020(int x, int y, int z)
{
    D_003009B4 = x - D_002FF170;
    D_003009B0 = y - D_002FF174;
    D_003009AC = z - D_002FF178;
    D_003009A8 = (D_003009B4 + 1) + (D_003009B0 + 1) * 3 + (D_003009AC + 1) * 9;
    D_002FF15C = D_002FF17C;
    D_002FF17C += D_001C6EAC[D_003009A8];
    D_002FF16C += D_00293194[D_003009A8];
    if (*D_002FF16C == 0) {
        D_003009A5 = D_0030099F * D_00293178[D_003009A8] / 16;
        if (D_003009A1 > D_003009A5) {
            D_003009A1 -= D_003009A5;
        } else {
            D_003009A1 = 0;
        }
    } else {
        D_003009A1 = *D_002FF16C;
    }
    D_003009A5 = 0;
    if (D_003009AC != 0) {
        if (z > D_002FF178) {
            D_003009A4 = D_002FF17C->unk_00;
            if (D_003009A4 != 0) {
                D_003009A5 += func_00079C60(D_003009A4);
            }
        } else {
            D_003009A4 = D_002FF15C->unk_00;
            if (D_003009A4 != 0) {
                D_003009A5 += func_00079C60(D_003009A4);
            }
        }
    }
    if (D_003009B4 != 0 && D_003009B0 != 0) {
        memset(D_003009B8, 0, 4);
        if (D_003009B4 == 1) {
            if (D_003009B0 == 1) {
                D_003009A4 = D_002FF15C[1].unk_01;
                if (D_003009A4 != 0) {
                    D_003009B8[0] = func_00079C50(D_003009A4);
                }
                D_003009A4 = D_002FF17C->unk_02;
                if (D_003009A4 != 0) {
                    D_003009B9[0] = func_00079C40(D_003009A4);
                }
                D_003009A4 = D_002FF17C[-1].unk_02;
                if (D_003009A4 != 0) {
                    D_003009BA[0] = func_00079C40(D_003009A4);
                }
                D_003009A4 = D_002FF17C->unk_01;
                if (D_003009A4 != 0) {
                    D_003009BB[0] = func_00079C40(D_003009A4);
                }
            } else {
                D_003009A4 = D_002FF15C->unk_02;
                if (D_003009A4 != 0) {
                    D_003009B8[0] = func_00079C40(D_003009A4);
                }
                D_003009A4 = D_002FF17C->unk_01;
                if (D_003009A4 != 0) {
                    D_003009B9[0] = func_00079C50(D_003009A4);
                }
                D_003009A4 = D_002FF15C[1].unk_01;
                if (D_003009A4 != 0) {
                    D_003009BA[0] = func_00079C50(D_003009A4);
                }
                D_003009A4 = D_002FF15C[1].unk_02;
                if (D_003009A4 != 0) {
                    D_003009BB[0] = func_00079C40(D_003009A4);
                }
            }
        } else {
            if (D_003009B0 == 1) {
                D_003009A4 = D_002FF15C->unk_01;
                if (D_003009A4 != 0) {
                    D_003009B8[0] = func_00079C50(D_003009A4);
                }
                D_003009A4 = D_002FF17C->unk_02;
                if (D_003009A4 != 0) {
                    D_003009B9[0] = func_00079C40(D_003009A4);
                }
                D_003009A4 = D_002FF17C[1].unk_01;
                if (D_003009A4 != 0) {
                    D_003009BA[0] = func_00079C50(D_003009A4);
                }
                D_003009A4 = D_002FF17C[1].unk_02;
                if (D_003009A4 != 0) {
                    D_003009BB[0] = func_00079C40(D_003009A4);
                }
            } else {
                D_003009A4 = D_002FF15C->unk_02;
                if (D_003009A4 != 0) {
                    D_003009B8[0] = func_00079C40(D_003009A4);
                }
                D_003009A4 = D_002FF17C[1].unk_01;
                if (D_003009A4 != 0) {
                    D_003009B9[0] = func_00079C50(D_003009A4);
                }
                D_003009A4 = D_002FF15C->unk_01;
                if (D_003009A4 != 0) {
                    D_003009BA[0] = func_00079C50(D_003009A4);
                }
                D_003009A4 = D_002FF15C[-1].unk_02;
                if (D_003009A4 != 0) {
                    D_003009BB[0] = func_00079C40(D_003009A4);
                }
            }
        }
        D_003009A3 = D_003009A1 / 2;
        if (D_003009A3 * 2 < D_003009A1) {
            D_003009A2 = D_003009A3 + 1;
        } else {
            D_003009A2 = D_003009A3;
        }
        if (D_003009B9[0] > D_003009B8[0]) {
            D_003009B8[0] = D_003009B9[0];
        }
        if (D_003009BB[0] > D_003009BA[0]) {
            D_003009BA[0] = D_003009BB[0];
        }
        if (D_003009B8[0] > D_003009A3) {
            D_003009B8[0] = D_003009A3;
        }
        if (D_003009BA[0] > D_003009A2) {
            D_003009BA[0] = D_003009A2;
        }
        D_003009A5 += D_003009B8[0] + D_003009BA[0];
    } else if (D_003009B4 != 0) {
        if (x > D_002FF170) {
            D_003009A4 = D_002FF17C->unk_01;
            if (D_003009A4 != 0) {
                D_003009A5 += func_00079C50(D_003009A4);
            }
        } else {
            D_003009A4 = D_002FF15C->unk_01;
            if (D_003009A4 != 0) {
                D_003009A5 += func_00079C50(D_003009A4);
            }
        }
    } else if (D_003009B0 != 0) {
        if (y > D_002FF174) {
            D_003009A4 = D_002FF17C->unk_02;
            if (D_003009A4 != 0) {
                D_003009A5 += func_00079C40(D_003009A4);
            }
        } else {
            D_003009A4 = D_002FF15C->unk_02;
            if (D_003009A4 != 0) {
                D_003009A5 += func_00079C40(D_003009A4);
            }
        }
    }
    if (D_003009A0 != 4) {
        D_003009A4 = D_002FF17C->unk_03;
        if (D_003009A4 != 0) {
            D_003009A5 += func_00079C70(D_003009A4);
        }
    }
    if (D_003009A1 > D_003009A5) {
        D_003009A1 -= D_003009A5;
    } else {
        D_003009A1 = 0;
    }
    D_003009A4 = D_002FF17C->unk_03;
    if (func_00079C70(D_003009A4) == 0xff) {
        D_003009A1 = 0;
    }
    *D_002FF16C = D_003009A1;
    if (D_003009A0 == 4) {
        if (D_003009A4 != 0) {
            D_003009A5 = func_00079C70(D_003009A4);
        }
        if (D_003009A1 > D_003009A5) {
            D_003009A1 -= D_003009A5;
        } else {
            D_003009A1 = 0;
        }
    }
    D_002FF170 = x;
    D_002FF174 = y;
    D_002FF178 = z;
}
