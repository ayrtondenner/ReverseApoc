/*
 * src/ufo2p/u_000a83f0.c: translation unit u_000a83f0 of UFO2P.EXE, 0x000A83F0..0x000A8E10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a83f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A83F0);

extern void func_0002E430(void);
extern void func_0002F220(void);
extern void func_0002E470(int);
extern void *func_0002E640(int, int, int, int, void *, void *, int, void (*)(void), void *);
extern void func_000A8B30(void);
extern void func_000A8D70(void);
extern signed char func_000B7800(char *);
extern char *func_00063800(unsigned short, unsigned short);
extern void *memset(void *, int, unsigned int);
extern int D_00182CB0;
extern char D_000D942E[];
extern char D_000D3374[];
extern char D_000D336C[];
extern char D_0012EFDC[];
extern int *D_00182D5C;
struct unk_00F0 {
    /* 0x00 */ u8 pad_00[0x10];
    /* 0x10 */ s32 field_10;
    /* 0x14 */ s32 field_14;
    /* 0x18 */ u8 pad_18[0xbc];
    /* 0xd4 */ s32 field_d4;
    /* 0xd8 */ s32 field_d8;
    /* 0xdc */ s32 field_dc;
    /* 0xe0 */ s32 field_e0;
    /* 0xe4 */ s32 field_e4;
    /* 0xe8 */ s32 field_e8;
    /* 0xec */ s32 field_ec;
    /* 0xf0 */ s32 field_f0;
    /* 0xf4 */ s32 field_f4;
};
extern struct unk_00F0 *D_00182D78;

struct unk_0034 {
    /* 0x00 */ u8 pad_00[0x20];
    /* 0x20 */ s32 field_20;
    /* 0x24 */ u8 pad_24[0x10];
}; /* size: 0x34 */

struct unk_002E {
    /* 0x00 */ struct unk_0034 *a;
    /* 0x04 */ struct unk_0034 *b;
    /* 0x08 */ s32 field_08;
    /* 0x0c */ s32 *field_0c;
    /* 0x10 */ u8 pad_10[0x1e];
}; /* size: 0x2E */

struct unk_0010 {
    /* 0x00 */ s8 a;
    /* 0x01 */ s8 b;
    /* 0x02 */ s16 pad_02;
    /* 0x04 */ s32 value;
    /* 0x08 */ u8 pad_08[8];
}; /* size: 0x10 */

/* The byte at +0x01 of each 0x10-byte record (struct unk_0010), seen from its own address. */
struct unk_0010_at_01 {
    /* 0x00 */ s8 b;
    /* 0x01 */ u8 pad_01[0xf];
}; /* size: 0x10 */

/* The dword at +0x04 of each 0x10-byte record (struct unk_0010), seen from its own address. */
struct unk_0010_at_04 {
    /* 0x00 */ s32 value;
    /* 0x04 */ u8 pad_04[0xc];
}; /* size: 0x10 */

extern void func_00027020(char *, int, int, int, int);
extern void func_0002E540(void);
extern void func_0002F720();
extern struct unk_002E *func_0002F7F0(void *, void *, int *, int, int, s32 *);
extern void func_0007B2E7(int *, unsigned short, unsigned short);
extern char *itoa(int, char *, int);
extern struct unk_0010 D_00141668[];
extern struct unk_0010_at_01 D_00141669[];
extern struct unk_0010_at_04 D_0014166C[];
extern short D_00183ADA;
extern unsigned char D_0012EFE8;
extern unsigned char D_0012EFEC;
extern short D_0012F00E;
extern short D_000D4D18;
extern char D_001C32A2[];
extern s32 *D_0012F4D0;
extern struct unk_002E *D_0012EFD8;

void func_000A8700(void)
{
    short i;
    short found;
    s32 *value;
    struct unk_002E *old;
    void *first;
    void *second;

    found = 0;
    for (i = 0; i < 100; i++) {
        if (D_00141669[i].b == D_0012EFE8 && D_00141668[i].a == D_00183ADA
            && D_0014166C[i].value != 0) {
            value = &D_00141668[i].value;
            found = 1;
            break;
        }
    }
    if (found && D_0012EFEC == 2) {
        func_0007B2E7(D_00182D5C + D_00182D78->field_f4, 0xf7, 0xf1);
        func_00027020(func_00063800(0x25, 0x108), 0, 0x1dd, 0xf2, 0);
        itoa(*value, D_001C32A2, 10);
        D_000D4D18 = 0x1c6;
        func_00027020(D_001C32A2, 0, 0x1c6, 0xf2, 0);
        if (value != D_0012F4D0) {
            if (D_0012EFD8) {
                old = D_0012EFD8;
                old->a->field_20 = 0;
                old->b->field_20 = 0;
                old->field_0c = 0;
            }
            first = func_0002E640(0x198, 0xf1, 0x1a7, 0x105,
                                  D_00182D5C + D_00182D78->field_e0,
                                  D_00182D5C + D_00182D78->field_d8, 0, 0, 0);
            second = func_0002E640(0xf7, 0xf1, 0x106, 0x105,
                                   D_00182D5C + D_00182D78->field_dc,
                                   D_00182D5C + D_00182D78->field_d4, 0, 0, 0);
            D_0012EFD8 = func_0002F7F0(first, second,
                                       D_00182D5C + D_00182D78->field_10,
                                       1, 50, value);
        } else {
            func_0002E540();
            func_0002F720();
        }
        D_0012F4D0 = value;
    }
    if (D_0012EFEC != 2 || D_0012F00E != -1) {
        if (D_0012EFD8) {
            old = D_0012EFD8;
            old->a->field_20 = 0;
            old->b->field_20 = 0;
            old->field_0c = 0;
            D_0012EFD8 = 0;
        }
        D_0012F4D0 = 0;
    }
}

/* The return value is unused in the target. */
void func_000A8970(void)
{
    int i, x, y, a;
    char *p;
    func_0002E430();
    func_0002F220();
    a = D_00182CB0;
    p = D_000D942E;
    func_0002E470(a);
    for (i = 0; i < 8; ++i, p += 0x2be) {
        if (p[0x15]) {
            x = (i % 4) * 36 + 24;
            y = (i / 4) * 36 + 53;
            func_0002E640(x, y, x + 32, y + 32,
                         0, 0, 0, func_000A8B30, 0);
        }
    }
    func_0002E640(602, 443, 636, 477, 0,
                 D_00182D5C + D_00182D78->field_14,
                 func_000B7800(D_000D3374), func_000A8D70, 0);
    func_0002E640(602, 443, 636, 477, 0,
                 D_00182D5C + D_00182D78->field_14,
                 func_000B7800(D_000D336C), func_000A8D70, 0);
    func_0002E640(602, 40, 636, 74, 0,
                 D_00182D5C + D_00182D78->field_e8,
                 0, func_000A8D70, func_00063800(38, 89));
    func_0002E640(602, 80, 636, 114, 0,
                 D_00182D5C + D_00182D78->field_ec,
                 0, func_000A8D70, func_00063800(38, 90));
    memset(D_0012EFDC, 0, 12);
}

INCLUDE_ASM(func_000A8B30);

extern volatile short D_000D4CE0;
extern volatile short D_000D4CE2;
extern short D_0012F00E;

 /* size: 0xF0 */

/* Return value is not established by the listing. */
void func_000A8D70(void)
{
    if (D_000D4CE0 >= 0x25a && D_000D4CE0 < 0x27c &&
        D_000D4CE2 >= 0x1bb && D_000D4CE2 < 0x1dd) {
        D_0012F00E = 1;
    } else if (D_000D4CE0 >= 0x25a && D_000D4CE0 < 0x27c &&
               D_000D4CE2 >= 0x28 && D_000D4CE2 < 0x4a) {
        D_0012F00E = 2;
    } else if (D_000D4CE0 >= 0x25a && D_000D4CE0 < 0x27c &&
               D_000D4CE2 >= 0x50 && D_000D4CE2 < 0x72) {
        D_0012F00E = 3;
    }
}
