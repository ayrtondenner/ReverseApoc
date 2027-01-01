/*
 * src/ufo2p/u_000ae260.c: translation unit u_000ae260 of UFO2P.EXE, 0x000AE260..0x000B0150 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000ae260`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0030 {
    /* 0x00 */ u8 pad_00[2];
    /* 0x02 */ u8 tag;
    /* 0x03 */ u8 id;
    /* 0x04 */ u8 data[0x2C];
};

/* An entry of D_002390F8 as func_000AE260 fills it (same 0x30 bytes as struct unk_0030). */
struct unk_0030_b {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 unk_01;
    /* 0x02 */ s8 unk_02;
    /* 0x03 */ u8 unk_03;
    /* 0x04 */ u8 unk_04;
    /* 0x05 */ u8 unk_05;
    /* 0x06 */ u8 unk_06;
    /* 0x07 */ u8 unk_07;
    /* 0x08 */ u8 pad_08[2];
    /* 0x0A */ s16 unk_0A;
    /* 0x0C */ u8 unk_0C;
    /* 0x0D */ u8 pad_0D;
    /* 0x0E */ s16 unk_0E;
    /* 0x10 */ s16 unk_10;
    /* 0x12 */ u8 unk_12[0x1C];
    /* 0x2E */ u8 unk_2E;
    /* 0x2F */ u8 pad_2F;
}; /* size: 0x30 */

struct unk_0012 {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 pad_01;
    /* 0x02 */ u8 unk_02;
    /* 0x03 */ u8 unk_03;
    /* 0x04 */ u8 pad_04[9];
    /* 0x0D */ u8 unk_0D;
    /* 0x0E */ u8 pad_0E[4];
}; /* size: 0x12 */

struct unk_0006 {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 pad_01[2];
    /* 0x03 */ s8 unk_03;
    /* 0x04 */ u8 pad_04[2];
}; /* size: 0x6 */

struct unk_0010 {
    /* 0x00 */ struct unk_0006 unk_00[2];
    /* 0x0C */ u8 pad_0C[4];
}; /* size: 0x10 */

struct unk_000C {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ s8 unk_01;
    /* 0x02 */ u8 pad_02[6];
    /* 0x08 */ s16 unk_08;
    /* 0x0A */ u8 pad_0A[2];
}; /* size: 0xC */

/* The same tables seen from an inner field: the original addresses these as their own symbols. */
struct unk_0010_03 {
    /* 0x00 */ s8 unk_03;
    /* 0x01 */ u8 pad_01[0xF];
}; /* size: 0x10 */

struct unk_0012_0D {
    /* 0x00 */ u8 unk_0D;
    /* 0x01 */ u8 pad_01[0x11];
}; /* size: 0x12 */

struct unk_000C_01 {
    /* 0x00 */ s8 unk_01;
    /* 0x01 */ u8 pad_01[0xB];
}; /* size: 0xC */

struct unk_000C_08 {
    /* 0x00 */ s16 unk_08;
    /* 0x02 */ u8 pad_02[0xA];
}; /* size: 0xC */

extern struct unk_0030 D_002390F8[];
extern struct unk_0010 D_00139DC6[];
extern struct unk_0012 D_0013A006[];
extern struct unk_000C D_0013A624[];
extern int D_002440C4;
extern struct unk_0010_03 D_00139DC9[];
extern struct unk_0012_0D D_0013A013[];
extern struct unk_000C_01 D_0013A625[];
extern struct unk_000C_08 D_0013A62C[];

/* void: eax holds no result at ret; the callers decide. */
void func_000AE260(int a, int b)
{
    struct unk_0030_b *p;
    struct unk_0012 *q;
    s16 i;

    p = (struct unk_0030_b *)D_002390F8 + D_002440C4;
    q = &D_0013A006[b];
    p->unk_07 = 0;
    p->unk_02 = b;
    p->unk_01 = q->unk_00;
    p->unk_03 = 0xff;
    p->unk_0A = 0;
    p->unk_0C = 0xff;
    p->unk_04 = a;
    p->unk_05 = a;
    p->unk_06 = a;
    p->unk_00 = a;
    if (q->unk_02 == 1) {
        if (&D_00139DC6[q->unk_03].unk_00[0] != 0
            && (D_00139DC9[q->unk_03].unk_03 != 0
                || &D_00139DC6[q->unk_03].unk_00[1] != 0)) {
            p->unk_0C = D_00139DC6[q->unk_03].unk_00[0].unk_00;
            p->unk_0A = D_00139DC9[q->unk_03].unk_03;
            if (p->unk_0A > 0) {
                p->unk_0A = 0;
            }
        }
    }
    if (q->unk_02 == 2) {
        if (D_0013A62C[q->unk_03].unk_08 >= 0) {
            p->unk_0A = D_0013A625[q->unk_03].unk_01;
            p->unk_0C = D_0013A624[q->unk_03].unk_00;
        }
    }
    p->unk_0E = D_0013A013[p->unk_02].unk_0D;
    p->unk_10 = 0;
    p->unk_2E = a;
    for (i = 0; i < 0x1c; i++) {
        p->unk_12[i] = 0;
    }
    D_002440C4++;
}

INCLUDE_ASM(func_000AE3B0);
INCLUDE_ASM(func_000AE410);

struct unk_00E2 {
    /* 0x00 */ u8 pad_00[0xAA];
    /* 0xAA */ s16 type;
    /* 0xAC */ u8 pad_AC[0x36];
}; /* size: 0xE2 */

struct unk_0004 {
    /* 0x00 */ s16 count;
    /* 0x02 */ s16 unk_02;
}; /* size: 0x4 */

/* The 0x6A-byte records at D_000F3ED0, seen through the symbol of each field read: val is one
   byte there, data the signed bytes from there on. */
union unk_006A {
    /* 0x00 */ u8 val;
    /* 0x00 */ s8 data[0x6A];
}; /* size: 0x6A */

extern struct unk_00E2 *D_0018276C;
extern struct unk_0004 D_00130500[][14];
/* fields 0x44 and 0x53 of the 0x6A-byte records at D_000F3ED0 */
extern union unk_006A D_000F3F14[];
extern union unk_006A D_000F3F23[];
extern int D_002440D4;
extern int D_00244524;
extern int D_00244528;
extern int D_0024452C;
extern s8 D_00244531;
extern s8 D_0024454B;
extern int D_0024454C;

extern u16 func_0005CD00(s16);
extern void func_000ADBF0(int, int);
extern void func_000ADE30(int);
extern s16 func_000AE410(int, int, int);
int func_000AECA0(void);

/* void: EAX holds leftovers at ret */
void func_000AEAB0(int a)
{
    struct unk_00E2 *p;
    s16 i;
    s16 n;
    s16 ok;

    p = &D_0018276C[a];
    for (i = 0xd; i >= 0; i--) {
        for (n = D_00130500[p->type][i].count; n != 0; n--) {
            if (D_002440D4 < 0x3c && D_00244528 < 0x24) {
                if (p->type == 1 && (i == 0 || i == 0xb)) {
                    ok = func_000AE410(1, i + 0x22, 2);
                } else {
                    ok = func_000AE410(1, i + 0x22, 1);
                }
                if (ok == 0) {
                    break;
                }
                if (D_000F3F14[i + 0x22].data[0] != 0) {
                    func_000ADE30(i + 0x22);
                } else {
                    func_000ADBF0(1, D_000F3F23[i + 0x22].data[func_000AECA0()]);
                }
                D_002440D4++;
                D_00244528++;
                D_00244524++;
                if (D_00244531 == -1) {
                    D_00244531 = D_0024454C;
                    D_0024454C++;
                }
            }
        }
    }
    if (p->type == 2) {
        n = func_0005CD00(D_002440D4 / 2) + D_002440D4 / 4;
        for (; n != 0; n--) {
            if (D_002440D4 < 0x3c) {
                if (func_000AE410(0x1b, 0xf, 2) == 0) {
                    break;
                }
                D_002440D4++;
                D_0024452C++;
                if (D_0024454B == -1) {
                    D_0024454B = D_0024454C;
                    D_0024454C++;
                }
            }
        }
    }
}

extern int func_000636D0(int, int);

int func_000AECA0(void)
{
    int v;

    v = func_000636D0(0x10, 4);
    if (v < 5) {
        return 0;
    }
    if (v < 9) {
        return 1;
    }
    if (v < 0xc) {
        return 2;
    }
    if (v < 0xe) {
        return 3;
    }
    return 4;
}

INCLUDE_ASM(func_000AECF0);
INCLUDE_ASM(func_000AF130);
INCLUDE_ASM(func_000AF450);
INCLUDE_ASM(func_000AF700);
INCLUDE_ASM(func_000AF7A0);
INCLUDE_ASM(func_000AF8F0);

struct unk_0092 {
    /* 0x00 */ s16 type;
    /* 0x02 */ u8 pad_02[0x1C];
    /* 0x1E */ s16 unk_1E;
    /* 0x20 */ u8 pad_20[2];
    /* 0x22 */ s16 group;
    /* 0x24 */ u8 pad_24[0x6E];
}; /* size: 0x92 */

extern struct unk_0092 D_00241D98[];

extern int func_000AFF10(int);
extern void func_000AFFB0(int);
int func_000B0040(int a, int b);

/* void: EAX holds leftovers at ret */
void func_000AFB10(void)
{
    int items[36];
    int types[6];
    int counts[6];
    struct unk_0092 *p;
    struct unk_0030_b *q;
    int i;
    int j;
    int k;
    int n;
    int limit;
    int id;

    n = 0;
    for (i = 0; i < 36; i++) {
        items[i] = -1;
    }
    for (i = 0; i < 0x3c; i++) {
        p = &D_00241D98[i];
        if (p->type != -1 && p->unk_1E == 1) {
            items[n++] = i;
            p->group = -1;
        }
    }
    for (j = 0; j < 6; j++) {
        counts[j] = 0;
        types[j] = -1;
    }
    limit = n / 6;
    if (n % 6 != 0) {
        limit++;
    }
    limit++;
    if (limit < 3) {
        limit = 3;
    }
    if (limit > 6) {
        limit = 6;
    }
    for (i = 0; i < 36; i++) {
        id = items[i];
        if (id != -1) {
            p = &D_00241D98[id];
for (j = 0; j < 6; j++) {
                if (types[j] != -1 && func_000B0040(p->type, types[j]) != 0
                    && counts[j] < limit) {
                    p->group = j;
                    counts[j]++;
                    break;
                }
            }
            if (j == 6) {
                for (j = 0; j < 6; j++) {
                    if (counts[j] == 0) {
                        p->group = j;
                        counts[j] = 1;
                        types[j] = p->type;
                        break;
                    }
                }
                if (j == 6) {
                    for (j = 0; j < 6; j++) {
                        if (p->type == types[j] && counts[j] < 6) {
                            p->group = j;
                            counts[j]++;
                            break;
                        }
                    }
                    if (j == 6) {
                        for (j = 0; j < 6; j++) {
                            if (counts[j] < 6 && func_000B0040(p->type, types[j]) != 0) {
                                p->group = j;
                                counts[j]++;
                                break;
                            }
                        }
                        if (j == 6 && p->type == 0xc) {
                            for (j = 0; j < 6; j++) {
                                if (counts[j] < 6) {
                                    p->group = j;
                                    counts[j]++;
                                    break;
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    for (j = 0; j < 6; j++) {
        if (counts[j] == 1) {
            for (k = 0; k < 6; k++) {
                if (k != j && counts[k] < 6 && func_000B0040(types[j], types[k]) != 0) {
                    for (i = 0; i < 36; i++) {
                        id = items[i];
                        if (id != -1) {
                            p = &D_00241D98[id];
                            if (p->group == j) {
                                p->group = k;
                                counts[j] = 0;
                                counts[k]++;
                                break;
                            }
                        }
                    }
                    break;
                }
            }
        }
    }
    for (i = 0; i < 36; i++) {
        id = items[i];
        if (id != -1) {
            p = &D_00241D98[id];
if (p->group == -1) {
                for (j = 0; j < 6; j++) {
                    if (types[j] != -1 && func_000B0040(p->type, types[j]) != 0
                        && counts[j] < 6) {
                        p->group = j;
                        counts[j]++;
                        break;
                    }
                }
                if (j == 6) {
                    for (j = 0; j < 6; j++) {
                        if (counts[j] == 0) {
                            p->group = j;
                            counts[j] = 1;
                            types[j] = p->type;
                            break;
                        }
                    }
                }
            }
        }
    }
    for (j = 0; j < 6; j++) {
        if (func_000AFF10(j) != 0) {
            func_000AFFB0(j);
        }
    }
    for (i = 0; i < 36; i++) {
        id = items[i];
        if (id != -1) {
            p = &D_00241D98[id];
if (p->group == -1) {
                p->type = -1;
                q = (struct unk_0030_b *)D_002390F8;
                for (k = 0; k < 0x2ee; k++) {
                    if (q->unk_02 != -1 && q->unk_03 == id) {
                        q->unk_02 = -1;
                    }
                    q++;
                }
            }
        }
    }
}

INCLUDE_ASM(func_000AFF10);

int func_000AFF70(int a)
{
    struct unk_0030 *p;
    int i;
    int found;

    p = D_002390F8;
    found = 0;
    i = 0;
    do {
        if (p->tag == 0x33 && p->id == a) {
            found = 1;
            break;
        }
        i++;
        p++;
    } while (i < 0x2EE);
    return found;
}
INCLUDE_ASM(func_000AFFB0);

struct unk_006A_id {
    /* 0x00 */ u16 id;
    /* 0x02 */ u8 pad_02[0x68];
}; /* size: 0x6A */

extern union unk_006A D_000F3EE2[];
extern union unk_006A D_000F3F12[];
extern struct unk_006A_id D_000F3F38[];

int func_000B0040(int a, int b)
{
    int i;
    int ia;
    int ib;
    int same;

    same = 1;
    for (i = 0; i < 0x2F; i++) {
        if (D_000F3F38[i].id == a) {
            ia = i;
            break;
        }
    }
    for (i = 0; i < 0x2F; i++) {
        if (D_000F3F38[i].id == b) {
            ib = i;
            break;
        }
    }
    if (D_000F3F14[ia].val != D_000F3F14[ib].val) {
        same = 0;
    }
    if (D_000F3F12[ia].val != D_000F3F12[ib].val) {
        same = 0;
    }
    if (((a == 1 || a == 5 || a == 0xC) && !(b == 1 || b == 5 || b == 0xC))
        || (!(a == 1 || a == 5 || a == 0xC) && (b == 1 || b == 5 || b == 0xC))) {
        same = 0;
    }
    if ((a == 0xC && b != a) || (a != 0xC && b == 0xC)) {
        same = 0;
    }
    if (D_000F3EE2[ia].val != D_000F3EE2[ib].val) {
        same = 0;
    }
    return same;
}
