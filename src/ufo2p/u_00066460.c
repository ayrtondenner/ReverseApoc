/*
 * src/ufo2p/u_00066460.c: translation unit u_00066460 of UFO2P.EXE, 0x00066460..0x00066C50 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00066460`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xB6];
    /* 0xB6 */ u8 unk_B6;
    /* 0xB7 */ u8 pad_B7[0x2B];
};
extern int D_001A3EFC;
extern unsigned char D_000D4CEA;
extern unsigned char D_000D4D40;
extern int D_000D4D44;
extern short D_000D4D70;
extern short D_000D4D72;
extern short D_000D4D74;
extern short D_000D4D7C;
extern struct unk_00E2 *D_0018276C;
extern short hover_info_changed;
extern short D_00183A80;
extern short D_00183B04;
extern short D_00183B06;
void func_000134C0(void);
void func_000135A0(void);
void func_00013710(void);
void func_00016864(void);
void func_0002EA00(void);
void func_000477F0(void);
void func_0004C110(void);
void func_0004DFD0(void);
void func_0005E430(s16 arg0);
void func_00066580(void);
int func_00066780(void);
void func_000B5E30(void);
void func_000B5FD0(void);

void func_00066460(void)
{
    short old;

    old = D_000D4D70;
    D_000D4D70 = 1;
    D_000D4D40 = 1;
    D_000D4D72 = D_00183B06 - 25;
    D_000D4D7C = -1;
    D_000D4D74 = D_00183B04 - 7;
    func_00066580();
    D_001A3EFC = 0;
    do {
        func_000477F0();
        func_000134C0();
        if (D_000D4CEA != 0) {
            func_0004C110();
        }
        if (D_000D4D7C != -1) {
            if (D_0018276C[D_000D4D7C].unk_B6 != 0) {
                D_001A3EFC = func_00066780();
                if (D_001A3EFC != 0) {
                    break;
                }
                func_0005E430(2);
                func_00066580();
                func_00013710();
            }
            D_000D4D7C = -1;
            func_000135A0();
        }
        func_0002EA00();
        func_00016864();
        func_000B5E30();
        func_000B5FD0();
    } while (D_001A3EFC == 0);
    func_000135A0();
    D_000D4D70 = old;
    D_000D4D44 = 0;
    D_000D4D40 = 0;
    hover_info_changed = 1;
    D_00183A80 = 1;
    func_0004DFD0();
}

struct unk_000C {
    /* 0x00 */ s32 unk_00;
    /* 0x04 */ s32 unk_04;
    /* 0x08 */ s32 unk_08;
};
struct unk_0018 {
    /* 0x00 */ s32 unk_00[5];
    /* 0x14 */ s32 unk_14;
};
extern char D_000D24B0[];
extern char D_000D24C8[];
extern char D_000D24CC[];
extern char D_000D24D4[];
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern short D_000D4D14;
extern struct unk_000C *D_0017FB4C;
extern int D_00182CB0;
extern int *D_00182D5C;
extern struct unk_0018 *D_00182D78;
extern int D_00182DEC;
extern char D_001A3F06[];
void dialog_button_press_cb(void);
void func_0005EDF0(void);
void func_00018A00(char *a);
char *func_00063800(int a, int b);
void func_00027020(char *a, int b, int c, int d, int e);
int sprintf(char *buf, const char *fmt, ...);
void func_000178EE(int a, int b, int c, int d);
void func_0002E430(void);
void func_0002F220(void);
void func_0002E470(int a);
signed char func_000B7800(char *a);
void func_0002E640(int a, int b, int c, int d, int e, int *f, int g, void (*h)(void), int i);
void func_00047B70(int a);
void func_00047FB0(void);
void func_00049A80(void);

void func_00066580(void)
{
    func_0005EDF0();
    func_00018A00(D_000D24B0);
    func_0005E430(2);
    D_000D4CD6 = 0;
    D_000D4CDA = 640;
    D_000D4CD8 = 352;
    D_000D4CDC = 480;
    D_000D4D14 = 320;
    func_00027020(func_00063800(37, 401), 230, 320, 362, 2);
    D_000D4D14 = 320;
    func_00027020(func_00063800(37, 0), 0, 320, 437, 0);
    sprintf(D_001A3F06, D_000D24C8, D_0017FB4C->unk_08);
    func_00027020(D_001A3F06, 0, 572, 364, 0);
    func_000178EE(D_00182CB0, D_00182DEC, 480, 160);
    func_0002E430();
    func_0002F220();
    func_0002E470(D_00182CB0);
    func_0002E640(602, 443, 636, 477, 0, D_00182D5C + D_00182D78->unk_14,
                  func_000B7800(D_000D24CC), dialog_button_press_cb, 0);
    func_0002E640(602, 443, 636, 477, 0, D_00182D5C + D_00182D78->unk_14,
                  func_000B7800(D_000D24D4), dialog_button_press_cb, 0);
    D_000D4CD6 = 0;
    D_000D4CDA = 640;
    D_000D4CD8 = 0;
    D_000D4CDC = 352;
    func_00047B70(10);
    func_00047FB0();
    func_00049A80();
    func_00016864();
}

/* dialog_button_press_cb: button callback that raises a flag
 * Sets the 32-bit flag D_001A3EFC to 1. The flag's readers are not traced yet.
 * Address: UFO2P.EXE 0x00066760
 * Evidence: call: 0x00066580 passes it twice (0x00066685, 0x000666CD) as a button callback to 0x0002E640
 * Evidence: call: same shape as 0x00066C50, which 0x00066780 hands to 0x0002E640 and whose flag ends its loop
 */
void dialog_button_press_cb(void)
{
    D_001A3EFC = 1;
}

INCLUDE_ASM(func_00066780);
