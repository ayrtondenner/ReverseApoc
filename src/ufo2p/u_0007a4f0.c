/*
 * src/ufo2p/u_0007a4f0.c: translation unit u_0007a4f0 of UFO2P.EXE, 0x0007A4F0..0x0007BDB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0007a4f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0007A4F0);
INCLUDE_ASM(func_0007A590);
INCLUDE_ASM(func_0007A5D0);
INCLUDE_ASM(func_0007A890);
INCLUDE_ASM(func_0007ABB0);
INCLUDE_ASM(func_0007AC10);
INCLUDE_ASM(func_0007AC90);
INCLUDE_ASM(func_0007AD00);

char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)
struct unk_007E {
    /* 0x00 */ char name[0x21];
    /* 0x21 */ s8 f21;
    /* 0x22 */ u8 pad_22[0x32];
    /* 0x54 */ s16 f54;
    /* 0x56 */ u8 pad_56[0x20];
    /* 0x76 */ s16 f76;
    /* 0x78 */ s16 f78;
    /* 0x7A */ u8 pad_7A[3];
    /* 0x7D */ s8 f7d;
};
extern short hover_info_changed;
extern short D_00173DC8[];
char *func_00063800(int a, int b);
int func_0002B320(char *buf, int x, int y, int c, int d);
int func_0004E420(struct unk_007E *p);
int func_00060500(struct unk_007E *p);
int func_00060860(struct unk_007E *p);
void func_000B4470(int i);

/* void: EAX at ret holds only the last callee's leftovers */
void func_0007AED0(struct unk_007E *p)
{
    char buf[240];

    if (p->f7d != -1 && p->f21 == 0) {
        strcpy(buf, func_00063800(0x18, 0x2f));
        strcat(buf, p->name);
        func_0002B320(buf, (signed char)(p->f76 / 32), (signed char)(p->f78 / 32), -1, 0);
    }
    if (func_0004E420(p) != 0) {
        hover_info_changed = 1;
    }
    if (func_00060500(p) != -1) {
        func_00060860(p);
    }
    if (p->f54 != -1) {
        func_000B4470(p->f54);
        D_00173DC8[p->f54 * 79] = -1;
        p->f54 = -1;
    }
    p->f7d = -1;
}

INCLUDE_ASM(func_0007AFF0);
INCLUDE_ASM(func_0007B270);
INCLUDE_ASM(func_0007B2B8);
INCLUDE_ASM(func_0007B2E7);
INCLUDE_ASM(func_0007BB23);
INCLUDE_ASM(func_0007BDA8);


 /* size: at least 0x7E */
