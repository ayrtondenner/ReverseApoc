/*
 * src/ufo2p/u_00075630.c: translation unit u_00075630 of UFO2P.EXE, 0x00075630..0x00076000 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00075630`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00075630);

void func_000740F0(void);
void func_000741E0(void);
void func_00075310(void);
void func_00075630(void);
void func_00076000(void);
void func_00076EF0(void);
void func_00077560(void);

/*
 * 20 records of 0x10 bytes at 0x0016EF38: five shorts, a function pointer at +0x0A and two
 * bytes at +0x0E and +0x0F. The next three symbols are the biased bases the clear loop uses,
 * 0x10 bytes below the first record's fields.
 */
extern u8 D_0016EF32[];
extern u8 D_0016EF36[];
extern u8 D_0016EF37[];

extern s16 D_0016EF38, D_0016EF3A, D_0016EF3C, D_0016EF3E, D_0016EF40;
extern void (*D_0016EF42)(void);
extern u8 D_0016EF46, D_0016EF47;
extern s16 D_0016EF50;
extern u16 D_0016EF48, D_0016EF4A, D_0016EF4C, D_0016EF4E;
extern void (*D_0016EF52)(void);
extern u8 D_0016EF56, D_0016EF57;
extern s16 D_0016EF68, D_0016EF6A, D_0016EF6C, D_0016EF6E, D_0016EF70;
extern void (*D_0016EF72)(void);
extern u8 D_0016EF76, D_0016EF77;
extern s16 D_0016EF80;
extern u16 D_0016EF78, D_0016EF7A, D_0016EF7C, D_0016EF7E;
extern void (*D_0016EF82)(void);
extern u8 D_0016EF86, D_0016EF87;
extern s16 D_0016EF90;
extern u16 D_0016EF88, D_0016EF8A, D_0016EF8C, D_0016EF8E;
extern void (*D_0016EF92)(void);
extern u8 D_0016EF96, D_0016EF97;
extern s16 D_0016EFB0;
extern u16 D_0016EFA8, D_0016EFAA, D_0016EFAC, D_0016EFAE;
extern void (*D_0016EFB2)(void);
extern u8 D_0016EFB6, D_0016EFB7;
extern s16 D_0016EFD8, D_0016EFDA, D_0016EFDC, D_0016EFDE, D_0016EFE0;
extern void (*D_0016EFE2)(void);
extern u8 D_0016EFE6, D_0016EFE7;
extern void (*D_0016F062)(void);

void func_00075970(void)
{
    int i;

    for (i = 0; i < 20; i++) {
        (D_0016EF36 + 0x10)[i * 0x10] = 0;
        (D_0016EF37 + 0x10)[i * 0x10] = 0;
        *(s32 *)&(D_0016EF32 + 0x10)[i * 0x10] = 0;
    }

    D_0016EF38 = 0;
    D_0016EF3A = 0;
    D_0016EF3C = 0x280;
    D_0016EF3E = 0x24;
    D_0016EF40 = -1;
    D_0016EF42 = func_00077560;
    D_0016EF46 = 1;
    D_0016EF47 = 1;

    D_0016EF68 = 0xc0;
    D_0016EF6A = 0x30;
    D_0016EF6C = 0x1c0;
    D_0016EF6E = 0x32;
    D_0016EF70 = -1;
    D_0016EF72 = func_000741E0;
    D_0016EF76 = 1;
    D_0016EF77 = 1;

    D_0016EF48 = 0xc0;
    D_0016EF4A = 0x34;
    D_0016EF4C = 0x1c2;
    D_0016EF4E = 0x136;
    D_0016EF50 = -1;
    D_0016EF52 = func_000740F0;
    D_0016EF56 = 1;
    D_0016EF57 = 1;

    D_0016EF78 = 0x18;
    D_0016EF7A = 0x160;
    D_0016EF7C = 0x23e;
    D_0016EF7E = 0x1c0;
    D_0016EF80 = -1;
    D_0016EF82 = func_00075310;
    D_0016EF86 = 1;
    D_0016EF87 = 1;

    D_0016EF88 = 0x1ce;
    D_0016EF8A = 0x3c;
    D_0016EF8C = 0x230;
    D_0016EF8E = 0x156;
    D_0016EF90 = -1;
    D_0016EF92 = func_00075630;
    D_0016EF96 = 1;
    D_0016EF97 = 1;

    D_0016EFA8 = 0xa;
    D_0016EFAA = 0x3c;
    D_0016EFAC = 0xb8;
    D_0016EFAE = 0x162;
    D_0016EFB0 = -1;
    D_0016EFB2 = func_00076EF0;
    D_0016EFB6 = 1;
    D_0016EFB7 = 1;

    D_0016EFD8 = 0xb8;
    D_0016EFDA = 0x24;
    D_0016EFDC = 0x1ce;
    D_0016EFDE = 0x1e0;
    D_0016EFE0 = -1;
    D_0016EFE2 = 0;
    D_0016EFE6 = 0;
    D_0016EFE7 = 1;

    D_0016F062 = func_00076000;
}

int abs(int);
#pragma intrinsic(abs)

extern unsigned int func_00011430(void);
extern void func_00076100(void);

extern unsigned char D_000D4CF8;
extern short D_000F3DCA;
extern unsigned char D_0016F066;
extern int D_00170EA8;
extern short D_00183AF2;
extern short D_00183B00;
extern short D_00183B02;
extern unsigned int D_001A473C;
extern int D_001A4740;
extern int D_001A4744;
extern int D_001A4748;
extern int D_001A47E8;
extern int D_001A4818;
extern int D_001A481C;
extern int D_001A4820;
extern int D_001A4824;
extern int D_001A4828;
extern int D_001A482C;
extern int D_001A4830;
extern int D_001A4834;

/* The result is unused in this body; void until a caller shows otherwise. */
void func_00075BD0(void)
{
    int tick;

    tick = func_00011430();
    if (D_001A4828) {
        D_0016EFB6 = 1;
        D_001A4828 = 0;
    }
    if (D_001A4834) {
        D_0016EF56 = 1;
        D_0016EF76 = 1;
        D_001A4834 = 0;
    }
    if (D_001A4830 && !D_000D4CF8 && !D_00170EA8 && D_000F3DCA != -1) {
        D_0016EF86 = 1;
        D_001A4830 = 0;
    }
    if (D_001A482C && !D_000D4CF8 && !D_00170EA8) {
        D_0016EF96 = 1;
        D_001A482C = 0;
    }
    if (D_000D4CF8 && !D_00170EA8) {
        D_0016F066 = 1;
    }
    if (D_00183B02 > 0xc0 && D_00183B02 < 0x1c0 && D_00183B00 > 0x34 && D_00183B00 < 0x134) {
        D_0016EF56 = 1;
        D_0016EF76 = 1;
        D_001A4834 = 1;
    } else if (D_00183B02 > 0x18 && D_00183B02 < 0x280 && D_00183B00 > 0x170 && D_00183B00 < 0x1c0) {
        if (!D_000D4CF8 && !D_00170EA8 && D_000F3DCA != -1) {
            D_0016EF86 = 1;
            D_001A4830 = 1;
        }
    } else if (D_00183B02 > 0x1ce && D_00183B02 < 0x230 && D_00183B00 > 0x3c && D_00183B00 < 0x156) {
        if (!D_000D4CF8 && !D_00170EA8) {
            D_0016EF96 = 1;
            D_001A482C = 1;
        }
    }
    if ((D_001A4744 && !D_001A47E8) || (D_001A4740 && !D_001A4748)) {
        if (tick - D_001A4818 > 2) {
            D_001A481C = tick;
            D_001A4744 = 0;
            D_001A4740 = 0;
            D_001A4828 = 1;
            D_0016EFB6 = 1;
        }
    }
    if (abs(D_001A4824 - D_00183B02) > 6 || abs(D_001A4820 - D_00183B00) > 6
        || D_000D4CF8 || D_00170EA8 || D_00183AF2) {
        D_001A481C = tick;
    }
    D_001A4824 = D_00183B02;
    D_001A4820 = D_00183B00;
    if (tick - D_001A481C > 5) {
        if (D_0016EFA8 < D_001A4824 && D_0016EFAC > D_001A4824
            && D_0016EFAA < D_001A4820 && D_0016EFAE > D_001A4820) {
            D_0016EFB6 = 1;
            D_001A4828 = 1;
        }
        if (D_0016EF88 < D_001A4824 && D_0016EF8C > D_001A4824
            && D_0016EF8A < D_001A4820 && D_0016EF8E > D_001A4820 && D_001A4748) {
            D_001A4818 = tick;
            D_001A4740 = D_001A4748;
            D_0016EFB6 = 1;
            D_001A4828 = 1;
        }
        if (D_0016EF48 < D_001A4824 && D_0016EF4C > D_001A4824
            && D_0016EF4A < D_001A4820 && D_0016EF4E > D_001A4820 && D_001A47E8 > 0) {
            D_001A4818 = tick;
            D_001A4744 = D_001A47E8;
            D_0016EFB6 = 1;
            D_001A4828 = 1;
        }
        if (D_0016EF78 < D_001A4824 && D_0016EF7C > D_001A4824
            && D_0016EF7A < D_001A4820 && D_0016EF7E > D_001A4820 && D_001A47E8 > 0) {
            D_001A4818 = tick;
            D_001A4744 = D_001A47E8;
            D_0016EFB6 = 1;
            D_001A4828 = 1;
        }
    }
    if (tick > D_001A473C) {
        D_001A473C = tick;
        func_00076100();
    }
}
