/*
 * src/tacp/u_0008e340.c: translation unit u_0008e340 of TACP.EXE, 0x0008E340..0x0008E720 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0008e340`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0008E420);

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x26];
    /* 0x026 */ s16 unk_026;
    /* 0x028 */ u8 pad_028[0x444];
    /* 0x46C */ u8 unk_46c;
    /* 0x46D */ u8 pad_46d[0x8];
    /* 0x475 */ u8 unk_475;
    /* 0x476 */ u8 unk_476;
    /* 0x477 */ u8 pad_477[0x25];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern struct unk_049C D_0011B360[];
extern int D_00293220[][60];

int func_0008E340(struct unk_049C *arg0, int arg1)
{
    struct unk_049C *rec;
    int *slot;
    int (*row)[60];

    row = D_00293220;
    rec = tacrec_table;
    slot = row[arg1];
    if (rec < D_0011B360) {
        do {
            if (rec->unk_026 == arg0->unk_026 && *slot != 0) {
                return 0;
            }
            rec++;
            slot++;
        } while (rec < D_0011B360);
    }
    return 1;
}

extern int D_000E6C24;
void func_0008E420(struct unk_049C *rec);

void func_0008E3A0(void)
{
    struct unk_049C *p;

    p = tacrec_table;
    if (p < D_0011B360) {
        do {
            if (p->unk_476 > 0) {
                if ((s32)p->unk_476 > D_000E6C24) {
                    p->unk_476 -= (u8)D_000E6C24;
                } else {
                    p->unk_476 = 0;
                    if (p->unk_475 == 1) {
                        p->unk_475 = 0;
                        if (p->unk_46c == 0) {
                            func_0008E420(p);
                        }
                    }
                }
            }
            p++;
        } while (p < D_0011B360);
    }
}
