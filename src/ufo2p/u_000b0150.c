/*
 * src/ufo2p/u_000b0150.c: translation unit u_000b0150 of UFO2P.EXE, 0x000B0150..0x000B0F70 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b0150`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0092 {
    /* 0x00 */ s16 type;
    /* 0x02 */ u8 pad_02[0x1C];
    /* 0x1E */ s16 b;
    /* 0x20 */ s16 pad_20;
    /* 0x22 */ s16 slot;
    /* 0x24 */ u8 pad_24[0x6E];
};
extern struct unk_0092 D_00241D98[];
int func_000B02E0(int a, int b, int c);
int func_000B0340(int a, int b);
int func_000B0390(int a, int b);

void func_000B0150(void)
{
    struct unk_0092 *p;
    int i;
    int j;
    int k;
    int v;
    int best;
    int bestv;
    int flag;

    p = D_00241D98;
    j = 0;
    do {
        if (p->type != -1 && p->b != 1 && p->slot == -1) {
            best = -1;
            bestv = 0;
            for (k = 0; k < 6; k++) {
                v = func_000B0340(k, p->b);
                if (v == 6) {
                    v += 12;
                }
                if (v != 0 && func_000B02E0(p->type, p->b, k) == 0) {
                    v += 6;
                }
                if (best == -1 || v < bestv) {
                    best = k;
                    bestv = v;
                    if (v < 3) {
                        break;
                    }
                }
            }
            p->slot = best;
        }
        p++;
    } while (++j < 60);
    p = D_00241D98;
    i = 0;
    do {
        if (p->type != -1 && func_000B0340(p->slot, p->b) == 1) {
            flag = (p->type == 1 || p->type == 5 || p->type == 12);
            bestv = 6;
            best = p->slot;
            for (k = 0; k < 6; k++) {
                if (func_000B0390(k, p->b) == flag) {
                    v = func_000B0340(k, p->b);
                    if (v > 1 && v < bestv && func_000B02E0(p->type, p->b, k) != 0) {
                        best = k;
                        bestv = v;
                    }
                }
            }
            p->slot = best;
        }
        p++;
    } while (++i < 60);
}

INCLUDE_ASM(func_000B02E0);
INCLUDE_ASM(func_000B0340);
INCLUDE_ASM(func_000B0390);
INCLUDE_ASM(func_000B0430);
INCLUDE_ASM(func_000B0B90);

 /* size: 0x92 */
