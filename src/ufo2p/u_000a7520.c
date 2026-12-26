/*
 * src/ufo2p/u_000a7520.c: translation unit u_000a7520 of UFO2P.EXE, 0x000A7520..0x000A83F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a7520`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0010b {
    /* 0x00 */ s8 v;
    /* 0x01 */ u8 pad_01[0x0F];
};
struct unk_0010 {
    /* 0x00 */ s32 v;
    /* 0x04 */ u8 pad_04[0x0C];
};
struct unk_0032 {
    /* 0x00 */ s32 v;
    /* 0x04 */ u8 pad_04[0x2E];
};
extern struct unk_0010b D_0014166A[];
extern struct unk_0010 D_0014166C[];
extern struct unk_0010 D_00141670[];
extern struct unk_0010 D_00141674[];
extern struct unk_0032 D_000DE692[];

s32 func_000A7520(s32 idx)
{
    s32 x;
    s32 q;

    x = D_000DE692[D_0014166A[idx].v].v * (D_00141670[idx].v + D_0014166C[idx].v);
    q = D_00141670[idx].v * D_000DE692[D_0014166A[idx].v].v + D_00141674[idx].v;
    if (x != 0) {
        return (q * 200 + x) / (x * 2);
    }
    return 100;
}

INCLUDE_ASM(func_000A75E0);
INCLUDE_ASM(func_000A7FF0);

 /* size: 0x10 */

 /* size: 0x10 */

 /* size: 0x32 */
