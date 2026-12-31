/*
 * src/tacp/u_000afdd0.c: translation unit u_000afdd0 of TACP.EXE, 0x000AFDD0..0x000B04C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000afdd0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_002AC9F8;

void func_000AFDD0(void)
{
    D_002AC9F8 = 1;
}
void func_000AFDE0(void)
{
    D_002AC9F8 = 0;
}
extern char D_002AC9FC[];
extern char D_002ACA00[];
extern char D_002A8EB4[];
extern s8 D_000E4B75;
extern s8 D_000E4B76;
extern s8 D_000E4C04;
extern s8 D_000E4C0E;
extern s8 D_002AC9F4;
extern s8 D_002ACA0C;
extern s16 D_002ACA1A;
extern int D_002ACA04;
extern int D_002ACA08;
extern int D_00335A84;
extern unsigned int D_00335A88;
extern int D_00335B20;
extern volatile int D_002AC984;
extern volatile int D_002AC988;
extern volatile int D_002AC98C;
extern int D_002AC9E0;
extern int D_002A81A0;
extern int D_002A81A4;
extern s8 D_002A8C98[][16];
extern s8 D_002A8DE7[];
extern s8 D_002A8DEC[][45];
extern s8 D_002A8EA0[];
extern char D_002AC480[];
extern char D_000E42A0[];
void func_00012EF0(char *, ...);
void func_000B0200(int, int);
int func_000B1280(int, s16, s16);
int func_000B12E0(int);
void func_000B1400(int);
s16 func_000B1430(s16);

void func_000AFDF0(void)
{
    int r;
    unsigned int n;

    n = 0;
    if (D_002AC9F8 != 0 && D_000E4B76 != 0 && D_000E4C0E != 0 && D_002AC9F4 != 0) {
        if (D_002ACA0C != D_000E4B75) {
            *(unsigned int *)D_002AC9FC = -1;
            *(int *)D_002A8EB4 = 51;
        }
        D_002ACA0C = D_000E4B75;
        if (D_000E4C04 == 1 && D_002ACA04 != 0) {
            D_000E4C04 = 4;
        }
        if (D_000E4C04 < 2) {
            D_000E4C04 = 2;
        }
        if (D_000E4B75 != 0 && D_000E4C04 == 3) {
            D_000E4C04 = 2;
        }
        if (D_000E4C04 > 4) {
            D_000E4C04 = 4;
        }
        if (D_000E4C04 != *(unsigned int *)D_002AC9FC
            && (D_000E4C04 > *(unsigned int *)D_002AC9FC || *(int *)D_002A8EB4 > 50)) {
            if (*(int *)D_002ACA00 == 0 && *(unsigned int *)D_002AC9FC != -1) {
                *(int *)D_002ACA00 = 1;
                func_000B1400(D_000E4C04 * 2000);
            } else if ((*(int *)D_002ACA00 == 1 && D_002ACA1A == 0)
                       || *(unsigned int *)D_002AC9FC == -1) {
                *(unsigned int *)D_002AC9FC = D_000E4C04;
                do {
                    if (D_000E4C04 == 1) {
                        r = func_000B1430(4);
                        if (r == 0 && D_002ACA08 == 0) {
                            r = func_000B1430(16);
                            D_002ACA08 = 1;
                            D_00335A88 = 0;
                            r = D_002A8EA0[r];
                        } else {
                            D_002ACA08 = 0;
                            if (D_000E4C04 == D_00335A88) {
                                do {
                                    r = func_000B1430(D_002A8DE7[D_000E4C04]);
                                    n++;
                                } while (D_002A8DEC[D_000E4C04 - 1][r] == D_00335A84 && n < 100);
                                D_00335A84 = D_002A8DEC[D_000E4C04 - 1][r];
                                D_00335A88 = D_000E4C04;
                            } else {
                                r = func_000B1430(D_002A8DE7[D_000E4C04]);
                                D_00335A84 = D_002A8DEC[D_000E4C04 - 1][r];
                                D_00335A88 = D_000E4C04;
                            }
                        }
                    } else {
                        D_002ACA08 = 0;
                        if (D_000E4C04 == D_00335A88) {
                            do {
                                r = func_000B1430(D_002A8DE7[D_000E4C04]);
                                n++;
                            } while (D_002A8DEC[D_000E4C04 - 1][r] == D_00335A84 && n < 100);
                        } else {
                            r = func_000B1430(D_002A8DE7[D_000E4C04]);
                        }
                        D_00335A84 = D_002A8DEC[D_000E4C04 - 1][r];
                        D_00335A88 = D_000E4C04;
                    }
                } while (D_000E4B75 != 0 && D_002A8C98[D_000E4C04][r] == 1);
                if (D_002ACA08 != 0) {
                    func_000B0200(D_000E4C04 - 1, D_002A8EA0[r]);
                } else {
                    func_000B0200(D_000E4C04 - 1, D_002A8DEC[D_000E4C04 - 1][r]);
                }
                func_000B1400(-(D_000E4C04 * 2000));
                *(int *)D_002ACA00 = 0;
            }
        }
        if (D_002AC9E0 != -1) {
            if (D_002AC988 != D_002AC98C) {
                func_00012EF0(D_000E42A0, D_002AC988, D_002AC98C, D_002AC984);
                D_00335B20 = func_000B1280(D_002AC98C, D_002A81A0, D_002A81A4);
                if (D_00335B20 != 0xc000) {
                    *(unsigned int *)D_002AC9FC = -1;
                }
                *(int *)(D_002AC480 + D_002AC98C * 0x74) = D_00335B20;
                D_002AC98C = (D_002AC98C + 1) & 3;
            }
            func_000B12E0(0);
        }
    }
}

void func_000B01D0(void)
{
    *(int *)((D_002AC9FC)) = -1;
    *(int *)((D_002ACA00)) = 1;
    *(int *)((D_002A8EB4)) = 200;
    return;
}
INCLUDE_ASM(func_000B0200);
extern s8 D_000E4B76;
extern s8 D_000E4C0E;
extern s8 D_002AC9F4;
extern int D_00335B04;
extern int D_00335B28;
void func_000C644A(int, int, int);

void func_000B0470(int param_1)
{
    if (D_000E4B76 != 0 && D_000E4C0E != 0 && D_002AC9F4 != 0 && D_002AC9F8 != 0) {
        func_000C644A(D_00335B04, D_00335B28, (param_1 * 100) / 0x55);
    }
}
