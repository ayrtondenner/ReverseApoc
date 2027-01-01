/*
 * src/ufo2p/u_000b8000.c: translation unit u_000b8000 of UFO2P.EXE, 0x000B8000..0x000B8B60 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b8000`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern s32 D_000D4D58;
extern s32 D_000D4D5C;
extern s32 D_001392A4[];
extern s32 D_001392B0;
extern void (*D_001392B4)(void);
extern s32 D_001392B8[];
extern s32 D_001392C4;
extern s32 D_001392C8;
extern char D_00170998[];
extern s16 hover_info_changed;
extern s16 D_00183A80;
extern char D_00248D5C[];
extern s32 D_00248DAC;
extern s32 D_00248DB0;
extern s32 D_00248DB4;
extern char D_00248DB8[];
void *memset(void *dst, int c, unsigned n);
void func_000113B0(void);
u32 func_00011430(void);
void func_000134C0(void);
void func_000135A0(void);
void func_00016864(void);
void func_0001695B(void);
void func_00016F03(void);
void func_000181A6(s32 a, s32 b, s32 c, s32 d);
void func_0002E540(void);
void func_0002EA00(void);
void func_0002EEB0(void);
void func_0002F720();
s32 func_0002FAF0(void);
void func_0004DFF0(void);
s32 func_0005CCF0(s16 a);
void func_000880F0(char *p, s32 a);
void func_00088150(char *p);
void func_000881C0(char *p);
void func_000B5B70(s32 a, s32 b, s32 c, s32 d, s32 e);
void func_000B5E30(void);
void func_000B5FD0(void);
void func_000B7B30(void);
void func_000B7D40(s32 a);
void func_000B8550(s32 a);
void func_000B8770(void);
void func_000B87F0(s32 a, s32 b, s32 c, s32 d);
void func_000B8DB0(void);
s32 func_000B9340(s32 a);

void func_000B8000(s32 arg)
{
    u32 tick;
    s32 old;
    s32 result;
    s32 changed;
    s32 i;

    D_001392C8 = 0;
    D_00248DB4 = 0;
    memset(D_00248D5C, 0, 0x50);
    memset(D_00248DB8, 0, 0xb4);
    func_00016F03();
    func_00016864();
    func_000B7D40(arg);
    func_000880F0(D_00170998, 0);
    func_00016864();
    func_000B5B70((s16)(func_0005CCF0(3) + 0xc3), -11, -1, -1, 0);
    func_000B5E30();
    func_000B5FD0();
    func_00088150(D_00170998);
    do {
        func_000134C0();
        tick = func_00011430();
        old = D_001392C8;
        D_00248DB0 = 0;
        result = func_000B9340(old);
        func_0001695B();
        if (result == 0) {
            func_0002EA00();
            changed = func_0002FAF0();
        } else {
            changed = 0;
        }
        if (D_001392B0 != 0) {
            D_001392C8 += D_001392B0;
            if (D_001392C8 < 0) {
                D_001392C8 = 0;
            }
            if (D_001392C8 > D_00248DAC) {
                D_001392C8 = D_00248DAC;
            }
            D_000D4CD6 = 0x221;
            D_000D4CDA = 0x237;
            D_000D4CD8 = 0x7b;
            D_000D4CDC = 0x1bd;
            func_000181A6(0x221, 0x7b, 0x237, 0x1bd);
            func_0002E540();
            func_0002F720();
        }
        if (old != D_001392C8 || changed != 0) {
            D_000D4CD6 = 0x221;
            D_000D4CDA = 0x237;
            D_000D4CD8 = 0x7b;
            D_000D4CDC = 0x1bd;
            func_0001695B();
        }
        func_000B5E30();
        func_000B5FD0();
        if (*(u8 *)D_001392B8 != 0) {
            D_001392C4 = 0;
            for (i = 0; i < 2; i++) {
                D_001392A4[i + 1] = 0;
                D_001392B8[i + 1] = 0;
            }
            func_000B8770();
            func_000B8DB0();
            func_000B87F0(0x34, 0x75, 0x212, 0x1cd);
            D_000D4CD6 = 0x221;
            D_000D4CDA = 0x237;
            D_000D4CD8 = 0x7b;
            D_000D4CDC = 0x1bd;
            func_000181A6(0x221, 0x7b, 0x237, 0x1bd);
            func_000B7B30();
            D_000D4CD6 = 0x221;
            D_000D4CDA = 0x237;
            D_000D4CD8 = 0x7b;
            D_000D4CDC = 0x1bd;
            func_0001695B();
            *(u8 *)D_001392B8 = 0;
        }
        if (D_001392B4 != 0) {
            D_001392C4 = 0;
            for (i = 0; i < 2; i++) {
                D_001392A4[i + 1] = 0;
                D_001392B8[i + 1] = 0;
            }
            func_000881C0(D_00170998);
            D_001392B4();
            D_001392B4 = 0;
            func_00016F03();
            func_00016864();
            func_000B7D40(arg);
            func_000880F0(D_00170998, 0);
            func_00016864();
            func_00088150(D_00170998);
        }
        if (D_00248DB4 != 0) {
            func_000B7D40(arg);
            func_00016864();
            D_00248DB4 = 0;
        }
        if (hover_info_changed != 0) {
            hover_info_changed = 0;
            D_000D4CD6 = 0x235;
            D_000D4CDA = 0x280;
            D_000D4CD8 = 0x24;
            D_000D4CDC = 0x1e0;
            func_000181A6(0x235, 0x24, 0x280, 0x1e0);
            func_0002E540();
            func_0002EEB0();
            func_0001695B();
        }
        while (func_00011430() < tick + 1) {
        }
    } while (D_00248DB0 == 0);
    if (D_00248DB0 == 2) {
        func_000B8550(arg);
    }
    D_001392C4 = 0;
    for (i = 0; i < 2; i++) {
        D_001392A4[i + 1] = 0;
        D_001392B8[i + 1] = 0;
    }
    func_000881C0(D_00170998);
    func_00016F03();
    func_00016864();
    D_000D4D58 = D_00248DB0 == 2;
    func_000135A0();
    hover_info_changed = 1;
    D_00183A80 = 1;
    D_000D4D5C = 0;
    func_0004DFF0();
    func_000113B0();
    func_00016864();
}

INCLUDE_ASM(func_000B8420);
INCLUDE_ASM(func_000B8450);
INCLUDE_ASM(func_000B84A0);
INCLUDE_ASM(func_000B8550);
INCLUDE_ASM(func_000B8770);
INCLUDE_ASM(func_000B87C0);
INCLUDE_ASM(func_000B87F0);
INCLUDE_ASM(func_000B88B0);
INCLUDE_ASM(func_000B89C0);
INCLUDE_ASM(func_000B89E0);
INCLUDE_ASM(func_000B8A70);
INCLUDE_ASM(func_000B8B00);

/* The two-dword arrays the reset loops clear start at 0x001392A8 and 0x001392BC. They are
 * reached from the symbols 4 bytes below, which the original's fixups name; the first byte of
 * D_001392B8 is a separate redraw flag. */
