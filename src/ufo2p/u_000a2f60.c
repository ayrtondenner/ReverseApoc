/*
 * src/ufo2p/u_000a2f60.c: translation unit u_000a2f60 of UFO2P.EXE, 0x000A2F60..0x000A31E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a2f60`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A2F60);
INCLUDE_ASM(func_000A2F88);
INCLUDE_ASM(func_000A2FB0);
INCLUDE_ASM(func_000A2FD8);
INCLUDE_ASM(func_000A3000);

extern int D_00182CB0;
extern char D_000D3160[];
extern int *D_00182D78;
extern int D_00182D5C;

void func_0002E430(void);
void func_0002E470(int a);
void func_000A3970(void);
signed char func_000B7800(char *s);
void func_0002E640(int a, int b, int c, int d, int e, int f, int g, void (*h)(void), int i);

extern int D_0012EFB8;
extern char D_000D3144[];
extern char D_000D315C[];
extern char D_001C31A8[];
extern unsigned short D_000D4CD6;
extern unsigned short D_000D4CD8;
extern unsigned short D_000D4CDA;
extern unsigned short D_000D4CDC;
extern unsigned short D_000D4D14;
extern int *D_0017FB4C;
extern int D_00182DEC;

void func_00018A00(int a);
void func_0005E430(short a);
int func_00063800(int a, int b);
void func_00027020(int a, int b, int c, int d, int e);
void func_000178EE(int a, int b, int c, int d);
int sprintf(char *s, char *fmt, ...);

void func_000A3050(void)
{
    int value;
    int code;

    func_00018A00((int)D_000D3144);
    func_0005E430(3);
    switch (D_0012EFB8) {
    case 0:
        code = 59;
        break;
    case 1:
        code = 60;
        break;
    case 2:
        code = 61;
        break;
    default:
        goto skip;
    }
    value = func_00063800(44, code);
skip:
    D_000D4CD6 = 0;
    D_000D4CDA = 640;
    D_000D4CD8 = 6;
    D_000D4CDC = 30;
    D_000D4D14 = 320;
    func_00027020(value, 230, 320, 6, 2);
    D_000D4CD6 = 572;
    D_000D4CDA = 640;
    D_000D4CD8 = 9;
    D_000D4CDC = 25;
    sprintf(D_001C31A8, D_000D315C, D_0017FB4C[2]);
    func_00027020((int)D_001C31A8, 0, 572, 9, 0);
    func_000178EE(D_00182CB0, D_00182DEC, 480, 160);
}

/* void: EAX at ret holds only func_0002E640's result; the callers decide. */
void func_000A3180(void)
{
    int index;
    int base;

    func_0002E430();
    func_0002E470(D_00182CB0);
    func_0002E640(0x25a, 0x1bb, 0x27c, 0x1dd, 0,
                  (index = D_00182D78[5], base = D_00182D5C, index * 4 + base),
                  func_000B7800(D_000D3160), func_000A3970, 0);
}
