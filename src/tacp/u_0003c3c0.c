/*
 * src/tacp/u_0003c3c0.c: translation unit u_0003c3c0 of TACP.EXE, 0x0003C3C0..0x0003D8A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003c3c0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0003C3C0);
INCLUDE_ASM(func_0003C600);
INCLUDE_ASM(func_0003CF60);

struct unk_049C {
    /* 0x000 */ s16 unk_00;
    /* 0x002 */ u8 pad_02[0x22];
    /* 0x024 */ s16 unk_24;
    /* 0x026 */ s16 unk_26;
    /* 0x028 */ u8 pad_28[0x3C];
    /* 0x064 */ s16 unk_64;
    /* 0x066 */ u8 pad_66[0x436];
};
extern struct unk_049C tacrec_table[];
extern s16 D_000E6D42;
extern s16 D_000E6D62;
extern s16 D_001B24AC[];

s16 func_0003D010(s16 key)
{
    struct unk_049C *p;
    s16 i;
    s16 j;
    s16 found;

    found = 0;
    p = tacrec_table;
    if (D_000E6D42 != 0) {
        for (i = 0; i < 60; i++, p++) {
            if (p->unk_00 != -1 && p->unk_64 != 0 && p->unk_24 == D_000E6D62 && p->unk_26 == key) {
                for (j = 0; j < D_000E6D42; j++) {
                    if (D_001B24AC[j] == i) {
                        found = 1;
                        goto done;
                    }
                }
            }
        }
    }
done:
    return found;
}

INCLUDE_ASM(func_0003D0B0);
INCLUDE_ASM(func_0003D160);
INCLUDE_ASM(func_0003D2E0);

 /* size: 0x49C */


int func_0003D2E0(void);
int func_00026197(int, int, int, int);

int func_0003D530(int r_eax, int r_edx, int r_ebx, int r_ecx)
{
    r_eax = func_0003D2E0();
    return func_00026197(r_eax, r_edx, r_ebx, r_ecx);
}

INCLUDE_ASM(func_0003D540);
