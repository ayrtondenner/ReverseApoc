/*
 * src/tacp/u_00077d90.c: translation unit u_00077d90 of TACP.EXE, 0x00077D90..0x00077DF0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00077d90`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_000E6C00;
extern char D_000E3084[];
extern int *D_000E6138;
extern int D_000E6134;
void func_00039E40(void);
void func_00039E80(int a);
void func_000785D0(void);
signed char func_000A5CD0(char *s);
void func_0003A050(int a, int b, int c, int d, int e, int f, int g, void (*h)(void), int i);

void func_00077D90(void)
{
    int index;
    int base;

    func_00039E40();
    func_00039E80(D_000E6C00);
    func_0003A050(0x25a, 0x1bb, 0x27c, 0x1dd, 0,
                  (index = D_000E6138[5], base = D_000E6134, index * 4 + base),
                  func_000A5CD0(D_000E3084), func_000785D0, 0);
}
