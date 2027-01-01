/*
 * src/ufo2p/u_00081a60.c: translation unit u_00081a60 of UFO2P.EXE, 0x00081A60..0x00085350 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00081a60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00081A60);
INCLUDE_ASM(func_00081E10);
INCLUDE_ASM(func_00082070);
INCLUDE_ASM(func_000820C0);
INCLUDE_ASM(func_00082160);
INCLUDE_ASM(func_00082720);

void func_00082160(void);
void func_0002E480(void);
extern short D_000F5AC0;
extern int D_000F5ABC;
extern signed char D_0016EF76;
extern signed char D_0016EF86;

void func_00082780(void)
{
    D_000F5AC0 = 1;
    D_000F5ABC = 0;
    func_00082160();
    D_0016EF76 = 1;
    D_0016EF86 = 1;
    func_0002E480();
}

/* Callees of func_00082780, declared here because the headers do not carry them. */


void func_000827B0(void)
{
    D_000F5AC0 = 0;
    D_000F5ABC = 0;
    func_00082160();
    D_0016EF76 = 1;
    D_0016EF86 = 1;
    func_0002E480();
}

INCLUDE_ASM(func_00082C10);
INCLUDE_ASM(func_000838F0);
INCLUDE_ASM(func_000841F0);
INCLUDE_ASM(func_00084270);
INCLUDE_ASM(func_00084800);
INCLUDE_ASM(func_00084880);
INCLUDE_ASM(func_00084A70);
INCLUDE_ASM(func_00084BE0);
INCLUDE_ASM(func_00084F20);
INCLUDE_ASM(func_00084F70);

void func_00081060(void);
void func_000810F0(void);
void func_00081430(void);
void func_00081A60(void);
void func_000820C0(void);
void func_00082C10(void);
void func_000863F0(void);
void func_00084BE0(void);
void func_00084F70(void);

extern short D_0016EF38, D_0016EF3A, D_0016EF3C, D_0016EF3E, D_0016EF40;
extern void (*D_0016EF42)(void);
extern char D_0016EF46, D_0016EF47;
extern short D_0016EF48, D_0016EF4A, D_0016EF4C, D_0016EF4E, D_0016EF50;
extern void (*D_0016EF52)(void);
extern char D_0016EF56, D_0016EF57;
extern short D_0016EF58, D_0016EF5A, D_0016EF5C, D_0016EF5E, D_0016EF60;
extern void (*D_0016EF62)(void);
extern char D_0016EF66, D_0016EF67;
extern short D_0016EF68, D_0016EF6A, D_0016EF6C, D_0016EF6E, D_0016EF70;
extern void (*D_0016EF72)(void);
extern signed char D_0016EF77;
extern short D_0016EF78, D_0016EF7A, D_0016EF7C, D_0016EF7E, D_0016EF80;
extern void (*D_0016EF82)(void);
extern signed char D_0016EF87;
extern short D_0016EF88, D_0016EF8A, D_0016EF8C, D_0016EF8E, D_0016EF90;
extern void (*D_0016EF92)(void);
extern char D_0016EF96, D_0016EF97;
extern short D_0016EF98, D_0016EF9A, D_0016EF9C, D_0016EF9E, D_0016EFA0;
extern void (*D_0016EFA2)(void);
extern char D_0016EFA6, D_0016EFA7;
extern short D_0016EFA8, D_0016EFAA, D_0016EFAC, D_0016EFAE, D_0016EFB0;
extern void (*D_0016EFB2)(void);
extern char D_0016EFB6, D_0016EFB7;
extern short D_0016EFB8, D_0016EFBA, D_0016EFBC, D_0016EFBE, D_0016EFC0;
extern void (*D_0016EFC2)(void);
extern char D_0016EFC6, D_0016EFC7;
extern void (*D_0016F062)(void);

void func_000827E0(void)
{
    D_0016EF38 = 0;
    D_0016EF3A = 0;
    D_0016EF3C = 0x280;
    D_0016EF3E = 0x1e0;
    D_0016EF40 = -1;
    D_0016EF42 = func_000820C0;
    D_0016EF46 = 1;
    D_0016EF47 = 1;

    D_0016EF58 = 0xc0;
    D_0016EF5A = 0x40;
    D_0016EF5C = 0x1c2;
    D_0016EF5E = 0x142;
    D_0016EF60 = -1;
    D_0016EF62 = func_00082C10;
    D_0016EF66 = 1;
    D_0016EF67 = 1;

    D_0016EF48 = 0xc0;
    D_0016EF4A = 0x40;
    D_0016EF4C = 0x1c2;
    D_0016EF4E = 0x142;
    D_0016EF50 = -1;
    D_0016EF52 = func_000810F0;
    D_0016EF56 = 1;
    D_0016EF57 = 0;

    D_0016EF68 = 0xbe;
    D_0016EF6A = 0x141;
    D_0016EF6C = 0x1c3;
    D_0016EF6E = 0x162;
    D_0016EF70 = -1;
    D_0016EF72 = func_00081A60;
    D_0016EF76 = 1;
    D_0016EF77 = 1;

    D_0016EF78 = 0xb;
    D_0016EF7A = 0x16c;
    D_0016EF7C = 0x24a;
    D_0016EF7E = 0x1bc;
    D_0016EF80 = -1;
    D_0016EF82 = func_00081430;
    D_0016EF86 = 1;
    D_0016EF87 = 1;

    D_0016EF88 = 0x1cd;
    D_0016EF8A = 0x3c;
    D_0016EF8C = 0x234;
    D_0016EF8E = 0x156;
    D_0016EF90 = -1;
    D_0016EF92 = func_00084BE0;
    D_0016EF96 = 1;
    D_0016EF97 = 1;

    D_0016EF98 = 0x1cd;
    D_0016EF9A = 0x3b;
    D_0016EF9C = 0x1f2;
    D_0016EF9E = 0x3c;
    D_0016EFA0 = -1;
    D_0016EFA2 = func_00084F70;
    D_0016EFA6 = 1;
    D_0016EFA7 = 1;

    D_0016EFA8 = 0xc8;
    D_0016EFAA = 0x64;
    D_0016EFAC = 0x162;
    D_0016EFAE = 0xc8;
    D_0016EFB0 = -1;
    D_0016EFB2 = 0;
    D_0016EFB6 = 0;
    D_0016EFB7 = 0;

    D_0016EFB8 = 0xa;
    D_0016EFBA = 0x3c;
    D_0016EFBC = 0xb8;
    D_0016EFBE = 0x154;
    D_0016EFC0 = -1;
    D_0016EFC2 = func_000863F0;
    D_0016EFC6 = 1;
    D_0016EFC7 = 1;

    D_0016F062 = func_00081060;
}

struct unk_0008 {
    /* 0x00 */ s32 x;
    /* 0x04 */ s32 y;
}; /* size: 0x8 */

/*
 * Position from the record b: base b[0], b[1], extent b[2], b[3], and the modes b[6], b[7]
 * (0 start, 1 centred, 2 end), which place a's extent a[8], a[9]. Units of 16, origin 192, 64.
 * BUG(original): a mode above 2 leaves x or y unset.
 */
struct unk_0008 func_00082AC0(u8 *a, u8 *b)
{
    int r[2];
    int x;
    int y;

    if (b[5] != 0) {
        switch (b[6]) {
        case 0:
            x = b[0] * 16 + 192;
            break;
        case 1:
            x = b[0] * 16 + 192 + b[2] * 16 / 2;
            x -= a[8] * 16 / 2;
            break;
        case 2:
            x = (b[0] + b[2]) * 16 + 192;
            x -= a[8] * 16;
            break;
        }
        switch (b[7]) {
        case 0:
            y = b[1] * 16 + 64;
            break;
        case 1:
            y = b[1] * 16 + 64 + b[3] * 16 / 2;
            y -= a[9] * 16 / 2;
            break;
        case 2:
            y = (b[1] + b[3]) * 16 + 64;
            y -= a[9] * 16;
            break;
        }
    } else {
        x = b[0] * 16 + 192;
        y = b[1] * 16 + 64;
    }
    r[0] = x;
    r[1] = y;
    return *(struct unk_0008 *)r;
}
