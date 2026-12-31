/*
 * src/tacp/u_0006dfe0.c: translation unit u_0006dfe0 of TACP.EXE, 0x0006DFE0..0x0006E280 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0006dfe0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0016 {
    /* 0x00 */ s32 f_00;
    /* 0x04 */ u8 f_04;
    /* 0x05 */ u8 f_05;
    /* 0x06 */ u8 f_06;
    /* 0x07 */ u8 f_07;
    /* 0x08 */ s16 f_08;
    /* 0x0A */ s16 f_0A;
    /* 0x0C */ s16 f_0C;
    /* 0x0E */ s16 f_0E;
    /* 0x10 */ s16 f_10;
    /* 0x12 */ s16 f_12;
    /* 0x14 */ s16 f_14;
};
struct unk_000C {
    /* 0x00 */ s32 count;
    /* 0x04 */ s32 size;
    /* 0x08 */ struct unk_0016 *data;
};
extern short D_000E6C36;
extern short D_000E6D62;
extern struct unk_0016 D_0011F118[];
extern struct {
    u8 f_00;
    u8 pad_01[0x15];
} D_0011F11F[];
extern short D_001B7BAA;
extern s32 D_001B8E3C;
extern u8 D_002E2EF8[];
extern struct unk_0016 *func_00021180(void);
extern void func_0006E2F0(struct unk_000C *a);
u16 func_0006E250(void);

/* Void: EAX only holds func_0006E2F0's result at the ret. */
void func_0006DFE0(void)
{
    struct unk_000C msg;
    struct unk_0016 *p;
    struct unk_0016 *q;
    u16 i;
    u16 n;
    u16 count;

    p = func_00021180();
    p->f_04 = 0xF;
    p->f_10 = D_001B7BAA;
    p->f_12 = D_000E6C36;
    for (i = 0; i < 8; i++) {
        D_002E2EF8[i] = 0;
    }

    q = D_0011F118;
    n = 0;
    for (i = 0; i < 0x91; i++) {
        if (q->f_04 != 0) {
            n++;
        }
        q++;
    }
    count = n;
    for (i = 0; i < count; i++) {
        D_0011F118[i].f_00 = D_001B8E3C++;
        D_0011F11F[i].f_00 = D_000E6D62;
    }

    if (count > 0) {
        msg.count = 1;
        msg.size = func_0006E250() * sizeof(struct unk_0016);
        msg.data = D_0011F118;
        func_0006E2F0(&msg);
    } else {
        p = func_00021180();
        p->f_04 = 0;
        msg.count = 1;
        msg.size = sizeof(struct unk_0016);
        msg.data = p;
        func_0006E2F0(&msg);
    }
}

INCLUDE_ASM(func_0006E100);

/* Record of the 0x91-entry table at D_0011F118; func_00021180 returns a free one. */
 /* size: 0x16 */

 /* size: 0x0C */

/* Field 0x07 of the same records, under the symbol the original's fixup names. */


/* Number of records in use. No row of its own: its original sits in func_0006E100's row. */
u16 func_0006E250(void)
{
    struct unk_0016 *q;
    u16 i;
    int n;

    q = D_0011F118;
    n = 0;
    for (i = 0; i < 0x91; i++) {
        if (q->f_04 != 0) {
            n++;
        }
        q++;
    }
    return n;
}
