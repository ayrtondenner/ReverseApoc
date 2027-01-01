/*
 * src/ufo2p/u_0008c860.c: translation unit u_0008c860 of UFO2P.EXE, 0x0008C860..0x0008E180 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0008c860`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_002E {
    /* 0x00 */ u8 data[0x2E];
};
void *memcpy(void *dst, const void *src, unsigned int n);
#pragma intrinsic(memcpy)
extern char D_000D2A38[];
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern int D_001276B4;
extern int D_001276B8;
extern int D_001276BC;
extern int D_001276C8;
extern int D_001276CC[];
extern struct unk_002E *D_001276F4[];
extern struct unk_002E D_00170CD0[];
extern unsigned short hover_info_changed;
extern short D_00183A80;
extern int D_001A715C[];
void func_000134C0(void);
void func_00016864(void);
void func_0001695B(void);
void func_000181A6(int x1, int y1, int x2, int y2);
void func_0002E540(void);
void func_0002EA00(void);
void func_0002EEB0(void);
void func_0002F510(struct unk_002E *p);
int func_0002FAF0(void);
void func_0005E430(s16 arg0);
void func_0005EDF0(void);
int func_00063800(int arg0, int arg1);
short func_00088720(int arg0, char *arg1, int arg2, int arg3, int arg4, int arg5);
void func_0008C4C0(int arg0);
void func_0008CB30(int arg0);
void func_0008CE80(void);
void func_0008DF20(void);
void func_0008E190(int arg0);
void func_0008E330(int arg0);
void func_0008ECA0(int arg0);
void func_0008F370(void);
void func_0008FC30(void);
void func_000B5E30(void);
void func_000B5FD0(void);

/* Nothing sets EAX for the return, so void; the callers decide. */
void func_0008C860(void)
{
    int last;
    int saved;
    int sel;
    int i;

    func_0008CE80();
    func_0008C4C0(1);
    D_001276B8 = 0;
    D_001276BC = 0;
    hover_info_changed = 0;
    last = 0;
    do {
        saved = D_001276B4;
        memcpy(D_001A715C, D_001276CC, 0x28);
        func_000134C0();
        func_0002EA00();
        sel = func_0002FAF0();
        for (i = 0; i < D_001276C8; i++) {
            if (D_001276F4[i] - D_00170CD0 == sel - 1 || D_001276CC[i] != D_001A715C[i]) {
                func_0008ECA0(i);
            }
        }
        if (D_001276B4 != saved) {
            func_0008E330(1);
        } else if (sel == 1) {
            func_0002F510(D_00170CD0);
            D_000D4CD6 = 0x232;
            D_000D4CDA = 0x250;
            D_000D4CD8 = 0xB5;
            D_000D4CDC = 0x1D1;
            func_0001695B();
        }
        func_0008CB30(0);
        if (hover_info_changed != last) {
            hover_info_changed = 0;
            D_000D4CD6 = 0;
            D_000D4CDA = 0x280;
            D_000D4CD8 = 0;
            D_000D4CDC = 0x1E0;
            func_000181A6(0, 0, 0x280, 0xB5);
            func_000181A6(0, 0xB5, 0xD5, 0x1D1);
            func_000181A6(0x232, 0xB5, 0x280, 0x1D1);
            func_000181A6(0, 0x1D1, 0x280, 0x1E0);
            func_0008DF20();
            func_0008E190(0);
            func_0008F370();
            func_0008E330(0);
            func_0008CB30(1);
            func_0002E540();
            D_000D4CD6 = 0;
            D_000D4CDA = 0x280;
            D_000D4CD8 = 0;
            D_000D4CDC = 0x1E0;
            func_0002EEB0();
            func_00016864();
            last = hover_info_changed;
        }
        hover_info_changed = 0;
        func_000B5E30();
        func_000B5FD0();
    } while (D_001276BC == 0);
    if (D_001276B8 != 0) {
        if (func_00088720(func_00063800(0x16, 0x6E), D_000D2A38, func_00063800(0x26, 0xB),
                          func_00063800(0x26, 0xC), 0x140, 0xF0) == 1) {
            func_0008FC30();
        }
    }
    func_0005EDF0();
    func_0005E430(1);
    hover_info_changed = 1;
    D_00183A80 = 1;
}

INCLUDE_ASM(func_0008CB30);
INCLUDE_ASM(func_0008CE80);
INCLUDE_ASM(func_0008DDC0);
INCLUDE_ASM(func_0008DE10);
INCLUDE_ASM(func_0008DED0);
INCLUDE_ASM(func_0008DF20);
INCLUDE_ASM(func_0008E060);

 /* size: 0x2E */
