/*
 * src/tacp/u_000b1860.c: translation unit u_000b1860 of TACP.EXE, 0x000B1860..0x000B1B70 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b1860`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

/* One record of tacrec_table; only the fields func_000B1860 touches are named. */
struct unk_049C {
    /* 0x000 */ s16 field_0;
    /* 0x002 */ u8 pad_002[4];
    /* 0x006 */ char field_6[0x1A];
    /* 0x020 */ s16 field_20;
    /* 0x022 */ s16 pad_022;
    /* 0x024 */ s16 field_24;
    /* 0x026 */ u8 pad_026[0x3E];
    /* 0x064 */ s16 field_64;
    /* 0x066 */ u8 pad_066[0x16];
    /* 0x07C */ u8 field_7C;
    /* 0x07D */ u8 field_7D;
    /* 0x07E */ u8 field_7E;
    /* 0x07F */ u8 pad_07F[0x2B];
    /* 0x0AA */ s16 field_AA;
    /* 0x0AC */ s16 field_AC;
    /* 0x0AE */ s16 field_AE;
    /* 0x0B0 */ u8 pad_0B0[0x16E];
    /* 0x21E */ s16 field_21E;
    /* 0x220 */ s16 pad_220;
    /* 0x222 */ s16 field_222;
    /* 0x224 */ s16 pad_224;
    /* 0x226 */ s16 field_226;
    /* 0x228 */ u8 pad_228[0x36];
    /* 0x25E */ u8 field_25E[0x62];
    /* 0x2C0 */ s16 field_2C0;
    /* 0x2C2 */ u8 pad_2C2[0x1DA];
}; /* size: 0x49C */

struct unk_0006 {
    /* 0x00 */ s16 field_0;
    /* 0x02 */ s16 pad_02[2];
}; /* size: 0x6 */

struct unk_0088 {
    /* 0x00 */ u8 pad_00[0xE];
    /* 0x0E */ s16 field_E;
    /* 0x10 */ s16 field_10;
    /* 0x12 */ s16 field_12;
    /* 0x14 */ struct unk_0006 field_14[12];
    /* 0x5C */ u8 field_5C;
    /* 0x5D */ u8 pad_5D[0x2B];
}; /* size: 0x88 */

extern struct unk_049C tacrec_table[];
extern struct unk_0088 D_00136148[];
extern s16 D_000E6D60;
extern s16 D_000E6D62;
extern char D_000E4C28[];

char *_inline_strcpy(char *dst, const char *src);
char *_inline_strcat(char *dst, const char *src);
short func_0001F1F0(short a, short b, short c, short d, int e, int f);
u8 func_00021B30(short a, short b);
void func_00037400(char *a, s8 b, s8 c, s8 d, int e, int f);
void func_00040440(short a, short b, short c, short d);
char *func_0005B360(u16 idx, u16 count);

void func_000B1860(short index)
{
    struct unk_049C *seen[10];
    struct unk_049C *self;
    struct unk_049C *p;
    struct unk_0088 *node;
    struct unk_0088 *next;
    short i;
    short j;
    short k;
    short n;
    short cur;
    short prev;
    short best;
    short best_sum;
    short sum;

    self = &tacrec_table[index];
    if (self->field_7C == 0) {
        self->field_7D = self->field_222;
        self->field_7E = self->field_226;
    }
    for (i = 0; i < 10; i++) {
        seen[i] = 0;
    }
    p = tacrec_table;
    n = 0;
    for (i = 0; i < 60; i++, p++) {
        if (p->field_0 != -1 && p->field_64 != 0 && p->field_25E[self->field_20] != 0 &&
            (func_00021B30(p->field_20, self->field_20) ||
             func_00021B30(self->field_20, p->field_20))) {
            seen[n] = p;
            n++;
            if (n >= 10) {
                break;
            }
        }
    }
    cur = self->field_2C0;
    prev = -1;
    for (i = 0; i < 10; i++) {
        if (cur == prev) {
            break;
        }
        node = &D_00136148[cur];
        prev = cur;
        best = -1;
        for (j = 0; j < node->field_5C; j++) {
            next = &D_00136148[node->field_14[j].field_0];
            sum = 0;
            for (k = 0; k < 10; k++) {
                if (seen[k] == 0) {
                    break;
                }
                sum += func_0001F1F0(seen[k]->field_AA, seen[k]->field_AC, seen[k]->field_AE,
                                     next->field_E, next->field_10, next->field_12);
            }
            if (sum > best_sum || best == -1) {
                best = node->field_14[j].field_0;
                best_sum = sum;
            }
        }
        if (best == -1) {
            break;
        }
        cur = best;
    }
    self->field_21E = 2;
    self->field_222 = 0;
    self->field_226 = 0;
    if (prev != -1 && prev != self->field_2C0) {
        node = &D_00136148[prev];
        func_00040440(index, node->field_E, node->field_10, node->field_12);
    }
    if (self->field_7C == 2) {
        return;
    }
    if (self->field_20 == D_000E6D60 && self->field_24 == D_000E6D62) {
        _inline_strcpy(D_000E4C28, func_0005B360(0x18, 0xb));
        _inline_strcat(D_000E4C28, self->field_6);
        func_00037400(D_000E4C28, self->field_AA, self->field_AC, self->field_AE, -1, 0xb);
    }
    self->field_7C = 2;
}
