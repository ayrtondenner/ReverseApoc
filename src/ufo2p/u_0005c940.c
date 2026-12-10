/*
 * src/ufo2p/u_0005c940.c: translation unit u_0005c940 of UFO2P.EXE, 0x0005C940..0x0005DB20 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0005c940`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0034 {
    /* 0x00 */ u8 data[0x34];
};
extern struct unk_0034 D_00153068[];
extern s32 *D_001715F0;
extern s32 *D_001715F4;
extern u8 *D_00182DFC;

struct unk_0034 *func_0005C940(s32 x, s32 y, s32 z)
{
    u8 *p;

    p = (u8 *)D_001715F0;
    z = ((s32 *)p)[z];
    p = D_00182DFC;
    z += z;
    p += z;
    z = (s32)D_001715F4;
    y = ((s32 *)z)[y];
    y += y;
    x += x;
    y += (s32)p;
    y += x;
    x = *(u16 *)y;
    return &D_00153068[x];
}

INCLUDE_ASM(func_0005C980);
INCLUDE_ASM(func_0005CAD0);
INCLUDE_ASM(func_0005CC00);
INCLUDE_ASM(func_0005CCF0);
INCLUDE_ASM(func_0005CD00);
INCLUDE_ASM(func_0005CDC0);
s32 func_0005CE00(s32 p1, s32 p2, s32 p3, s32 p4, s32 p5, volatile s32 p6)
{
    if ((s16)p4 > (s16)p1)
        p4 = p4 - p1;
    else
        p4 = p1 - p4;
    if ((s16)p5 > (s16)p2) {
        p5 = p5 - p2;
        p2 = p5;
    } else
        p2 = p2 - p5;
    p5 = p6;
    if ((s16)p3 < (s16)p5) {
        p1 = p5 - p3;
        p3 = p1;
    } else
        p3 = p3 - p5;
    p1 = p4;
    if ((s16)p2 > (s16)p4)
        p1 = p2;
    if ((s16)p3 > (s16)p1)
        p1 = p3;
    return p1;
}
INCLUDE_ASM(func_0005CE50);
INCLUDE_ASM(func_0005CEB0);
INCLUDE_ASM(func_0005D070);

struct unk_0276 {
    /* 0x00 */ s16 field_00;
    /* 0x02 */ s16 state;
    /* 0x04 */ u8 data[0x272];
};
extern struct unk_0276 D_00160FD8[];
s16 func_0005D210(s16 a, s16 b, s16 c, struct unk_0276 *record);

s16 func_0005D1B0(s16 a, s16 b, s16 c)
{
    struct unk_0276 *record;
    s16 result;
    s16 index;

    record = D_00160FD8;
    result = 1;
    index = 0;
    do {
        if (record->state == -1) {
            result = func_0005D210(a, b, c, record);
            break;
        }
        ++index;
        ++record;
    } while (index < 80);
    if (result != 0)
        index = -result;
    return index;
}

INCLUDE_ASM(func_0005D210);
INCLUDE_ASM(func_0005DAA0);

struct unk_000A {
    /* 0x00 */ u16 field_00;
    /* 0x02 */ s16 field_02;
    /* 0x04 */ s16 field_04;
    /* 0x06 */ s16 field_06;
    /* 0x08 */ s16 field_08;
}; /* size: 0x0A */
extern struct unk_000A D_0017DF1C[];

struct unk_000A *func_0005CD90(void)
{
    s16 *p;
    s16 n;

    p = (s16 *)D_0017DF1C;
    for (n = 10; n < 0x96; ++n) {
        if (*p == 0)
            break;
        p += 5;
    }
    if (n == 0x96)
        p = 0;
    return (struct unk_000A *)p;
}

 /* size: 0x276 */



 /* size: 0x34 */
