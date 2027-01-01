/*
 * src/ufo2p/u_000a7520.c: translation unit u_000a7520 of UFO2P.EXE, 0x000A7520..0x000A83F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a7520`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0010b {
    /* 0x00 */ s8 v;
    /* 0x01 */ u8 pad_01[0x0F];
};
struct unk_0010 {
    /* 0x00 */ s32 v;
    /* 0x04 */ u8 pad_04[0x0C];
};
struct unk_0032 {
    /* 0x00 */ s32 v;
    /* 0x04 */ u8 pad_04[0x2E];
};
extern struct unk_0010b D_0014166A[];
extern struct unk_0010 D_0014166C[];
extern struct unk_0010 D_00141670[];
extern struct unk_0010 D_00141674[];
extern struct unk_0032 D_000DE692[];

INCLUDE_ASM(func_000A75E0);

struct unk_00CE {
    /* 0x00 */ u8 pad_00[0x23];
    /* 0x23 */ u8 field_23;
    /* 0x24 */ s16 field_24;
    /* 0x26 */ u8 pad_26[0x23];
    /* 0x49 */ u8 field_49;
    /* 0x4A */ u8 field_4a;
    /* 0x4B */ u8 field_4b;
    /* 0x4C */ u8 pad_4c[0x7A];
    /* 0xC6 */ s16 field_c6;
    /* 0xC8 */ u8 pad_c8[6];
}; /* size: 0xCE */
struct unk_0024 {
    /* 0x00 */ u8 pad_00[0x20];
    /* 0x20 */ s32 field_20;
}; /* size: at least 0x24 */
struct unk_bar {
    /* 0x00 */ struct unk_0024 *field_00;
    /* 0x04 */ struct unk_0024 *field_04;
    /* 0x08 */ s32 field_08;
    /* 0x0C */ s32 field_0c;
}; /* size: at least 0x10 */
struct unk_0014 {
    /* 0x00 */ s32 field_00;
    /* 0x04 */ s32 field_04;
    /* 0x08 */ s32 field_08;
    /* 0x0C */ s32 field_0c;
    /* 0x10 */ s32 field_10;
}; /* size: at least 0x14 */
extern struct unk_00CE slot_table_records[];
extern struct unk_00CE slot_table[];
extern u8 D_0012EFEC;
extern s16 D_00183ADA;
extern int D_0012EFD8[]; /* D_0012EFDC seen from index 1 */
extern int D_0012EFDC[];
extern struct unk_bar *D_0012EFD4;
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern s16 D_000D4D12;
extern char D_000D338C[];
extern char D_000D3390[];
extern char D_000D3398[];
extern char D_001C3252[];
extern int *D_00182D5C;
extern struct unk_0014 *D_00182D78;
int func_000AB6D0(struct unk_00CE *p);
void func_000181A6(int x1, int y1, int x2, int y2);
signed char func_000B7800(char *s);
struct unk_0024 *func_0002E640(int x1, int y1, int x2, int y2, int *e, int *f, int g, void (*h)(void), int i);
struct unk_bar *func_0002F7F0(struct unk_0024 *a, struct unk_0024 *b, int *c, int d, int e, int *f);
void func_0002F720(void);
void func_00027020(char *s, int color, short x, short y, int font);
void func_0004EE50(struct unk_00CE *p, int x, int y, int d);
char *func_00063800(int a, int b);
int sprintf(char *buf, const char *fmt, ...);

void func_000A7FF0(int arg)
{
    struct unk_00CE *p;
    int count;
    int scroll;
    int n;
    int pos;
    int y;
    struct unk_0024 *first;
    struct unk_0024 *second;

    count = 0;
    for (p = slot_table_records; p < slot_table; p++) {
        if (func_000AB6D0(p) && p->field_23 == D_0012EFEC && p->field_24 == D_00183ADA && p->field_c6 == -1) {
            count++;
        }
    }
    scroll = (count - 6) * 47 > 0 ? (count - 6) * 47 : 0;
    scroll = D_0012EFD8[D_0012EFEC] * 16 < scroll ? D_0012EFD8[D_0012EFEC] * 16 : scroll;
    if (arg) {
        D_000D4CD6 = 161;
        D_000D4CDA = 183;
        D_000D4CD8 = 168;
        D_000D4CDC = 470;
        func_000181A6(161, 168, 183, 470);
        if (D_0012EFD4) {
            D_0012EFD4->field_00->field_20 = 0;
            D_0012EFD4->field_04->field_20 = 0;
            D_0012EFD4->field_0c = 0;
        }
        n = count * 47 - 293 > 0 ? count * 47 - 293 : 0;
        if (n > 0) {
            n = n / 16 + 1;
        }
        D_0012EFD8[D_0012EFEC] = n > D_0012EFD8[D_0012EFEC] ? D_0012EFD8[D_0012EFEC] : n;
        first = func_0002E640(161, 168, 183, 192, 0, D_00182D5C + D_00182D78->field_04, func_000B7800(D_000D338C), 0, 0);
        second = func_0002E640(161, 449, 183, 470, 0, D_00182D5C + D_00182D78->field_00, func_000B7800(D_000D3390), 0, 0);
        D_0012EFD4 = func_0002F7F0(first, second, D_00182D5C + D_00182D78->field_10, 0, n, &D_0012EFDC[D_0012EFEC - 1]);
    } else {
        func_0002F720();
    }
    D_000D4CD6 = 18;
    D_000D4CDA = 150;
    D_000D4CD8 = 172;
    D_000D4CDC = 465;
    func_000181A6(18, 172, 150, 465);
    D_000D4CD6 = 18;
    D_000D4CDA = 184;
    D_000D4CD8 = 172;
    D_000D4CDC = 465;
    pos = 0;
    for (p = slot_table_records; p < slot_table; p++) {
        if (func_000AB6D0(p) && p->field_23 == D_0012EFEC && p->field_24 == D_00183ADA && p->field_c6 == -1) {
            if (pos + 47 > scroll && pos < scroll + 293) {
                y = pos + 172 - scroll;
                D_000D4D12 = 150;
                func_00027020((char *)p, 0, 60, y + 6, 0);
                func_0004EE50(p, 20, y + 11, -1);
                switch (D_0012EFEC) {
                case 1:
                    sprintf(D_001C3252, D_000D3398, func_00063800(37, 344), p->field_49);
                    break;
                case 3:
                    sprintf(D_001C3252, D_000D3398, func_00063800(37, 344), p->field_4a);
                    break;
                case 2:
                    sprintf(D_001C3252, D_000D3398, func_00063800(37, 344), p->field_4b);
                    break;
                }
                func_00027020(D_001C3252, 0, 60, y + 34, 0);
            }
            pos += 47;
        }
    }
}

/* Defined last: the compiler pads a function that another one follows, and this row has no
 * room for the padding. */
s32 func_000A7520(s32 idx)
{
    s32 x;
    s32 q;

    x = D_000DE692[D_0014166A[idx].v].v * (D_00141670[idx].v + D_0014166C[idx].v);
    q = D_00141670[idx].v * D_000DE692[D_0014166A[idx].v].v + D_00141674[idx].v;
    if (x != 0) {
        return (q * 200 + x) / (x * 2);
    }
    return 100;
}

 /* size: 0x10 */

 /* size: 0x10 */

 /* size: 0x32 */
