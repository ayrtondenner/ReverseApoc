/*
 * src/tacp/u_000613d0.c: translation unit u_000613d0 of TACP.EXE, 0x000613D0..0x00061520 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000613d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0022;

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 type;
    /* 0x03 */ u8 pad_03[7];
    /* 0x0A */ s16 s_0a;
    /* 0x0C */ s8 c_0c;
    /* 0x0D */ u8 pad_0d[0x23];
}; /* size: 0x30 */

extern struct unk_0030 D_000EA2BE[];
struct unk_0012 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 b_02;
    /* 0x03 */ u8 pad_03[0x0F];
}; /* size: 0x12 */

extern struct unk_0012 D_002B2852[];
extern int func_00023BB0(int index, struct unk_0022 *p);

int func_000614C0(s16 idx, struct unk_0022 *p)
{
    s32 t;
    int result;
    struct unk_0030 *e;
    struct unk_0012 *q;

    result = 0;
    if (idx != -1) {
        e = D_000EA2BE + idx;
        t = e->type;
        q = D_002B2852 + t;
        if (q->b_02 == 1) {
            if (func_00023BB0(t, p)) {
                if (e->c_0c >= 0 && e->s_0a != 0) {
                    result = 1;
                }
            }
        }
    }
    return result;
}

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x32];
    /* 0x032 */ s16 field_32;
    /* 0x034 */ s16 field_34;
    /* 0x036 */ u8 pad_036[0x74];
    /* 0x0AA */ s16 field_aa;
    /* 0x0AC */ s16 field_ac;
    /* 0x0AE */ s16 field_ae;
    /* 0x0B0 */ u8 pad_0b0[0x172];
    /* 0x222 */ u16 field_222;
    /* 0x224 */ u8 pad_224[0x278];
}; /* size: 0x49C */

struct unk_0026 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 field_04;
    /* 0x05 */ u8 pad_05[0x1b];
    /* 0x20 */ u8 field_20;
    /* 0x21 */ u8 pad_21[3];
    /* 0x24 */ s16 field_24;
}; /* size: 0x26 */

struct unk_0008 {
    /* 0x00 */ s16 field_00;
    /* 0x02 */ s16 field_02;
    /* 0x04 */ s16 field_04;
    /* 0x06 */ s16 field_06;
}; /* size: 0x8 */

extern struct unk_049C tacrec_table[];
extern struct unk_0026 D_002B1EF4[];

struct unk_0008 func_0007DC50(struct unk_049C *p, int x, int y, int z, u8 a, u8 b, u8 c);

int func_000613D0(int a, int b, int c)
{
    int answer;
    struct unk_049C *p;
    struct unk_049C *q;
    struct unk_0026 *r;
    struct unk_0008 res;
    int idx;

    answer = 0;
    p = &tacrec_table[(short)a];
    q = &tacrec_table[(short)c];
    if ((short)b == 0) {
        idx = p->field_32;
    } else {
        idx = p->field_34;
    }
    r = (struct unk_0026 *)(D_000EA2BE + idx);
    r = &D_002B1EF4[((struct unk_0030 *)r)->c_0c];
    if (r->field_24 != 0) {
        res = func_0007DC50(p, q->field_aa, q->field_ac, q->field_ae, r->field_04,
                            r->field_24, r->field_20);
        switch (p->field_222) {
        case 0:
            if (res.field_00 != 0) {
                answer = 1;
            }
            break;
        case 1:
            if (res.field_00 != 0 && res.field_06 < 20) {
                answer = 1;
            }
            break;
        case 2:
            if (res.field_00 != 0 && res.field_06 < 0) {
                answer = 1;
            }
            break;
        }
    }
    return answer;
}
