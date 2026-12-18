/*
 * src/tacp/u_00079e00.c: translation unit u_00079e00 of TACP.EXE, 0x00079E00..0x0007A620 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00079e00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00079E00);
void func_0007A000(void);

/* The zero path ends in a call to func_0007A000, defined right after it: the call is dropped and the code runs on into it (F-0005). */
unsigned char func_00079FE0(unsigned char r_eax)
{
    if ((r_eax >> 6) != 0) goto L79FF0;
    return r_eax & 63;
L79FF0:;
    return 0;
}

void func_0007A000(void)
{
    return;
}

unsigned char func_0007A010(unsigned char r_eax)
{
    if ((r_eax >> 6) != 2) goto L7A021;
    return r_eax & 63;
L7A021:;
    return 0;
}

unsigned char func_0007A030(unsigned char r_eax)
{
    return r_eax | 0x80;
}

unsigned char func_0007A040(unsigned char r_eax)
{
    if ((r_eax >> 6) != 1) goto L7A051;
    return r_eax & 63;
L7A051:;
    return 0;
}

unsigned char func_0007A060(unsigned char r_eax)
{
    if (r_eax != 0) r_eax = r_eax | 0x40;
    return r_eax;
}

unsigned char func_0007A070(unsigned char r_eax)
{
    if ((r_eax >> 6) != 3) goto L7A081;
    return r_eax & 63;
L7A081:;
    return 0;
}

unsigned char func_0007A090(unsigned char r_eax)
{
    if (r_eax != 0) r_eax = r_eax | 0xc0;
    return r_eax;
}

extern int *D_001C6F18;
extern int *D_001C6F1C;
extern char D_001D3738[];

char *func_0007A0A0(int a, int b, int c)
{
    return D_001D3738 + D_001C6F18[c] + D_001C6F1C[b] + a;
}
extern unsigned char D_00293050[];

unsigned char func_0007A0D0(unsigned char i)
{
    return D_00293050[i];
}

/* Same cell address as func_0007A0A0 (x, y, z); the byte's top two bits must be 2, then its low six bits index D_00293050. */
unsigned char func_0007A0E0(int x, int y, int z)
{
    unsigned char *p;
    unsigned char r;
    unsigned char b;
    int t;

    p = (unsigned char *)(D_001D3738 + D_001C6F18[z] + D_001C6F1C[y] + x);
    t = *p >> 6;
    r = 0;
    if (t == 2) {
        b = *p;
        if ((b >> 6) == t) {
            b &= 63;
        } else {
            b = 0;
        }
        r = D_00293050[b];
    }
    return r;
}

INCLUDE_ASM(func_0007A140);
INCLUDE_ASM(func_0007A3A0);
INCLUDE_ASM(func_0007A500);
INCLUDE_ASM(func_0007A590);
