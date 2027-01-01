/*
 * src/ufo2p/u_0007a4f0.c: translation unit u_0007a4f0 of UFO2P.EXE, 0x0007A4F0..0x0007BDB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0007a4f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0007A4F0);
INCLUDE_ASM(func_0007A590);
INCLUDE_ASM(func_0007A5D0);
INCLUDE_ASM(func_0007A890);
INCLUDE_ASM(func_0007ABB0);
INCLUDE_ASM(func_0007AC10);
INCLUDE_ASM(func_0007AC90);
INCLUDE_ASM(func_0007AD00);

char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)
struct unk_007E {
    /* 0x00 */ char name[0x21];
    /* 0x21 */ s8 f21;
    /* 0x22 */ u8 pad_22[2];
    /* 0x24 */ s16 f24;
    /* 0x26 */ u8 pad_26[0x2E];
    /* 0x54 */ s16 f54;
    /* 0x56 */ u8 pad_56[0x20];
    /* 0x76 */ s16 f76;
    /* 0x78 */ s16 f78;
    /* 0x7A */ s16 f7a;
    /* 0x7C */ u8 pad_7C;
    /* 0x7D */ s8 f7d;
    /* 0x7E */ s16 f7e;
    /* 0x80 */ s16 f80;
    /* 0x82 */ s16 f82;
    /* 0x84 */ u8 pad_84[0x14];
    /* 0x98 */ s16 f98;
    /* 0x9A */ u8 pad_9A[0xC];
    /* 0xA6 */ s8 fa6;
    /* 0xA7 */ u8 pad_A7[0x25];
    /* 0xCC */ s8 fcc;
    /* 0xCD */ u8 pad_CD;
}; /* size: 0xCE */
extern short hover_info_changed;
extern short D_00173DC8[];
char *func_00063800(int a, int b);
int func_0002B320(char *buf, int x, int y, int c, int d);
int func_0004E420(struct unk_007E *p);
int func_00060500(struct unk_007E *p);
int func_00060860(struct unk_007E *p);
void func_000B4470(int i);

/* void: EAX at ret holds only the last callee's leftovers */
void func_0007AED0(struct unk_007E *p)
{
    char buf[240];

    if (p->f7d != -1 && p->f21 == 0) {
        strcpy(buf, func_00063800(0x18, 0x2f));
        strcat(buf, p->name);
        func_0002B320(buf, (signed char)(p->f76 / 32), (signed char)(p->f78 / 32), -1, 0);
    }
    if (func_0004E420(p) != 0) {
        hover_info_changed = 1;
    }
    if (func_00060500(p) != -1) {
        func_00060860(p);
    }
    if (p->f54 != -1) {
        func_000B4470(p->f54);
        D_00173DC8[p->f54 * 79] = -1;
        p->f54 = -1;
    }
    p->f7d = -1;
}

struct unk_0276 {
    /* 0x000 */ u8 pad_000[0x10A];
    /* 0x10A */ s16 f10a;
    /* 0x10C */ u8 pad_10C[0x16A];
}; /* size: 0x276 */

struct unk_00E2 {
    /* 0x00 */ s16 f00;
    /* 0x02 */ s16 f02;
    /* 0x04 */ s16 f04;
    /* 0x06 */ s16 f06;
    /* 0x08 */ s16 f08;
    /* 0x0A */ u8 pad_0A[4];
    /* 0x0E */ s16 f0e;
    /* 0x10 */ s16 f10;
    /* 0x12 */ s16 f12;
    /* 0x14 */ u8 pad_14[0xCE];
}; /* size: 0xE2 */

/* D_001610E2 is field 0x10A of D_00160FD8[0]: the same records, seen from that field. */
struct unk_0276_10A {
    /* 0x000 */ s16 f10a;
    /* 0x002 */ u8 pad_002[0x274];
}; /* size: 0x276 */

extern struct unk_0276 D_00160FD8[];
extern struct unk_0276_10A D_001610E2[];
extern struct unk_00E2 *D_0018276C;
s16 func_0005EDB0(s16 id);
s32 func_0005F110(s16 a, s16 kind);
s16 func_0005F180(s16 a);
int func_0004E3B0(struct unk_0276 *p);

/* void: EAX at ret holds only the last callee's leftovers */
void func_0007AFF0(struct unk_007E *p)
{
    char buf[80];
    struct unk_0276 *rec;
    struct unk_00E2 *b;
    int id;

    rec = &D_00160FD8[p->f7e];
    p->f76 = D_0018276C[D_001610E2[p->f7e].f10a].f0e << 5;
    p->f78 = D_0018276C[D_001610E2[p->f7e].f10a].f10 << 5;
    p->f7a = D_0018276C[D_001610E2[p->f7e].f10a].f12 << 5;
    p->f98 = 0;
    p->f82 = -1;
    p->fa6 = 0;
    p->f7d = 1;
    p->f80 = p->f7e = rec->f10a;
    if (p->f21 == 0) {
        id = func_0005EDB0(rec->f10a);
        if (id != -1) {
            if (p->f24 != id) {
                if (func_0005F110(id, 0x11) > func_0005F180(id)) {
                    p->f24 = id;
                }
            }
            if (p->f24 == id && p->fcc != 0) {
                b = &D_0018276C[p->f7e];
                strcpy(buf, func_00063800(0x18, 0x2a));
                strcat(buf, p->name);
                func_0002B320(buf, (signed char)((b->f04 - b->f02) / 2 + b->f02),
                              (signed char)((b->f08 - b->f06) / 2 + b->f06), -1, 0);
                p->fcc = 0;
            }
        }
    }
    if (func_0004E420(p) != 0 || func_0004E3B0(rec) != 0) {
        hover_info_changed = 1;
    }
}

INCLUDE_ASM(func_0007B270);
INCLUDE_ASM(func_0007B2B8);
INCLUDE_ASM(func_0007B2E7);
INCLUDE_ASM(func_0007BB23);
INCLUDE_ASM(func_0007BDA8);


 /* size: at least 0x7E */
