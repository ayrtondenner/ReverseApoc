/*
 * src/tacp/u_00057870.c: translation unit u_00057870 of TACP.EXE, 0x00057870..0x00058BE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00057870`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00057870);
INCLUDE_ASM(func_000578E0);
INCLUDE_ASM(func_00057D20);
INCLUDE_ASM(func_00057DE0);
INCLUDE_ASM(func_00057F70);

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x32];
    /* 0x032 */ s16 f_032;
    /* 0x034 */ s16 f_034;
    /* 0x036 */ u8 pad_036[0x27a];
    /* 0x2B0 */ s16 f_2B0;
    /* 0x2B2 */ s8 f_2B2;
    /* 0x2B3 */ u8 pad_2B3;
    /* 0x2B4 */ s16 f_2B4;
    /* 0x2B6 */ s8 f_2B6;
    /* 0x2B7 */ u8 pad_2B7;
    /* 0x2B8 */ u8 f_2B8;
    /* 0x2B9 */ u8 pad_2B9[0x1e3];
};
extern struct unk_049C tacrec_table[];
extern int D_000E6C24;

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 f_02;
    /* 0x03 */ u8 f_03;
    /* 0x04 */ u8 pad_04[0x2c];
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 f_00;
    /* 0x01 */ u8 pad_01[0x11];
}; /* size: 0x12 */

extern struct unk_0030 D_000EA2BE[];
extern struct unk_0030 D_000F2F5E[];
extern struct unk_0012 D_002B2854[];

void func_00023AA0(struct unk_049C *p);
void func_00057DE0(struct unk_0030 *p, int id);
void func_00075EF0(int index, struct unk_049C *p);

/* void: the callers decide; EAX holds the last callee's result at ret. */
void func_00057C70(s16 id)
{
    struct unk_049C *rec;
    struct unk_0030 *p;
    int i;

    rec = &tacrec_table[id];
    i = 0;
    for (p = D_000EA2BE; p < D_000F2F5E; p++, i++) {
        if (p->f_02 != -1 && p->f_03 == id) {
            if (rec->f_2B8 == 0) {
                p->f_02 = -1;
            } else if (D_002B2854[p->f_02].f_00 != 0) {
                func_00075EF0(i, &tacrec_table[id]);
                func_00057DE0(p, id);
            }
        }
    }
    rec->f_032 = -1;
    rec->f_034 = -1;
    rec->f_2B0 = -1;
    rec->f_2B4 = -1;
    func_00023AA0(rec);
}

/* void: EAX holds the record pointer at ret. */
void func_00058090(void)
{
    struct unk_049C *p;
    u16 i;

    p = tacrec_table;
    for (i = 0; i < 60; i++) {
        if (p->f_2B2 > D_000E6C24) {
            p->f_2B2 -= D_000E6C24;
        } else {
            p->f_2B2 = 0;
        }
        if (p->f_2B6 > D_000E6C24) {
            p->f_2B6 -= D_000E6C24;
        } else {
            p->f_2B6 = 0;
        }
        p++;
    }
}

INCLUDE_ASM(func_00058110);
INCLUDE_ASM(func_000581C0);
INCLUDE_ASM(func_00058830);
INCLUDE_ASM(func_00058A20);

 /* size: 0x49C */

struct unk_001A {
    /* 0x00 */ s8 type;
    /* 0x01 */ u8 f_01;
    /* 0x02 */ u8 f_02;
    /* 0x03 */ u8 pad_03;
    /* 0x04 */ s16 f_04;
    /* 0x06 */ s16 f_06;
    /* 0x08 */ s16 f_08;
    /* 0x0A */ s16 f_0A;
    /* 0x0C */ s16 f_0C;
    /* 0x0E */ s8 f_0E;
    /* 0x0F */ u8 pad_0F;
    /* 0x10 */ s16 f_10;
    /* 0x12 */ u8 pad_12[4];
    /* 0x16 */ s16 f_16;
    /* 0x18 */ u8 f_18;
    /* 0x19 */ u8 f_19;
}; /* size: 0x1A */

extern struct unk_001A D_001C6F70[];

/* The source record: a 0x26-byte element of the D_002B1EF4 array. */
struct unk_0026 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 f_04;
    /* 0x05 */ u8 pad_05[0x1b];
    /* 0x20 */ s8 f_20;
    /* 0x21 */ u8 pad_21;
    /* 0x22 */ s16 f_22;
    /* 0x24 */ u8 pad_24[2];
}; /* size: 0x26 */

extern struct unk_0026 D_002B1EF4[];

/* void: EAX holds the loop index at ret and no caller is known to read it. */
void func_00058A50(s16 a, s16 b, s16 c, struct unk_0026 *source,
                   s16 d, s16 e, s16 f, s16 g)
{
    struct unk_001A *p;
    s16 i;

    p = D_001C6F70;
    i = 0;
    do {
        if (p->type == -1) {
            break;
        }
        i++;
        p++;
    } while (i < 400);
    if (i < 400) {
        p->type = source->f_20;
        p->f_01 = source->f_04;
        p->f_04 = a;
        p->f_02 = f;
        p->f_06 = b;
        p->f_0A = d;
        p->f_16 = ((long)source - (long)D_002B1EF4) / 0x26;
        p->f_10 = g;
        p->f_08 = c;
        if (p->type == 4 || p->type == 2) {
            p->f_0A += p->f_01 / p->f_02 / 2 * 2 + 10;
        }
        p->f_0C = e;
        p->f_0E = -1;
        if (source->f_22 == 2) {
            p->f_0E = 0x1e;
        }
        p->f_19 = 0;
        p->f_18 = 0;
    }
}

void func_00058B30(s16 a, s16 b, s16 c, s16 d, s16 e, s16 f)
{
    struct unk_001A *p;
    s16 i;

    p = D_001C6F70;
    i = 0;
    do {
        if (p->type == -1) {
            break;
        }
        i++;
        p++;
    } while (i < 400);
    if (i < 400) {
        p->type = 4;
        p->f_0A = 1;
        p->f_01 = d;
        p->f_04 = a;
        p->f_02 = e;
        p->f_06 = b;
        p->f_08 = c;
        if (p->type == 4 || p->type == 2) {
            p->f_0A += p->f_01 / p->f_02 / 2 * 2 + 10;
        }
        p->f_0C = -1;
        p->f_0E = -1;
        p->f_16 = -1;
        p->f_10 = f;
        p->f_19 = 0;
        p->f_18 = 0;
    }
}
