/*
 * src/tacp/u_0007a6b0.c: translation unit u_0007a6b0 of TACP.EXE, 0x0007A6B0..0x0007AFB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0007a6b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0007A6B0);
INCLUDE_ASM(func_0007A8E0);

extern int D_000E4C14;
extern int D_000E4C18;
extern int D_000E6C24;
extern char tacrec_table[];
extern char D_0011B360[];
extern unsigned char D_0027A0EA;
extern int D_0027AD0C;
extern int D_002930F0;
extern int D_002930F4;
extern int D_002930F8;
void func_0007A8E0(int, int);
int func_0007B090(char *);
void func_0007B4B0(void);

/* The result type is not proven: EAX is not set for a return. */
void func_0007AAD0(void)
{
    int i;
    int j;
    char *rec;

    if (D_002930F4 >= D_000E4C14) {
        D_002930F4 = 0;
    }
    if (D_002930F8 >= D_000E4C18) {
        D_002930F8 = 0;
    }
    for (i = 0; i < D_000E6C24; i++) {
        for (j = 0; j < D_0027AD0C; j++) {
            func_0007A8E0(D_002930F4, D_002930F8);
            D_002930F4++;
            if (D_002930F4 == D_000E4C14) {
                D_002930F4 = 0;
                D_002930F8++;
                if (D_002930F8 == D_000E4C18) {
                    D_002930F8 = 0;
                }
            }
        }
        if (D_002930F0 == 0x24) {
            D_002930F0 = 0;
            if (D_0027A0EA == 0) {
                for (rec = tacrec_table; rec < D_0011B360; rec += 0x49C) {
                    func_0007B090(rec);
                }
            }
            func_0007B4B0();
        }
        D_002930F0++;
    }
}

INCLUDE_ASM(func_0007ABF0);
