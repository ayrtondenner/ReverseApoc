/*
 * src/ufo2p/u_000b3400.c: translation unit u_000b3400 of UFO2P.EXE, 0x000B3400..0x000B3AE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b3400`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

/* A 0x276-byte record of the table at D_00160FD8 (80 records, ending at D_0016D4B8). */
struct unk_0276 {
    /* 0x000 */ s16 pad_000;
    /* 0x002 */ s16 f_002;        /* -1 marks a free record */
    /* 0x004 */ u8 pad_004[0x106];
    /* 0x10A */ s16 f_10a;        /* the key compared with the first argument */
    /* 0x10C */ u8 pad_10c[0x20];
    /* 0x12C */ s16 f_12c;        /* must be 0 */
    /* 0x12E */ u8 pad_12e[0x148];
}; /* size: 0x276 */

extern struct unk_0276 D_00160FD8[];
extern char D_0016D4B8[];

/* Find the first record after index idx whose key is key and whose f_12c is 0; its index, or -1. */
int func_000B3400(int key, int idx)
{
    struct unk_0276 *p;
    int result;

    p = &D_00160FD8[idx + 1];
    result = -1;
    if (p < (struct unk_0276 *)D_0016D4B8) {
        do {
            if ((int)p->f_002 != -1 && (int)p->f_10a == key && p->f_12c == 0) {
                result = p - D_00160FD8;
                break;
            }
            p++;
        } while (p < (struct unk_0276 *)D_0016D4B8);
    }
    return result;
}

int func_000B3480(int r_eax, int r_edx)
{
    return ((*(unsigned char *)((char *)r_edx + 1)) & 255) - ((*(unsigned char *)((char *)r_eax + 1)) & 255);
}

INCLUDE_ASM(func_000B34A0);
