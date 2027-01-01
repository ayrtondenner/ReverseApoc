/*
 * src/tacp/u_0003d8a0.c: translation unit u_0003d8a0 of TACP.EXE, 0x0003D8A0..0x00040B40 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003d8a0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0003D8A0);
INCLUDE_ASM(func_0003DD80);
INCLUDE_ASM(func_000401C0);

struct unk_000E {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 kind;
    /* 0x05 */ u8 unit;
    /* 0x06 */ u8 pad_06[2];
    /* 0x08 */ s16 field_08;
    /* 0x0A */ s16 field_0a;
    /* 0x0C */ s16 field_0c;
};
extern s16 D_000E6D42;
extern u8 D_001B24AC[];
extern s16 D_002CCE70;
extern s16 D_002CCE72;
extern s16 D_002CCE74;
extern struct unk_000E *func_00021180(void);

void func_000403C0(void)
{
    s16 i;
    struct unk_000E *p;
    u8 unit;

    if (D_002CCE72 != -1 && D_000E6D42 != 0) {
        for (i = 0; i < D_000E6D42; i++) {
            p = func_00021180();
            if (p != 0) {
                unit = D_001B24AC[i * 2];
                p->kind = 5;
                p->unit = unit;
                p->field_08 = D_002CCE74;
                p->field_0a = D_002CCE70;
                p->field_0c = D_002CCE72;
            }
        }
    }
}

INCLUDE_ASM(func_00040440);

struct unk_049C {
    /* 0x000 */ u8 pad_000[0xAE];
    /* 0x0AE */ s16 unk_0AE;
    /* 0x0B0 */ u8 pad_0B0[0x0A];
    /* 0x0BA */ s16 unk_0BA;
    /* 0x0BC */ s16 unk_0BC;
    /* 0x0BE */ s16 unk_0BE;
    /* 0x0C0 */ u8 pad_0C0[0x08];
    /* 0x0C8 */ u16 unk_0C8;
    /* 0x0CA */ u8 pad_0CA[0x3D2];
};
extern struct unk_049C tacrec_table[];
extern s16 D_000E4D6E;
extern s16 D_000E4D70;
extern s16 D_000E4D72;
extern s16 D_000E4D74;
extern s16 D_000E4D76;
extern s16 D_000E4D78;
extern s16 D_000E4D7A;
extern s16 D_000E6BF6;
extern int D_000E6BF8;
extern int D_000E6BFC;
extern s16 D_000E6C18;
extern s16 D_000E6C1A;
extern s16 D_000E6C38;
extern s16 D_000E6CC0;
extern s16 D_00284CEE;
extern s16 D_002B6F68;
extern s16 D_002B6F6A;
extern void func_00016820(void);
extern void func_00017630(void);
extern void func_00019FA0(void);
extern void func_0001B9F0(void);
extern void func_0001C100(int);
extern void func_0001C250(void);
extern void func_00026197(void);
extern void func_00044B10(int);
extern void func_00056D70(void);
extern void func_0005CA80(void);

/* void: EAX only holds a callee's result at both returns. */
void func_000404E0(short index)
{
    struct unk_049C *p;
    short a;
    short b;

    p = &tacrec_table[index];
    if (D_000E6C38 == 0) {
        func_00056D70();
        D_000E6BF8 = p->unk_0BA - p->unk_0BC - 320;
        D_000E6BFC = (p->unk_0BA + p->unk_0BC) / 2 - p->unk_0BE - 176;
        D_000E6BFC += p->unk_0AE * 40;
        D_000E6BFC -= p->unk_0C8 / 2;
        a = D_000E6BFC - D_000E6BF8 / 2 - 680;
        b = D_000E6BF8 + a + 320;
        D_002B6F6A = b / 24;
        D_000E4D70 = b % 24;
        D_002B6F68 = a / 24;
        D_000E4D72 = a % 24;
        D_000E6BF6 = D_000E6BF8 % 2;
        if (D_000E4D6E != p->unk_0AE) {
            D_000E4D6E = p->unk_0AE;
            D_000E6CC0 = 1;
            D_00284CEE = 1;
        }
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00016820();
        func_0001C250();
        func_0005CA80();
        func_00019FA0();
        if (D_000E6C18 > 0)
            func_0001B9F0();
        func_0001C100(D_000E6C1A);
        func_00017630();
        D_000E4D74 = 0;
        D_000E4D76 = 0;
        D_000E4D78 = 640;
        D_000E4D7A = 352;
        func_00026197();
    } else {
        func_00044B10(index);
    }
}

INCLUDE_ASM(func_000406E0);
INCLUDE_ASM(func_000408A0);

 /* size: 0x49C */



 /* size: 0x0E */
