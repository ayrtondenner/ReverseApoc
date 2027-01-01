/*
 * src/tacp/u_0006bcb0.c: translation unit u_0006bcb0 of TACP.EXE, 0x0006BCB0..0x0006C750 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0006bcb0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0006BCB0);

typedef struct {
    short type;
    char pad[148];
    char b96;
} S0006BEE0;

int func_0006BEE0(S0006BEE0 *p)
{
    if ((p->type == 0 || (p->type >= 14 && p->type <= 20)
         || (p->type >= 22 && p->type <= 24) || p->type == 27)
        && p->b96 != 2) {
        return 1;
    }
    return 0;
}

INCLUDE_ASM(func_0006BF30);

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x20];
    /* 0x020 */ s16 f20;
    /* 0x022 */ s16 pad_022;
    /* 0x024 */ s16 f24;
    /* 0x026 */ u8 pad_026[5];
    /* 0x02B */ u8 f2b;
    /* 0x02C */ u8 f2c;
    /* 0x02D */ u8 f2d;
    /* 0x02E */ u8 pad_02e[0x3EE];
    /* 0x41C */ s16 f41c;
    /* 0x41E */ u8 pad_41e;
    /* 0x41F */ u8 f41f;
    /* 0x420 */ u8 pad_420[0x14];
    /* 0x434 */ s16 f434;
    /* 0x436 */ u8 pad_436[0x66];
};
struct unk_00B0 {
    /* 0x00 */ u8 pad_00[6];
    /* 0x06 */ char name[0x1A];
    /* 0x20 */ s16 f20;
    /* 0x22 */ s16 pad_22;
    /* 0x24 */ s16 f24;
    /* 0x26 */ u8 pad_26[4];
    /* 0x2A */ u8 f2a;
    /* 0x2B */ u8 pad_2b[3];
    /* 0x2E */ u8 f2e;
    /* 0x2F */ u8 pad_2f[0x15];
    /* 0x44 */ u8 f44;
    /* 0x45 */ char f45;
    /* 0x46 */ u8 pad_46[8];
    /* 0x4E */ s16 f4e;
    /* 0x50 */ u8 pad_50[0x14];
    /* 0x64 */ s16 f64;
    /* 0x66 */ u8 pad_66[0x44];
    /* 0x AA */ s8 faa;
    /* 0xAB */ u8 pad_ab;
    /* 0xAC */ s8 fac;
    /* 0xAD */ u8 pad_ad;
    /* 0xAE */ s8 fae;
    /* 0xAF */ u8 pad_af;
};
extern struct unk_049C tacrec_table[];
extern signed char D_000EA2C0[];
extern unsigned char D_002B2855[];
extern unsigned char D_002B2580[];
extern short D_000EA1B4[];
extern signed char D_001B1FB4[];
extern int D_00279F68[][8];
extern int D_0027A068[];
extern short D_000E6D60;
extern short D_000E6D62;
extern char D_000E29F0[];
extern char D_002D1A04[];
unsigned short func_0001F080(int a);
int func_00037400(char *s, int b, int c, int d, int e, int f);
char *func_0005B360(u16 idx, u16 count);
int func_00060080(int a, int b);
struct unk_049C_full;
void func_0006C2C0(int a, int b, struct unk_049C_full *c);
void func_000B1E50(int a, int b, int c);
int sprintf(char *s, char *fmt, ...);

void func_0006C090(struct unk_049C *a, struct unk_00B0 *b)
{
    int r;
    int k;

    r = 0;
    if (b->f45 == 0) {
        if (b->f4e != -1) {
            r = D_002B2580[D_002B2855[D_000EA2C0[b->f4e * 48] * 18] * 10];
        }
        if (r != 0) {
            r = r / 2;
        }
    }
    if (func_0001F080(99) < 80 - r) {
        b->f2a = 1;
        k = a->f41c;
        if (k != -1 && a->f41f == 1) {
            D_000EA1B4[a->f434] += b->f64;
        }
        D_00279F68[D_001B1FB4[a->f20]][D_001B1FB4[b->f20]] += b->f44 * 2;
        D_00279F68[D_001B1FB4[b->f20]][D_001B1FB4[a->f20]] -= b->f44;
        D_00279F68[D_001B1FB4[b->f20]][D_001B1FB4[b->f20]] -= b->f44;
        D_0027A068[D_001B1FB4[b->f20]] += b->f44;
        func_000B1E50((short)(a - tacrec_table), 1, 0);
        if (b->f20 == D_000E6D60 && b->f24 == D_000E6D62) {
            sprintf(D_002D1A04, D_000E29F0, func_0005B360(24, 35), b->name);
            func_00037400(D_002D1A04, b->faa, b->fac, b->fae, -1, 0);
        }
        func_0006C2C0(1, a->f24, (struct unk_049C_full *)b);
    }
    a->f2b = 0;
    a->f2c = 0xff;
    a->f2d = 0;
    func_00060080((short)(a - tacrec_table), -1);
    b->f2e = 0xff;
}

/* The 14 bytes at +0x45E of a tacrec_table record, copied as one block. */
struct unk_000E {
    /* 0x00 */ s16 f00;
    /* 0x02 */ s16 f02;
    /* 0x04 */ s16 f04;
    /* 0x06 */ s16 f06;
    /* 0x08 */ s16 f08;
    /* 0x0A */ s16 f0a;
    /* 0x0C */ s16 f0c;
}; /* size: 0xE */

/* One 0x49C-byte record of tacrec_table, with the fields func_0006C2C0 uses. */
struct unk_049C_full {
    /* 0x000 */ s16 f00;
    /* 0x002 */ u8 pad_002[0x1E];
    /* 0x020 */ s16 f20;
    /* 0x022 */ s16 pad_022;
    /* 0x024 */ s16 f24;
    /* 0x026 */ u8 pad_026[0x34];
    /* 0x05A */ u8 f5a;
    /* 0x05B */ u8 pad_05b[0x17];
    /* 0x072 */ u8 f72;
    /* 0x073 */ u8 pad_073[9];
    /* 0x07C */ u8 f7c;
    /* 0x07D */ u8 pad_07d[0x5B];
    /* 0x0D8 */ s16 fd8;
    /* 0x0DA */ s16 fda;
    /* 0x0DC */ s16 fdc;
    /* 0x0DE */ u8 pad_0de[0x13C];
    /* 0x21A */ s16 f21a;
    /* 0x21C */ u8 pad_21c[4];
    /* 0x220 */ s16 f220;
    /* 0x222 */ s16 f222;
    /* 0x224 */ s16 f224;
    /* 0x226 */ s16 f226;
    /* 0x228 */ s16 f228;
    /* 0x22A */ s16 f22a;
    /* 0x22C */ s16 f22c;
    /* 0x22E */ u8 f22e;
    /* 0x22F */ u8 pad_22f[0x1F];
    /* 0x24E */ s16 f24e;
    /* 0x250 */ u8 pad_250[8];
    /* 0x258 */ s16 f258;
    /* 0x25A */ u8 pad_25a[4];
    /* 0x25E */ u8 f25e[0x1C];
    /* 0x27A */ u8 f27a[6];
    /* 0x280 */ u8 f280[6];
    /* 0x286 */ u8 f286;
    /* 0x287 */ u8 f287;
    /* 0x288 */ u8 f288;
    /* 0x289 */ u8 f289;
    /* 0x28A */ u8 f28a;
    /* 0x28B */ u8 pad_28b[3];
    /* 0x28E */ s16 f28e;
    /* 0x290 */ s16 f290;
    /* 0x292 */ u8 pad_292[4];
    /* 0x296 */ s16 f296;
    /* 0x298 */ s16 f298;
    /* 0x29A */ u8 pad_29a[4];
    /* 0x29E */ s16 f29e;
    /* 0x2A0 */ u8 pad_2a0[4];
    /* 0x2A4 */ s16 f2a4;
    /* 0x2A6 */ u8 f2a6;
    /* 0x2A7 */ u8 f2a7;
    /* 0x2A8 */ u8 f2a8;
    /* 0x2A9 */ u8 f2a9;
    /* 0x2AA */ s16 f2aa;
    /* 0x2AC */ s16 f2ac;
    /* 0x2AE */ s16 f2ae;
    /* 0x2B0 */ u8 pad_2b0[0x12];
    /* 0x2C2 */ s32 f2c2[1]; /* count not known */
    /* 0x2C6 */ u8 pad_2c6[0x152];
    /* 0x418 */ s8 f418;
    /* 0x419 */ u8 pad_419;
    /* 0x41A */ s16 f41a;
    /* 0x41C */ s16 f41c;
    /* 0x41E */ u8 pad_41e;
    /* 0x41F */ u8 f41f;
    /* 0x420 */ u8 pad_420[4];
    /* 0x424 */ s32 f424;
    /* 0x428 */ u8 pad_428[6];
    /* 0x42E */ s32 f42e;
    /* 0x432 */ s16 f432;
    /* 0x434 */ s16 f434;
    /* 0x436 */ u8 pad_436[0x28];
    /* 0x45E */ struct unk_000E f45e;
    /* 0x46C */ u8 f46c;
    /* 0x46D */ u8 pad_46d[5];
    /* 0x472 */ s16 f472;
    /* 0x474 */ u8 f474;
    /* 0x475 */ u8 f475;
    /* 0x476 */ u8 f476;
    /* 0x477 */ u8 f477;
    /* 0x478 */ u8 pad_478[0x24];
}; /* size: 0x49C */

extern struct unk_049C_full D_0011B360[]; /* the end of tacrec_table */
extern u8 D_0027A0EA;
extern u8 D_0027A0EB;
extern u8 D_0027A0EC;
extern s16 D_000E6D64;
extern u8 D_000E6D66;
extern int D_001ED32C;
extern s16 D_000E4C20;
int func_0006B5A0(struct unk_049C_full *p);
void func_00088450(s32 a);
void func_000B1C70(int a);
void func_000608A0(int a);
void func_00095630(int a);
void func_00040440(int a, int b, int c, int d);
void func_00023190(int a);
void *memset(void *dst, int c, unsigned n);

#define TACREC ((struct unk_049C_full *)tacrec_table)

/* void: EAX is not set on every path to ret. */
void func_0006C2C0(int x, int y, struct unk_049C_full *p)
{
    struct unk_049C_full *q;
    int oldx;
    int oldy;
    int n; /* the highest f418, then whether a record was found */
    int k;

    oldx = p->f20;
    oldy = p->f24;
    p->f20 = x;
    p->f24 = y;
    if (func_0006B5A0(p)) {
        p->f20 = oldx;
        p->f24 = oldy;
        return;
    }
    if (x != oldx || oldy != y) {
        func_00088450((s32)p);
        p->f20 = x;
        p->f24 = y;
        if (p->f7c != 0) {
            func_000B1C70((short)(p - TACREC));
        }
        if (p->f72 < 40) {
            p->f72 = 40;
        }
        if (D_0027A0EA != 0 && D_0027A0EB == D_000E6D64 && x == D_0027A0EC && y == D_0027A0EB) {
            n = -1;
            for (q = TACREC; q < D_0011B360; q++) {
                if (q->f00 != -1 && D_0027A0EB == q->f24 && D_0027A0EC == q->f20
                    && q->f418 > n) {
                    n = q->f418;
                }
            }
            p->f418 = n + 1;
        }
    }
    p->f25e[oldx] = 0x24;
    func_000608A0((short)(p - TACREC));
    if (p->f41a != -1) {
        k = p->f432;
        if (k != -1) {
            func_00095630(k);
        }
    }
    if (p->f41c != -1) {
        k = p->f434;
        if (k != -1) {
            func_00095630(k);
        }
    }
    p->f22e = 0;
    p->f24e = 0;
    func_00040440((short)(p - TACREC), p->fd8, p->fda, p->fdc);
    p->f21a = -1;
    p->f220 = 0;
    p->f222 = 1;
    p->f224 = 1;
    p->f226 = 2;
    p->f228 = 0;
    p->f22a = 0;
    p->f22c = 0;
    p->f28a = (p->f222 + 1) * 40;
    p->f258 = -1;
    memset(p->f27a, 0, 6);
    memset(p->f280, 0, 6);
    p->f286 = 0;
    p->f287 = 0;
    p->f288 = 0xff;
    p->f289 = 0xff;
    p->f28e = -1;
    p->f290 = -1;
    p->f296 = -1;
    p->f298 = -1;
    p->f29e = -1;
    p->f2a4 = -1;
    p->f2a6 = 0;
    p->f2a7 = 0;
    p->f2a8 = 0;
    p->f2a9 = 0;
    p->f2aa = 0;
    p->f2ac = 0;
    p->f2ae = 0;
    p->f2c2[x] = -1;
    p->f41a = -1;
    p->f41c = -1;
    p->f46c = 0;
    p->f475 = 0;
    p->f476 = 0;
    p->f477 = 0;
    p->f5a /= 2;
    if (D_000E6D66 != 0 || y == D_000E6D64) {
        n = 0;
        for (q = TACREC; q < D_0011B360; q++) {
            if (q != p && (q->f24 == D_000E6D64 || D_000E6D66 != 0) && q->f20 == x) {
                p->f41c = q->f41c;
                p->f41f = q->f41f;
                p->f424 = q->f424;
                p->f42e = q->f42e;
                p->f434 = q->f434;
                p->f45e = q->f45e;
                p->f472 = q->f472;
                p->f474 = 0;
                q->f474 = 0;
                p->f475 = 1;
                p->f476 = 1;
                n = 1;
                break;
            }
        }
        if (n == 0) {
            p->f41c = -1;
            p->f434 = -1;
            /* BUG(original): q is the end of the table here, not the record p. */
            q->f45e.f06 = 1;
            q->f45e.f08 = 1;
            q->f45e.f0a = 2;
        }
    }
    func_00023190(D_000E6D60);
    switch (D_001ED32C) {
    case -1:
        D_000E4C20 = 2;
        break;
    case 0:
        break;
    case 1:
        D_000E4C20 = 3;
        break;
    }
}
