/*
 * src/ufo2p/u_000b5020.c: translation unit u_000b5020 of UFO2P.EXE, 0x000B5020..0x000B58D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b5020`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B5020);
INCLUDE_ASM(func_000B50A0);
INCLUDE_ASM(func_000B5110);
INCLUDE_ASM(func_000B5200);
INCLUDE_ASM(func_000B52A0);

/* Byte flags, one per record kind (func_000B52A0 sets them by kind). */
extern u8 D_000DE620;
extern u8 D_000DE62A;
extern u8 D_000DE634;
extern u8 D_000DE63E;
extern u8 D_000DE652;
extern u8 D_000DE65C;
extern u8 D_000DE666;
extern u8 D_000DE670;
extern u8 D_000DE67A;

/* Record of 0xE2 bytes; the kind is the signed short at +0xAA (read with movsx). */
struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xAA];
    /* 0xAA */ s16 kind;
    /* 0xAC */ u8 pad_ac[0x36];
}; /* size: 0xE2 */

/* Pointer to the record array, indexed by record number. */
extern struct unk_00E2 *D_0018276C;

int func_000B5320(int index)
{
    int result;

    result = 1;
    switch ((int)D_0018276C[index].kind) {
    case 0:
        if (D_000DE666 != 0) result = 0;
        return result;
    case 1:
        if (D_000DE652 != 0) result = 0;
        return result;
    case 2:
        if (D_000DE65C != 0) result = 0;
        return result;
    case 3:
        if (D_000DE67A != 0) result = 0;
        return result;
    case 4:
        if (D_000DE634 != 0) result = 0;
        return result;
    case 5:
        if (D_000DE63E != 0) result = 0;
        return result;
    case 6:
        if (D_000DE670 != 0) result = 0;
        return result;
    case 7:
        if (D_000DE62A != 0) result = 0;
        return result;
    case 8:
        if (D_000DE620 != 0) result = 0;
        return result;
    case 9:
        return result;
    default:
        return result;
    }
}

INCLUDE_ASM(func_000B53E0);

/* Records of 0x92 bytes, seen from the signed short at 0x00241DB6. */
struct unk_0092 {
    /* 0x00 */ s16 index;
    /* 0x02 */ u8 pad_02[0x90];
}; /* size: 0x92 */

/* The same records, seen from the byte at 0x00241E02. */
struct unk_0092_flag {
    /* 0x00 */ u8 flag;
    /* 0x01 */ u8 pad_01[0x91];
}; /* size: 0x92 */

/* Record of 0x1B6 bytes. */
struct unk_01B6 {
    /* 0x00 */ u8 pad_00[6];
    /* 0x06 */ u8 level;
    /* 0x07 */ u8 pad_07[0xA];
    /* 0x11 */ u8 flag;
    /* 0x12 */ u8 pad_12[0x1A4];
}; /* size: 0x1B6 */

/* Table entries of 3 shorts; each of the entry's shorts has its own symbol. */
struct unk_0006 {
    /* 0x00 */ s16 value;
    /* 0x02 */ s16 pad_02[2];
}; /* size: 0x6 */

/* Table entries of 2 shorts; each of the entry's shorts has its own symbol. */
struct unk_0004 {
    /* 0x00 */ s16 value;
    /* 0x02 */ s16 pad_02;
}; /* size: 0x4 */

extern struct unk_0092 D_00241DB6[];
extern struct unk_0092_flag D_00241E02[];
extern struct unk_01B6 *D_0017FB4C;
extern int D_000E0E7C;
extern int D_002440C4;
extern int D_002440D4;
extern struct unk_0006 D_0013ACFC[][12]; /* first kind */
extern struct unk_0006 D_0013ACFE[][12]; /* second kind */
extern struct unk_0006 D_0013AD00[][12]; /* count of the second kind */
extern struct unk_0004 D_0013AFCC[][12]; /* kind */
extern struct unk_0004 D_0013AFCE[][12]; /* its count */
extern s16 D_0013B1AC[][12][2];

u16 func_0005CD00(int);
int func_000AE050(int, int, int);

int func_000B5430(void)
{
    int saved;
    int result;
    int index;
    int level;
    int roll;
    int kind;
    int count;
    int count2;
    int i;

    saved = D_002440C4;
    result = 1;
    if (D_00241E02[D_002440D4].flag != 0) {
        index = D_00241DB6[D_002440D4].index;
        level = D_0017FB4C[index].level + (D_000E0E7C - 1);
        if (D_0017FB4C[index].flag != 0) level += 3;
        if (level < 0) level = 0;
        if (level >= 12) level = 11;

        roll = func_0005CD00(9);
        /* count holds the first kind here: the reuse decides the stack slots of the two counts. */
        count = D_0013ACFC[roll][level].value;
        if (D_002440C4 < 500) func_000AE050(index, count, 0);
        else result = 0;
        kind = D_0013ACFE[roll][level].value;
        count = D_0013AD00[roll][level].value;
        for (i = 0; i < count; i++) {
            if (D_002440C4 < 500) func_000AE050(index, kind, 2);
            else result = 0;
        }

        roll = func_0005CD00(9);
        kind = D_0013AFCC[roll][level].value;
        count2 = D_0013AFCE[roll][level].value;
        for (i = 0; i < count2; i++) {
            if (D_002440C4 < 500) func_000AE050(index, kind, 2);
            else result = 0;
        }

        roll = func_0005CD00(9);
        for (i = 0; i < 2; i++) {
            kind = D_0013B1AC[roll][level][i];
            if (kind != 0) {
                if (D_002440C4 < 500) func_000AE050(index, kind, 2);
                else result = 0;
            }
        }
    }
    if (result == 0) D_002440C4 = saved;
    return result;
}

struct unk_02BE {
    /* 0x000 */ u8 pad_000[2];
    /* 0x002 */ char unk_002[0x2BC];
};
extern struct unk_02BE D_000D942E[];
extern char D_000D41A8[];
extern char D_000D41BC[];
extern char D_000D41C0[];
extern char D_00170998[];
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern s16 D_000D4D12;
extern s16 D_000D4D14;
extern s16 hover_info_changed;
extern s16 D_00183A80;
extern char *D_00182CB0;
extern char *D_00182DEC;
extern int *D_00182D5C;
extern int *D_00182D78;
extern int D_001A1138;
void *memmove(void *dst, const void *src, unsigned int n);
void func_000134C0(void);
void func_00016864(void);
void func_0001695B(void);
void func_00016F03(void);
void func_000181A6(int a, int b, int c, int d);
int func_00018A00(char *name);
void func_00027020(char *text, int a, int b, int c, int d);
void func_0002E430(void);
void func_0002E470(char *p);
void func_0002E540(void);
int func_0002E640(int a, int b, int c, int d, int e, int *f, signed char g, void (*h)(void), char *i);
void func_0002EA00(void);
void func_0002EEB0(void);
void func_0002F220(void);
char *func_00063800(int a, int b);
void func_00080A10(void);
void func_000880F0(char *p, int a);
void func_00088150(char *p);
void func_000881C0(char *p);
void func_000B5E30(void);
void func_000B5FD0(void);
signed char func_000B7800(char *name);

void func_000B5640(int index)
{
    int done;

    do {
        D_000D4CD8 = 0;
        D_000D4CD6 = 0;
        D_000D4CDA = 0x280;
        D_000D4CDC = 0x1e0;
        func_00016F03();
        func_000880F0(D_00170998, 0);
        func_00018A00(D_000D41A8);
        memmove(D_00182CB0, D_00182DEC, 0x4b000);
        D_000D4D14 = 0x140;
        func_00027020(func_00063800(0x16, 0x81), 0xe6, 0, 6, 2);
        D_000D4D14 = 0x12c;
        func_00027020(D_000D942E[index].unk_002, 1, 0x8c, 0x1a4, 0);
        D_000D4D14 = 0x12c;
        D_000D4D12 = 0x244;
        func_00027020(func_00063800(0x16, 0x82), 1, 0, 0x1b8, 0);
        func_0002E430();
        func_0002F220();
        func_0002E470(D_00182CB0);
        func_0002E640(0x25a, 0x28, 0x280, 0x4b, 0, &D_00182D5C[D_00182D78[0x1d]],
                      func_000B7800(D_000D41BC), func_00080A10, func_00063800(0x26, 0x4b));
        done = func_0002E640(0x25a, 0x1bb, 0x280, 0x1e0, 0, &D_00182D5C[D_00182D78[5]],
                             func_000B7800(D_000D41C0), 0, 0);
        func_00016864();
        func_00088150(D_00170998);
        hover_info_changed = 0;
        do {
            if (hover_info_changed) {
                hover_info_changed = 0;
                D_000D4CD6 = 0x24c;
                D_000D4CDA = 0x280;
                D_000D4CD8 = 0x28;
                D_000D4CDC = 0x1e0;
                func_000181A6(0x24c, 0x28, 0x280, 0x1e0);
                func_0002E540();
                func_0002EEB0();
                func_0001695B();
            }
            func_000134C0();
            func_0002EA00();
            func_000B5E30();
            func_000B5FD0();
        } while (D_001A1138 == 0);
    } while (D_001A1138 != done);
    func_000881C0(D_00170998);
    func_00016F03();
    func_00016864();
    func_0002E430();
    D_00183A80 = 1;
    hover_info_changed = 1;
}

