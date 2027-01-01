/*
 * src/tacp/u_000b15b0.c: translation unit u_000b15b0 of TACP.EXE, 0x000B15B0..0x000B1860 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b15b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B15B0);

struct unk_049C {
    /* 0x000 */ u8 pad_000[6];
    /* 0x006 */ char name[0x1A];
    /* 0x020 */ s16 f20;
    /* 0x022 */ u8 pad_022[2];
    /* 0x024 */ s16 f24;
    /* 0x026 */ u8 pad_026[0x56];
    /* 0x07C */ u8 state;
    /* 0x07D */ u8 f7D;
    /* 0x07E */ u8 f7E;
    /* 0x07F */ u8 pad_07F[0x2B];
    /* 0x0AA */ s16 xa;
    /* 0x0AC */ s16 xb;
    /* 0x0AE */ s16 xc;
    /* 0x0B0 */ u8 pad_0B0[0x172];
    /* 0x222 */ s16 f222;
    /* 0x224 */ u8 pad_224[2];
    /* 0x226 */ s16 f226;
    /* 0x228 */ u8 pad_228[0x30];
    /* 0x258 */ s16 f258;
    /* 0x25A */ u8 pad_25A[0x38];
    /* 0x292 */ s16 tx;
    /* 0x294 */ s16 ty;
    /* 0x296 */ s16 tz;
    /* 0x298 */ u8 pad_298[0x204];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern int D_000E4C10;
extern int D_000E4C14;
extern int D_000E4C18;
extern char D_000E4C28[];
extern s16 D_000E6D60;
extern s16 D_000E6D62;
int func_0001F080(int n);
int func_0004F0E0(struct unk_049C *p, int x, int y, int z);
char *func_0005B360(u16 idx, u16 count);
int func_00037400(char *s, int a, int b, int c, int d, int e);
char *strcpy(char *, const char *);
char *strcat(char *, const char *);
#pragma intrinsic(strcpy, strcat)

/* void: EAX is not set on purpose at ret */
void func_000B16A0(s16 n) {
    struct unk_049C *p;
    s16 x;
    s16 y;
    s16 z;

    p = &tacrec_table[n];
    if (p->state == 0) {
        p->f7D = p->f222;
        p->f7E = p->f226;
    }
    p->f222 = 2;
    p->f226 = 1;
    if (p->f258 == -1) {
        x = p->xa + func_0001F080(20) - 10;
        if (x < 0) x = 0;
        if (x >= D_000E4C10) x = D_000E4C10 - 1;
        y = p->xb + func_0001F080(20) - 10;
        if (y < 0) y = 0;
        if (y >= D_000E4C14) y = D_000E4C14 - 1;
        z = p->xc + func_0001F080(2) - 1;
        if (z < 0) z = 0;
        if (z >= D_000E4C18) z = D_000E4C18 - 1;
        p->tx = x;
        p->ty = y;
        p->tz = z;
        func_0004F0E0(p, p->tx, p->ty, p->tz);
    } else {
        p->tz = -1;
    }
    if (p->state != 3) {
        if (p->f20 == D_000E6D60 && p->f24 == D_000E6D62) {
            strcpy(D_000E4C28, func_0005B360(0x18, 10));
            strcat(D_000E4C28, p->name);
            func_00037400(D_000E4C28, (s8)p->xa, (s8)p->xb, (s8)p->xc, -1, 10);
        }
        p->state = 3;
    }
}
