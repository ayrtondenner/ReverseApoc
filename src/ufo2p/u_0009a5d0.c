/*
 * src/ufo2p/u_0009a5d0.c: translation unit u_0009a5d0 of UFO2P.EXE, 0x0009A5B0..0x0009B0B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0009a5d0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0009A880);
INCLUDE_ASM(func_0009A8D0);
INCLUDE_ASM(func_0009A9C0);

/* Declarations from the func_0009A5D0 hit (20261101-132005 attempt-2 checks/0005), whose
 * body reads D_00182D78 and D_0017FB4C through structs. func_0009A5B0's body (all its hits
 * agree) needs only D_001277E6 (short) and the func_0009A5D0 prototype. */
struct unk_0110 {
    /* 0x000 */ s32 pad_000[5];
    /* 0x014 */ s32 field_14;
    /* 0x018 */ s32 pad_018[60];
    /* 0x108 */ s32 field_108;
    /* 0x10c */ s32 field_10c;
}; /* size: 0x110 */

struct unk_000C {
    /* 0x00 */ s32 pad_00;
    /* 0x04 */ s32 pad_04;
    /* 0x08 */ s32 field_8;
}; /* size: 0x0C */

extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern short D_001277E6;
extern int D_00182CB0;
extern s32 *D_00182D5C;
extern struct unk_0110 *D_00182D78;
extern struct unk_000C *D_0017FB4C;
extern char D_000D2AD8[];

void func_0009A5A0(void);
void func_0009A5B0(void);
void func_0009A5D0(void);
void func_00016864(void);
void func_000181A6(int x, int y, int w, int h);
void func_00027020(char *s, int color, int x, int y, int font);
void func_0002E430(void);
void func_0002E470(int a);
void func_0002E540(void);
void func_0002E640(int x1, int y1, int x2, int y2, s32 *a5, s32 *a6, int a7, void (*a8)(void), int a9);
int func_00063800(int a, int b);
void func_00098240(void);
void func_00099050(void);
signed char func_000B7800(char *s);
char *itoa(int value, char *buffer, int radix);

/* No ret: the call to func_0009A5D0, defined right after, is dropped and the code runs into it. */
void func_0009A5B0(void)
{
    D_001277E6 = D_001277E6 == 0;
    func_0009A5D0();
}

void func_0009A5D0(void)
{
    char buf[12];

    D_000D4CD6 = 0;
    D_000D4CDA = 0x280;
    D_000D4CD8 = 0;
    D_000D4CDC = 0x1e0;
    func_000181A6(0, 0, 0x280, 0x1e0);
    func_0002E430();
    func_0002E470(D_00182CB0);
    func_0002E640(0x25a, 0x1bb, 0x27c, 0x1dd, 0, D_00182D5C + D_00182D78->field_14,
                  func_000B7800(D_000D2AD8), func_0009A5A0, 0);
    if (D_001277E6 == 0) {
        func_0002E640(0x25a, 0x28, 0x27c, 0x4a, D_00182D5C + D_00182D78->field_10c,
                      D_00182D5C + D_00182D78->field_10c, 0, 0, func_00063800(0x26, 0x81));
        func_0002E640(0x25a, 0x50, 0x27c, 0x72, 0, D_00182D5C + D_00182D78->field_108,
                      0, func_0009A5B0, func_00063800(0x2c, 0x1a));
        func_00098240();
    } else {
        /* The original adds the operands the other way round here (base first). */
        func_0002E640(0x25a, 0x28, 0x27c, 0x4a, 0, D_00182D5C + D_00182D78->field_10c,
                      0, func_0009A5B0, func_00063800(0x26, 0x81));
        func_0002E640(0x25a, 0x50, 0x27c, 0x72, D_00182D5C + D_00182D78->field_108,
                      D_00182D5C + D_00182D78->field_108, 0, 0, func_00063800(0x2c, 0x1a));
        func_00099050();
    }
    itoa(D_0017FB4C->field_8, buf, 10);
    func_00027020(buf, 0, 0x23c, 9, 0);
    func_0002E540();
    func_00016864();
}
