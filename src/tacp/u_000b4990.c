/*
 * src/tacp/u_000b4990.c: translation unit u_000b4990 of TACP.EXE, 0x000B4990..0x000B5C40 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b4990`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B4A60);
struct unk_0008 {
    /* 0x00 */ s16 x;
    /* 0x02 */ s16 y;
    /* 0x04 */ s16 z;
    /* 0x06 */ s16 state;
};
struct unk_049C {
    /* 0x000 */ s16 kind;
    /* 0x002 */ u8 pad_002[0xA8];
    /* 0x0AA */ s16 x;
    /* 0x0AC */ s16 y;
    /* 0x0AE */ s16 z;
    /* 0x0B0 */ u8 pad_0B0[0x10];
    /* 0x0C0 */ s16 size_x;
    /* 0x0C2 */ s16 size_y;
    /* 0x0C4 */ s16 size_z;
    /* 0x0C6 */ u8 pad_0C6[0x12];
    /* 0x0D8 */ s16 next_x;
    /* 0x0DA */ s16 next_y;
    /* 0x0DC */ s16 next_z;
    /* 0x0DE */ s16 pad_0DE;
    /* 0x0E0 */ s16 min_x;
    /* 0x0E2 */ s16 min_y;
    /* 0x0E4 */ s16 min_z;
    /* 0x0E6 */ s16 max_x;
    /* 0x0E8 */ s16 max_y;
    /* 0x0EA */ s16 max_z;
    /* 0x0EC */ s16 pad_0EC;
    /* 0x0EE */ u16 direction;
    /* 0x0F0 */ u8 pad_0F0[0x22];
    /* 0x112 */ struct unk_0008 path[24];
    /* 0x1D2 */ u8 path_index;
    /* 0x1D3 */ u8 pad_1D3[0x49];
    /* 0x21C */ s16 mode;
    /* 0x21E */ u8 pad_21E[0x9E];
    /* 0x2BC */ u8 active;
    /* 0x2BD */ u8 pad_2BD[0x1DF];
};
int func_000B4F90(s16 a, s16 b, s16 c);

void func_000B4D10(struct unk_049C *p)
{
    s16 z;
    s16 y;
    s16 x;

    x = p->next_x;
    y = p->next_y;
    z = p->next_z;
    if (p->active == 1 && func_000B4F90(x, y, z)) {
        if (p->path[p->path_index].state != -1) {
            x = p->path[p->path_index].x;
            y = p->path[p->path_index].y;
            z = p->path[p->path_index].z;
        }
    }
    if (x < p->x) {
        p->min_x = x;
        p->max_x = p->x + p->size_x;
    } else {
        p->min_x = p->x;
        p->max_x = x + p->size_x;
    }
    if (y < p->y) {
        p->min_y = y;
        p->max_y = p->y + p->size_y;
    } else {
        p->min_y = p->y;
        p->max_y = y + p->size_y;
    }
    if (z < p->z) {
        p->min_z = z;
        p->max_z = p->z + p->size_z;
    } else {
        p->min_z = p->z;
        p->max_z = z + p->size_z;
    }
    if (p->mode == 2 || p->kind == 5
        || (p->kind == 3 && (p->size_x != 1 || p->size_x != p->size_y))) {
        switch (p->direction) {
        case 0:
            break;
        case 1:
            p->min_x--;
            p->max_x--;
            break;
        case 2:
            p->min_x--;
            p->max_x--;
            break;
        case 3:
            p->min_x--;
            p->max_x--;
            p->min_y--;
            p->max_y--;
            break;
        case 4:
            p->min_y--;
            p->max_y--;
            break;
        case 5:
            p->min_y--;
            p->max_y--;
            break;
        case 6:
            break;
        case 7:
            break;
        }
    }
}
struct unk_0004 {
    /* 0x00 */ s16 active;
    /* 0x02 */ s16 id;
};
struct unk_0088 {
    /* 0x00 */ u8 active;
    /* 0x01 */ u8 pad_01[0x87];
};
extern struct unk_0004 D_0027AB74[];
extern struct unk_0088 D_00136148[];
extern int D_0027AD04;
extern int D_0027AD08;
extern int D_002AFFFC;
extern s16 func_000B3380(s16 a, s16 b);
extern void func_000B5160(s16 a, s16 b);

void func_000B5010(void)
{
    s16 found;
    s16 i;
    struct unk_0004 *entry;
    struct unk_0088 *item;

    D_002AFFFC = 1;
    found = 0;
    if (D_0027AB74[D_0027AD04].active != 0 && D_0027AD08 < 3500) {
        found = 1;
    }
    if (found == 0) {
        D_0027AD08 = 0;
        D_0027AD04++;
        if (D_0027AD04 >= 100) {
            D_0027AD04 = 0;
        }
        for (i = 0; i < 100; i++) {
            if (D_0027AD04 >= 100) {
                D_0027AD04 = 0;
            }
            if (D_0027AB74[D_0027AD04].active != 0) {
                found = 1;
                break;
            }
            D_0027AD04++;
        }
        if (D_0027AD04 >= 100) {
            D_0027AD04 = 0;
        }
    }
    if (found != 0) {
        entry = &D_0027AB74[D_0027AD04];
        item = &D_00136148[D_0027AD08];
        for (; D_0027AD08 < 3500; D_0027AD08++) {
            if (item->active != 0 && entry->id != D_0027AD08
                && func_000B3380(entry->id, D_0027AD08) != 0) {
                func_000B5160(entry->id, D_0027AD08);
                D_0027AD08++;
                break;
            }
            item++;
        }
        if (D_0027AD08 >= 3500) {
            entry->active = 0;
            entry->id = 0;
            D_0027AD08 = 0;
        }
    }
    D_002AFFFC = 0;
}
INCLUDE_ASM(func_000B5160);

extern u8 *func_0001EB80(s16 a, s16 b, s16 c);
extern u8 D_000F4717[];
extern u8 D_001048D0[];
extern s8 D_000F471F[];

int func_000B4990(int x1, int y1, int z1, int x2, int y2, int z2)
{
    u8 *p;
    u8 *q;
    int ok;

    ok = 1;
    if (x1 != x2 || y1 != y2)
        ok = 0;
    p = func_0001EB80(x1, y1, z1);
    if (D_000F4717[p[0] * 0x56] != 0 || p[3] != 0)
        ok = 0;
    else if (z1 - 1 >= 0) {
        p = func_0001EB80(x1, y1, z1 - 1);
        p = D_001048D0 + p[3] * 0x56;
        if ((s8)p[0x51] >= 0x27 && (s8)p[0x4f] != -1)
            ok = 0;
    }
    q = func_0001EB80(x2, y2, z2);
    if ((q[0] == 0 && q[3] == 0) || q[3] != 0 ||
        D_000F471F[q[0] * 0x56] == -1)
        ok = 0;
    return ok;
}

/* Shape 4: as shape 3, with c - 1 passed directly to the second call. */
int func_000B4F90(s16 a, s16 b, s16 c)
{
    u8 *p;
    u8 *q;
    int r;

    p = func_0001EB80(a, b, c);
    r = 0;
    if (p[3] == 0 && D_000F4717[p[0] * 0x56] == 0) {
        r = 1;
        if (c > 0) {
            q = func_0001EB80(a, b, c - 1);
            q = D_001048D0 + q[3] * 0x56;
            if ((signed char)q[0x51] >= 0x27 && (signed char)q[0x4f] != -1) {
                r = 0;
            }
        }
    }
    return r;
}
