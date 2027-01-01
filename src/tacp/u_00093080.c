/*
 * src/tacp/u_00093080.c: translation unit u_00093080 of TACP.EXE, 0x00093080..0x00093BB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00093080`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00093080);
INCLUDE_ASM(func_00093180);
INCLUDE_ASM(func_00093420);
INCLUDE_ASM(func_00093630);

int func_00093A60(int r_eax)
{
    if (r_eax == 1) goto L93A88;
    if (r_eax == 2) goto L93A88;
    if (r_eax == 3) goto L93A88;
    if (r_eax == 4) goto L93A88;
    if (r_eax == 5) goto L93A88;
    if (r_eax == 6) goto L93A88;
    if (r_eax == 7) goto L93A88;
    if (r_eax != -1) goto L93A8E;
L93A88:;
    return 1;
L93A8E:;
    return 0;
}

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 kind;
    /* 0x03 */ u8 slot;
    /* 0x04 */ u8 pad_04[0x2C];
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 type;
    /* 0x03 */ u8 index;
    /* 0x04 */ u8 pad_04[0xE];
}; /* size: 0x12 */

struct unk_000C {
    /* 0x00 */ u8 type;
    /* 0x01 */ u8 pad_01[0xB];
}; /* size: 0xC */

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x20];
    /* 0x020 */ s16 unk_20;
    /* 0x022 */ u8 pad_022[4];
    /* 0x026 */ s16 unk_26;
    /* 0x028 */ u8 pad_028[0x474];
}; /* size: 0x49C */

extern void *memset(void *s, int c, unsigned int n);
extern int func_0009AFD0(struct unk_049C *rec, int a, int b);

extern u8 D_000EA08B;
extern struct unk_0030 D_000EA2BE[];
extern struct unk_0030 D_000F2F5E[];
extern struct unk_049C tacrec_table[];
extern struct unk_049C D_0011B360[];
extern struct unk_049C *D_00293AB4;
extern struct unk_0012 D_002B2852[];
extern struct unk_000C D_002B2E7A[];
extern int D_0030A638;
extern int D_0030A63C[];

int func_00093AA0(struct unk_049C *self)
{
    struct unk_0030 *p;
    struct unk_0012 *q;
    struct unk_049C *rec;
    int *v;
    int count;
    int sum;
    u8 slot;
    int kind;

    if (D_000EA08B != 0) {
        D_00293AB4 = 0;
        return 0;
    }
    if (self != D_00293AB4) {
        memset(D_0030A63C, 0, 240);
        for (p = D_000EA2BE; p < D_000F2F5E; p++) {
            kind = p->kind;
            if (kind != -1) {
                slot = p->slot;
                if (slot < 60) {
                    q = &D_002B2852[kind];
                    if (q->type == 2 && D_002B2E7A[q->index].type == 9) {
                        D_0030A63C[slot] = 1;
                    }
                }
            }
        }
        count = 0;
        sum = 0;
        v = D_0030A63C;
        for (rec = tacrec_table; rec < D_0011B360; rec++, v++) {
            if (func_0009AFD0(rec, self->unk_20, self->unk_26)) {
                count++;
                sum += *v;
            }
        }
        D_0030A638 = sum * 100 / count;
        D_00293AB4 = self;
    }
    return D_0030A638;
}
