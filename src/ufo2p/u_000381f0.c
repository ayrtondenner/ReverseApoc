/*
 * src/ufo2p/u_000381f0.c: translation unit u_000381f0 of UFO2P.EXE, 0x000381F0..0x000383F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000381f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_00FA {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ s16 field_04;
    /* 0x06 */ u8 pad_06[0x2A];
    /* 0x30 */ s16 field_30;
    /* 0x32 */ s16 field_32;
    /* 0x34 */ u8 pad_34[0x30];
    /* 0x64 */ u16 field_64;
    /* 0x66 */ s16 field_66;
    /* 0x68 */ s16 field_68;
    /* 0x6A */ u8 pad_6a[4];
    /* 0x6E */ s16 field_6e;
    /* 0x70 */ u8 pad_70[0x7C];
    /* 0xEC */ s16 field_ec;
    /* 0xEE */ s16 field_ee;
    /* 0xF0 */ u8 pad_f0[8];
    /* 0xF8 */ s16 field_f8;
}; /* size: 0xFA */

extern int D_000D6B80[];
extern short D_001285EC[][63];

int func_000381F0(struct unk_00FA *p)
{
    int i;
    int sector;
    int current;
    int target;
    int reverse;
    int value;
    int distance;

    if (D_001285EC[p->field_04][0] == 0) {
        i = 0;
        goto done;
    }
    sector = -1;
    i = p->field_f8;
    if (i > -1 && p->field_f8 < 64 && p->field_64 < 360) {
        sector = p->field_64 / 40;
        if (D_000D6B80[i * 10 + sector] == -1)
            sector = -1;
        if (p->field_66 == 8 && p->field_6e == 0)
            sector = -1;
        if (p->field_ec == p->field_30 && p->field_ee == p->field_32)
            sector = -1;
        if (p->field_04 == 15)
            sector = -1;
    }
    if (sector == -1) {
        i = p->field_68;
        goto done;
    }
    i = p->field_f8;
    current = i / 8;
    target = i % 8;
    if (target < current) {
        if (target + 8 - current > 4)
            goto backward;
        goto forward;
    }
    if (target - current > 4) {
backward:
        reverse = 1;
    } else {
forward:
        reverse = 0;
    }
    for (i = 8; i > 1; i--) {
        if (D_000D6B80[p->field_f8 * 10 + i] != -1)
            break;
    }
    value = sector * 100 / i;
    if (value > 100)
        value = 100;
    if (reverse) {
        if (target < current)
            distance = current - target;
        else
            distance = current + 8 - target;
        distance *= value;
        i = current - distance / 100;
        if (distance % 100 > 50)
            i--;
        if (i < 0)
            i += 8;
    } else {
        if (target < current)
            distance = target + 8 - current;
        else
            distance = target - current;
        distance *= value;
        i = current + distance / 100;
        if (distance % 100 > 50)
            i++;
        if (i >= 8)
            i -= 8;
    }
done:
    return i;
}
