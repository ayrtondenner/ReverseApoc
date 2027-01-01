/*
 * src/ufo2p/u_000a96b0.c: translation unit u_000a96b0 of UFO2P.EXE, 0x000A96B0..0x000A99D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a96b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern char D_000D3374[];
extern char D_000D33A8[];
extern char D_000D33AC[];
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern short D_000D4D14;
extern short D_000D4D18;
extern unsigned char D_0012EFEC;
extern int D_0012F4BC;
extern int D_0012F4CC;
extern int *D_0017FB4C;
extern int D_00182CB0;
extern int *D_00182D5C;
extern int *D_00182D78;
extern int D_00182DEC;
extern char D_001C3398[];

void func_00016864(void);
void func_0001695B(void);
void func_000178EE(int a, int b, int c, int d);
void func_00018A00(char *name);
void func_00027020(char *s, int color, int x, int y, int font);
void func_0002E430(void);
void func_0002E470(int a);
void func_0002E640(int x1, int y1, int x2, int y2, int *a5, int *a6, int a7, void (*a8)(void), int a9);
void func_0002F220(void);
void func_0005E430(s16 a);
char *func_00063800(int a, int b);
void func_000AA2A0(void);
void func_000AA690(int a);
signed char func_000B7800(char *s);
void list_screen_on_close(void);
int sprintf(char *s, const char *fmt, ...);

void func_000A96B0(int a)
{
    if (a) {
        D_0012F4CC = -1;
        D_0012F4BC = 0;
        func_000AA2A0();
    }
    func_00018A00(D_000D33AC);
    func_0005E430(3);
    D_000D4CD6 = 0;
    D_000D4CDA = 640;
    D_000D4CD8 = 0;
    D_000D4CDC = 480;
    sprintf(D_001C3398, D_000D33A8, D_0017FB4C[2]);
    func_00027020(D_001C3398, 0, 572, 9, 0);
    func_00027020(func_00063800(37, 342), 0, 23, 60, 0);
    switch (D_0012EFEC) {
    case 1:
        D_000D4D14 = 320;
        func_00027020(func_00063800(37, 339), 230, 320, 6, 2);
        func_00027020(func_00063800(37, 343), 0, 251, 60, 0);
        D_000D4D18 = 396;
        func_00027020(func_00063800(37, 344), 0, 396, 60, 0);
        break;
    case 3:
        D_000D4D14 = 320;
        func_00027020(func_00063800(37, 340), 230, 320, 6, 2);
        func_00027020(func_00063800(37, 343), 0, 251, 60, 0);
        D_000D4D18 = 396;
        func_00027020(func_00063800(37, 344), 0, 396, 60, 0);
        break;
    case 2:
        D_000D4D14 = 320;
        func_00027020(func_00063800(37, 341), 230, 320, 6, 2);
        D_000D4D18 = 303;
        func_00027020(func_00063800(37, 345), 0, 303, 60, 0);
        D_000D4D18 = 408;
        func_00027020(func_00063800(37, 346), 0, 408, 60, 0);
        break;
    }
    func_00027020(func_00063800(37, 377), 0, 456, 60, 0);
    func_000178EE(D_00182CB0, D_00182DEC, 480, 160);
    func_00016864();
    func_0002E430();
    func_0002F220();
    func_0002E470(D_00182CB0);
    func_0002E640(602, 443, 636, 477, 0, D_00182D5C + D_00182D78[5],
                  func_000B7800(D_000D3374), list_screen_on_close, 0);
    func_000AA690(1);
    func_0001695B();
}
