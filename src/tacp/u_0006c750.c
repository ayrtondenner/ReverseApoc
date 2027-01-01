/*
 * src/tacp/u_0006c750.c: translation unit u_0006c750 of TACP.EXE, 0x0006C750..0x0006DFE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0006c750`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0006C750);
INCLUDE_ASM(func_0006CAE0);
INCLUDE_ASM(func_0006CBF0);
INCLUDE_ASM(func_0006CDD0);

struct unk_049C {
    /* 0x000 */ s16 id; /* -1 when free */
    /* 0x002 */ u8 pad_002[0x62];
    /* 0x064 */ s16 unk_064;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 unk_080;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 unk_0AA;
    /* 0x0AC */ s16 unk_0AC;
    /* 0x0AE */ s16 unk_0AE;
    /* 0x0B0 */ u8 pad_0B0[0xA];
    /* 0x0BA */ s16 unk_0BA;
    /* 0x0BC */ s16 unk_0BC;
    /* 0x0BE */ s16 unk_0BE;
    /* 0x0C0 */ u8 pad_0C0[0xE];
    /* 0x0CE */ s16 unk_0CE;
    /* 0x0D0 */ u8 pad_0D0[0x188];
    /* 0x258 */ s16 unk_258; /* index into tacrec_table, -1 when none */
    /* 0x25A */ u8 pad_25A[0x46];
    /* 0x2A0 */ s16 unk_2A0;
    /* 0x2A2 */ s16 unk_2A2;
    /* 0x2A4 */ s16 unk_2A4;
    /* 0x2A6 */ u8 unk_2A6;
    /* 0x2A7 */ u8 pad_2A7;
    /* 0x2A8 */ u8 unk_2A8;
    /* 0x2A9 */ u8 pad_2A9[0x13];
    /* 0x2BC */ u8 unk_2BC;
    /* 0x2BD */ u8 pad_2BD[0x1DF];
};
extern struct unk_049C tacrec_table[];
void func_00072530(short a);
void func_00067B60(short a);
void func_000240C0(short *x, short *y, short *z, struct unk_049C *rec);
short func_0005B6E0(short x0, short y0, short z0, short x1, short y1, short z1,
                    struct unk_049C *a, struct unk_049C *b);
int func_0006D1C0(short x0, short y0, short z0, short x1, short y1, short z1);
short func_0004B0E0(short x0, short y0, short z0, short x1, short y1, short z1, int g);
short func_0004F190(short x0, short y0, short x1, short y1);
short func_0004C060(short x0, short y0, short z0, short x1, short y1, short z1, int g,
                    int h, short i, short j);

/* void: EAX is not set for a result on any path; the callers decide. */
void func_0006CFA0(int index)
{
    struct unk_049C *p;
    struct unk_049C *q;
    short x;
    short y;
    short z;
    short r;

    p = &tacrec_table[index];
    func_00072530((short)index);
    func_00067B60((short)index);
    if (p->unk_258 != -1 && p->unk_2A4 != -1) {
        q = &tacrec_table[p->unk_258];
        if (q->id != -1 && q->unk_064 > q->unk_080) {
            x = p->unk_0BA;
            y = p->unk_0BC;
            z = p->unk_0BE + p->unk_0CE * 4 / 5;
            func_000240C0(&x, &y, &z, p);
            if (func_0005B6E0(x, y, z, q->unk_0BA, q->unk_0BC,
                              q->unk_0BE + q->unk_0CE * 4 / 5, p, q) != 0
                && func_0006D1C0(p->unk_0AA, p->unk_0AC, p->unk_0AE,
                                 p->unk_2A0, p->unk_2A2, p->unk_2A4) != 0
                && func_0004B0E0(p->unk_0AA, p->unk_0AC, p->unk_0AE,
                                 p->unk_2A0, p->unk_2A2, p->unk_2A4, p->unk_2BC) == 0) {
                r = func_0004F190(p->unk_0AA, p->unk_0AC, p->unk_2A0, p->unk_2A2);
                if (func_0004C060(p->unk_0AA, p->unk_0AC, p->unk_0AE,
                                  p->unk_2A0, p->unk_2A2, p->unk_2A4, p->unk_2BC, 2,
                                  r, (short)index) == 0) {
                    p->unk_2A8 = 1;
                    p->unk_2A6 = 2;
                }
            }
        }
    }
    if (p->unk_2A8 == 3) {
        p->unk_2A8 = 0;
        p->unk_2A6 = 0;
    }
}

INCLUDE_ASM(func_0006D1C0);
INCLUDE_ASM(func_0006D210);
INCLUDE_ASM(func_0006D5D0);
INCLUDE_ASM(func_0006DE40);
INCLUDE_ASM(func_0006DEB0);
INCLUDE_ASM(func_0006DF30);

/* One record of tacrec_table; only the fields this unit's C uses are named. */
 /* size: 0x49C */
