/*
 * src/tacp/u_0009b0e0.c: translation unit u_0009b0e0 of TACP.EXE, 0x0009B0E0..0x0009C350 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0009b0e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0009B0E0);
INCLUDE_ASM(func_0009B140);
INCLUDE_ASM(func_0009B9E0);
struct unk_0036 {
    /* 0x00 */ u8 pad_00[0x32];
    /* 0x32 */ s16 field_32;
    /* 0x34 */ s16 field_34;
}; /* size: not read (only the fields at 0x32 and 0x34 are used) */

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 field_02;
    /* 0x03 */ u8 pad_03[9];
    /* 0x0C */ s8 field_0c;
    /* 0x0D */ u8 pad_0d[0x23];
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 field_02;
    /* 0x03 */ u8 field_03;
    /* 0x04 */ u8 pad_04[0x0E];
}; /* size: 0x12 */

struct unk_0010 {
    /* 0x00 */ u8 pad_00[0x0E];
    /* 0x0E */ s16 field_0e;
}; /* size: 0x10 */

extern struct unk_0030 D_000EA2BE[];
extern struct unk_0012 D_002B2852[];
extern struct unk_0010 D_002B2612[];

/*
 * For the records indexed by p->field_32 and p->field_34 (-1 = none), stores the record's
 * s8 at 0x0C, or when that is -1 the s16 at 0x0E of its type's table row; -1 by default.
 * The result is void: EAX holds leftovers at ret.
 */
void func_0009BCA0(struct unk_0036 *p, int *out1, int *out2)
{
    struct unk_0030 *e;
    struct unk_0012 *t;
    struct unk_0010 *r;
    int idx;
    int v;
    int w;

    *out1 = -1;
    *out2 = -1;
    idx = p->field_32;
    if (idx != -1) {
        e = &D_000EA2BE[idx];
        t = &D_002B2852[e->field_02];
        if (t->field_02 == 1) {
            if (e->field_0c != -1) {
                *out1 = e->field_0c;
            } else {
                r = &D_002B2612[t->field_03];
                w = r->field_0e;
                if (w != -1) {
                    *out1 = w;
                }
            }
        }
    }
    idx = p->field_34;
    if (idx != -1) {
        e = &D_000EA2BE[idx];
        t = &D_002B2852[e->field_02];
        if (t->field_02 == 1) {
            v = e->field_0c;
            if (v == -1) {
                r = &D_002B2612[t->field_03];
                v = r->field_0e;
                if (v == -1) {
                    return;
                }
            }
            *out2 = v;
        }
    }
}
struct unk_0046 {
    /* 0x00 */ u8 pad_00[0x45];
    /* 0x45 */ u8 kind;
}; /* size: not read (only the field at 0x45 is used) */

/* s8 table, 0x30-byte rows, indexed by the slot value (0x0009BDAB) */
extern s8 D_000EA2C0[];
/* u8 table, 0x12-byte rows, indexed by the s8 read above (0x0009BDBB) */
extern u8 D_002B2855[];

/*
 * Returns a small code for slot idx of self by self->kind: kind 0 maps the s16 slot
 * value through two tables, kinds 1 and 2 return min(v / 10, 4) + 0x10 or + 0x15,
 * an empty slot (-1) or another kind gives 0. The s16 slot array starts at 0x46.
 */
int func_0009BD70(struct unk_0046 *self, int idx)
{
    u8 kind;
    int v;

    kind = self->kind;
    switch (kind) {
    case 0:
        v = ((s16 *)((u8 *)self + 0x46))[idx];
        if (v == -1) {
            return 0;
        }
        return D_002B2855[D_000EA2C0[v * 0x30] * 0x12] + 1;
    case 1:
        if (((s16 *)((u8 *)self + 0x46))[idx] == -1) {
            return 0;
        }
        v = ((s16 *)((u8 *)self + 0x46))[idx] / 10;
        if (v >= 4) {
            v = 4;
        }
        return v + 0x10;
    case 2:
        if (((s16 *)((u8 *)self + 0x46))[idx] == -1) {
            return 0;
        }
        v = ((s16 *)((u8 *)self + 0x46))[idx] / 10;
        if (v >= 4) {
            v = 4;
        }
        return v + 0x15;
    default:
        return 0;
    }
}

int func_0009BE20(struct unk_0046 *p)
{
    switch (p->kind) {
    case 0:
        return 5;
    case 1:
        return 5;
    case 2:
        return 6;
    default:
        return 0;
    }
}

INCLUDE_ASM(func_0009BE50);
