/*
 * src/tacp/u_00093bb0.c: translation unit u_00093bb0 of TACP.EXE, 0x00093BB0..0x00095630 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00093bb0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00093BB0);
INCLUDE_ASM(func_00093BE0);
INCLUDE_ASM(func_00093C04);
INCLUDE_ASM(func_00093C0C);
INCLUDE_ASM(func_00093C70);
INCLUDE_ASM(func_00095080);

struct unk_0014 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ s8 field_04;
    /* 0x05 */ s8 field_05;
    /* 0x06 */ u8 pad_06[0x0A];
    /* 0x10 */ s16 field_10;
    /* 0x12 */ s16 field_12;
}; /* size: 0x14 */

struct unk_049C {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_02[0x1E];
    /* 0x020 */ s16 field_20;
    /* 0x022 */ u8 pad_22[2];
    /* 0x024 */ s16 field_24;
    /* 0x026 */ s16 field_26;
    /* 0x028 */ u8 pad_28[0x3C];
    /* 0x064 */ s16 field_64;
    /* 0x066 */ u8 pad_66[0x16];
    /* 0x07C */ u8 field_7c;
    /* 0x07D */ u8 pad_7d[3];
    /* 0x080 */ s16 field_80;
    /* 0x082 */ u8 pad_82[0x390];
    /* 0x412 */ s16 field_412;
    /* 0x414 */ u8 pad_414[8];
    /* 0x41C */ s16 field_41c;
    /* 0x41E */ u8 pad_41e[6];
    /* 0x424 */ float field_424;
    /* 0x428 */ u8 pad_428;
    /* 0x429 */ u8 field_429;
    /* 0x42A */ u8 pad_42a[0x0A];
    /* 0x434 */ s16 field_434;
    /* 0x436 */ u8 pad_436[0x66];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern struct unk_049C D_0011B360[];
extern s16 D_000E6D64;
extern u8 D_000E6D66;
extern struct unk_0014 *func_00021180(void);

/* The return value is not established by the listing. */
void func_00094E40(int arg)
{
    struct unk_049C *p;

    for (p = tacrec_table; (char *)p < D_0011B360; p++) {
        if (p->id != -1 && p->field_64 > 0 && p->field_20 == arg &&
            (p->field_24 == D_000E6D64 || D_000E6D66 != 0)) {
            p->field_412 = p->field_26;
        }
    }
}

/* The return value is not established by the listing. */
void func_00094EB0(int arg)
{
    struct unk_049C *p;
    int u;
    s16 key;

    for (p = tacrec_table; (char *)p < D_0011B360; p++) {
        if (p->id != -1 && p->field_64 > 0 && p->field_20 == arg) {
            key = p->field_24;
            if (key == D_000E6D64 || D_000E6D66 != 0) {
                key = p->field_412;
                u = p->field_26;
                p->field_26 = key;
                p->field_412 = u;
            }
        }
    }
}

void func_00094F30(int a, int b)
{
    struct unk_049C *p;
    struct unk_0014 *out;

    for (p = tacrec_table; p < D_0011B360; p++) {
        if (p->id != -1 && p->field_64 > 0 && p->field_20 == a) {
            if (p->field_24 == D_000E6D64 || D_000E6D66 != 0) {
                if ((p->field_26 == b && p->field_412 != b)
                    || (p->field_26 != b && p->field_412 == b)) {
                    out = func_00021180();
                    if (out != 0) {
                        out->field_04 = 0x10;
                        out->field_05 = p - tacrec_table;
                        out->field_10 = p->field_24;
                        out->field_12 = b;
                    }
                }
            }
        }
    }
}

extern int D_002A1578;
extern int D_002A157C;
extern int D_002A1580[];
extern int D_002A1670[];

/* Pushes the pair (a, b) into a 60-entry ring unless it is already there. */
void func_00095010(int a, int b)
{
    int i;
    int k;
    int miss;

    i = D_002A157C;
    k = 0;
    for (;;) {
        miss = a != D_002A1580[i] || b != D_002A1670[i];
        if (miss == 0 || k >= D_002A1578) {
            break;
        }
        i++;
        k++;
        if (i == 60) {
            i = 0;
        }
    }
    if (k == D_002A1578) {
        D_002A1578++;
        D_002A1580[i] = a;
        D_002A1670[i] = b;
    }
}

extern float D_000E3220;
extern void func_00095630(int a);

/*
 * The two record tests are helpers the original inlined (-oneatx); no row holds
 * them, so each is written out here with its own copies of the arguments.
 */
int func_000953B0(int a, int b, float c)
{
    struct unk_049C *p;
    int idx2;
    int idx1;
    int flag_y;
    int found;
    int flag_x;
    float t;
    float m;
    int idx_b;
    int r1;
    int r2;

    found = 0;
    flag_x = 1;
    flag_y = 1;
    m = 0;
    idx2 = -1;
    idx1 = -1;
    idx_b = -1;

    for (p = tacrec_table; p < D_0011B360; p++) {
        {
            struct unk_049C *q1;
            int a1;
            int b1;

            q1 = p;
            a1 = a;
            b1 = b;
            r1 = q1->field_20 == a1 && (q1->field_24 == D_000E6D64 || D_000E6D66 != 0) &&
                q1->field_26 == b1 && q1->id != -1 && q1->field_64 > 0 &&
                q1->field_80 < q1->field_64 && q1->field_7c == 0;
        }
        if (r1) {
            found = 1;
            if (p->field_41c != -1) {
                flag_x = 0;
                if (p->field_429 == 0) {
                    flag_y = 0;
                }
                t = (p->field_424 > m) ? p->field_424 : m;
                m = t;
                if (p->field_26 == p->field_412) {
                    idx1 = p->field_434;
                } else {
                    idx_b = p->field_412;
                    idx2 = p->field_434;
                }
            }
        } else {
            {
                struct unk_049C *q2;
                int a2;
                int b2;

                q2 = p;
                a2 = a;
                b2 = b;
                r2 = q2->field_20 == a2 && (q2->field_24 == D_000E6D64 || D_000E6D66 != 0) &&
                    q2->field_412 == b2 && q2->id != -1 && q2->field_64 > 0 &&
                    q2->field_80 < q2->field_64 && q2->field_7c == 0;
            }
            if (r2) {
                idx_b = p->field_26;
            }
        }
    }

    if (found == 0) {
        return 0;
    }
    if (flag_x != 0) {
        return 1;
    }
    if (flag_y == 0) {
        return 0;
    }
    if (m == 0 && c == 0) {
        return 0;
    }
    if (m == 0 && 0 < c) {
        if (idx1 != -1) {
            func_00095630(idx1);
        }
        if (idx2 != -1) {
            func_00095630(idx2);
        }
        if (idx_b != -1) {
            func_00095010(a, idx_b);
        }
        return 1;
    }
    if (c / m > D_000E3220) {
        if (idx1 != -1) {
            func_00095630(idx1);
        }
        if (idx2 != -1) {
            func_00095630(idx2);
        }
        if (idx_b != -1) {
            func_00095010(a, idx_b);
        }
        return 1;
    }
    return 0;
}
