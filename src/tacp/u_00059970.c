/*
 * src/tacp/u_00059970.c: translation unit u_00059970 of TACP.EXE, 0x00059970..0x0005A430 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00059970`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_049C {
    /* 0x000 */ u8 data[0x49C];
};
struct unk_015E {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ s16 unk_002;
    /* 0x004 */ s16 unk_004;
    /* 0x006 */ s16 unk_006;
    /* 0x008 */ u8 pad_008[0x62];
    /* 0x06A */ s16 unk_06A;
    /* 0x06C */ u8 pad_06C[0x62];
    /* 0x0CE */ s16 unk_0CE;
    /* 0x0D0 */ u8 pad_0D0[0x62];
    /* 0x132 */ s16 unk_132;
    /* 0x134 */ s16 unk_134;
    /* 0x136 */ s16 unk_136;
    /* 0x138 */ s16 unk_138;
    /* 0x13A */ s16 unk_13A;
    /* 0x13C */ s16 unk_13C;
    /* 0x13E */ s16 unk_13E;
    /* 0x140 */ s16 unk_140;
    /* 0x142 */ s16 unk_142;
    /* 0x144 */ s16 unk_144;
    /* 0x146 */ s16 unk_146;
    /* 0x148 */ s16 unk_148;
    /* 0x14A */ s16 unk_14A;
    /* 0x14C */ s16 unk_14C;
    /* 0x14E */ s16 unk_14E;
    /* 0x150 */ s16 unk_150;
    /* 0x152 */ s16 unk_152;
    /* 0x154 */ s16 unk_154;
    /* 0x156 */ s16 unk_156;
    /* 0x158 */ s16 unk_158;
    /* 0x15A */ struct unk_049C *unk_15A;
};
struct unk_0026 {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ u8 pad_02[0x24];
};
struct unk_015E *func_0005C9E0(void);
u16 func_0001F080(int a);
void func_0001ED10(int a, int b, int c, int d);
void func_0001EF90(int a, int b, int c, int d, int e, int f);
extern struct unk_0026 D_002B1EF4[];
extern struct unk_0026 D_002B1EF6[];
extern struct unk_0026 D_002B1EFE[];
extern struct unk_049C tacrec_table[];
extern s16 D_000E6CA0;
extern s16 D_000E6CA2;
extern s16 D_000E6CA4;
extern s16 D_000E6CA6;
extern s16 D_000E6CA8;
extern s16 D_000E6CAA;
extern s16 D_000E6CAC;
extern s16 D_000E6CAE;
extern s16 D_000E6CB0;
extern s16 D_000E6CB2;
extern s16 D_000E6CB4;
extern s16 D_000E6CBA;
extern s16 D_000E6CBC;
extern s16 D_000E6CBE;

/* void: EAX is not set at ret. */
void func_00059970(s16 kind, s16 b, s16 c, s16 d, s16 rec)
{
    struct unk_015E *p;
    s16 x;
    s16 y;
    s16 z;

    if (kind >= 0 && kind < 0x2C) {
        p = func_0005C9E0();
        if (p != 0) {
            x = func_0001F080(0xD8);
            y = func_0001F080(0xD8);
            z = func_0001F080(0x168);
            func_0001ED10(0x78, 0x78, x, y);
            func_0001EF90(0x78, 0x78, 200, x, y, z);
            p->unk_000 = kind;
            p->unk_13A = -1;
            p->unk_002 = D_002B1EF6[kind].unk_00;
            p->unk_004 = D_002B1EF4[kind].unk_00;
            p->unk_006 = b;
            p->unk_06A = c;
            p->unk_0CE = d;
            p->unk_132 = 0;
            p->unk_134 = 1;
            p->unk_136 = D_002B1EFE[kind].unk_00;
            p->unk_138 = 0;
            p->unk_158 = 0;
            if (rec != -1) {
                p->unk_15A = &tacrec_table[rec];
            } else {
                p->unk_15A = 0;
            }
            p->unk_13C = D_000E6CBA;
            p->unk_13E = D_000E6CBC;
            p->unk_140 = D_000E6CBE;
            p->unk_142 = D_000E6CA0;
            p->unk_144 = D_000E6CA2;
            p->unk_146 = D_000E6CA4;
            p->unk_148 = D_000E6CA6;
            p->unk_14A = D_000E6CB4;
            p->unk_14C = D_000E6CB2;
            p->unk_14E = D_000E6CB0;
            p->unk_150 = D_000E6CAC;
            p->unk_152 = D_000E6CAE;
            p->unk_154 = D_000E6CA8;
            p->unk_156 = D_000E6CAA;
        }
    }
}

INCLUDE_ASM(func_00059B80);
INCLUDE_ASM(func_00059EA0);
INCLUDE_ASM(func_0005A010);
INCLUDE_ASM(func_0005A1B0);
INCLUDE_ASM(func_0005A3C0);

/* One 0x49C-byte record of tacrec_table. */
 /* size: 0x49C */

/* The pool record func_0005C9E0 returns. */
 /* size: 0x15E */

/* One s16 column of the table indexed by the record's kind (row stride 0x26). */
 /* size: 0x26 */


 /* the same rows, from +0x02 */
 /* the same rows, from +0x0A */
