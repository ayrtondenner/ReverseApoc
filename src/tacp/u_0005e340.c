/*
 * src/tacp/u_0005e340.c: translation unit u_0005e340 of TACP.EXE, 0x0005E340..0x0005FEA0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0005e340`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0005E340);
INCLUDE_ASM(func_0005EDE0);
INCLUDE_ASM(func_0005EFD0);

/* One 0x49C-byte record of tacrec_table; only the fields this unit's C uses are named. */
struct unk_049C {
    /* 0x000 */ s16 field_00;
    /* 0x002 */ u8 pad_02[4];
    /* 0x006 */ char name[0x1A];
    /* 0x020 */ s16 field_20;
    /* 0x022 */ s16 pad_22;
    /* 0x024 */ s16 field_24;
    /* 0x026 */ u8 pad_26[0x1F];
    /* 0x045 */ u8 field_45;
    /* 0x046 */ u8 pad_46[0xC];
    /* 0x052 */ s8 field_52[0x12]; /* length not known; bounded by field_64 */
    /* 0x064 */ s16 field_64;
    /* 0x066 */ u8 pad_66[0x1A];
    /* 0x080 */ s16 field_80;
    /* 0x082 */ u8 pad_82[0x26];
    /* 0x0A8 */ s16 field_A8;
    /* 0x0AA */ s16 field_AA;
    /* 0x0AC */ s16 field_AC;
    /* 0x0AE */ s16 field_AE;
    /* 0x0B0 */ u8 pad_B0[0x1E];
    /* 0x0CE */ s16 field_CE;
    /* 0x0D0 */ s16 field_D0;
    /* 0x0D2 */ u8 pad_D2[0x1C];
    /* 0x0EE */ s16 field_EE;
    /* 0x0F0 */ s16 pad_F0;
    /* 0x0F2 */ s16 field_F2;
    /* 0x0F4 */ u8 pad_F4[0xC];
    /* 0x100 */ u16 field_100;
    /* 0x102 */ u16 field_102;
    /* 0x104 */ u8 pad_104[0x1B8];
    /* 0x2BC */ u8 field_2BC;
    /* 0x2BD */ u8 field_2BD;
    /* 0x2BE */ u8 pad_2BE[0x1BB];
    /* 0x479 */ u8 field_479;
    /* 0x47A */ u8 field_47A;
    /* 0x47B */ u8 pad_47B;
    /* 0x47C */ u8 field_47C;
    /* 0x47D */ u8 pad_47D[0x1F];
}; /* size: 0x49C */

struct unk_0026 {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ u8 pad_02[0x1A];
    /* 0x1C */ s16 unk_1C;
    /* 0x1E */ u8 pad_1E[0x8];
}; /* size: 0x26 */

/* The s16 at +0x20 of each tacrec_table record. */
struct unk_049C_at_20 {
    /* 0x000 */ s16 unk_020;
    /* 0x002 */ u8 pad_002[0x49A];
}; /* size: 0x49C */

/* The s16 at +0x1C of each D_002B1EF8 record. */
struct unk_0026_at_1C {
    /* 0x00 */ s16 unk_1C;
    /* 0x02 */ u8 pad_02[0x24];
}; /* size: 0x26 */

extern struct unk_049C tacrec_table[];
extern struct unk_0026 D_002B1EF8[];
extern struct unk_049C_at_20 D_00109EF0[];
extern struct unk_0026_at_1C D_002B1F14[];

extern u16 func_0001F080(int arg0);
extern void func_00057870(struct unk_049C *arg0, s16 arg1, s16 arg2);
extern void func_0005F240(struct unk_049C *arg0, s16 arg1, s16 arg2, s16 arg3, s16 arg4);
extern void func_0005FEA0(struct unk_049C *arg0, s16 arg1, s16 arg2, s16 arg3);
extern void func_00095880(struct unk_049C *arg0, s16 arg1, u8 arg2, s16 arg3, s16 arg4);

/* void: EAX holds only a callee's result at ret; the callers decide. */
void func_0005F130(s16 arg0, s16 arg1, s16 arg2, s16 arg3)
{
    struct unk_049C *rec;
    s16 value;
    u8 before;

    value = D_002B1EF8[arg1].unk_00 / 2 + func_0001F080(D_002B1EF8[arg1].unk_00);
    rec = &tacrec_table[arg0];
    if (rec->field_64 != 0) {
        before = rec->field_64;
        switch (arg1) {
        case 0x22:
            func_00057870(rec, value, arg3);
            break;
        case 0x1E:
            rec->field_A8 = D_00109EF0[arg3].unk_020;
            break;
        default:
            switch (D_002B1F14[arg1].unk_1C) {
            case 5:
                func_0005FEA0(rec, value, arg2, 5);
                break;
            default:
                func_0005F240(rec, value, arg2, D_002B1F14[arg1].unk_1C, arg3);
                break;
            }
            break;
        }
        before -= rec->field_64;
        func_00095880(rec, arg2, before, arg3, arg1);
    }
}

INCLUDE_ASM(func_0005F240);

extern s16 D_000E4C20;
extern char D_000E4C28[];
extern s16 D_000E6D60;
extern s16 D_000E6D62;
extern int D_001ED32C;
extern int D_0027EED0[];
extern int D_00292DE8;

char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)

void func_00023190(int a);
void func_00037400(char *text, int x, int y, int z, int e, int f);
void func_000408A0(int a);
void func_00057D20(struct unk_049C *p);
char *func_0005B360(u16 idx, u16 count);
void func_00062F50(int a, int b, int c, int d);
void func_00088410(struct unk_049C *p);
void func_0005B0E0(struct unk_049C *p);

/* void: EAX holds no one value at ret; the callers decide. */
void func_0005FA90(struct unk_049C *p, s16 amount, s16 index)
{
    if (p->field_20 == D_000E6D60 && p->field_24 == D_000E6D62) {
        strcpy(D_000E4C28, func_0005B360(0x18, 5));
        strcat(D_000E4C28, p->name);
        func_00037400(D_000E4C28, (s8)p->field_AA, (s8)p->field_AC, (s8)p->field_AE, -1, 5);
        D_00292DE8 = 1;
    }
    if (p->field_45 <= 1) {
        if (index == 0) {
            if (amount > 5) {
                amount = 5;
            }
            if (amount > p->field_100 - 1) {
                amount = p->field_100 - 1;
            }
            if (amount + p->field_52[index] > 5) {
                amount = 5 - p->field_52[index];
            }
            p->field_52[index] += amount;
            func_0005B0E0(p);
            if (p->field_102 > p->field_100) {
                p->field_102 = p->field_100;
            }
        } else {
            p->field_52[index] += amount;
            if (p->field_52[index] > 5) {
                p->field_52[index] = 5;
            }
        }
    } else {
        p->field_52[index] += amount;
        if (p->field_52[index] > 5) {
            p->field_52[index] = 5;
        }
    }
}

void func_0005FC20(struct unk_049C *p)
{
    if (p->field_80 >= p->field_64) {
        func_00088410(p);
        if (p->field_20 == D_000E6D60) {
            if (p->field_24 == D_000E6D62) {
                func_000408A0((s16)(p - tacrec_table));
                strcpy(D_000E4C28, func_0005B360(0x18, 6));
                strcat(D_000E4C28, p->name);
                func_00037400(D_000E4C28, (s8)p->field_AA, (s8)p->field_AC, (s8)p->field_AE, -1, 6);
                D_00292DE8 = 1;
            } else {
                strcpy(D_000E4C28, func_0005B360(0x18, 6));
                strcat(D_000E4C28, func_0005B360(9, p->field_20));
                func_00037400(D_000E4C28, (s8)p->field_AA, (s8)p->field_AC, (s8)p->field_AE, -1, 6);
            }
        }
        p->field_CE = p->field_D0 * 6 / 32;
        if ((p->field_2BC & 2) && p->field_2BD != 0 && p->field_AA != -1) {
            func_00062F50(p->field_AA, p->field_AC, p->field_AE, -1);
        }
        func_00057D20(p);
        func_00023190(D_000E6D60);
        switch (D_001ED32C) {
        case -1:
            D_000E4C20 = 2;
            break;
        case 0:
            break;
        case 1:
            D_000E4C20 = 3;
            break;
        }
        if (p->field_00 == 0xc) {
            p->field_EE = 4;
            p->field_F2 = 4;
        }
        if (p->field_00 == 0xa) {
            if (p->field_EE == 0) {
                p->field_EE = 1;
            }
            if (p->field_EE == 3) {
                p->field_EE = 2;
            }
        }
        p->field_479 = 0;
        p->field_47C = 0;
        p->field_47A = 0;
        D_0027EED0[p - tacrec_table] = 1;
    }
}
