/*
 * src/tacp/u_00011af0.c: translation unit u_00011af0 of TACP.EXE, 0x00011AF0..0x000127F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00011af0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00011AF0);
INCLUDE_ASM(func_00011B40);
INCLUDE_ASM(func_00011CD0);

struct unk_049C {
    /* 0x000 */ s16 word_000;
    /* 0x002 */ u8 pad_002[0x62];
    /* 0x064 */ s16 word_064;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 word_080;
    /* 0x082 */ u8 pad_082[0x80];
    /* 0x102 */ s16 word_102;
    /* 0x104 */ u8 pad_104[0x128];
    /* 0x22C */ s16 word_22C;
    /* 0x22E */ u8 pad_22E[0x22];
    /* 0x250 */ s16 word_250;
    /* 0x252 */ s16 word_252;
    /* 0x254 */ u8 pad_254[0x32];
    /* 0x286 */ u8 byte_286;
    /* 0x287 */ u8 pad_287[0x215];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern short D_000E6D42;
extern short D_000E6D44;
extern short D_000E6D4E;
extern short D_001B24AC[];
extern int D_0027F6D4;
extern int D_002B727C;
unsigned short func_0001F080(short arg0);
void func_000404E0(short arg0);
void func_0003D0B0(void);

/* void or int: EAX is not set for a result at ret, so void. */
void func_00011BB0(void)
{
    struct unk_049C *p;
    int i;
    int score;
    int best;
    int found; /* BUG(original): never initialised */

    p = tacrec_table;
    best = 0;
    for (i = 0; i < 60; i++, p++) {
        score = p->word_000;
        if (score != -1 && p->word_064 > p->word_080) {
            score = p->word_22C;
            if (p->word_250 != 0 || p->word_252 != 0) {
                score += 6;
            }
            if (p->byte_286 != 0) {
                score += p->byte_286 + 7;
            }
            if (D_000E6D42 != 0 && i == D_0027F6D4) {
                score += 3;
            }
            score += func_0001F080(7);
            if (p->word_102 != 0) {
                score += 2;
            }
            if (score > best) {
                D_002B727C = i;
                best = score;
                found = 1;
            }
        }
    }
    if (found) {
        if (D_002B727C != D_0027F6D4) {
            D_0027F6D4 = D_002B727C;
            D_000E6D44 = 0;
            D_000E6D42 = 1;
            D_001B24AC[0] = D_0027F6D4;
            D_000E6D4E = 2;
            func_000404E0(D_001B24AC[0]);
            func_0003D0B0();
        }
    } else {
        D_000E6D42 = 0;
    }
}

extern unsigned char D_002B6F6B[];
extern unsigned char D_002B6F6C[];
void func_000267BB(unsigned char *arg0);

/* void or int: EAX only holds func_000267BB's result at ret, so void. */
void func_00011DA0(unsigned char *src, int scale)
{
    int i;
    int v;

    i = 0;
    do {
        v = *src;
        if (v > 63) {
            do {
                v -= 64;
            } while (v > 63);
        }
        v *= scale;
        v /= 100;
        D_002B6F6B[++i] = v;
        src++;
    } while (i < 0x300);
    func_000267BB(D_002B6F6C);
}

INCLUDE_ASM(func_00011E00);
INCLUDE_ASM(func_00011E40);
INCLUDE_ASM(func_00011EE0);
