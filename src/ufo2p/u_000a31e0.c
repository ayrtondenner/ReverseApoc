/*
 * src/ufo2p/u_000a31e0.c: translation unit u_000a31e0 of UFO2P.EXE, 0x000A31E0..0x000A34F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a31e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_0012EFB4, D_0012EFB8;
void func_000A3320(void);
extern int D_0012EFB0;
extern unsigned short hover_info_changed;
extern short D_000D4CD6, D_000D4CD8, D_000D4CDA, D_000D4CDC;
extern char D_000D3168[];
void func_000A3050(void);
void func_000A3180(void);
void func_000A3990(void);
void func_00016864(void);
void func_000135A0(void);
void func_000134C0(void);
void func_0002EA00(void);
void func_000A3480(void);
void func_000181A6(int, int, int, int);
void func_0002E540(void);
void func_0002EEB0(void);
void func_000B5E30(void);
void func_000B5FD0(void);
signed char func_000B7800(char *);
int func_000B76F0(int);

int func_000A31E0(int value)
{
    int result;
    int previous;

    D_0012EFB4 = -1;
    D_0012EFB8 = value;
    result = 0;
    func_000A3050();
    func_000A3180();
    func_000A3990();
    func_000A3320();
    func_00016864();
    func_000135A0();
    D_0012EFB0 = 0;
    hover_info_changed = 0;
    previous = 0;
    do {
        func_000134C0();
        func_0002EA00();
        func_000A3320();
        func_000A3480();
        if (hover_info_changed != previous) {
            hover_info_changed = 0;
            D_000D4CD6 = 0;
            D_000D4CD8 = 0;
            D_000D4CDA = 640;
            D_000D4CDC = 480;
            func_000181A6(0, 0, 640, 480);
            func_000A3320();
            func_0002E540();
            D_000D4CD6 = 0;
            D_000D4CD8 = 0;
            D_000D4CDA = 640;
            D_000D4CDC = 480;
            func_0002EEB0();
            func_00016864();
            previous = hover_info_changed;
        }
        hover_info_changed = 0;
        func_000B5E30();
        func_000B5FD0();
    } while (D_0012EFB0 == 0 && !func_000B76F0(func_000B7800(D_000D3168)));
    if (D_0012EFB0 == 2)
        result = 1;
    return result;
}

extern volatile short D_000D4CE0, D_000D4CE2;
struct unk_0051 {
    /* 0x00 */ char text_00[0x28];
    /* 0x28 */ char text_28[0x29];
};
extern short D_000D4D16;
extern struct unk_0051 D_001C2E74[];
void func_0001695B(void);
void func_00018005(int, int, int, int, int);
void func_00027020(char *, int, int, int, int);
void func_0006B8B0(int, int, int, int, int);

void func_000A3320(void)
{
    int i;
    int y;
    char *b;
    char *a;

    D_000D4CD6 = 0x26;
    D_000D4CDA = 0x224;
    D_000D4CD8 = 0x5f;
    D_000D4CDC = 0x19f;
    func_000181A6(0x26, 0x5f, 0x224, 0x19f);
    a = D_001C2E74[0].text_00;
    b = a + 0x28;
    for (i = 0, y = 0x5f; i < 10; i++, y += 0x20) {
        if (i == D_0012EFB4)
            func_00018005(0x26, y, 0x224, y + 0x20, 15);
        if (D_000D4CE0 >= 0x26 && D_000D4CE0 < 0x224 &&
            D_000D4CE2 >= y && D_000D4CE2 < y + 0x20)
            func_0006B8B0(0x26, (short)y, 0x1fe, 0x20, 1);
        D_000D4D16 = y + 15;
        func_00027020(a, 0, 0x30, D_000D4D16, 0);
        D_000D4D16 = y + 15;
        func_00027020(b, 0, 0x125, D_000D4D16, 0);
        b += 0x51;
        a += 0x51;
    }
    func_0001695B();
}

extern unsigned char D_000D4CEA;
extern unsigned char D_001C319E[];
void func_000A34F0(void);


/* Return value is not established by the listing. */
void func_000A3480(void)
{
    int index;

    if (D_000D4CEA && D_000D4CE0 >= 0x26 && D_000D4CE0 < 0x224 &&
        D_000D4CE2 >= 0x5f && D_000D4CE2 < 0x19f) {
        index = (D_000D4CE2 - 0x5f) / 32;
        if (D_0012EFB8 == 0 || D_001C319E[index] != 0)
            D_0012EFB4 = index;
        func_000A3320();
        func_000A34F0();
    }
}
