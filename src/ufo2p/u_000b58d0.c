/*
 * src/ufo2p/u_000b58d0.c: translation unit u_000b58d0 of UFO2P.EXE, 0x000B58D0..0x000B5FB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b58d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern unsigned char D_000D4C83;
extern volatile short D_002483E0[][9];
extern short D_002483E8[][9];
extern volatile short D_002483F0[][9];
extern short D_002486D0[];
extern short D_00248B24[];
extern int D_00248ADC[];
extern int D_00248AF4[];

/* void: EAX only holds the loop counter at ret. */
void func_000B58D0(void)
{
    short i;

    if (D_000D4C83 != 0) {
        for (i = 0; i < 0x20; i++) {
            D_002483E0[i][0] = -1;
            D_002483F0[i][0] = -1;
            D_002483E8[i][0] = -1;
        }
        for (i = 0; i < 6; i++) {
            D_002486D0[i] = -1;
            D_00248B24[i] = 0;
            D_00248ADC[i] = 0;
            D_00248AF4[i] = 0;
        }
    }
}

INCLUDE_ASM(func_000B5950);
INCLUDE_ASM(func_000B5B70);
INCLUDE_ASM(func_000B5C60);

 /* cmp byte ptr; a one-byte flag */
/*
 * One array of 0x12-byte records, seen through three symbols: D_002483E8 and D_002483F0 are its
 * shorts at 0x08 and 0x10. volatile on the first two stored keeps the loop's increment below
 * them, where one struct array puts it too.
 */

extern unsigned char D_00135814; /* cmp byte ptr; a one-byte "open" flag */
extern int D_00248630;           /* fclose_'s argument: a FILE pointer */
extern int D_00248650;
extern int D_002486C4;

extern void func_000C33BA(int a);
extern void func_000C2FFB(int a);
extern void func_000C2A65(int a, int b, int c);
extern void func_000C2165(void);
extern int fclose(int f); /* links as fclose_ */

/* void: EAX only holds fclose_'s result at ret, no caller reads it (not read). */
void func_000B5DE0(void)
{
    int one;
    unsigned char c;

    if (D_00135814 != 0) {
        func_000C33BA(D_00248650);
        one = 1;
        func_000C2FFB(0);
        func_000C2A65(D_002486C4, one, one);
        func_000C2165();
        c = 0;
        fclose(D_00248630);
        D_00135814 = c;
    }
}

/* One playing sound: 32 slots from D_002483E0 to D_00248620. */
struct unk_0012 {
    /* 0x00 */ s16 unk_00; /* index into D_00131CD8, -1 when free */
    /* 0x02 */ s16 unk_02;
    /* 0x04 */ s16 unk_04; /* counts down by D_000D4D58 */
    /* 0x06 */ s16 unk_06;
    /* 0x08 */ s16 unk_08;
    /* 0x0A */ s16 unk_0A;
    /* 0x0C */ s16 unk_0C;
    /* 0x0E */ s16 unk_0E;
    /* 0x10 */ s16 unk_10; /* handle, -1 when free */
}; /* size: 0x12 */

struct unk_0040 {
    /* 0x00 */ u8 unk_00[0x3C];
    /* 0x3C */ s16 unk_3C;
    /* 0x3E */ s16 unk_3E;
}; /* size: 0x40 */

extern int D_000D4D58;
extern struct unk_0040 D_00131CD8[];
extern struct unk_0012 D_00248620[]; /* the end of D_002483E0 */

extern void func_000B5C60(short a);
extern short func_000B6D20(short a, short b, short c, short d, int e);
extern short func_000B6E50(short a, short b, short c);
extern void func_000C3756(int a, int b, int c);
extern void func_000C39F9(int a, int b, int c);
extern int func_000C4816(int a, int b);

/* void: the early returns leave no value in EAX. */
void func_000B5E30(void)
{
    struct unk_0012 *p;
    struct unk_0040 *q;

    p = (struct unk_0012 *)D_002483E0;
    if (D_000D4C83 != 0 && D_00135814 != 0) {
        for (; p < D_00248620; p++) {
            if (p->unk_00 == -1) {
                continue;
            }
            if (p->unk_04 == 0 && p->unk_0A >= -10) {
                if (func_000C4816(D_002486C4, p->unk_10) != 0) {
                    p->unk_00 = -1;
                    p->unk_10 = -1;
                    continue;
                }
                q = &D_00131CD8[p->unk_00];
                func_000C3756(D_002486C4, p->unk_10,
                              func_000B6D20(p->unk_0A, p->unk_0C, p->unk_0E, q->unk_3C, 350000));
                func_000C39F9(D_002486C4, p->unk_10,
                              func_000B6E50(p->unk_0A, p->unk_0C, p->unk_0E));
                continue;
            }
            if (D_000D4D58 != 0 || p->unk_0A < -10 || (D_000D4D58 == 0 && p->unk_04 < 0)) {
                if (p->unk_04 != 0) {
                    p->unk_04 -= D_000D4D58;
                    if (p->unk_04 < 0) {
                        p->unk_04 = 0;
                    }
                } else if (p->unk_0A < -10) {
                    p->unk_0A += 10;
                }
                if (p->unk_04 == 0) {
                    func_000B5C60(p - (struct unk_0012 *)D_002483E0);
                }
            }
        }
    }
}
