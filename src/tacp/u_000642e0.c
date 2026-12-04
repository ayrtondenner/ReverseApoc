/*
 * src/tacp/u_000642e0.c: translation unit u_000642e0 of TACP.EXE, 0x000642E0..0x000648D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000642e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000642E0);
INCLUDE_ASM(func_000644B0);
INCLUDE_ASM(func_000645C0);
INCLUDE_ASM(func_00064660);
INCLUDE_ASM(func_00064770);

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x49C];
}; /* size: 0x49C */

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ s8 id;
    /* 0x03 */ u8 row;
    /* 0x04 */ u8 pad_04[6];
    /* 0x0A */ s16 count;
    /* 0x0C */ u8 pad_0C[0x24];
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 kind;
    /* 0x01 */ u8 link;
    /* 0x02 */ u8 pad_02[0x10];
}; /* size: 0x12 */

struct unk_000C {
    /* 0x00 */ u8 pad_00[0xA];
    /* 0x0A */ u8 state;
    /* 0x0B */ u8 pad_0B;
}; /* size: 0x0C */

extern struct unk_049C tacrec_table[];
extern struct unk_0030 D_000EA2BE[];
extern struct unk_0012 D_002B2854[];
/* D_002B2854 + 1: the same 0x12-stride table seen from its link byte */
extern struct unk_0012 D_002B2855[];
extern struct unk_000C D_002B2E70[];

/* void: EAX is only the loop counter at ret */
void func_000646F0(struct unk_049C *p) {
    struct unk_0030 *rec;
    struct unk_000C *st;
    int i;
    int row;
    int id;

    rec = D_000EA2BE;
    row = p - tacrec_table;
    for (i = 0; i < 0x2EE; i++, rec++) {
        id = rec->id;
        if (id == -1) continue;
        if (rec->row != row) continue;
        if (D_002B2854[id].kind != 2) continue;
        st = &D_002B2E70[D_002B2855[id].kind];
        if (st->state != 8) continue;
        if (rec->count >= 100) continue;
        rec->count++;
        return;
    }
}
