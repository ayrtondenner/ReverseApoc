/*
 * src/tacp/u_000a1340.c: translation unit u_000a1340 of TACP.EXE, 0x000A1340..0x000A1610 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a1340`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000A1340);

/* One record of tacrec_table (stride 0x49C). */
struct unk_049C {
    /* 0x000 */ u8 pad_000[0x64];
    /* 0x064 */ s16 limit;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 count;
    /* 0x082 */ u8 pad_082[0x22E];
    /* 0x2B0 */ s16 slot0;
    /* 0x2B2 */ s16 pad_2B2;
    /* 0x2B4 */ s16 slot1;
    /* 0x2B6 */ u8 pad_2B6[0x1E6];
}; /* size: 0x49C */

extern short D_000E6D42;
extern short D_000E6D44;
extern short D_001B24AC[];
extern int D_002A17AC;
extern int *D_000E6D18;
extern int *D_000E6D1C;
extern struct unk_049C tacrec_table[];
void func_00019C60(short x, int y, int w, int h);
void func_000281D7(int *sprite, unsigned short x, unsigned short y);
void func_000A1340(struct unk_049C *rec);
int func_000A1580(struct unk_049C *rec);

/* The bytes do not show a result, so void. */
void func_000A1480(int arg0)
{
    if (D_000E6D42 != 0) {
        if (func_000A1580(&tacrec_table[D_001B24AC[D_000E6D44]]) != 0) {
            if (arg0 == 0) {
                func_00019C60((short)(D_002A17AC * 0x21F), arg0, 0x61, 0x61);
            } else {
                func_000A1340(&tacrec_table[D_001B24AC[D_000E6D44]]);
                func_000281D7(D_000E6D1C[0x61] + D_000E6D18, D_002A17AC * 0x21F, 0);
            }
        }
    }
}

struct unk_0012 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x11];
}; /* size: 0x12 */

struct unk_000C {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x0B];
}; /* size: 0x0C */

extern struct unk_0012 D_002B2854[];
extern struct unk_0012 D_002B2855[];
extern struct unk_000C D_002B2E7A[];

int func_000A1530(short arg0)
{
    int index;
    unsigned int other;
    int result;

    index = arg0;
    result = 0;
    if (index != -1) {
        if (D_002B2854[index].value == 2) {
            other = D_002B2855[index].value;
            if (D_002B2E7A[other].value == 4) {
                result = 1;
            }
        }
    }
    return result;
}

struct unk_0030 {
    /* 0x00 */ s8 kind;
    /* 0x01 */ u8 pad_01[0x2F];
};
extern struct unk_0030 D_000EA2C0[];

int func_000A1580(struct unk_049C *p)
{
    int result;

    result = 0;
    if (p->count < p->limit) {
        if (p->slot0 != -1 && func_000A1530(D_000EA2C0[p->slot0].kind)) {
            result = 1;
            D_002A17AC = 0;
        } else if (p->slot1 != -1 && func_000A1530(D_000EA2C0[p->slot1].kind)) {
            result = 1;
            D_002A17AC = 1;
        }
    }
    return result;
}
