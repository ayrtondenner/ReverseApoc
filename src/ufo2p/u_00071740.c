/*
 * src/ufo2p/u_00071740.c: translation unit u_00071740 of UFO2P.EXE, 0x00071740..0x00072DF0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00071740`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00071740);
extern char D_00160FDA[];
extern char D_00161104[];
extern char D_0016114C[];
extern u8 D_000D5060;
extern void (*D_001392B4)(void);
extern void func_000738F0(void);

void func_00071940(void)
{
    u8 mode;
    u8 cur;
    s32 i;

    mode = D_000D5060;
    for (i = 0; i < 0xC4E0; i += 0x276) {
        if (*(s16 *)(D_00160FDA + i) != -1 && *(s16 *)(D_00161104 + i) == 0) {
            cur = *(u8 *)(D_0016114C + i);
            if (cur == mode) {
                D_001392B4 = func_000738F0;
                break;
            }
        }
    }
    D_000D5060 = mode;
}
INCLUDE_ASM(func_00071990);
INCLUDE_ASM(func_00071AF0);
INCLUDE_ASM(func_00071CB0);
INCLUDE_ASM(func_00071CE0);
INCLUDE_ASM(func_00071E80);
INCLUDE_ASM(func_000720F0);
INCLUDE_ASM(func_00072360);
INCLUDE_ASM(func_000724B0);
INCLUDE_ASM(func_00072850);
INCLUDE_ASM(func_00072AA0);
INCLUDE_ASM(func_00072DB0);

/* 20 records of 0x10 bytes: a dword at 0x0016EF42 and a byte at 0x0016EF46 each. */
extern u8 D_0016EF46[];
extern s32 D_0016EF42[];

/* 180 records of 0xCE bytes; the flag fields are read at +0x21, +0x23 and +0x7D. */
extern u8 slot_table_records[];
void func_00080A10(void);

void func_00071900(void)
{
    s16 i;
    u8 *rec;

    i = 0;
    rec = slot_table_records;
    do {
        if (rec[0x21] == 0 && rec[0x23] < 4 && (s8)rec[0x7D] != -1) {
            D_001392B4 = func_00080A10;
            return;
        }
        i++;
        rec += 0xCE;
    } while (i < 0xB4);
}

void func_00072D80(void)
{
    s16 i;

    i = 0;
    do {
        D_0016EF46[i * 16] = 0;
        D_0016EF42[i * 4] = 0;
        i++;
    } while (i < 20);
}
