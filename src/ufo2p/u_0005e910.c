/*
 * src/ufo2p/u_0005e910.c: translation unit u_0005e910 of UFO2P.EXE, 0x0005E910..0x0005F750 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0005e910`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0005E910);
INCLUDE_ASM(func_0005EA00);

/*
 * One table of 0x18-byte records at D_001296A4: the bytes at +0x01, +0x0E and +0x0F and the words
 * at +0x10 and +0x12 have their own symbols, so each is declared as a field column.
 */
struct unk_0018 {
    /* 0x00 */ u8 f_00;
    /* 0x01 */ u8 pad_01[0x17];
}; /* size: 0x18 */
extern struct unk_0018 D_001296A4[];
extern struct unk_0018 D_001296A5[];
extern struct unk_0018 D_001296B2[];
extern struct unk_0018 D_001296B3[];

struct unk_0018_word {
    /* 0x00 */ s16 f_00;
    /* 0x02 */ u8 pad_02[0x16];
}; /* size: 0x18 */
extern struct unk_0018_word D_001296B4[];
extern struct unk_0018_word D_001296B6[];

struct unk_0276 {
    /* 0x000 */ u8 pad_000[0x02];
    /* 0x002 */ s16 f_02;
    /* 0x004 */ s16 f_04;
    /* 0x006 */ u8 pad_006[0x2A];
    /* 0x030 */ s16 x;
    /* 0x032 */ s16 y;
    /* 0x034 */ s16 z;
    /* 0x036 */ u8 pad_036[0x24];
    /* 0x05A */ s16 f_5A;
    /* 0x05C */ u8 pad_05C[0x04];
    /* 0x060 */ s16 f_60;
    /* 0x062 */ u8 pad_062[0x02];
    /* 0x064 */ s16 f_64;
    /* 0x066 */ s16 f_66;
    /* 0x068 */ u8 pad_068[0x67];
    /* 0x0CF */ u8 f_CF;
    /* 0x0D0 */ s16 f_D0;
    /* 0x0D2 */ u8 pad_0D2[0x35];
    /* 0x107 */ u8 f_107;
    /* 0x108 */ u8 pad_108[0x02];
    /* 0x10A */ s16 f_10A;
    /* 0x10C */ u8 pad_10C[0x20];
    /* 0x12C */ s16 f_12C;
    /* 0x12E */ u8 pad_12E[0x2E];
    /* 0x15C */ u16 f_15C;
    /* 0x15E */ u8 pad_15E[0x2E];
    /* 0x18C */ u8 kind;
    /* 0x18D */ u8 slot[0x2D];
    /* 0x1BA */ s16 count[0x2D];
    /* 0x214 */ s16 value[0x2D];
    /* 0x26E */ u8 pad_26E[0x06];
    /* 0x274 */ s16 f_274;
}; /* size: 0x276 */
extern struct unk_0276 D_00160FD8[];

struct unk_016A_item {
    /* 0x00 */ u8 x;
    /* 0x01 */ u8 y;
    /* 0x02 */ u8 pad_02[0x06];
}; /* size: 0x08 */

struct unk_016A {
    /* 0x000 */ s16 count;
    /* 0x002 */ struct unk_016A_item item[0x2D];
}; /* size: 0x16A */
extern struct unk_016A D_0012A31C[];

struct unk_0034 {
    /* 0x00 */ u8 pad_00[0x0E];
    /* 0x0E */ u8 f_0E;
    /* 0x0F */ u8 pad_0F[0x25];
}; /* size: 0x34 */
extern struct unk_0034 D_00153068[];

extern s32 D_000D5054;
extern s16 hover_info_changed;

u16 *func_0005C910(s32 x, s32 y, s32 z);
s16 func_0005FD80(s16 id, s32 b);
s32 func_0004E3B0(struct unk_0276 *p);
s32 func_0004E2F0(struct unk_0276 *p);
s32 func_000604B0(struct unk_0276 *p);
void func_000607A0(struct unk_0276 *p);
s16 func_00073000(struct unk_0276 *unit, int index);
void func_0006BD50(void);
void func_0005F460(struct unk_0276 *p);

/* Defined right before func_0005EDA0: wcc386 drops this ret and runs into that one. */
void func_0005EB20(struct unk_0276 *p)
{
    struct unk_016A *rec;
    struct unk_0034 *tile;
    s32 x;
    s16 ok;
    s16 i;
    s16 j;
    s16 w;
    s16 h;
    struct unk_016A_item *a;
    struct unk_016A_item *b;

    rec = &D_0012A31C[p->kind];
    ok = 0;
    if (p->f_02 == 0) {
        ok = 1;
    }
    if (ok == 0 && p->f_02 == 1) {
        x = p->x;
        tile = &D_00153068[*func_0005C910(x, p->y, p->z - 1)];
        if (tile->f_0E != 0) {
            ok = func_0005FD80(p - D_00160FD8, -1);
        } else {
            ok = 1;
        }
    }
    if (ok != 0) {
        if (func_0004E3B0(p) != 0) {
            hover_info_changed = 1;
        }
        if (func_0004E2F0(p) == 7 && func_000604B0(p) != 0) {
            func_000607A0(p);
        }
        p->f_64 = 0;
        p->f_CF = 0xFF;
        p->f_66 = 8;
        p->f_10A = p->f_D0;
        if (p->f_12C == 0 && func_00073000(p, 0) != 0) {
            func_0006BD50();
            if (D_000D5054 >= 3 && D_000D5054 < 7) {
                hover_info_changed = 1;
            }
        }
        for (i = 0; i < 0x2D; i++) {
            if (p->slot[i] != 0 && p->slot[i] != 0xFF
                && p->value[i] >= D_001296B4[p->slot[i]].f_00) {
                w = D_001296B2[p->slot[i]].f_00;
                h = D_001296B3[p->slot[i]].f_00;
                for (j = 0, a = &rec->item[i]; j < rec->count; j++) {
                    b = &rec->item[j];
                    if (b->x >= a->x && b->x < a->x + w && b->y >= a->y && b->y < a->y + h) {
                        p->slot[j] = 0;
                        p->count[j] = 0;
                    }
                }
            }
            p->value[i] = 0;
        }
        if (p->f_02 == 0) {
            p->f_107 = 0;
            func_0005F460(p);
        } else {
            p->f_107 = 1;
        }
    }
}

void func_0005EDA0(void)
{
    return;
}

struct unk_0012 {
    /* 0x00 */ s16 f_00;
    /* 0x02 */ u8 pad_02[0x10];
}; /* size: 0x12 */
extern struct unk_0012 D_00129EDE[];

struct unk_026E {
    /* 0x000 */ u8 pad_000[0x18D];
    /* 0x18D */ u8 slot[0x2D];
    /* 0x1BA */ u8 pad_1BA[0x5A];
    /* 0x214 */ s16 value[0x2D];
}; /* size: 0x26E, or more */

/* Defined after func_0005EDA0: right before it, wcc386 drops this ret and runs into that one. */
s16 func_0005E970(struct unk_026E *p)
{
    s16 best;
    s16 i;
    s16 k;

    best = 0;
    for (i = 0; i < 0x2D; i++) {
        if (D_001296A4[p->slot[i]].f_00 == 2) {
            k = D_001296A5[p->slot[i]].f_00;
            if (best < D_00129EDE[D_001296A5[p->slot[i]].f_00].f_00
                && p->value[i] < D_001296B6[p->slot[i]].f_00) {
                best = D_00129EDE[k].f_00;
            }
        }
    }
    return best;
}

struct unk_02BE {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[0x13];
    /* 0x015 */ u8 active;
    /* 0x016 */ u8 kind[8][8];
    /* 0x056 */ u8 flag[8][8];
    /* 0x096 */ u8 data[0x228];
}; /* size: 0x2BE */
extern struct unk_02BE D_000D942E[];

s16 func_0005EDB0(s16 id)
{
    s16 r;
    s16 i;
    struct unk_02BE *p;

    r = -1;
    p = D_000D942E;
    i = 0;
    do {
        if (p->active != 0 && id == p->id) {
            r = i;
            break;
        }
        i++;
        p++;
    } while (i < 16);
    return r;
}

INCLUDE_ASM(func_0005EDF0);
INCLUDE_ASM(func_0005EE60);
INCLUDE_ASM(func_0005EEA0);

struct unk_0010 {
    /* 0x00 */ s16 f_00;
    /* 0x02 */ u8 data[0x0E];
}; /* size: 0x10 */
extern struct unk_0010 D_000DC01A[];

s32 func_0005F110(s16 a, s16 kind)
{
    struct unk_02BE *rec;
    s32 total;
    s32 r;
    s32 c;

    total = 0;
    rec = &D_000D942E[a];
    if (rec->active != 0) {
        for (r = 0; r < 8; r++) {
            c = 0;
            do {
                if (rec->kind[r][c] == kind && rec->flag[r][c] == 0) {
                    total += D_000DC01A[kind].f_00;
                }
                c++;
            } while (c < 8);
        }
    }
    return total;
}

INCLUDE_ASM(func_0005F180);
INCLUDE_ASM(func_0005F230);
INCLUDE_ASM(func_0005F290);
INCLUDE_ASM(func_0005F320);
struct unk_0008 {
    /* 0x00 */ s16 f_00;
    /* 0x02 */ u8 data[0x06];
};
extern struct unk_0008 D_00143F88[];

struct unk_0008 *func_0005F3B0(void)
{
    struct unk_0008 *p;
    s16 i;

    p = D_00143F88;
    i = 0;
    while (i < 50) {
        if (p->f_00 == 0) {
            break;
        }
        i++;
        p++;
    }
    if (i == 50) {
        p = 0;
    }
    return p;
}
/* Returns p: declared void, wcc386 keeps p in edx and the registers swap. */
struct unk_0008 *func_0005F3E0(void)
{
    struct unk_0008 *p;
    s16 i;

    p = D_00143F88;
    i = 0;
    do {
        i++;
        p->f_00 = 0;
        p++;
    } while (i < 50);
    return p;
}
INCLUDE_ASM(func_0005F410);

struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xA8];
    /* 0xA8 */ s16 f_A8;
    /* 0xAA */ u8 pad_AA[0x38];
}; /* size: 0xE2 */
extern struct unk_00E2 *D_0018276C;

struct unk_007E {
    /* 0x00 */ s16 f_00;
    /* 0x02 */ u8 pad_02[0x7C];
}; /* size: 0x7E */
extern struct unk_007E D_0012862A[];

extern s16 D_00170EC0[][34];
extern s16 D_00183A68;

s16 func_0004DB40(struct unk_0276 *p, s16 a);
void func_00058040(int i);
s16 func_0005CD00(s16 a);
void func_0005F410(int i);
void func_0005F750(struct unk_0276 *p);
void func_00060930(int a);
void func_00080630(int x, int y, int z);
void func_00091AF0(int i, int a);

void func_0005F460(struct unk_0276 *p)
{
    s16 i;
    s16 n;

    i = p - D_00160FD8;
    if (p->f_12C != 0) {
        switch (p->f_04) {
        case 0x1B:
            do {
                n = func_0005CD00(D_00183A68 - 1);
            } while (n == p->f_D0);
            if (func_0004DB40(p, D_0018276C[n].f_A8) != 0) {
                p->f_CF = 0;
                p->f_D0 = n;
                return;
            }
            if (p->f_02 != -1) {
                func_00058040((s16)(p - D_00160FD8));
            }
            return;
        }
        switch (p->f_15C) {
        case 0xFF:
            func_00080630(p->x, p->y, p->z);
            func_00058040(i);
            return;
        case 5:
            func_0005F410(i);
            break;
        }
        if (D_0012862A[i].f_00 != 0) {
            D_00170EC0[p->f_12C][p->f_04]++;
        }
        func_00058040(i);
        return;
    }
    /* The cast keeps the call: this unit's flags would inline func_0005EDB0. */
    if (((s16 (*)(s16))func_0005EDB0)(p->f_10A) != -1) {
        func_00091AF0(i, p->f_10A);
        func_0005F750(p);
    }
    if (p->f_274 == p->f_10A) {
        func_00060930(p->f_10A);
    }
}

void func_0005F5E0(struct unk_0276 *p)
{
    s16 n;

    n = p - D_00160FD8;
    p->f_60 = -1;
    p->f_5A = p->f_60;
    if (p->f_12C != 0) {
        switch (p->f_04) {
        case 10:
            return;
        case 14:
            func_00091AF0(n, p->f_10A);
            func_00058040(n);
            return;
        }
        if (p->f_04 != 11 && p->f_04 != 12 && p->f_04 != 13 && p->f_04 != 15) {
            D_00170EC0[p->f_12C][p->f_04]++;
        }
        switch (p->f_15C) {
        case 0xff:
            func_00080630(p->x, p->y, p->z);
            func_00058040(n);
            return;
        case 5:
            func_0005F410(n);
            break;
        }
        if (D_0012862A[n].f_00 != 0) {
            D_00170EC0[p->f_12C][p->f_04]++;
        }
        func_00058040(n);
    } else {
        if ((*func_0005EDB0)(p->f_10A) != -1) {
            func_00091AF0(n, p->f_10A);
            func_0005F750(p);
        }
        if (p->f_274 == p->f_10A) {
            func_00060930(p->f_10A);
        }
    }
}
