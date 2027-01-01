/*
 * src/tacp/u_000642e0.c: translation unit u_000642e0 of TACP.EXE, 0x000642E0..0x000648D0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000642e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000642E0);
INCLUDE_ASM(func_000645C0);
INCLUDE_ASM(func_00064770);

struct unk_049C {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[4];
    /* 0x006 */ char name[0x1A];
    /* 0x020 */ u16 f20;
    /* 0x022 */ u8 pad_022[2];
    /* 0x024 */ u16 f24;
    /* 0x026 */ u8 pad_026[0x84];
    /* 0x0AA */ s8 xa;
    /* 0x0AB */ u8 pad_0AB;
    /* 0x0AC */ s8 xb;
    /* 0x0AD */ u8 pad_0AD;
    /* 0x0AE */ s8 xc;
    /* 0x0AF */ u8 pad_0AF[0x1AF];
    /* 0x25E */ u8 flag[0x28];
    /* 0x286 */ u8 kind;
    /* 0x287 */ u8 pad_287;
    /* 0x288 */ s8 link;
    /* 0x289 */ u8 pad_289[0x213];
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

void func_00059540(s16 idx, int a, int b);

/* void: EAX is only scratch at ret */
void func_00064660(struct unk_049C *p, int amount) {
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
        if (amount < rec->count) {
            rec->count -= amount;
            return;
        }
        amount -= rec->count;
        func_00059540(i, -1, 0);
    }
}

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

extern int D_00292DE8;
extern u16 D_000E6D60;
extern u16 D_000E6D62;
extern char D_000E4C28[];
char *func_0005B360(u16 idx, u16 count);
int func_00037400(char *s, int a, int b, int c, int d, int e);
char *strcpy(char *, const char *);
char *strcat(char *, const char *);
#pragma intrinsic(strcpy, strcat)

void func_000644B0(int n) {
    struct unk_049C *p;
    struct unk_049C *q;

    p = &tacrec_table[n];
    if (D_00292DE8 == 0 && p->f20 == D_000E6D60 && p->f24 == D_000E6D62
        && p->link != -1 && p->kind <= 1) {
        q = &tacrec_table[p->link];
        if (q->id != -1 && q->flag[(s16)p->f20] == 0) {
            strcpy(D_000E4C28, func_0005B360(0x18, 0x1c));
            strcat(D_000E4C28, p->name);
            func_00037400(D_000E4C28, p->xa, p->xb, p->xc, -1, 0x1c);
        }
    }
}
