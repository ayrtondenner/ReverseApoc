/*
 * src/tacp/u_00069750.c: translation unit u_00069750 of TACP.EXE, 0x00069750..0x0006AFB0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00069750`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00069C30);
INCLUDE_ASM(func_0006A730);
INCLUDE_ASM(func_0006AD60);

struct unk_049C {
    /* 0x000 */ u8 b[0x49C];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern u8 D_00109F34[];
extern u8 D_00109F50[];

short func_00066C40(short idx);

int func_00069750(short idx)
{
    u8 *rec = tacrec_table[idx].b;
    int flag = 0;
    short i = 0;
    u8 *p;
    int k;

    do {
        p = rec + i;
        if (p[0x280] != 0) {
            k = p[0x27a] * 0x49c;
            if (*(s16 *)(D_00109F34 + k) > *(s16 *)(D_00109F50 + k)) {
                flag = 1;
                break;
            }
        }
        i++;
    } while (i < 6);
    if (*(s16 *)(rec + 0x258) != -1) {
        flag = 1;
    }
    if (func_00066C40(idx) != -1) {
        flag = 1;
    }
    if (rec[0x286] != 0) {
        flag = 1;
    }
    if (rec[0x2a6] != 0) {
        flag = 1;
    }
    if (rec[0x2a8] != 0) {
        flag = 1;
    }
    return flag;
}

extern short D_000E4C20;
extern int D_001ED2F4;
extern int D_001ED2CC;
extern unsigned char D_0027A0EA;

void func_0006AFB0(void);
void func_0006B7E0(int mode);
void func_0006C750(void);
void func_00024640(void);

void func_0006AF70(void)
{
    if (D_000E4C20 == 0) {
        func_0006AFB0();
        func_0006B7E0(0);
        func_0006C750();
        if (D_001ED2F4 == 1 && D_001ED2CC == 1 && D_0027A0EA == 0) {
            func_00024640();
        }
    }
}
