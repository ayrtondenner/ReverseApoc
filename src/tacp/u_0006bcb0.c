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
void func_0006C2C0(int a, int b, struct unk_00B0 *c);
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
        func_0006C2C0(1, a->f24, b);
    }
    a->f2b = 0;
    a->f2c = 0xff;
    a->f2d = 0;
    func_00060080((short)(a - tacrec_table), -1);
    b->f2e = 0xff;
}

INCLUDE_ASM(func_0006C2C0);

/* One 0x49C-byte record of tacrec_table. */
 /* size: 0x49C */

 /* size: 0xB0 (not known past 0xAE) */
