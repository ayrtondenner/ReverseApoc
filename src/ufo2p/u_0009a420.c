/*
 * src/ufo2p/u_0009a420.c: translation unit u_0009a420 of UFO2P.EXE, 0x0009A420..0x0009A5B0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0009a420`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0009A420);

extern char D_001285E4[];
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern char D_000D2B50[];
extern char *D_00182CB0;
extern char *D_00182DEC;
extern short hover_info_changed;
extern short D_00183A80;

void *memmove(void *dst, const void *src, unsigned int n);
void func_00016F03(void);
void func_000135A0(void);
int func_00018A00(char *name);
void func_0005E430(s16 arg0);
void func_0009A5D0(void);
void func_000134C0(void);
void func_000181A6(int x0, int y0, int x1, int y1);
void func_0002E540(void);
void func_0002EEB0(void);
void func_0001695B(void);
void func_0002EA00(void);
void func_000B5E30(void);
void func_000B5FD0(void);
void func_00016864(void);
void func_0004DFD0(void);

void func_0009A460(void)
{
    *(short *)D_001285E4 = 0;
    D_000D4CD8 = 0;
    D_000D4CD6 = 0;
    D_000D4CDA = 0x280;
    D_000D4CDC = 0x1e0;
    func_00016F03();
    func_000135A0();
    func_00018A00(D_000D2B50);
    memmove(D_00182CB0, D_00182DEC, 0x4b000);
    func_0005E430(3);
    func_0009A5D0();
    while (*(short *)D_001285E4 == 0) {
        func_000134C0();
        if (hover_info_changed != 0) {
            hover_info_changed = 0;
            D_000D4CD6 = 0x21c;
            D_000D4CD8 = 0x28;
            D_000D4CDA = 0x280;
            D_000D4CDC = 0x1e0;
            func_000181A6(0x21c, 0x28, 0x280, 0x1e0);
            func_0002E540();
            func_0002EEB0();
            func_0001695B();
        }
        func_0002EA00();
        func_000B5E30();
        func_000B5FD0();
    }
    func_00016F03();
    func_00016864();
    func_0005E430(1);
    hover_info_changed = 1;
    D_00183A80 = 1;
    func_0004DFD0();
}

void func_0009A5A0(void)
{
    *(short *)((D_001285E4)) = 1;
    return;
}

