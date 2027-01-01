/*
 * src/tacp/u_000b1b70.c: translation unit u_000b1b70 of TACP.EXE, 0x000B1B70..0x000B1DE0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b1b70`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B1B70);

/* One record of tacrec_table; only the fields func_000B1C70 touches are named. */
struct unk_049C {
    /* 0x000 */ u8 pad_000[6];
    /* 0x006 */ char field_6[0x1A];
    /* 0x020 */ s16 field_20;
    /* 0x022 */ s16 pad_022;
    /* 0x024 */ s16 field_24;
    /* 0x026 */ u8 pad_026[0x4C];
    /* 0x072 */ u8 field_72;
    /* 0x073 */ u8 pad_073[9];
    /* 0x07C */ u8 field_7C;
    /* 0x07D */ u8 field_7D;
    /* 0x07E */ u8 field_7E;
    /* 0x07F */ u8 pad_07F[0x2B];
    /* 0x0AA */ s16 field_AA;
    /* 0x0AC */ s16 field_AC;
    /* 0x0AE */ s16 field_AE;
    /* 0x0B0 */ u8 pad_0B0[0x28];
    /* 0x0D8 */ s16 field_D8;
    /* 0x0DA */ s16 field_DA;
    /* 0x0DC */ s16 field_DC;
    /* 0x0DE */ u8 pad_0DE[0x136];
    /* 0x214 */ s16 field_214;
    /* 0x216 */ s16 field_216;
    /* 0x218 */ s16 field_218;
    /* 0x21A */ u8 pad_21A[8];
    /* 0x222 */ s16 field_222;
    /* 0x224 */ s16 pad_224;
    /* 0x226 */ s16 field_226;
    /* 0x228 */ u8 pad_228[0x6E];
    /* 0x296 */ s16 field_296;
    /* 0x298 */ u8 pad_298[0x1D4];
    /* 0x46C */ u8 field_46C;
    /* 0x46D */ u8 pad_46D[0x2F];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern s16 D_000E6D60;
extern s16 D_000E6D62;
extern s16 D_000E6D64;
extern u8 D_000E6D66;
extern char D_000E4C28[];

char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)

void func_00037400(char *a, s8 b, s8 c, s8 d, int e, int f);
void func_0004F0E0(struct unk_049C *p, int a, int b, int c);
void func_0004F280(int index);
char *func_0005B360(u16 idx, u16 count);
void func_0008E420(struct unk_049C *p);

/* void: EAX is only a leftover at ret */
void func_000B1C70(s16 index)
{
    struct unk_049C *p;

    p = &tacrec_table[index];
    switch (p->field_7C) {
    case 1:
        break;
    case 2:
        break;
    case 3:
        p->field_296 = -1;
        break;
    case 4:
        if (p->field_AA != p->field_214 || p->field_AC != p->field_216 ||
            p->field_AE != p->field_218) {
            func_0004F280(index);
        }
        func_0004F0E0(p, p->field_D8, p->field_DA, p->field_DC);
        break;
    }
    p->field_222 = p->field_7D;
    p->field_226 = p->field_7E;
    p->field_72 += 20;
    p->field_7C = 0;
    if ((p->field_24 == D_000E6D64 || D_000E6D66 != 0) && p->field_46C == 0) {
        func_0008E420(p);
    }
    if (p->field_20 == D_000E6D60 && p->field_24 == D_000E6D62) {
        strcpy(D_000E4C28, func_0005B360(0x18, 0xc));
        strcat(D_000E4C28, p->field_6);
        func_00037400(D_000E4C28, p->field_AA, p->field_AC, p->field_AE, -1, 0xc);
    }
}
