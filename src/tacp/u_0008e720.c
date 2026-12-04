/*
 * src/tacp/u_0008e720.c: translation unit u_0008e720 of TACP.EXE, 0x0008E720..0x00090990 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0008e720`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0008E770);
INCLUDE_ASM(func_0008F3F0);
INCLUDE_ASM(func_0008F7F0);
INCLUDE_ASM(func_0008FB80);

struct unk_02B9 {
    /* 0x000 */ s16 field_000;
    /* 0x002 */ u8 pad_002[0x1e];
    /* 0x020 */ s16 field_020;
    /* 0x022 */ u8 pad_022[0x10];
    /* 0x032 */ s16 field_032;
    /* 0x034 */ s16 field_034;
    /* 0x036 */ u8 pad_036[0xca];
    /* 0x100 */ s16 field_100;
    /* 0x102 */ u8 pad_102[0x1b6];
    /* 0x2b8 */ u8 field_2b8;
}; /* size: at least 0x2B9 */

s16 func_000614C0(int, struct unk_02B9 *);
void func_0009BCA0(struct unk_02B9 *, int *, int *);

int func_0008F2F0(struct unk_02B9 *a, int mode)
{
    int x, y, result;

    result = 1;
    if (a->field_100 == 0 && (mode == 101 || mode == 102 || mode == 103 || mode == 106 || mode == 107 || mode == 110 || mode == 111))
        result = 0;
    if (a->field_2b8 == 0 && (mode == 101 || mode == 106 || mode == 107))
        result = 0;
    if (func_000614C0(a->field_032, a) == 0 && func_000614C0(a->field_034, a) == 0 && (mode == 108 || mode == 109))
        result = 0;
    func_0009BCA0(a, &x, &y);
    if (x == -1 && x == y && mode == 110)
        result = 0;
    if ((x == 26 || x == -1) && (y == 26 || y == -1) && mode == 110)
        result = 0;
    if (a->field_020 == 27 && mode != 111)
        result = 0;
    if (a->field_000 == 11 && mode == 110)
        result = 0;
    return result;
}

struct unk_02BD {
    /* 0x000 */ u8 pad_000[0x224];
    /* 0x224 */ s16 field_224;
    /* 0x226 */ u8 pad_226[0x96];
    /* 0x2BC */ u8 flags;
}; /* size: at least 0x2BD */

struct unk_0004 {
    /* 0x00 */ int v;
}; /* size: 0x04 */

int func_00091000(struct unk_02BD *a, int b, int c, int d, int e);
int func_00090990(struct unk_02BD *a, int mode, int amount, int flag);

/* int or void: the bytes cannot tell (eax holds func_00090990's result at ret); the callers decide. */
void func_00090960(struct unk_02BD *a, int b, int c, int d, volatile int e, struct unk_0004 f)
{
    int ee;

    ee = e;
    func_00090990(a, a->field_224, func_00091000(a, b, d, ee, f.v), 1);
}

int func_00090940(struct unk_02BD *a, struct unk_02BD *b)
{
    int x;

    x = (u8)(a->flags ^ 4);
    return (x | (u8)(b->flags ^ 4)) ^ 4;
}
