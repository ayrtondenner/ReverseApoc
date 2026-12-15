/*
 * src/tacp/u_0005b360.c: translation unit u_0005b360 of TACP.EXE, 0x0005B360..0x0005E340 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0005b360`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0005B3A0);
INCLUDE_ASM(func_0005B6D0);
INCLUDE_ASM(func_0005B6E0);
INCLUDE_ASM(func_0005C640);
INCLUDE_ASM(func_0005CDD0);

extern char *D_00292D18[];

/* Skips `count` NUL-terminated strings from string table entry `idx`; returns the pointer past them. */
char *func_0005B360(u16 idx, u16 count)
{
    char *p;
    char *q;
    char c;
    u16 i;

    p = D_00292D18[idx];
    q = p;
    i = 0;
    if (count > 0) {
        do {
            for (;;) {
                c = *p;
                q = p + 1;
                if (c == 0)
                    break;
                p = q;
            }
            i++;
            p = q;
        } while (i < count);
    }
    return q;
}

struct unk_015E {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 data[0x132];
    /* 0x134 */ s16 timer;
    /* 0x136 */ u8 pad_136[2];
    /* 0x138 */ s16 flag;
    /* 0x13A */ s16 idx;                 /* index into tacrec_table, -1 when none */
    /* 0x13C */ u8 pad_13C[0x1E];
    /* 0x15A */ struct unk_049C *rec;    /* a tacrec_table record, or 0 */
}; /* size: 0x15E */

extern struct unk_015E D_0012241C[];

void func_0005CDD0(struct unk_015E *p);
void func_0005CA80(void);

void func_0005CA10(void)
{
    struct unk_015E *p;
    s16 i;

    for (i = 0, p = D_0012241C; i < 50; i++, p++) {
        if (p->flag)
            p->id = -1;
        if (p->id != -1) {
            if (p->timer < 1)
                p->timer++;
            else
                func_0005CDD0(p);
        }
    }
    func_0005CA80();
}

struct unk_015E *func_0005C9E0(void)
{
    struct unk_015E *p;
    s16 i;

    p = D_0012241C;
    i = 0;
    do {
        if (p->id == -1) {
            break;
        }
        i++;
        p++;
    } while (i < 50);
    if (i == 50) {
        p = 0;
    }
    return p;
}

/* A tacrec_table record (stride 0x49C, from imul ebx, ebx, 0x49c). */
struct unk_049C {
    /* 0x000 */ s16 id;                  /* -1 when unused */
    /* 0x002 */ u8 pad_002[0x1E];
    /* 0x020 */ s16 owner;               /* compared with D_000E6D60 */
    /* 0x022 */ u8 pad_022[0x23C];
    /* 0x25E */ u8 flags[0x23E];         /* indexed by D_000E6D60 */
}; /* size: 0x49C */

extern s16 D_000E6D60;
extern struct unk_049C tacrec_table[];
extern u8 D_00109EF0[];                  /* tacrec_table + 0x20: the owner field */
extern u8 D_0010A12E[];                  /* tacrec_table + 0x25E: the flags field */

int func_0005CD00(struct unk_015E *a);

struct unk_0012 {
    /* 0x00 */ s16 free;
    /* 0x02 */ s16 x;
    /* 0x04 */ s16 y;
    /* 0x06 */ s16 z;
    /* 0x08 */ s16 left;
    /* 0x0A */ s16 right;
    /* 0x0C */ s16 top;
    /* 0x0E */ s16 bottom;
    /* 0x10 */ u8 visible;
    /* 0x11 */ u8 pad_11;
}; /* size: 0x12 */
extern struct unk_0012 D_00126878[];
extern s16 D_000E6BF8;
extern s32 D_000E6BFC;
extern s16 D_000E4D6E;

/* No result is consumed by the caller. */
void func_0005CA80(void)
{
    s16 j, i, k, n, x, y, z, sx, sy;
    s16 gy, gx, gz;
    struct unk_015E *p;
    struct unk_0012 *q;
    s16 *history;

    i = 0;
    do {
        D_00126878[i].free = 1;
        i++;
    } while (i < 300);
    i = 0;
    p = D_0012241C;
    do {
        if (p->id != -1) {
            n = *(s16 *)((u8 *)p + 0x132);
            j = 0;
            if (p->timer > 0) {
                do {
                    history = (s16 *)((u8 *)p + n * 2);
                    x = history[3];
                    y = history[0x35];
                    z = history[0x67];
                    sx = x - y - D_000E6BF8;
                    sy = D_000E4D6E * 40 + ((x + y) / 2 - z - D_000E6BFC);
                    if (sx >= -1 && sx < 641 && sy >= -1 && sy < 353) {
                        gx = (int)x / 24;
                        gy = (int)y / 24;
                        gz = (int)z / 40;
                        for (k = 0, q = D_00126878; k < 300; k++, q++) {
                            if (q->free)
                                break;
                            if (gx == q->x && gy == q->y && gz == q->z) {
                                if (sx - 1 < q->left) q->left = sx - 1;
                                if (sx + 2 > q->right) q->right = sx + 2;
                                if (sy - 1 < q->top) q->top = sy - 1;
                                if (sy + 2 > q->bottom) q->bottom = sy + 2;
                                break;
                            }
                        }
                        if (k != 300 && q->free) {
                            q->left = sx - 1;
                            q->free = 0;
                            q->right = sx + 2;
                            q->x = gx;
                            q->top = sy - 1;
                            q->y = gy;
                            q->bottom = sy + 2;
                            q->z = gz;
                            q->visible = func_0005CD00(p);
                        }
                    }
                    n--;
                    if (n < 0) n = 49;
                    j++;
                } while (j < p->timer);
            }
        }
        i++;
        p++;
    } while (i < 50);
}

int func_0005CD00(struct unk_015E *a)
{
    int result;

    D_000E6D60 = D_000E6D60;
    result = 0;
    if (!a->rec)
        result = 1;
    if (a->rec && a->rec->id != -1) {
        if (a->rec->owner == D_000E6D60)
            result = 1;
        if (a->rec->flags[D_000E6D60])
            result = 1;
    }
    if (a->idx != -1 && tacrec_table[a->idx].id != -1) {
        if (*(s16 *)(D_00109EF0 + a->idx * 0x49c) == D_000E6D60)
            result = 1;
        if (D_0010A12E[a->idx * 0x49c + D_000E6D60])
            result = 1;
    }
    return result;
}
