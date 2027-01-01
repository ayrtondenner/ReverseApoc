/*
 * src/ufo2p/u_00077f30.c: translation unit u_00077f30 of UFO2P.EXE, 0x00077F30..0x000784A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00077f30`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern short D_000F3DC4;
extern unsigned char D_0016EF86;
extern short D_001A4816;
void func_000780C0(void);
void func_0002E480(void);

/* void: EAX only holds func_0002E480's result at ret */
void func_00077F30(void)
{
    D_000F3DC4 = 0;
    D_0016EF86 = 1;
    D_001A4816 = 1;
    func_000780C0();
    func_0002E480();
}

extern short D_000F3DCC;
extern unsigned char D_0016EF96;
extern unsigned int D_001A473C;
struct unk_0276 {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ u8 pad_002[0x274];
};
extern struct unk_0276 D_00161104[];
unsigned int func_00011430(void);

/* void: EAX only holds a leftover value at ret */
void func_00077F60(void)
{
    signed char step;
    short count;
    int clamped;

    step = 1;
    while (func_00011430() < D_001A473C + 1) {
    }
    D_001A473C = func_00011430();
    if (D_000F3DCC >= 0 && D_000F3DCC <= 80) {
        for (count = 0; count < 1;) {
            if (D_000F3DCC < 0 || D_000F3DCC > 80)
                break;
            D_000F3DCC += step;
            if (D_00161104[D_000F3DCC].unk_000 == 0)
                count++;
        }
        clamped = (D_000F3DCC > 0 ? D_000F3DCC : 0) < 80 ? (D_000F3DCC > 0 ? D_000F3DCC : 0) : 80;
        D_000F3DCC = clamped;
    }
    D_0016EF96 = 1;
}

void func_00078010(void)
{
    signed char direction;
    short count;
    int clamped;

    direction = -1;
    while (func_00011430() < D_001A473C + 1)
        ;
    D_001A473C = func_00011430();
    if (D_000F3DCC >= 0 && D_000F3DCC <= 80) {
        count = 0;
        while (count < 1 && D_000F3DCC >= 0 && D_000F3DCC <= 80) {
            D_000F3DCC += direction;
            if (D_00161104[D_000F3DCC].unk_000 == 0)
                count++;
        }
        clamped = (D_000F3DCC > 0 ? D_000F3DCC : 0) < 80 ? (D_000F3DCC > 0 ? D_000F3DCC : 0) : 80;
        D_000F3DCC = clamped;
    }
    D_0016EF96 = 1;
}
INCLUDE_ASM(func_000780C0);
INCLUDE_ASM(func_00078400);


/* void: EAX is not set before ret, the callers decide */


 /* size: 0x276 */
