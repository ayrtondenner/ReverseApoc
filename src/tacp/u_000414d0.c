/*
 * src/tacp/u_000414d0.c: translation unit u_000414d0 of TACP.EXE, 0x000414D0..0x00041780 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000414d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000414D0);
struct unk_0016 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 kind;
    /* 0x05 */ u8 unit;
    /* 0x06 */ s16 pad_06;
    /* 0x08 */ s16 field_08;
    /* 0x0A */ s16 field_0A;
    /* 0x0C */ s16 field_0C;
    /* 0x0E */ s16 field_0E;
    /* 0x10 */ s16 field_10;
    /* 0x12 */ s16 field_12;
    /* 0x14 */ s16 field_14;
};
extern struct unk_0016 *func_00021180(void);
extern short D_000E6D42;
extern short D_001B24AC[];
extern short D_000E6C38;
extern short D_002CCE70, D_002CCE72, D_002CCE74;
extern short D_00109F7A[], D_00109F7C[];
extern int func_00041070(short);
extern int func_0004F190(int, int, int, int);

void func_00041530(void)
{
    struct unk_0016 *p;
    int i, j, offset, result;
    u8 unit;
    short mode;

    if (D_002CCE72 != -1 && D_000E6D42 != 0) {
        for (i = 0, j = 0; i < D_000E6D42; j += 2, i++) {
            p = func_00021180();
            if (p != 0) {
                unit = *(u8 *)((char *)D_001B24AC + j);
                p->kind = 9;
                mode = D_000E6C38;
                p->unit = unit;
                if (mode == 0) {
                    result = func_00041070(*(short *)((char *)D_001B24AC + j));
                    p->field_0E = result;
                } else if (D_002CCE72 != -1) {
                    offset = p->unit * 0x49c;
                    result = func_0004F190(*(short *)((char *)D_00109F7A + offset),
                        *(short *)((char *)D_00109F7C + offset), D_002CCE74, D_002CCE70);
                    p->field_0E = result;
                }
            }
        }
    }
}

extern short D_000E6D60;
extern u8 D_0010A12E[];
extern short D_00109EF0[];
extern short D_00284CE4;

/* void: the bytes cannot tell, EAX holds the index or the loop bound at ret. */
void func_000415F0(int a)
{
    struct unk_0016 *p;
    int i;
    int j;
    u8 unit;

    if (D_0010A12E[(int)D_000E6D60 + a * 0x49c] != 0 ||
        D_000E6D60 == *(short *)((char *)D_00109EF0 + a * 0x49c)) {
        for (i = 0, j = 0; i < D_000E6D42; i++) {
            p = func_00021180();
            if (p != 0) {
                unit = *(u8 *)((char *)D_001B24AC + j);
                p->kind = 0xa;
                p->unit = unit;
                p->field_0E = D_00284CE4;
            }
            j += 2;
        }
    }
}

/* size: 0x16 */



/* void: the bytes cannot tell, EAX just holds the loop bound at ret. */
void func_00041660(short a, int b, int c)
{
    struct unk_0016 *p;
    int i;
    int j;
    u8 unit;

    if (c != -1) {
        for (i = 0, j = 0; i < D_000E6D42; j += 2, i++) {
            p = func_00021180();
            if (p != 0) {
                unit = *(u8 *)((char *)D_001B24AC + j);
                p->kind = 0xb;
                p->unit = unit;
                p->field_08 = a;
                p->field_0C = c;
                p->field_0A = b;
            }
        }
    }
}

/* void: the bytes cannot tell, EAX just holds the loop bound at ret. */
void func_000416C0(int a, int b)
{
    struct unk_0016 *p;
    int i;
    int j;
    u8 unit;

    for (i = 0, j = 0; i < D_000E6D42; i++) {
        if (*(short *)((char *)D_001B24AC + j) != a) {
            p = func_00021180();
            if (p != 0) {
                unit = *(u8 *)((char *)D_001B24AC + j);
                p->kind = 6;
                p->unit = unit;
                p->field_0E = a;
                p->field_12 = b;
            }
        }
        j += 2;
    }
}

/* void: the bytes cannot tell, EAX just holds the loop bound at ret. */
void func_00041720(short a, int b, int c, int d)
{
    struct unk_0016 *p;
    int j;
    int i;
    u8 unit;

    if (c != -1) {
        for (i = 0, j = 0; i < D_000E6D42; i++) {
            p = func_00021180();
            if (p != 0) {
                unit = *(u8 *)((char *)D_001B24AC + j);
                p->kind = 0xc;
                p->unit = unit;
                p->field_08 = a;
                p->field_0C = c;
                p->field_0A = b;
                p->field_12 = d;
            }
            j += 2;
        }
    }
}
