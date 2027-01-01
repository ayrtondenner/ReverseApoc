/*
 * src/tacp/u_0007e3c0.c: translation unit u_0007e3c0 of TACP.EXE, 0x0007E3C0..0x00080490 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0007e3c0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0007E4E0);

int func_0007FCD0(int a, int x, int b, int n, int c)
{
    int half;

    if (x <= 0) {
        if (b <= a + 5) {
            return -0x7FFFFFFF;
        }
        return 0x7FFFFFFE;
    }
    if (x >= n) {
        if (b <= c + 5) {
            return -0x7FFFFFFF;
        }
        return 0x7FFFFFFE;
    }
    half = n / 2;
    return (half - x) * (half - n) * a / (x * n)
         + (half - n) * half * b / (x * (x - n))
         + (half - x) * half * c / (n * (n - x));
}

INCLUDE_ASM(func_0007FD90);

double sqrt(double);
#pragma intrinsic(sqrt)

extern u8 D_000EA2BE[];
extern char tacrec_table[];
short func_00022140(short index, short mode);

struct unk_049C {
    /* 0x00 */ u8 pad_00[0x2E];
    /* 0x2E */ s8 f2e;
    /* 0x2F */ u8 pad_2F[0x03];
    /* 0x32 */ s16 f32;
    /* 0x34 */ s16 f34;
    /* 0x36 */ u8 pad_36[0x0F];
    /* 0x45 */ u8 f45;
    /* 0x46 */ u8 pad_46[0x0C];
    /* 0x52 */ s8 f52[0x10];
    /* 0x62 */ s16 f62;
    /* 0x64 */ s16 f64;
    /* 0x66 */ u8 pad_66[0x16];
    /* 0x7C */ u8 f7c;
    /* 0x7D */ u8 pad_7D[0x11];
    /* 0x8E */ u8 f8e;
    /* 0x8F */ u8 pad_8F[0x69];
    /* 0xF8 */ u16 f8;
    /* 0xFA */ u8 pad_FA[0x06];
    /* 0x100 */ u16 f100;
    /* 0x102 */ u8 pad_102[0x11A];
    /* 0x21C */ s16 f21c;
    /* 0x21E */ u8 pad_21E[0x47E];
}; /* size: 0x49C */

int func_00080110(struct unk_049C *p, int index)
{
    int score, damage, skill, bonus, extra, t;
    u8 *entry;

    entry = D_000EA2BE;
    entry += index * 48;
    score = p->f8e * 2;
    if (p->f8 == 0) {
        score = score * 80 / 100;
    } else {
        t = p->f100 / 5;
        if (t > p->f8) {
            score = score * 95 / 100;
        } else if (p->f100 * 2 / 5 < p->f8) {
            score = score * 125 / 100;
        }
    }
    if (p->f21c == 1) {
        score = score * 80 / 100;
    }
    if (p->f21c == 2) {
        score = score * 60 / 100;
    }
    if ((index == p->f32 || index == p->f34) && entry[5] == 1) {
        score = score * 110 / 100;
    }
    damage = (p->f62 - p->f64) * 100 / p->f62;
    skill = 0;
    if (index == p->f32 || index == p->f34) {
        if (p->f45 <= 1) {
            skill = p->f52[3 - entry[5]] * 150;
        }
    } else {
        if (p->f45 <= 1) {
            skill = func_00022140((short)(((char *)p - tacrec_table) / 1180), 2) * 150;
        }
    }
    bonus = p->f7c == 3 ? 200 : 0;
    extra = p->f2e != -1 ? 1000 : 0;
    return (int)sqrt((double)(score * score + damage * damage + skill * skill + bonus * bonus + extra * extra));
}

extern u8 D_0027A808;
short func_0005AE80(int index);

int func_0007E3C0(int recIndex, int index)
{
    int v;
    u8 *rec;
    u8 *entry;
    int k, n, q, d, num, r;

    rec = (u8 *)tacrec_table + recIndex * 0x49C;
    entry = D_000EA2BE + index * 0x30;
    v = rec[0x71];
    if (index == *(short *)(rec + 0x32) || index == *(short *)(rec + 0x34)) {
        if (entry[5] == 1) {
            v = v * 9 / 10;
        }
        if ((rec[0x45] == 0 || rec[0x45] == 1) && rec[(k = 3 - entry[5]) + 0x52] != 0) {
            v = v / 4;
        }
    } else {
        if ((rec[0x45] == 0 || rec[0x45] == 1) && rec[0x54] != 0 && rec[0x55] != 0) {
            v = v / 4;
        }
    }
    if (D_0027A808 == 0) {
        n = func_0005AE80(index);
    } else {
        n = 0;
    }
    q = v * 49 * v / 25;
    d = q - n * n;
    num = (v * 7 / 160 + 16) * d;
    q += n * 128 * n;
    r = num / q;
    if (r <= 0) {
        r = 0;
    }
    return r;
}

INCLUDE_ASM(func_00080310);
struct unk_001E {
    /* 0x00 */ s16 f0;
    /* 0x02 */ u8 pad_02[0x1C];
};
extern u8 D_000EA2C1;
extern u8 D_000EA2C4;
extern s16 D_000EA2CE;
extern struct unk_001E D_001C9810[];
short func_0007E4E0(int a, int b, int c, int d, int e, int f, int g, int h, int i, int j, int k);

int func_000803A0(int a, int b, int c, int d, int e, int f, int g, int h, int i, int j)
{
    int old_c1, old_c4, old_ce;
    int result;

    old_c1 = D_000EA2C1;
    old_c4 = D_000EA2C4;
    old_ce = D_000EA2CE;
    result = func_0007E4E0(a, b, c, d, e, f, g, 0, h, i, j);
    if (result == 0) {
        D_001C9810[D_000EA2CE - 1].f0 = -1;
    }
    D_000EA2C1 = old_c1;
    D_000EA2C4 = old_c4;
    D_000EA2CE = old_ce;
    return result == 0;
}
INCLUDE_ASM(func_00080440);
