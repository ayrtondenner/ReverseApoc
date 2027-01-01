/*
 * src/ufo2p/u_000b7b00.c: translation unit u_000b7b00 of UFO2P.EXE, 0x000B7B00..0x000B8000 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b7b00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_00248DB0;

void func_000B7B00(void)
{
    D_00248DB0 = 1;
}

INCLUDE_ASM(func_000B7B10);
INCLUDE_ASM(func_000B7B20);

extern char *D_00182CB0;
extern int *D_00182D5C;
extern int *D_00182D78;
extern int D_00248DAC;
extern char D_000D4564[];
extern char D_000D456C[];
extern char D_000D4574[];
extern char D_000D4578[];
extern int D_001392C8;
void func_0002E430(void);
void func_0002F220(void);
void func_0002E470(int);
char *func_00063800(int group, int index);
signed char func_000B7800(char *);
int func_0002E640(int, int, int, int, int, int *, int, void (*)(void), int);
void func_0002F7F0(int, int, int *, int, int, char *);
void func_000B7A90(void);
void func_000B7B10(void);
void func_000B7B20(void);

void func_000B7B30(void)
{
    int a;
    int b;

    func_0002E430();
    func_0002F220();
    func_0002E470((int)D_00182CB0);
    func_0002E640(0x25a, 0x28, 0x280, 0x50, 0, D_00182D5C + D_00182D78[13], func_000B7800(D_000D4564), func_000B7A90, (int)func_00063800(0x26, 0x77));
    func_0002E640(0x25a, 0x50, 0x280, 0x78, 0, D_00182D5C + D_00182D78[29], 0, func_000B7B10, (int)func_00063800(0x26, 0x4b));
    func_0002E640(0x25a, 0x78, 0x280, 0xa0, 0, D_00182D5C + D_00182D78[30], 0, func_000B7B20, (int)func_00063800(0x26, 0x42));
    func_0002E640(0x25a, 0x1bb, 0x280, 0x1e0, 0, D_00182D5C + D_00182D78[5], func_000B7800(D_000D456C), func_000B7B00, 0);
    a = func_0002E640(0x21e, 0x63, 0x234, 0x7b, 0, D_00182D5C + D_00182D78[1], func_000B7800(D_000D4574), 0, 0);
    b = func_0002E640(0x21e, 0x1bd, 0x234, 0x1d3, 0, D_00182D5C + D_00182D78[0], func_000B7800(D_000D4578), 0, 0);
    func_0002F7F0(a, b, D_00182D5C + D_00182D78[4], 0, D_00248DAC, (char *)&D_001392C8);
}

struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xaa];
    /* 0xAA */ u16 unk_AA;
    /* 0xAC */ u8 pad_AC[0x1c];
    /* 0xC8 */ u8 unk_C8;
    /* 0xC9 */ u8 pad_C9[0x19];
};
struct unk_000C {
    /* 0x00 */ u8 pad_00[8];
    /* 0x08 */ char *unk_08;
};
extern char D_000D4580[];
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern s16 D_000D4D14;
extern struct unk_000C *D_0017FB4C;
extern struct unk_00E2 *D_0018276C;
extern char *D_00182DEC;
void *memmove(void *dst, const void *src, unsigned int n);
int func_00018A00(char *name);
int func_00027020(char *text, int font, int x, int y, int flags);
int func_00028100(char *text, int font, int x, int y, int flags);
void func_000B8770(void);
void func_000B87F0(int a, int b, int c, int d);
void func_000B8DB0(void);
void func_000B9340(int a);

/* Draws the alert screen: the ufodata alert picture, its captions, and the texts of record arg. */
void func_000B7D40(int arg)
{
    func_000B8770();
    func_000B8DB0();
    func_000B87F0(0x34, 0x75, 0x212, 0x1cd);
    func_00018A00(D_000D4580);
    memmove(D_00182CB0, D_00182DEC, 0x4b000);
    D_000D4CD6 = 0;
    D_000D4CD8 = 0;
    D_000D4CDA = 0x280;
    D_000D4CDC = 0x1e0;
    D_000D4D14 = 0x140;
    func_00027020(func_00063800(0x25, 0x13f), 0xe6, 0, 6, 2);
    D_000D4D14 = 0xa0;
    func_00027020(func_00063800(0x16, 0x74), 3, 0, 0x63, 0);
    D_000D4D14 = 0x1aa;
    func_00027020(func_00063800(0x16, 0x75), 3, 0, 0x63, 0);
    func_00028100(D_0017FB4C->unk_08, 1, 0x23c, 9, 0);
    func_00027020(func_00063800(0x2c, 0xe), 3, 0x61, 0x39, 0);
    func_00027020(func_00063800(9, D_0018276C[arg].unk_C8), 2, -1, -1, 0);
    func_00027020(func_00063800(0x2c, 0xf), 3, 0x12e, 0x39, 0);
    func_00027020(func_00063800(6, D_0018276C[arg].unk_AA), 2, -1, -1, 0);
    func_000B7B30();
    func_000B9340(D_001392C8);
}

INCLUDE_ASM(func_000B7F30);



 /* size: 0xE2 */

 /* size: at least 0x0C */
