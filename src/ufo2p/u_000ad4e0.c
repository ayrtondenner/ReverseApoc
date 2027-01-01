/*
 * src/ufo2p/u_000ad4e0.c: translation unit u_000ad4e0 of UFO2P.EXE, 0x000AD4E0..0x000AE260 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000ad4e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_00CE {
    /* 0x00 */ char unk_00[0x1A];
    /* 0x1A */ u16 unk_1A;
    /* 0x1C */ u8 pad_1C[4];
    /* 0x20 */ u8 unk_20;
    /* 0x21 */ u8 unk_21;
    /* 0x22 */ u8 unk_22;
    /* 0x23 */ u8 unk_23;
    /* 0x24 */ u8 pad_24[2];
    /* 0x26 */ u16 unk_26;
    /* 0x28 */ u16 unk_28;
    /* 0x2A */ u16 unk_2A;
    /* 0x2C */ u16 unk_2C;
    /* 0x2E */ u8 unk_2E;
    /* 0x2F */ u8 unk_2F;
    /* 0x30 */ u8 unk_30;
    /* 0x31 */ u8 unk_31;
    /* 0x32 */ u8 unk_32;
    /* 0x33 */ u8 unk_33;
    /* 0x34 */ u8 unk_34;
    /* 0x35 */ u8 unk_35;
    /* 0x36 */ u8 unk_36;
    /* 0x37 */ u8 unk_37;
    /* 0x38 */ u8 unk_38;
    /* 0x39 */ u8 unk_39;
    /* 0x3A */ u8 unk_3A;
    /* 0x3B */ u8 unk_3B;
    /* 0x3C */ u8 unk_3C;
    /* 0x3D */ u8 pad_3D;
    /* 0x3E */ u8 unk_3E;
    /* 0x3F */ u8 unk_3F;
    /* 0x40 */ u8 unk_40;
    /* 0x41 */ u8 unk_41;
    /* 0x42 */ u8 unk_42;
    /* 0x43 */ u8 unk_43;
    /* 0x44 */ u8 unk_44;
    /* 0x45 */ u8 unk_45;
    /* 0x46 */ u8 unk_46;
    /* 0x47 */ u8 pad_47[0xC];
    /* 0x53 */ u8 unk_53;
    /* 0x54 */ u8 pad_54[3];
    /* 0x57 */ u8 unk_57;
    /* 0x58 */ u8 pad_58[0x24];
    /* 0x7C */ u8 unk_7C;
    /* 0x7D */ u8 unk_7D;
    /* 0x7E */ s16 unk_7E;
    /* 0x80 */ u8 pad_80[0x32];
    /* 0xB2 */ u8 unk_B2;
    /* 0xB3 */ u8 unk_B3;
    /* 0xB4 */ u8 unk_B4;
    /* 0xB5 */ u8 unk_B5;
    /* 0xB6 */ u8 unk_B6;
    /* 0xB7 */ u8 unk_B7;
    /* 0xB8 */ u8 unk_B8;
    /* 0xB9 */ u8 unk_B9;
    /* 0xBA */ u8 unk_BA;
    /* 0xBB */ u8 unk_BB;
    /* 0xBC */ u8 unk_BC;
    /* 0xBD */ u8 unk_BD;
    /* 0xBE */ u8 unk_BE;
    /* 0xBF */ u8 unk_BF;
    /* 0xC0 */ u8 unk_C0;
    /* 0xC1 */ u8 unk_C1;
    /* 0xC2 */ u8 pad_C2[8];
    /* 0xCA */ s16 unk_CA;
    /* 0xCC */ u8 pad_CC[2];
};
struct unk_0276 {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ u8 pad_002[0x274];
};
struct unk_000A {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 pad_01;
    /* 0x02 */ u8 unk_02[4];
    /* 0x06 */ u8 pad_06[4];
};
extern struct unk_00CE slot_table_records[];
extern struct unk_0276 D_001610E2[];
extern struct unk_000A *D_00170EBC;
extern u8 D_001715FC[];
extern u8 D_000D5060;
s16 func_000AD630(struct unk_00CE *arg0, s16 arg1);

/* The bytes do not show a result: EAX is unused at the ret. */
void func_000AD4E0(s16 arg0, s16 arg1)
{
    struct unk_00CE *p;
    s16 i;
    s16 hit;

    for (p = slot_table_records, i = 0; i < 0xB4; i++, p++) {
        hit = 0;
        if (arg1 == 1) {
            if (p->unk_7D == 3 && p->unk_7E == arg0 && p->unk_23 == 0) {
                hit = 1;
            }
        } else if (p->unk_7C == D_000D5060) {
            if (p->unk_7D == 3 && p->unk_23 == 0 && D_001610E2[p->unk_7E].unk_000 == arg0
                && (D_001715FC[i] != 0 || p->unk_CA == arg0)) {
                hit = 1;
                if (p->unk_CA != -1) {
                    p->unk_CA = -1;
                }
            }
            if (p->unk_7D == 1 && p->unk_7E == arg0
                && (D_001715FC[i] != 0 || p->unk_CA == arg0)) {
                hit = 1;
                if (p->unk_CA != -1) {
                    p->unk_CA = -1;
                }
            }
        }
        if (arg1 == 2 && hit != 0) {
            /* BUG(original): the same comparison is made twice (je, then jne, on one cmp). */
            if (D_00170EBC[arg0].unk_00 == 4
                && (p->unk_1A == *(s32 *)D_00170EBC[arg0].unk_02
                    || p->unk_1A == *(s32 *)D_00170EBC[arg0].unk_02)) {
                hit = 0;
            }
        }
        if (hit != 0 && p->unk_21 == 0) {
            func_000AD630(p, 0);
        }
    }
}

INCLUDE_ASM(func_000AD630);
INCLUDE_ASM(func_000ADA30);
struct unk_000C {
    /* 0x00 */ s32 unk_00;
    /* 0x04 */ s32 unk_04;
    /* 0x08 */ s32 unk_08;
};
struct unk_005C {
    /* 0x00 */ s32 unk_00;
    /* 0x04 */ s32 unk_04;
    /* 0x08 */ s32 unk_08;
    /* 0x0C */ s32 unk_0C;
    /* 0x10 */ s32 unk_10;
    /* 0x14 */ s32 unk_14;
    /* 0x18 */ s32 unk_18;
    /* 0x1C */ s32 unk_1C;
    /* 0x20 */ struct unk_000C unk_20[5];
};
extern struct unk_005C D_000F5248[];
extern int D_002440C4;
u16 func_0005CD00(s16 arg0);
int func_000AE050(s16 arg0, int arg1, int arg2);
int func_000B4B20(int arg0);

int func_000ADBF0(s16 arg0, s16 arg1)
{
    struct unk_005C *p;
    int saved;
    int result;
    int flag;
    int ok;
    int id;
    int i;
    int j;

    saved = D_002440C4;
    result = 1;
    if (arg1 != -1) {
        p = &D_000F5248[arg1];
        flag = 0;
        if (p->unk_00 != -1 && func_0005CD00(100) <= p->unk_04) {
            ok = 1;
            if (arg0 == 1) {
                ok = func_000B4B20(p->unk_00);
            }
            if (ok != 0) {
                flag = 1;
            }
        }
        if (flag != 0) {
            id = p->unk_00;
            if (id != -1) {
                if (D_002440C4 < 500) {
                    func_000AE050(arg0, id, 0);
                } else {
                    result = 0;
                }
            }
            id = p->unk_08;
            if (id != -1) {
                for (i = 0; i < p->unk_0C; i++) {
                    if (D_002440C4 < 500) {
                        func_000AE050(arg0, id, 2);
                    } else {
                        result = 0;
                    }
                }
            }
        }
        if (flag == 0 || p->unk_14 == 100) {
            flag++;
        } else {
            flag = 0;
            if (p->unk_14 != 0 && func_0005CD00(100) <= p->unk_14) {
                flag = 1;
            }
        }
        if (flag != 0) {
            id = p->unk_10;
            if (id != -1) {
                if (D_002440C4 < 500) {
                    func_000AE050(arg0, id, flag - 1);
                } else {
                    result = 0;
                }
                id = p->unk_18;
                if (id != -1) {
                    for (i = 0; i < p->unk_1C; i++) {
                        if (D_002440C4 < 500) {
                            func_000AE050(arg0, id, 2);
                        } else {
                            result = 0;
                        }
                    }
                }
            }
        }
        for (i = 0; i < 5; i++) {
            id = p->unk_20[i].unk_00;
            if (id != -1) {
                for (j = 0; j < p->unk_20[i].unk_08; j++) {
                    if (func_0005CD00(100) <= p->unk_20[i].unk_04) {
                        ok = 1;
                        if (arg0 == 1) {
                            ok = func_000B4B20(id);
                        }
                        if (ok != 0) {
                            if (D_002440C4 < 500) {
                                func_000AE050(arg0, id, 2);
                            } else {
                                result = 0;
                            }
                        }
                    }
                }
            }
        }
    }
    if (result == 0) {
        D_002440C4 = saved;
    }
    return result;
}
INCLUDE_ASM(func_000ADE30);
INCLUDE_ASM(func_000AE050);

struct unk_006A {
    /* 0x00 */ u8 pad_00[0x3C];
    /* 0x3C */ u16 unk_3C;
    /* 0x3E */ u16 unk_3E;
    /* 0x40 */ u16 unk_40;
    /* 0x42 */ u8 unk_42;
    /* 0x43 */ u8 unk_43;
    /* 0x44 */ u8 unk_44;
    /* 0x45 */ u8 pad_45[0xD];
    /* 0x52 */ u8 unk_52;
    /* 0x53 */ u8 pad_53[5];
    /* 0x58 */ u8 unk_58;
    /* 0x59 */ u8 pad_59;
    /* 0x5A */ u16 unk_5A;
    /* 0x5C */ u16 unk_5C;
    /* 0x5E */ u16 unk_5E;
    /* 0x60 */ u16 unk_60;
    /* 0x62 */ u16 unk_62;
    /* 0x64 */ u16 unk_64;
    /* 0x66 */ u16 unk_66;
    /* 0x68 */ u16 unk_68;
}; /* size: 0x6A */

struct unk_0092 {
    /* 0x00 */ u16 unk_00;
    /* 0x02 */ u16 unk_02;
    /* 0x04 */ char unk_04[0x1A];
    /* 0x1E */ s16 unk_1E;
    /* 0x20 */ u16 unk_20;
    /* 0x22 */ s16 unk_22;
    /* 0x24 */ u8 unk_24;
    /* 0x25 */ u8 unk_25;
    /* 0x26 */ u8 unk_26;
    /* 0x27 */ u8 unk_27;
    /* 0x28 */ u8 unk_28;
    /* 0x29 */ u8 unk_29;
    /* 0x2A */ u8 unk_2A;
    /* 0x2B */ u8 unk_2B;
    /* 0x2C */ u8 unk_2C;
    /* 0x2D */ u8 unk_2D;
    /* 0x2E */ u8 unk_2E;
    /* 0x2F */ u8 unk_2F;
    /* 0x30 */ u8 unk_30;
    /* 0x31 */ u8 unk_31;
    /* 0x32 */ u8 unk_32;
    /* 0x33 */ u8 unk_33;
    /* 0x34 */ u8 unk_34;
    /* 0x35 */ u8 unk_35;
    /* 0x36 */ u8 unk_36;
    /* 0x37 */ u8 pad_37;
    /* 0x38 */ u16 unk_38;
    /* 0x3A */ u16 unk_3A;
    /* 0x3C */ u16 unk_3C;
    /* 0x3E */ s16 unk_3E;
    /* 0x40 */ s16 unk_40;
    /* 0x42 */ u8 unk_42;
    /* 0x43 */ u8 pad_43;
    /* 0x44 */ u8 unk_44[0xC];
    /* 0x50 */ u8 unk_50;
    /* 0x51 */ u8 unk_51;
    /* 0x52 */ u8 unk_52;
    /* 0x53 */ u8 unk_53;
    /* 0x54 */ u8 unk_54;
    /* 0x55 */ u8 unk_55;
    /* 0x56 */ u8 unk_56;
    /* 0x57 */ u8 unk_57;
    /* 0x58 */ u8 unk_58;
    /* 0x59 */ u8 unk_59;
    /* 0x5A */ u8 unk_5A;
    /* 0x5B */ u8 unk_5B;
    /* 0x5C */ u8 unk_5C;
    /* 0x5D */ u8 unk_5D;
    /* 0x5E */ u8 unk_5E;
    /* 0x5F */ u8 unk_5F;
    /* 0x60 */ u8 unk_60;
    /* 0x61 */ u8 pad_61;
    /* 0x62 */ u16 unk_62;
    /* 0x64 */ u16 unk_64;
    /* 0x66 */ u16 unk_66;
    /* 0x68 */ u8 unk_68;
    /* 0x69 */ u8 unk_69;
    /* 0x6A */ u8 unk_6A;
    /* 0x6B */ u8 unk_6B;
    /* 0x6C */ u8 unk_6C;
    /* 0x6D */ u8 unk_6D;
    /* 0x6E */ u8 unk_6E;
    /* 0x6F */ u8 unk_6F;
    /* 0x70 */ u16 unk_70;
    /* 0x72 */ u16 unk_72;
    /* 0x74 */ u16 unk_74;
    /* 0x76 */ u16 unk_76;
    /* 0x78 */ u16 unk_78;
    /* 0x7A */ u16 unk_7A;
    /* 0x7C */ u16 unk_7C;
    /* 0x7E */ u16 unk_7E;
    /* 0x80 */ u16 unk_80;
    /* 0x82 */ u16 unk_82;
    /* 0x84 */ u16 unk_84;
    /* 0x86 */ s16 unk_86;
    /* 0x88 */ u8 unk_88;
    /* 0x89 */ u8 unk_89;
    /* 0x8A */ u8 unk_8A;
    /* 0x8B */ u8 unk_8B;
    /* 0x8C */ u8 unk_8C;
    /* 0x8D */ u8 unk_8D;
    /* 0x8E */ u8 unk_8E;
    /* 0x8F */ u8 unk_8F;
    /* 0x90 */ u8 unk_90;
    /* 0x91 */ u8 unk_91;
}; /* size: 0x92 */

extern struct unk_006A D_000F3ED0[];
extern struct unk_0092 D_00241D98[];
extern int D_002440D4;
char *strcpy(char *dst, const char *src);
#pragma intrinsic(strcpy)

/* The bytes do not show a result: EAX only holds the last copied byte at the ret. */
void func_000AD6D0(struct unk_00CE *arg0, s16 arg1)
{
    struct unk_006A *q;
    struct unk_0092 *p;
    int i;

    p = &D_00241D98[D_002440D4];
    q = &D_000F3ED0[arg0->unk_39];
    p->unk_00 = q->unk_68;
    p->unk_02 = arg0->unk_1A;
    strcpy(p->unk_04, arg0->unk_00);
    p->unk_1E = arg0->unk_21;
    if (arg0->unk_21 == 0) {
        p->unk_20 = 0;
    } else {
        p->unk_20 = 0x63;
    }
    p->unk_22 = -1;
    p->unk_24 = arg0->unk_20;
    p->unk_25 = arg0->unk_22;
    p->unk_26 = arg0->unk_23;
    p->unk_27 = arg0->unk_53;
    p->unk_28 = arg0->unk_38;
    p->unk_2A = p->unk_29 = arg0->unk_3A;
    p->unk_2C = p->unk_2B = arg0->unk_3E;
    p->unk_2E = p->unk_2D = arg0->unk_3F;
    p->unk_2F = arg0->unk_41;
    if (p->unk_2F <= 0) {
        p->unk_2F = 1;
    }
    p->unk_31 = p->unk_30 = arg0->unk_42;
    p->unk_32 = arg0->unk_43;
    p->unk_34 = p->unk_33 = arg0->unk_44;
    p->unk_35 = arg0->unk_45;
    p->unk_36 = arg0->unk_46;
    p->unk_3C = arg0->unk_3A / 8;
    if (arg0->unk_3A % 8 > 4) {
        p->unk_3C++;
    }
    if (p->unk_3C > 14) {
        p->unk_3C = 14;
    }
    if (p->unk_3C < 5) {
        p->unk_3C = 5;
    }
    p->unk_3E = arg0->unk_3B;
    p->unk_40 = arg0->unk_3C;
    p->unk_42 = 0;
    for (i = 0; i < 12; i++) {
        p->unk_44[i] = 0xFF;
    }
    p->unk_27 = arg0->unk_53;
    p->unk_50 = arg0->unk_B3;
    p->unk_51 = arg0->unk_B2;
    p->unk_52 = arg0->unk_57;
    p->unk_53 = arg0->unk_B5;
    p->unk_54 = arg0->unk_B6;
    p->unk_55 = arg0->unk_B7;
    p->unk_56 = arg0->unk_B8;
    p->unk_57 = arg0->unk_B9;
    p->unk_58 = arg0->unk_BA;
    p->unk_59 = arg0->unk_BB;
    p->unk_5A = arg0->unk_BC;
    p->unk_5B = arg0->unk_BD;
    p->unk_5C = arg0->unk_BE;
    p->unk_5D = arg0->unk_BF;
    p->unk_5E = arg0->unk_C0;
    p->unk_5F = arg0->unk_C1;
    p->unk_60 = arg0->unk_B4;
    p->unk_6C = p->unk_6B = arg0->unk_40;
    p->unk_6D = q->unk_52;
    p->unk_6F = q->unk_58;
    p->unk_78 = q->unk_5A;
    p->unk_7A = q->unk_5C;
    p->unk_7C = q->unk_5E;
    p->unk_7E = q->unk_60;
    p->unk_80 = q->unk_62;
    p->unk_82 = q->unk_64;
    p->unk_84 = q->unk_66;
    p->unk_86 = -1;
    p->unk_6E = arg1;
    p->unk_70 = arg0->unk_26;
    p->unk_72 = arg0->unk_28;
    p->unk_74 = arg0->unk_2A;
    p->unk_76 = arg0->unk_2C;
    p->unk_88 = arg0->unk_2E;
    p->unk_89 = arg0->unk_2F;
    p->unk_8A = arg0->unk_30;
    p->unk_8B = arg0->unk_31;
    p->unk_8C = arg0->unk_32;
    p->unk_8D = arg0->unk_33;
    p->unk_8E = arg0->unk_34;
    p->unk_8F = arg0->unk_35;
    p->unk_90 = arg0->unk_36;
    p->unk_91 = arg0->unk_37;
    p->unk_38 = 1;
    p->unk_3A = 1;
    p->unk_62 = q->unk_3C;
    p->unk_64 = q->unk_3E;
    p->unk_66 = q->unk_40;
    p->unk_68 = q->unk_42;
    p->unk_69 = q->unk_43;
    p->unk_6A = q->unk_44;
}

 /* size: 0xCE */

 /* size: 0x276 */

/* unk_02 is a 32-bit value; bytes keep the size at 0xA whatever the packing. */
 /* size: 0xA */
