/*
 * src/tacp/u_00072ae0.c: translation unit u_00072ae0 of TACP.EXE, 0x00072AE0..0x000743A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00072ae0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00072AE0);
INCLUDE_ASM(func_00072D70);
INCLUDE_ASM(func_00072EA0);
INCLUDE_ASM(func_00072F40);
INCLUDE_ASM(func_00073780);

struct unk_049C {
    /* 0x000 */ u8 pad_000[0x20];
    /* 0x020 */ s16 owner;
    /* 0x022 */ u8 pad_022[0x8C];
    /* 0x0AE */ s16 level;
    /* 0x0B0 */ u8 pad_0B0[0x0A];
    /* 0x0BA */ s16 x;
    /* 0x0BC */ s16 y;
    /* 0x0BE */ s16 z;
    /* 0x0C0 */ u8 pad_0C0[0x0E];
    /* 0x0CE */ s16 height;
    /* 0x0D0 */ u8 pad_0D0[0x3CC];
}; /* size: 0x49C */

struct unk_0088 {
    /* 0x00 */ u8 active;
    /* 0x01 */ u8 pad_01;
    /* 0x02 */ s16 min_x;
    /* 0x04 */ s16 min_y;
    /* 0x06 */ s16 min_z;
    /* 0x08 */ s16 max_x;
    /* 0x0A */ s16 max_y;
    /* 0x0C */ s16 max_z;
    /* 0x0E */ s16 x;
    /* 0x10 */ s16 y;
    /* 0x12 */ s16 z;
    /* 0x14 */ u8 pad_14[0x74];
}; /* size: 0x88 */

extern struct unk_049C tacrec_table[];
extern struct unk_0088 D_00136148[];
extern u8 D_001AA4A8[];
extern signed char D_001B1FB4[];
extern short D_000E6D60;
extern short D_00292F24;
extern int D_000E4C18;

void func_000240C0(s16 *x, s16 *y, s16 *z, struct unk_049C *rec);
short func_0001F1F0(short a, short b, short c, short d, int e, int f);
short func_00063100(short a, short b, short c, short d, int e, int f, struct unk_049C *rec);
void func_00075460(short a, short b, short c, short d, int e, int f);

/* void or int: EAX is not set at ret, so void */
void func_00074050(s16 arg)
{
    u8 *vis;
    struct unk_049C *rec;
    s16 i;
    s16 x, y, z;
    struct unk_0088 *entry;
    s16 c, b, a;

    rec = (struct unk_049C *)((char *)tacrec_table + arg * 0x49c);
    vis = D_001AA4A8 + D_001B1FB4[D_000E6D60];
    entry = D_00136148;
    if (arg == 0) {
        D_00292F24++;
        if (D_00292F24 == D_000E4C18) {
            D_00292F24 = 0;
        }
    }
    if (rec->owner != D_000E6D60) {
        return;
    }
    x = rec->x;
    y = rec->y;
    z = rec->height * 4 / 5 + rec->z;
    func_000240C0(&x, &y, &z, rec);
    if (z >= D_000E4C18 * 40) {
        z = D_000E4C18 * 40 - 1;
    }
    for (i = 0; i < 3500; i++, entry++, vis += 8) {
        if (entry->active == 0) {
            return;
        }
        if (*vis == 0) {
            if ((rec->level >= entry->min_z - 1 && rec->level <= entry->max_z + 1) ||
                (D_00292F24 >= entry->min_z && D_00292F24 <= entry->max_z)) {
                a = entry->x * 24 + 12;
                b = entry->y * 24 + 12;
                c = entry->z * 40 + 15;
                if (func_0001F1F0(x, y, z, a, b, c) < 1200) {
                    if (func_00063100(x, y, z, a, b, c, rec) != 0) {
                        func_00075460(x, y, z, a, b, c);
                    }
                }
            }
        }
    }
}

extern unsigned char D_000E6D69[];
extern unsigned char D_000E9E3E;
extern int *D_001C6F18;
extern int *D_001C6F1C;

int func_000743A0(int x, int y, int z);

/* The result is void: eax holds no value of its own at ret. */
void func_00074260(short idx)
{
    struct unk_0088 *p;
    short x;
    short y;
    short z;
    short bit;
    short mask;
    int n;
    int tx;
    int tz;
    int ty;

    p = &D_00136148[idx];
    for (z = p->min_z; z <= p->max_z; z++) {
        for (y = p->min_y; y <= p->max_y; y++) {
            for (x = p->min_x; x <= p->max_x; x++) {
                tx = x;
                tz = z;
                ty = y;
                n = D_001C6F1C[ty] + tx + D_001C6F18[tz];
                bit = n % 8;
                mask = 1;
                mask <<= bit;
                D_000E6D69[n / 8] |= mask;
                if (D_000E9E3E == 0) {
                    D_000E9E3E = func_000743A0(tx, ty, tz);
                }
            }
        }
    }
}
