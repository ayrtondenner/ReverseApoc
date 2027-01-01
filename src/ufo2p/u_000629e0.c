/*
 * src/ufo2p/u_000629e0.c: translation unit u_000629e0 of UFO2P.EXE, 0x000629E0..0x00063480 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000629e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000629E0);
INCLUDE_ASM(func_00062D00);

struct unk_01BC {
    /* 0x000 */ u8 pad_000[4];
    /* 0x004 */ s16 unk_004;
    /* 0x006 */ char unk_006[0x2A];
    /* 0x030 */ s8 unk_030;
    /* 0x031 */ u8 pad_031;
    /* 0x032 */ s8 unk_032;
    /* 0x033 */ u8 pad_033[0xD7];
    /* 0x10A */ s16 unk_10A;
    /* 0x10C */ u8 pad_10C[0x20];
    /* 0x12C */ s16 unk_12C;
    /* 0x12E */ u8 pad_12E[0x48];
    /* 0x176 */ u16 unk_176;
    /* 0x178 */ u8 pad_178[0x42];
    /* 0x1BA */ s16 unk_1BA[1]; /* length not known */
};
extern int D_000E7320;
int func_00062D00(struct unk_01BC *arg0);
int func_00060BA0(int i);
char *func_00063800(int arg0, int arg1);
int func_0002B320(char *arg0, int arg1, int arg2, int arg3, int arg4);
char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)

int func_00062DB0(struct unk_01BC *arg0)
{
    char text[120];
    int ret;
    int i;
    int limit;

    ret = 1;
    if (arg0->unk_12C == 0 && arg0->unk_10A != -1) {
        i = func_00062D00(arg0);
        if (i == -1 && func_00060BA0(arg0->unk_004) == 0) {
            strcpy(text, func_00063800(0x18, 0x23));
            strcat(text, arg0->unk_006);
            func_0002B320(text, arg0->unk_030, arg0->unk_032, -1, 0);
            ret = 0;
        } else if (i != -1) {
            limit = arg0->unk_176 / D_000E7320;
            if (arg0->unk_1BA[i] <= limit) {
                strcpy(text, func_00063800(0x18, 0x1d));
                strcat(text, arg0->unk_006);
                func_0002B320(text, arg0->unk_030, arg0->unk_032, -1, 8);
                ret = 0;
            }
        }
    }
    return ret;
}

extern int D_000D4D58;
extern int D_000E7328;
extern int D_000E732C;
int func_00062FD0(int r_eax);
int func_0005CD00(int r_eax);

void func_00062F00(void)
{
    D_000E7328 = D_000E7328 - D_000D4D58;
    if (D_000E7328 <= 0) {
        func_00062FD0(1);
        D_000E7328 = (func_0005CD00(5000) & 0xffff) + 0x1d4c;
    }
    D_000E732C = D_000E732C - D_000D4D58;
    if (D_000E732C <= 0) {
        func_00062FD0(0);
        D_000E732C = (func_0005CD00(5000) & 0xffff) + 0x1d4c;
    }
}

/* size: at least 0x1BC */





void func_00062F80(void)
{
    D_000E7328 = func_0005CD00(10000) & 0xffff;
    D_000E732C = func_0005CD00(10000) & 0xffff;
}

INCLUDE_ASM(func_00062FD0);
INCLUDE_ASM(func_000633D0);
INCLUDE_ASM(func_00063440);
