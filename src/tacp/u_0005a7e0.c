/*
 * src/tacp/u_0005a7e0.c: translation unit u_0005a7e0 of TACP.EXE, 0x0005A7E0..0x0005B0E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0005a7e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 type;
    /* 0x03 */ u8 owner;
    /* 0x04 */ u8 pad_04[6];
    /* 0x0A */ s16 value;
    /* 0x0C */ u8 kind;
    /* 0x0D */ u8 pad_0D[0x23];
};
struct unk_0012 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 type;
    /* 0x03 */ u8 index;
    /* 0x04 */ u8 pad_04[0xE];
};
struct unk_000A {
    /* 0x00 */ u8 pad_00;
    /* 0x01 */ s8 max;
    /* 0x02 */ s8 step;
    /* 0x03 */ u8 pad_03[7];
};
struct unk_0010 {
    /* 0x00 */ u8 kind[3];
    /* 0x03 */ s8 max[3];
    /* 0x06 */ s8 step[3];
    /* 0x09 */ u8 pad_09[7];
};
struct unk_000C {
    /* 0x00 */ u8 pad_00;
    /* 0x01 */ s8 max;
    /* 0x02 */ s8 step;
    /* 0x03 */ u8 pad_03[9];
};
extern s16 D_000E6D42;
extern s16 D_000E6D44;
extern struct unk_0030 D_000EA2BE[];
extern struct unk_0030 D_000F2F5E[];
extern s16 D_001B24AC[];
extern int D_001ED368;
extern struct unk_000A D_002B257C[];
extern struct unk_0010 D_002B2612[];
extern struct unk_0012 D_002B2852[];
extern struct unk_000C D_002B2E70[];
#define MIN(a, b) ((a) < (b) ? (a) : (b))

void func_0005A7E0(void)
{
    struct unk_0030 *p;
    struct unk_0012 *t;
    struct unk_000A *a;
    struct unk_0010 *b;
    struct unk_000C *c;

    for (p = D_000EA2BE; p < D_000F2F5E; p++) {
        if (p->type != -1 && p->value != -1) {
            if (D_000E6D42 && p->owner == D_001B24AC[D_000E6D44]) {
                D_001ED368 = 1;
            }
            t = &D_002B2852[p->type];
            switch (t->type) {
            case 0:
                a = &D_002B257C[t->index];
                if (p->value < a->max) {
                    p->value = MIN(p->value + a->step, a->max);
                }
                break;
            case 1:
                b = &D_002B2612[t->index];
                if (p->kind == b->kind[0]) {
                    if (p->value < b->max[0]) {
                        p->value = MIN(p->value + b->step[0], b->max[0]);
                    }
                } else if (p->kind == b->kind[1]) {
                    if (p->value < b->max[1]) {
                        p->value = MIN(p->value + b->step[1], b->max[1]);
                    }
                } else if (p->kind == b->kind[2]) {
                    if (p->value < b->max[2]) {
                        p->value = MIN(p->value + b->step[2], b->max[2]);
                    }
                }
                break;
            case 2:
                c = &D_002B2E70[t->index];
                if (p->value < c->max) {
                    p->value = MIN(p->value + c->step, c->max);
                }
                break;
            }
        }
    }
}

INCLUDE_ASM(func_0005A9A0);
INCLUDE_ASM(func_0005AA10);
INCLUDE_ASM(func_0005AD00);
INCLUDE_ASM(func_0005AE80);

 /* size: 0x30 */

 /* size: 0x12 */

 /* size: 0x0A */

 /* size: 0x10 */

 /* size: 0x0C */
