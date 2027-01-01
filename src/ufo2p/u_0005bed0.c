/*
 * src/ufo2p/u_0005bed0.c: translation unit u_0005bed0 of UFO2P.EXE, 0x0005BED0..0x0005C910 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0005bed0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0005BED0);
INCLUDE_ASM(func_0005C0D0);
INCLUDE_ASM(func_0005C1B0);
INCLUDE_ASM(func_0005C440);

struct unk_0276 {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ s16 unk_002;
    /* 0x004 */ u8 pad_004[0x4A];
    /* 0x04E */ s16 unk_04E;
    /* 0x050 */ s16 unk_050;
    /* 0x052 */ s16 unk_052;
    /* 0x054 */ u8 pad_054[0x106];
    /* 0x15A */ s16 unk_15A;
    /* 0x15C */ s16 unk_15C;
    /* 0x15E */ u8 pad_15E[8];
    /* 0x166 */ u8 unk_166;
    /* 0x167 */ u8 pad_167[0x10F];
};
struct unk_01B6 {
    /* 0x000 */ u8 pad_000[0x14];
    /* 0x014 */ u16 unk_014;
    /* 0x016 */ u8 pad_016[0x1A0];
};
extern struct unk_0276 D_00160FD8[];
extern s16 D_00170EC0[][34];
extern struct unk_01B6 *D_0017FB4C;
u8 func_00092270(int a, int b);
int func_0005C6A0(s16 a);
s16 func_0005D1B0(s16 a, s16 b, s16 c);
void func_0005DAA0(struct unk_0276 *p);
void func_0003B930(struct unk_0276 *p);
void func_0004DEF0(struct unk_0276 *p, s16 a, s16 b, s16 c);
void func_00058040(int i);

/* The result is void: no path sets EAX on purpose before the ret. */
void func_0005C520(s16 a, s16 b, s16 c)
{
    s16 i;
    s16 j;
    s16 n;
    s16 idx;
    struct unk_0276 *p;

    if (func_00092270(b, c) && b != 0) {
        for (i = 0; i < 34; i++) {
            if (D_00170EC0[b][i] != 0) {
                n = D_00170EC0[b][i] + D_0017FB4C[b].unk_014 - 1;
                if (D_0017FB4C[b].unk_014 != 0) {
                    n /= D_0017FB4C[b].unk_014;
                }
                if (n > 5) {
                    n = 5;
                }
                for (j = 0; j < n; j++) {
                    if (D_00170EC0[b][i] != 0) {
                        if (!func_0005C6A0(b)) {
                            break;
                        }
                        idx = func_0005D1B0(i, a, b);
                        if (idx >= 0) {
                            D_00170EC0[b][i]--;
                            p = &D_00160FD8[idx];
                            if (p->unk_002 == 1) {
                                p->unk_166 = 6;
                                func_0005DAA0(p);
                                p->unk_15A = a;
                                p->unk_15C = 0;
                                func_0003B930(p);
                                func_0004DEF0(p, p->unk_04E, p->unk_050, p->unk_052);
                            } else {
                                func_00058040(idx);
                            }
                        }
                    }
                }
            }
        }
    }
}

INCLUDE_ASM(func_0005C6A0);
INCLUDE_ASM(func_0005C740);
INCLUDE_ASM(func_0005C880);

 /* size: 0x276 */

 /* size: 0x1B6 */
