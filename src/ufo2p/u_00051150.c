/*
 * src/ufo2p/u_00051150.c: translation unit u_00051150 of UFO2P.EXE, 0x00051150..0x000514A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00051150`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern char D_00182AD4[];
extern short D_00183A56;
extern short hover_info_changed;
extern char D_00182A6C[];
extern int D_000D5054;
extern unsigned char D_000D9443[];
extern char D_000D942E[];
extern short D_00183A52[];

struct unk_0276;
void func_00051250(struct unk_0276 *p);
int func_0004E420(struct unk_009A *p);

struct unk_009A {
    /* 0x00 */ u8 pad_00[0x21];
    /* 0x21 */ u8 flag_21;
    /* 0x22 */ u8 pad_22[2];
    /* 0x24 */ s16 index_24;
    /* 0x26 */ u8 pad_26[0x48];
    /* 0x6E */ u8 flag_6e;
    /* 0x6F */ u8 pad_6f[5];
    /* 0x74 */ s16 field_74;
    /* 0x76 */ u8 pad_76[7];
    /* 0x7D */ u8 mode_7d;
    /* 0x7E */ u8 pad_7e[2];
    /* 0x80 */ s16 field_80;
    /* 0x82 */ s16 field_82;
    /* 0x84 */ s16 field_84[10];
    /* 0x98 */ s16 field_98;
}; /* size: 0x9A or more (not read) */

void func_00051150(void)
{
    struct unk_009A *p;
    int i;
    int off;
    int v;

    for (i = 0, off = 0; i < D_00183A52[D_000D5054]; off += 4, i++) {
        p = *(struct unk_009A **)(D_00182A6C + off + D_000D5054 * 0x34);
        if (D_000D9443[p->index_24 * 0x2BE] != 0 && p->flag_21 == 0) {
            p->flag_6e = 1;
            if (func_0004E420(p) != 0)
                hover_info_changed = 1;
            v = *(short *)(D_000D942E + p->index_24 * 0x2BE);
            p->field_80 = v;
            p->field_74 = -1;
            if (p->mode_7d == 1) {
                p->field_98 = 0;
                p->field_82 = -1;
            } else {
                p->field_84[p->field_98] = -1;
            }
        }
    }
}

/* void: EAX only holds the loop count at ret */
void func_00051210(void)
{
    void *value;
    int offset;
    int i;

    value = 0;
    for (i = 0, offset = 0; i < D_00183A56; ) {
        value = *(void **)(D_00182AD4 + offset);
        offset += 4;
        i++;
        func_00051250(value);
    }
    if (value != 0)
        hover_info_changed = 1;
}

struct unk_0276 {
    /* 0x000 */ u8 pad_000[2];
    /* 0x002 */ s16 f_02;
    /* 0x004 */ u8 pad_004[0x2A];
    /* 0x02E */ s16 f_2E;
    /* 0x030 */ s16 x;
    /* 0x032 */ s16 y;
    /* 0x034 */ s16 z;
    /* 0x036 */ u8 pad_036[0x99];
    /* 0x0CF */ u8 f_CF;
    /* 0x0D0 */ s16 f_D0;
    /* 0x0D2 */ s16 f_D2;
    /* 0x0D4 */ u8 pad_0D4[0x36];
    /* 0x10A */ s16 f_10A;
    /* 0x10C */ u8 pad_10C[0x50];
    /* 0x15C */ s16 f_15C;
    /* 0x15E */ u8 pad_15E[0x116];
    /* 0x274 */ s16 f_274;
}; /* size: 0x276 */

struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xA8];
    /* 0xA8 */ s16 f_A8;
    /* 0xAA */ u8 pad_AA[0x38];
}; /* size: 0xE2 */

struct unk_02D4 {
    /* 0x000 */ u8 pad_000[4];
    /* 0x004 */ s16 x[10];
    /* 0x018 */ s16 y[10];
    /* 0x02C */ s16 z[10];
    /* 0x040 */ s16 f_40[10];
    /* 0x054 */ u8 pad_054[0x280];
}; /* size: 0x2D4 */

struct unk_0008 {
    /* 0x00 */ s16 x;
    /* 0x02 */ s16 y;
    /* 0x04 */ s16 z;
    /* 0x06 */ s16 found;
}; /* size: 0x8 */

extern u8 D_000D5060;
extern struct unk_0276 D_00160FD8[];
extern struct unk_00E2 *D_0018276C;
extern struct unk_02D4 D_001439E0[];
extern u8 D_00144995[];
extern char D_00144996[];
extern char D_001449E2[];

s16 func_0004DB40(struct unk_0276 *p, s16 a);
struct unk_0008 func_0004D9B0(s16 a, s16 x, s16 y, s16 z);
void func_0004DEF0(struct unk_0276 *p, s16 a, s16 b, s16 c);
short func_00038A50(short a, short b, short c, short d, int e, int f);

void func_00051250(struct unk_0276 *p)
{
    struct unk_0008 pos;
    struct unk_02D4 *q;
    s16 best;
    s16 dist;
    s16 d;
    s16 a;
    s16 j;
    int i;
    int id;

    dist = 0x7FFA;
    best = -1;
    if (D_000D5060 == 0) {
        if (D_000D9443[p->f_2E * 0x2BE] == 0)
            return;
        if (p->f_10A == *(s16 *)(D_000D942E + p->f_2E * 0x2BE))
            return;
        if (p->f_15C == 1)
            p->f_15C = 0;
        if (p->f_274 != -1) {
            id = p - D_00160FD8;
            p->f_274 = -1;
            for (i = 0; i < 180; i++) {
                if (D_00144995[i * 0xCE] == 3 && *(s16 *)(D_00144996 + i * 0xCE) == id)
                    *(s16 *)(D_001449E2 + i * 0xCE) = -1;
            }
        }
        if (p->f_02 == 0) {
            a = D_0018276C[*(s16 *)(D_000D942E + p->f_2E * 0x2BE)].f_A8;
            func_0004DB40(p, a);
            p->f_CF = 0;
            p->f_D0 = *(s16 *)(D_000D942E + p->f_2E * 0x2BE);
        } else if (p->f_02 == 1) {
            pos = func_0004D9B0(*(s16 *)(D_000D942E + p->f_2E * 0x2BE), p->x, p->y, p->z);
            if (pos.found != 0) {
                p->f_CF = 0;
                p->f_D0 = *(s16 *)(D_000D942E + p->f_2E * 0x2BE);
                func_0004DEF0(p, pos.x, pos.y, pos.z);
            }
        }
    } else {
        q = &D_001439E0[D_000D5060];
        for (j = 0; j < 10; j++) {
            if (q->f_40[j] != -1) {
                d = func_00038A50(q->x[j], q->y[j], q->z[j], p->x, p->y, p->z);
                if (d < dist) {
                    dist = d;
                    best = j;
                }
            }
        }
        if (best != -1) {
            p->f_CF = 2;
            p->f_D0 = q->x[best];
            p->f_D2 = q->y[best];
            func_0004DEF0(p, q->x[best], q->y[best], q->z[best]);
        }
    }
}
