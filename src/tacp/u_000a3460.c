/*
 * src/tacp/u_000a3460.c: translation unit u_000a3460 of TACP.EXE, 0x000A3460..0x000A3A10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a3460`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A3510);
INCLUDE_ASM(func_000A3570);
void func_000A3790(void)
{
    return;
}
INCLUDE_ASM(func_000A37A0);

struct unk_049C {
    /* 0x000 */ u8 data[0x49C];
}; /* size: 0x49C */

extern short D_000E6D42;
extern short D_000E6D44;
extern short D_001B24AC[];
extern struct unk_049C tacrec_table[];
extern unsigned char D_0027EEC8;
extern unsigned char D_002A17B0;

int func_000A3510(struct unk_049C *rec);
void func_00019C60(int a, int b, int c, int d);
void func_000A3570(int a);

void func_000A3460(int arg)
{
    if (D_000E6D42 != 0 && func_000A3510(&tacrec_table[D_001B24AC[D_000E6D44]]) != 0) {
        if (arg == 0) {
            if (D_002A17B0 & 1) {
                func_00019C60(0, arg, 0x62, 0x62);
            }
            if (D_002A17B0 & 2) {
                func_00019C60(0x21e, 0, 0x62, 0x62);
            }
        } else {
            D_0027EEC8 = 0;
            if (D_002A17B0 & 1) {
                func_000A3570(0);
            }
            if (D_002A17B0 & 2) {
                func_000A3570(1);
            }
        }
    } else {
        D_0027EEC8 = 0;
    }
}
