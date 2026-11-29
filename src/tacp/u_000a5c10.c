/*
 * src/tacp/u_000a5c10.c: translation unit u_000a5c10 of TACP.EXE, 0x000A5C10..0x000A6040 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a5c10`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A5C10);
INCLUDE_ASM(func_000A5CB0);
INCLUDE_ASM(func_000A5CD0);
INCLUDE_ASM(func_000A5D70);
void func_000A5DA0(void)
{
    return;
}
INCLUDE_ASM(func_000A5DB0);

extern int D_000E6C24;
extern int D_002A1C9C;
void func_000A6000(void);

extern char D_000E3660[];
int func_000A5CD0(int);
int func_000A5BA0(int);
int func_00021180(void);
extern char D_000E6CC0[];
extern char D_00284CEE[];

void func_000A5F90(void)
{
    char *r_p;
    short r_s;

    if (D_000E6C24 != 0) {
        D_002A1C9C = D_000E6C24;
        func_000A6000();
    } else {
        if (D_002A1C9C == 0) D_002A1C9C = 1;
        r_p = (char *)func_00021180();
        if (r_p != 0) {
            r_s = (short)D_002A1C9C;
            r_p[4] = 14;
            *(short *)(r_p + 0x12) = r_s;
        }
        D_002A1C9C = D_000E6C24;
    }
    *(short *)D_00284CEE = *(short *)D_000E6CC0 = 1;
}

void func_000A6000(void)
{
    int r_eax;

    r_eax = func_000A5CD0((int)D_000E3660);
    r_eax = func_000A5BA0((signed char)r_eax);
    if (r_eax != 0) goto LA603D;
    r_eax = func_00021180();
    if (r_eax == 0) goto LA602A;
    *(signed char *)((char *)r_eax + 4) = 14;
    *(short *)((char *)r_eax + 18) = 0;
LA602A:;
    *(short *)((D_000E6CC0)) = 1;
    *(short *)((D_00284CEE)) = 1;
LA603D:;
    return;
}


extern char *D_002A1970[];
char *_inline_strcpy(char *dst, const char *src);

void func_000A5D40(int index, char *dst)
{
    _inline_strcpy(dst, D_002A1970[index]);
}
