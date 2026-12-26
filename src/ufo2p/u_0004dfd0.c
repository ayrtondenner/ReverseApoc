/*
 * src/ufo2p/u_0004dfd0.c: translation unit u_0004dfd0 of UFO2P.EXE, 0x0004DFD0..0x0004E1C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0004dfd0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

void func_0005EDF0(void);
extern int D_000E12F8;

void func_0004DFD0(void)
{
    unsigned i;

    i = 1;
    do {
        func_0005EDF0();
    } while (i < 0);
    D_000E12F8 = i;
}

INCLUDE_ASM(func_0004DFF0);

struct unk_0276 {
    /* 0x000 */ u8 pad_000[2];
    /* 0x002 */ s16 id;
    /* 0x004 */ u8 pad_004[0x12E];
    /* 0x132 */ s16 flag;
    /* 0x134 */ u8 pad_134[0x40];
    /* 0x174 */ u8 owner;
    /* 0x175 */ u8 pad_175[5];
    /* 0x17A */ s16 total;
    /* 0x17C */ u8 pad_17C[0x11];
    /* 0x18D */ u8 item[45];
    /* 0x1BA */ u8 pad_1BA[0x5A];
    /* 0x214 */ s16 qty[45];
    /* 0x26E */ u8 pad_26E[8];
}; /* size: 0x276 */

struct unk_0018 {
    /* 0x00 */ u8 kind;
    /* 0x01 */ u8 ref;
    /* 0x02 */ u8 pad_02[0x10];
    /* 0x12 */ s16 limit;
    /* 0x14 */ u8 pad_14[4];
}; /* size: 0x18 */

struct unk_0012 {
    /* 0x00 */ s16 value;
    /* 0x02 */ u8 pad_02[0x10];
}; /* size: 0x12 */

extern struct unk_0276 D_00160FD8[];
struct unk_0018r {
    /* 0x00 */ u8 ref;
    /* 0x01 */ u8 pad_01[0x17];
}; /* size: 0x18 */

struct unk_0018l {
    /* 0x00 */ s16 limit;
    /* 0x02 */ u8 pad_02[0x16];
}; /* size: 0x18 */

extern struct unk_0018 D_001296A4[];
extern struct unk_0018r D_001296A5[];
extern struct unk_0018l D_001296B6[];
extern struct unk_0012 D_00129EDC[];
extern u8 D_000D5060;

void func_0004E0C0(void)
{
    struct unk_0276 *p;
    s16 i;
    s16 j;
    s16 k;

    p = D_00160FD8;
    for (i = 0; i < 80; i++, p++) {
        if (p->id != -1 && p->owner == D_000D5060 && p->flag != 0) {
            p->total = 0;
            for (j = 0; j < 45; j++) {
                if (D_001296A4[p->item[j]].kind == 2) {
                    k = D_001296A5[p->item[j]].ref;
                    if (D_00129EDC[D_001296A5[p->item[j]].ref].value != 0
                        && p->qty[j] < D_001296B6[p->item[j]].limit) {
                        p->total += D_00129EDC[k].value;
                    }
                }
            }
        }
    }
}
