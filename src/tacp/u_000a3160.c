/*
 * src/tacp/u_000a3160.c: translation unit u_000a3160 of TACP.EXE, 0x000A3160..0x000A3460 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a3160`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

/* One record of tacrec_table; only the fields this unit uses are named. */
struct unk_049C {
    /* 0x000 */ u8 pad_000[0x20];
    /* 0x020 */ s16 field_020;
    /* 0x022 */ u8 pad_022[0x88];
    /* 0x0AA */ s16 field_0AA;
    /* 0x0AC */ s16 field_0AC;
    /* 0x0AE */ s16 field_0AE;
    /* 0x0B0 */ u8 pad_0B0[0x22];
    /* 0x0D2 */ s16 field_0D2;
    /* 0x0D4 */ s16 field_0D4;
    /* 0x0D6 */ s16 field_0D6;
    /* 0x0D8 */ s16 field_0D8;
    /* 0x0DA */ s16 field_0DA;
    /* 0x0DC */ s16 field_0DC;
    /* 0x0DE */ u8 pad_0DE[0x22];
    /* 0x100 */ u16 field_100;
    /* 0x102 */ u16 field_102;
    /* 0x104 */ u8 pad_104[0x10E];
    /* 0x212 */ s16 field_212;
    /* 0x214 */ s16 field_214;
    /* 0x216 */ s16 field_216;
    /* 0x218 */ s16 field_218;
    /* 0x21A */ s16 field_21A;
    /* 0x21C */ u8 pad_21C[2];
    /* 0x21E */ s16 field_21E;
    /* 0x220 */ s16 field_220;
    /* 0x222 */ u8 pad_222[0x27A];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern void func_0004F340(struct unk_049C *rec);
extern short func_0001F1F0(short a, short b, short c, short d, int e, int f);

/* void: no result is set up before any ret. */
void func_000A3160(int index)
{
    struct unk_049C *a;
    struct unk_049C *b;
    int limit_a;
    int limit_b;
    int x;
    int y;
    int z;

    a = &tacrec_table[index];
    if (a->field_21E == 2) {
        limit_a = a->field_100;
    } else if (a->field_21E == 1) {
        limit_a = a->field_100 / 2;
    } else if (a->field_21E == 0) {
        limit_a = a->field_100 / 3;
    }
    if (a->field_220 == 1 && a->field_212 == 2 && a->field_21A != -1) {
        b = &tacrec_table[a->field_21A];
        if (b->field_21E == 2) {
            limit_b = b->field_100;
        } else if (b->field_21E == 1) {
            limit_b = b->field_100 / 2;
        } else if (b->field_21E == 0) {
            limit_b = b->field_100 / 3 + 1;
        }
        if (a->field_020 == b->field_020) {
            x = b->field_0AA - a->field_0AA;
            y = b->field_0AC - a->field_0AC;
            z = b->field_0AE - a->field_0AE;
            if (x * x + y * y + z * z > 25) {
                if (a->field_102 < limit_a) {
                    if (a->field_102 == 0) {
                        func_0004F340(a);
                    }
                    a->field_102++;
                } else if (b->field_102 > 1) {
                    b->field_102--;
                }
            } else if (b->field_102 == 0 && b->field_0AA == b->field_214
                       && b->field_0AA == b->field_214 && b->field_0AA == b->field_214) {
                if ((int)func_0001F1F0(b->field_0AA, b->field_0AC, b->field_0AE,
                                       a->field_0D8, a->field_0DA, a->field_0DC) < 6) {
                    a->field_214 = a->field_0D8;
                    a->field_216 = a->field_0DA;
                    a->field_218 = a->field_0DC;
                    a->field_0D2 = a->field_0D8;
                    a->field_0D4 = a->field_0DA;
                    a->field_0D6 = a->field_0DC;
                }
            } else if (a->field_102 > 1) {
                a->field_102--;
            } else if (b->field_102 < limit_b && (b->field_102 != 0 || b->field_212 == 2)) {
                if (b->field_102 == 0) {
                    func_0004F340(b);
                }
                b->field_102++;
            }
        }
    }
}
