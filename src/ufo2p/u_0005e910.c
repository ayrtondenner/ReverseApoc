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
INCLUDE_ASM(func_0005EB20);
void func_0005EDA0(void)
{
    return;
}

/*
 * One table of 0x18-byte records at D_001296A4: the byte at +0x01 and the word at +0x12 have
 * their own symbols (D_001296A5, D_001296B6), so each is declared as a field column.
 */
struct unk_0018 {
    /* 0x00 */ u8 f_00;
    /* 0x01 */ u8 pad_01[0x17];
}; /* size: 0x18 */
extern struct unk_0018 D_001296A4[];
extern struct unk_0018 D_001296A5[];

struct unk_0018_word {
    /* 0x00 */ s16 f_00;
    /* 0x02 */ u8 pad_02[0x16];
}; /* size: 0x18 */
extern struct unk_0018_word D_001296B6[];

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
INCLUDE_ASM(func_0005F460);
INCLUDE_ASM(func_0005F5E0);
