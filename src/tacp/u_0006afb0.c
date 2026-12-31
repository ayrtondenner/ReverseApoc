/*
 * src/tacp/u_0006afb0.c: translation unit u_0006afb0 of TACP.EXE, 0x0006AFB0..0x0006B130 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0006afb0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0030 {
    /* 0x00 */ u8 unk_00[2];
    /* 0x02 */ u8 unk_02;
    /* 0x03 */ u8 unk_03;
    /* 0x04 */ u8 unk_04;
    /* 0x05 */ u8 unk_05;
    /* 0x06 */ u8 unk_06;
    /* 0x07 */ u8 unk_07;
    /* 0x08 */ u8 unk_08[0x0A];
    /* 0x12 */ u8 unk_12[0x1E];
}; /* size: 0x30 */

extern u8 D_0027A0EA;
extern u8 D_0027A0EC;
extern struct unk_0030 *D_00292EE4;
extern struct unk_0030 D_000EA2BE[];
extern struct unk_0030 D_000F2F5E[];
extern int D_00292EE0;
extern int D_002D1820;
extern int D_000E6C24;
extern double D_000E29D8;
extern double D_000E29E0;
extern double D_000E29E8;

double pow(double x, double y);
#pragma intrinsic(pow)

u16 func_0001F080(int range);
int func_0006B130(int x, int y, int z, u8 *data);

void func_0006AFB0(void)
{
    struct unk_0030 *p;
    float f;
    int n;
    int r;

    if (D_0027A0EA != 0 && D_0027A0EC != 1) {
        return;
    }
    while (D_00292EE4 < D_000F2F5E) {
        p = D_00292EE4;
        if (p->unk_02 != 0x39 || p->unk_03 != 0xFF || p->unk_07 != 0) {
            r = 1;
        } else {
            r = 0;
        }
        if (r == 0) {
            break;
        }
        D_00292EE4++;
    }
    if (D_00292EE4 == D_000F2F5E) {
        D_00292EE4 = D_000EA2BE;
        D_00292EE0 = D_002D1820;
        D_002D1820 = 0;
        while (D_00292EE4 < D_000F2F5E) {
            p = D_00292EE4;
            if (p->unk_02 != 0x39 || p->unk_03 != 0xFF || p->unk_07 != 0) {
                r = 1;
            } else {
                r = 0;
            }
            if (r == 0) {
                break;
            }
            D_00292EE4++;
        }
        if (D_00292EE4 == D_000F2F5E) {
            return;
        }
    }
    n = D_00292EE0 * D_000E6C24;
    f = n * D_000E29D8;
    D_002D1820++;
    if (0.0 < f) {
        n = (1.0 - pow(D_000E29E0, f)) * D_000E29E8;
        if (func_0001F080(999) < n) {
            r = func_0006B130(D_00292EE4->unk_04, D_00292EE4->unk_05, D_00292EE4->unk_06,
                              D_00292EE4->unk_12);
            if (r >= 0) {
                D_00292EE4->unk_02 = 0xFF;
            } else if (r == -2) {
                D_00292EE4->unk_07 = 1;
            }
        }
    }
    D_00292EE4++;
}
