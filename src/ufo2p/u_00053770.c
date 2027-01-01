/*
 * src/ufo2p/u_00053770.c: translation unit u_00053770 of UFO2P.EXE, 0x00053770..0x00059E20 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00053770`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00053770);
INCLUDE_ASM(func_000537C0);
INCLUDE_ASM(func_00053810);
INCLUDE_ASM(func_00053860);
INCLUDE_ASM(func_000538B0);
INCLUDE_ASM(func_000543D0);
struct unk_015E {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[0x4];
    /* 0x006 */ s16 unk_006[50];
    /* 0x06A */ s16 unk_06A[50];
    /* 0x0CE */ s16 unk_0CE[50];
    /* 0x132 */ s16 unk_132;
    /* 0x134 */ u8 pad_134[0x6];
    /* 0x13A */ s16 unk_13A;
    /* 0x13C */ u8 pad_13C[0x22];
};
extern struct unk_015E rec15e_table[];

struct unk_015E *func_000546A0(void)
{
    struct unk_015E *p;
    s16 i;

    p = rec15e_table;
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

INCLUDE_ASM(func_000546D0);
struct unk_0010 {
    /* 0x00 */ s16 active;
    /* 0x02 */ s16 x;
    /* 0x04 */ s16 y;
    /* 0x06 */ s16 z;
    /* 0x08 */ s16 left;
    /* 0x0A */ s16 right;
    /* 0x0C */ s16 top;
    /* 0x0E */ s16 bottom;
}; /* size: 0x10 */
extern struct unk_0010 slot_table[];
extern int D_00182CDC;
extern int D_00182CE0;

/* EAX is unused at ret, so void is a guess. */
void func_00054720(void)
{
    s16 i, n, k, j, y, x, z, sy, sx, sz, init;
    s16 a, b;
    struct unk_015E *p;
    struct unk_0010 *q;

    init = 0;
    do {
        slot_table[init++].active = 1;
    } while (init < 300);
    i = 0;
    p = rec15e_table;
    do {
        if (p->id != -1) {
            n = ((s16 *)p)[153];
            j = 0;
            if (((s16 *)p)[154] > 0) {
                do {
                    x = ((s16 *)p)[n + 3];
                    y = ((s16 *)p)[n + 53];
                    z = ((s16 *)p)[n + 103];
                    a = x - y - D_00182CDC;
                    b = x / 2 + y / 2 - z - D_00182CE0;
                    if (a >= -1 && a < 641 && b >= -1 && b < 353) {
                        sx = x / 32;
                        sy = y / 32;
                        sz = z / 16;
                        for (k = 0, q = slot_table; k < 300; k++, q++) {
                            if (q->active != 0) break;
                            if (sx == q->x && sy == q->y && sz == q->z) {
                                if (a - 1 < q->left) q->left = a - 1;
                                if (a + 2 > q->right) q->right = a + 2;
                                if (b - 1 < q->top) q->top = b - 1;
                                if (b + 2 > q->bottom) q->bottom = b + 2;
                                break;
                            }
                        }
                        if (k != 300 && q->active != 0) {
                            q->active = 0;
                            q->left = a - 1;
                            q->x = sx;
                            q->right = a + 2;
                            q->y = sy;
                            q->top = b - 1;
                            q->z = sz;
                            q->bottom = b + 2;
                        }
                    }
                    n--;
                    if (n < 0) n = 49;
                    j++;
                } while (j < ((s16 *)p)[154]);
            }
        }
        i++;
        p++;
    } while (i < 50);
}

INCLUDE_ASM(func_00054990);
INCLUDE_ASM(func_000564E0);
INCLUDE_ASM(func_000566B0);
INCLUDE_ASM(func_000571A0);
INCLUDE_ASM(func_000573A0);
INCLUDE_ASM(func_00057790);
INCLUDE_ASM(func_00057870);
INCLUDE_ASM(func_00057950);
INCLUDE_ASM(func_00057A80);
INCLUDE_ASM(func_00058040);
INCLUDE_ASM(func_00058190);
INCLUDE_ASM(func_000581D0);
INCLUDE_ASM(func_000582C0);
INCLUDE_ASM(func_00058390);
INCLUDE_ASM(func_00058400);

struct unk_0276 {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ s16 unk_002;
    /* 0x004 */ s16 unk_004;
    /* 0x006 */ char unk_006[0x28];
    /* 0x02E */ s16 unk_02E;
    /* 0x030 */ s8 unk_030;
    /* 0x031 */ u8 pad_031[0x1];
    /* 0x032 */ s8 unk_032;
    /* 0x033 */ u8 pad_033[0x9C];
    /* 0x0CF */ u8 unk_0CF;
    /* 0x0D0 */ s16 unk_0D0;
    /* 0x0D2 */ u8 pad_0D2[0x2E];
    /* 0x100 */ s16 unk_100;
    /* 0x102 */ s16 unk_102;
    /* 0x104 */ u8 pad_104[0x6];
    /* 0x10A */ s16 unk_10A;
    /* 0x10C */ u8 pad_10C[0x8];
    /* 0x114 */ s16 unk_114;
    /* 0x116 */ s16 unk_116;
    /* 0x118 */ s16 unk_118;
    /* 0x11A */ s16 unk_11A[3];
    /* 0x120 */ s16 unk_120[3];
    /* 0x126 */ s16 unk_126[3];
    /* 0x12C */ s16 unk_12C;
    /* 0x12E */ s16 unk_12E;
    /* 0x130 */ u8 pad_130[0x28];
    /* 0x158 */ s16 unk_158;
    /* 0x15A */ s16 unk_15A;
    /* 0x15C */ s16 unk_15C;
    /* 0x15E */ u8 pad_15E[0x4];
    /* 0x162 */ s16 unk_162;
    /* 0x164 */ s16 unk_164;
    /* 0x166 */ u8 unk_166;
    /* 0x167 */ u8 pad_167[0x1];
    /* 0x168 */ s16 unk_168;
    /* 0x16A */ u8 unk_16A;
    /* 0x16B */ u8 pad_16B[0x22];
    /* 0x18D */ u8 unk_18D[0x2D];
    /* 0x1BA */ s16 unk_1BA[0x2D];
    /* 0x214 */ s16 unk_214[0x2D];
    /* 0x26E */ u8 pad_26E[0x1];
    /* 0x26F */ u8 unk_26F;
    /* 0x270 */ u8 pad_270[0x1];
    /* 0x271 */ u8 unk_271;
    /* 0x272 */ u8 pad_272[0x4];
};
struct unk_007E {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ u8 pad_02[0x7C];
};
struct unk_02BE {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ u8 pad_002[0x2BC];
};
struct unk_02BE_015 {
    /* 0x000 */ u8 unk_000;
    /* 0x001 */ u8 pad_001[0x2BD];
};
extern struct unk_0276 D_00160FD8[];
extern struct unk_007E D_00128618[];
extern struct unk_02BE D_000D942E[];
extern struct unk_02BE_015 D_000D9443[];
extern struct unk_0276 *D_00182AD4[];
extern s16 D_00183A40;
extern s16 D_000D4E28;
extern u8 D_000D5060;
extern char *strcpy(char *dst, const char *src);
extern char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)
extern char *func_00063800(int a, int b);
extern int func_0002B320(char *text, int a, int b, int c, int d);
extern int func_00051250(struct unk_0276 *p);
extern void func_00058930(s16 index);
extern void func_00058EB0(struct unk_0276 *p);
extern void func_00059530(struct unk_0276 *p);
extern s16 func_0005EA00(struct unk_0276 *p);
extern void func_0003C620(struct unk_0276 *p);
extern void func_000596A0(s16 index);

/* EAX is unused at ret, so void is a guess. */
void func_000586C0(s16 index)
{
    char text[120];
    struct unk_0276 *p;

    p = &D_00160FD8[index];
    if (p->unk_168 > p->unk_12E && p->unk_12E >= D_00128618[p->unk_004].unk_00) {
        p->unk_16A = 1;
        if (p->unk_12C == 0 && D_000D5060 == 0) {
            p->unk_102 = p->unk_100;
            if (p->unk_10A == -1 && D_000D9443[p->unk_02E].unk_000 != 0) {
                if (p->unk_0CF != 0 || p->unk_0D0 != D_000D942E[p->unk_02E].unk_000) {
                    strcpy(text, func_00063800(0x18, 0x22));
                    strcat(text, p->unk_006);
                    func_0002B320(text, p->unk_030, p->unk_032, -1, 6);
                }
                func_00051250(p);
            }
        }
    }
    if (p->unk_002 != -1) {
        if (D_000D4E28 != 9 || p != D_00182AD4[D_00183A40]) {
            func_00058930(index);
        }
        if (D_000D4E28 != 9 || p != D_00182AD4[D_00183A40]) {
            if (p->unk_12E >= D_00128618[p->unk_004].unk_00 || p->unk_12C != 1) {
                func_00058EB0(p);
            }
        }
        if (p->unk_10A == -1) {
            func_00059530(p);
            if (p->unk_162 != 0 && p->unk_162 > p->unk_12E * 15 / 100
                && p->unk_12E >= D_00128618[p->unk_004].unk_00) {
                if (func_0005EA00(p) != 0) {
                    func_0003C620(p);
                }
            }
            p->unk_162 = 0;
            if (D_000D4E28 != 9 || p != D_00182AD4[D_00183A40]) {
                func_000596A0(index);
            }
        }
    }
}

INCLUDE_ASM(func_00058930);
INCLUDE_ASM(func_00058EB0);
struct unk_0018 {
    /* 0x00 */ u8 unk_00;
    /* 0x01 */ u8 pad_01[0x17];
};
struct unk_0022 {
    /* 0x000 */ s16 unk_00;
    /* 0x002 */ u8 pad_002[0xA];
    /* 0x00C */ s16 unk_0C;
    /* 0x00E */ u8 pad_00E[0x14];
};
extern struct unk_0018 D_001296A5[];
extern struct unk_0022 D_00129B48[];
extern struct unk_0022 D_00129B54[];
extern struct unk_0276 D_00160FDA[];
extern struct unk_0276 D_00161104[];
extern s16 func_000922B0(s16 a, s16 b);
extern s16 func_00038A50(s16 a, s16 b, s16 c, s16 d, int e, int f);

void func_00059530(struct unk_0276 *p)
{
    struct unk_015E *q;
    s16 i;
    s16 best;
    s16 best_dist;
    s16 j;
    s16 dist;
    int slot;

    p->unk_164 = -1;
    best = -1;
    for (i = 0; i < 4; i++) {
        slot = p->unk_11A[i];
        if (slot != -1
            && D_00129B54[D_001296A5[p->unk_18D[slot]].unk_00].unk_00 != 0) {
            q = rec15e_table;
            for (j = 0; j < 50; j++, q++) {
                if (q->id != -1 && D_00129B48[q->id].unk_00 != 0 && q->unk_13A != -1
                    && D_00160FDA[q->unk_13A].unk_000 != -1
                    && func_000922B0(D_00161104[q->unk_13A].unk_000, p->unk_12C) != 0) {
                    dist = func_00038A50(p->unk_114, p->unk_116, p->unk_118,
                                         q->unk_006[q->unk_132], q->unk_06A[q->unk_132],
                                         q->unk_0CE[q->unk_132]);
                    if (best == -1 || dist < best_dist) {
                        best_dist = dist;
                        best = j;
                    }
                }
            }
        }
    }
    if (best != -1) {
        p->unk_164 = best;
    }
}

INCLUDE_ASM(func_000596A0);
INCLUDE_ASM(func_00059AA0);
struct unk_0018_s16 {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ u8 pad_02[0x16];
};
extern struct unk_0018_s16 D_001296AC[];
extern struct unk_0018_s16 D_001296B6[];
extern u8 D_0012D8E2[][0x94];
extern u8 D_0012D8E3[][0x94];
extern u8 D_0012D905[][0x94];
extern void func_0005B2C0(int index, int target, int slot);
extern u16 func_0005CD00(int range);
extern void func_0005A5A0(s16 index, s16 target, s16 slot);
extern void func_00059E20(s16 index, s16 target, s16 slot);
extern void func_0005DAA0(struct unk_0276 *p);

void func_00059B70(s16 index)
{
    struct unk_0276 *p;
    struct unk_0276 *q;
    s16 found;
    s16 i;
    s16 type;
    s16 ok;
    s16 empty;

    found = 0;
    p = &D_00160FD8[index];
    if (p->unk_271 == 0 && p->unk_12E >= D_00128618[p->unk_004].unk_00
        && D_0012D8E2[p->unk_166][0] != 0 && p->unk_26F == 0) {
        for (i = 0; i < 3; i++) {
            if (p->unk_11A[i] == -1) {
                continue;
            }
            empty = D_001296AC[p->unk_18D[p->unk_11A[i]]].unk_00 == -1;
            if (p->unk_1BA[p->unk_11A[i]] == 0 && empty == 0) {
                continue;
            }
            found = 1;
            if (p->unk_120[i] == 0 && p->unk_126[i] != 0
                && p->unk_214[p->unk_11A[i]] < D_001296B6[p->unk_18D[p->unk_11A[i]]].unk_00) {
                type = D_001296A5[p->unk_18D[p->unk_11A[i]]].unk_00;
                if (D_00129B54[D_001296A5[p->unk_18D[p->unk_11A[i]]].unk_00].unk_00 != 0) {
                    if (p->unk_164 != -1 && rec15e_table[p->unk_164].id != -1) {
                        func_0005B2C0(index, p->unk_164, i);
                    }
                } else if ((p->unk_15C == 1 || p->unk_15C == 4) && p->unk_15A != -1
                           && (p->unk_158 == -1 || func_0005CD00(100) < 50)) {
                    ok = 1;
                    if (type == 0xE) {
                        ok = 0;
                    }
                    if (ok != 0) {
                        func_0005A5A0(index, p->unk_15A, i);
                    }
                } else if (p->unk_158 != -1) {
                    q = &D_00160FD8[p->unk_158];
                    if (q->unk_002 != -1
                        && (D_0012D8E3[p->unk_166][q->unk_004] != 0 || q->unk_004 == 0x21)) {
                        func_00059E20(index, p->unk_158, i);
                    }
                }
            }
        }
        if (found == 0 && D_0012D905[p->unk_166][0] != 0
            && p->unk_12C != 0 && p->unk_12C != 1) {
            p->unk_166 = 0;
            func_0005DAA0(p);
        }
    }
}




/* The same records, seen from their byte at 0x15 (D_000D9443). */
