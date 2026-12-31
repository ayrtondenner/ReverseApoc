/*
 * src/ufo2p/u_000a83f0.c: translation unit u_000a83f0 of UFO2P.EXE, 0x000A83F0..0x000A8E10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a83f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A83F0);
INCLUDE_ASM(func_000A8700);

extern void func_0002E430(void);
extern void func_0002F220(void);
extern void func_0002E470(int);
extern void func_0002E640(int, int, int, int, int, void *, int, void (*)(void), void *);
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
    /* 0x00 */ u8 pad_00[0x14];
    /* 0x14 */ s32 field_14;
    /* 0x18 */ u8 pad_18[0xd0];
    /* 0xe8 */ s32 field_e8;
    /* 0xec */ s32 field_ec;
};
extern struct unk_00F0 *D_00182D78;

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
