/*
 * src/ufo2p/u_0002e430.c: translation unit u_0002e430 of UFO2P.EXE, 0x0002E430..0x0002E540 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002e430`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0034 {
    /* 0x00 */ s32 field_00;
    /* 0x04 */ s32 field_04;
    /* 0x08 */ s32 field_08;
    /* 0x0C */ s32 field_0c;
    /* 0x10 */ s32 field_10;
    /* 0x14 */ s32 field_14;
    /* 0x18 */ s32 field_18;
    /* 0x1C */ s32 field_1c;
    /* 0x20 */ s32 field_20;
    /* 0x24 */ u8 pad_24[0x10];
};
extern struct unk_0034 D_00141CA8[];
extern struct unk_0034 D_00142668[];
extern int D_001A1128;
extern int D_001A1138;
extern int D_001A1144;
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
void func_0002EC30(s32 a, s32 b, s32 c, s32 d, s32 e);
void func_0001695B(void);

void func_0002E430(int a)
{
    struct unk_0034 *p;
    int zero;

    zero ^= zero;
    p = D_00141CA8;
    D_001A1128 = zero;
    D_001A1144 = zero;
    D_001A1138 = zero;
    if (p < D_00142668) {
        do {
            p++;
            p[-1].field_20 = 0;
        } while (p < D_00142668);
    }
}
void func_0002E470(int a)
{
    D_001A1128 = a;
}
void func_0002E480(void)
{
    struct unk_0034 *p;
    s32 sv[3];
    s32 d8;
    s32 busy;
    s32 t1;
    s32 t2;

    sv[0] = D_000D4CD6;
    t1 = D_000D4CDA;
    p = D_00141CA8;
    sv[1] = t1;
    t2 = D_000D4CDC;
    d8 = D_000D4CD8;
    sv[2] = t2;
    if (p < D_00142668) {
        do {
            busy = p->field_20 != 0;
            if (busy != 0 && p->field_1c == 0) {
                if (p->field_20 == 2 || p->field_20 == 3) {
                    func_0002EC30(p->field_0c, p->field_10, p->field_14, p->field_18, p->field_08);
                } else {
                    func_0002EC30(p->field_0c, p->field_10, p->field_14, p->field_18, p->field_04);
                }
                func_0001695B();
            }
            p++;
        } while (p < D_00142668);
    }
    D_000D4CD6 = (s16)sv[0];
    D_000D4CDA = (s16)sv[1];
    D_000D4CD8 = (s16)d8;
    D_000D4CDC = (s16)sv[2];
}
