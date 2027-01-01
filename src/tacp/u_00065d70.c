/*
 * src/tacp/u_00065d70.c: translation unit u_00065d70 of TACP.EXE, 0x00065D70..0x00067110 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00065d70`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00065D70);
INCLUDE_ASM(func_00066BA0);
struct unk_049C {
    /* 0x000 */ s16 unk_00;
    /* 0x002 */ u8 pad_002[0x1E];
    /* 0x020 */ s16 unk_20;
    /* 0x022 */ u8 pad_022[0x2];
    /* 0x024 */ s16 unk_24;
    /* 0x026 */ u8 pad_026[0x3E];
    /* 0x064 */ s16 unk_64;
    /* 0x066 */ u8 pad_066[0x1A];
    /* 0x080 */ s16 unk_80;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 unk_AA;
    /* 0x0AC */ s16 unk_AC;
    /* 0x0AE */ s16 unk_AE;
    /* 0x0B0 */ u8 pad_0B0[0xA];
    /* 0x0BA */ s16 unk_BA;
    /* 0x0BC */ s16 unk_BC;
    /* 0x0BE */ s16 unk_BE;
    /* 0x0C0 */ u8 pad_0C0[0xE];
    /* 0x0CE */ s16 unk_CE;
    /* 0x0D0 */ u8 pad_0D0[0x8];
    /* 0x0D8 */ s16 unk_D8;
    /* 0x0DA */ s16 unk_DA;
    /* 0x0DC */ s16 unk_DC;
    /* 0x0DE */ u8 pad_0DE[0x1A];
    /* 0x0F8 */ s16 unk_F8;
    /* 0x0FA */ u8 pad_0FA[0xC];
    /* 0x106 */ u8 unk_106;
    /* 0x107 */ u8 pad_107[0xCC];
    /* 0x1D3 */ u8 unk_1D3;
    /* 0x1D4 */ u8 pad_1D4[0x3E];
    /* 0x212 */ s16 unk_212;
    /* 0x214 */ s16 unk_214;
    /* 0x216 */ s16 unk_216;
    /* 0x218 */ s16 unk_218;
    /* 0x21A */ s16 unk_21A;
    /* 0x21C */ u8 pad_21C[0x8];
    /* 0x224 */ s16 unk_224;
    /* 0x226 */ u8 pad_226[0x2];
    /* 0x228 */ s16 unk_228;
    /* 0x22A */ s16 unk_22A;
    /* 0x22C */ u8 pad_22C[0x2C];
    /* 0x258 */ s16 unk_258;
    /* 0x25A */ u8 pad_25A[0x4];
    /* 0x25E */ u8 unk_25E[0x1C];
    /* 0x27A */ u8 unk_27A[6];
    /* 0x280 */ u8 unk_280[6];
    /* 0x286 */ u8 unk_286;
    /* 0x287 */ u8 pad_287[0x1];
    /* 0x288 */ s8 unk_288;
    /* 0x289 */ s8 unk_289;
    /* 0x28A */ u8 unk_28A;
    /* 0x28B */ u8 pad_28B[0x5];
    /* 0x290 */ s16 unk_290;
    /* 0x292 */ u8 pad_292[0xE];
    /* 0x2A0 */ s16 unk_2A0;
    /* 0x2A2 */ s16 unk_2A2;
    /* 0x2A4 */ s16 unk_2A4;
    /* 0x2A6 */ u8 unk_2A6;
    /* 0x2A7 */ u8 pad_2A7[0x1];
    /* 0x2A8 */ u8 unk_2A8;
    /* 0x2A9 */ u8 unk_2A9;
    /* 0x2AA */ u8 pad_2AA[0x1F2];
};
void func_000401C0(short idx);
void func_00040440(short idx, short x, short y, short z);
void func_00047A10(short idx);
void func_000480E0(struct unk_049C *p);
void func_0004F280(short idx);
short func_0006AD60(short idx);
extern struct unk_049C tacrec_table[];

void func_00066E10(short idx)
{
    struct unk_049C *p;

    p = &tacrec_table[idx];
    p->unk_2A6 = 0;
    p->unk_2A8 = 0;
    p->unk_2A9 = 0;
    if (p->unk_AA != p->unk_214 || p->unk_AC != p->unk_216 || p->unk_AE != p->unk_218) {
        if (p->unk_212 == 1) {
            func_00040440(idx, p->unk_214, p->unk_216, p->unk_218);
        } else if (p->unk_212 == 0) {
            func_000480E0(p);
            if (p->unk_AA == p->unk_2A0 && p->unk_AC == p->unk_2A2 && p->unk_AE == p->unk_2A4) {
                p->unk_D8 = p->unk_AA;
                p->unk_DA = p->unk_AC;
                p->unk_DC = p->unk_AE;
            }
            p->unk_1D3 = 1;
        } else if (func_0006AD60(idx)) {
            func_00047A10(idx);
        } else if (p->unk_21A == -1) {
            p->unk_212 = 1;
            func_00040440(idx, p->unk_214, p->unk_216, p->unk_218);
        } else if (tacrec_table[p->unk_21A].unk_00 == -1) {
            p->unk_212 = 1;
            func_00040440(idx, p->unk_214, p->unk_216, p->unk_218);
        } else {
            func_000401C0(idx);
        }
        p->unk_1D3 = 1;
        p->unk_106 = 1;
        func_0004F280(idx);
    }
}

INCLUDE_ASM(func_00066FD0);

/* Record of 0x49C bytes; the fields read by func_00066D30 and func_00066BF0 are named. */

u8 func_00021B30(short a, short b);
void func_00066E10(short idx);

short func_00066BA0(short idx);
short func_00066C40(short idx);
short func_00068570(short x0, short y0, short z0, short x1, short y1, short z1);
void func_0004F0E0(struct unk_049C *p, short x, short y, short z);

extern u8 D_0027A0EA;
extern u8 D_0027A0EB;
extern u8 D_0027A0EC;
extern s16 D_000E6D64;
extern u8 D_000E6D66;

/* void: EAX is only a leftover at both returns; the callers decide. */
void func_000668C0(short idx)
{
    struct unk_049C *p;
    struct unk_049C *q;
    struct unk_049C *t;
    short found;
    short ok;
    short i;
    short n;

    p = &tacrec_table[idx];
    if (D_0027A0EA != 0
        && ((D_0027A0EB != p->unk_24 || D_0027A0EC != p->unk_20
             || (p->unk_24 != D_000E6D64 && D_000E6D66 == 0)) ? 1 : 0)) {
        return;
    }
    if (p->unk_00 == 5) {
        return;
    }
    found = 0;
    if (p->unk_290 != -1) {
        q = &tacrec_table[p->unk_290];
        if (q->unk_00 != -1 && q->unk_64 > q->unk_80) {
            for (i = 0; i < 6; i++) {
                if (p->unk_280[i] != 0 && (u16)p->unk_27A[i] == (u16)p->unk_290) {
                    found = 1;
                    break;
                }
            }
            if (!found && q->unk_25E[p->unk_20] != 0) {
                if (func_00068570(p->unk_BA, p->unk_BC, p->unk_CE * 4 / 5 + p->unk_BE,
                                  q->unk_BA, q->unk_BC, q->unk_CE * 4 / 5 + q->unk_BE)) {
                    found = 1;
                }
            }
        }
    }
    if (found) {
        func_0004F0E0(p, q->unk_AA, q->unk_AC, q->unk_AE);
        return;
    }
    ok = 0;
    if (p->unk_258 != -1) {
        q = &tacrec_table[p->unk_258];
        if (q->unk_00 != -1 && q->unk_64 > q->unk_80) {
            ok = 1;
        }
    }
    if (ok) {
        func_0004F0E0(p, q->unk_AA, q->unk_AC, q->unk_AE);
        return;
    }
    if (p->unk_286 != 0 && p->unk_288 != -1) {
        q = &tacrec_table[p->unk_288];
        if (q->unk_00 != -1 && q->unk_64 > q->unk_80) {
            ok = 1;
        }
    }
    if (ok) {
        func_0004F0E0(p, q->unk_AA, q->unk_AC, q->unk_AE);
        return;
    }
    n = func_00066BA0(idx);
    if (n != -1) {
        t = &tacrec_table[n];
        func_0004F0E0(p, t->unk_AA, t->unk_AC, t->unk_AE);
        return;
    }
    n = func_00066C40(idx);
    if (n != -1) {
        t = &tacrec_table[n];
        func_0004F0E0(p, t->unk_AA, t->unk_AC, t->unk_AE);
        return;
    }
    if (p->unk_289 != -1) {
        q = &tacrec_table[p->unk_289];
        if (q->unk_00 != -1 && q->unk_64 != 0) {
            ok = 1;
        }
    }
    if (ok) {
        func_0004F0E0(p, q->unk_AA, q->unk_AC, q->unk_AE);
    }
}

/* Returns 1 when a slot with a nonzero count at 0x280 has id val at 0x27A. */
int func_00066BF0(short idx, unsigned short val)
{
    struct unk_049C *p;
    short i;
    int result;

    p = &tacrec_table[idx];
    result = 0;
    i = 0;
    do {
        if (p->unk_280[i] > 0 && (unsigned short)p->unk_27A[i] == val) {
            result = 1;
            break;
        }
        i++;
    } while (i < 6);
    return result;
}

/* Index of the record with the highest unk_280 value for id idx, or -1. */
short func_00066C40(short idx)
{
    struct unk_049C *sel;
    struct unk_049C *p;
    short i;
    short j;
    short best;
    short ret;

    ret = -1;
    best = 0;
    p = tacrec_table;
    sel = p + idx;
    for (i = 0; i < 60; i++, p++) {
        if (p->unk_00 != -1 && p->unk_64 != 0 && p->unk_64 > p->unk_80
            && p->unk_25E[sel->unk_20] != 0
            && (func_00021B30(sel->unk_20, p->unk_20) || func_00021B30(p->unk_20, sel->unk_20))) {
            for (j = 0; j < 6; j++) {
                if ((short)p->unk_280[j] > best && (short)p->unk_27A[j] == idx) {
                    ret = i;
                    best = (short)p->unk_280[j];
                }
            }
        }
    }
    return ret;
}

int func_00066D30(short idx)
{
    struct unk_049C *p;
    int ret;

    ret = 0;
    p = &tacrec_table[idx];
    if (p->unk_2A6 != 0 && p->unk_F8 == 0) {
        p->unk_2A6--;
        if (p->unk_28A != 0 && p->unk_2A8 == 0) {
            p->unk_2A6 = 0;
        }
        if (p->unk_2A6 == 0) {
            p->unk_2A8 = 0;
            p->unk_2A9 = 0;
            if (p->unk_AA != p->unk_214 || p->unk_AC != p->unk_216 || p->unk_AE != p->unk_218) {
                ret = 1;
                func_00066E10(idx);
            } else if (p->unk_224 != 0) {
                if (p->unk_22A != 0) {
                    p->unk_228 = 1;
                } else {
                    p->unk_228 = 0;
                }
            }
        }
    }
    return ret;
}
