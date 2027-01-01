/*
 * src/ufo2p/u_000477b0.c: translation unit u_000477b0 of UFO2P.EXE, 0x000477B0..0x00048D30 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000477b0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000477B0);
INCLUDE_ASM(func_000477F0);
struct cell_487a0 {
    char *src;
    u32 val;
};
extern struct cell_487a0 *D_00182CAC;
extern int D_000E0CCC;
extern u8 D_000D4D40;
extern int D_000D5054;
extern int D_000E12F0;
extern s16 D_00183A22[];
int func_00041F30(void);
void func_00048250(s16 rows);
void func_000483A0(s16 rows);
void func_000484F0(s16 rows);
void func_00048640(int rows);
void func_00049FC0(void);
void func_00047FB0(void);
void func_00049A80(void);
void func_0001695B(void);
void func_00048860(void);
void func_000496F0(void);
void func_000488E0(void);
void func_000498C0(void);
void func_00049070(void);
void func_00049400(void);
void func_00048D30(void);
void func_00047D70(void);
void func_00049E30(int);
void func_00046800(void);
void func_000B5E30(void);
void func_000B5FD0(void);
extern u16 (*D_00182DFC)[100];

void func_000480B0(u8 layers)
{
    u16 n;

    n = func_00041F30();
    while (n != 0) {
        switch (n) {
        case 9:
            func_00048250(layers);
            break;
        case 3:
            func_000484F0(layers);
            break;
        case 1:
            func_00048250(layers);
            func_000484F0(layers);
            break;
        case 6:
            func_000483A0(layers);
            break;
        case 2:
            func_000483A0(layers);
            func_000484F0(layers);
            break;
        case 12:
            func_00048640(layers);
            break;
        case 8:
            func_00048640(layers);
            func_00048250(layers);
            break;
        case 4:
            func_000483A0(layers);
            func_00048640(layers);
            break;
        }
        if (D_000E0CCC != 0) {
            func_00049FC0();
        }
        if (D_000D4D40 != 0) {
            func_00047FB0();
            func_00049A80();
            func_0001695B();
            D_00182CAC--;
            while (D_00182CAC->src != 0) {
                *(u32 *)D_00182CAC->src = D_00182CAC->val;
                D_00182CAC--;
            }
            D_00182CAC++;
            func_00046800();
        } else {
            func_00048860();
            func_000496F0();
            func_000488E0();
            func_000498C0();
            func_00049070();
            func_00049400();
            func_00048D30();
            func_00047FB0();
            func_00049A80();
            func_00047D70();
            if (D_000D5054 == 10) {
                func_00049E30(D_00183A22[D_000E12F0]);
            }
            func_0001695B();
            D_00182CAC--;
            while (D_00182CAC->src != 0) {
                *(u32 *)D_00182CAC->src = D_00182CAC->val;
                D_00182CAC--;
            }
            D_00182CAC++;
            func_00046800();
        }
        func_000B5E30();
        func_000B5FD0();
        n = func_00041F30();
    }
}
#include "common.h"

struct tile_483a0 {
    s16 sprite;
    u8 pad[50];
};

extern s16 D_000D4D74;
extern s16 D_000D4D72;
extern struct tile_483a0 D_0015309A[];
extern int *D_00182D68;
extern int D_000E7188;
extern char *D_00182DB4;
void func_00017C79(void);
void func_00017C17(void);
void func_00017D0B(void);
void func_00016F2B(char *, int, int);

extern u8 D_000D5060;

struct unk_0276 {
    /* 0x000 */ u8 pad_000[2];
    /* 0x002 */ s16 type;
    /* 0x004 */ u8 pad_004[0x2c];
    /* 0x030 */ s16 x;
    /* 0x032 */ s16 y;
    /* 0x034 */ u8 pad_034[0xc];
    /* 0x040 */ s16 width;
    /* 0x042 */ s16 height;
    /* 0x044 */ u8 pad_044[0x24];
    /* 0x068 */ s16 sprite;
    /* 0x06a */ u8 pad_06a[0xa0];
    /* 0x10a */ s16 state;
    /* 0x10c */ u8 pad_10c[0x20];
    /* 0x12c */ s16 owner;
    /* 0x12e */ u8 pad_12e[0x46];
    /* 0x174 */ u8 layer;
    /* 0x175 */ u8 pad_175[0x101];
}; /* size: 0x276 */
extern struct unk_0276 D_00160FD8[];
u8 func_00092270(int, int);
void func_000487A0(char *p1, u16 p2, u16 p3);

void func_00047D70(void)
{
    struct unk_0276 *p;
    s16 sprite, i, row, col, x, y;

    p = D_00160FD8;
    for (i = 0; i < 80; i++, p++) {
        if (p->type != -1 && p->layer == D_000D5060 &&
            (p->owner == 0 || p->state == -1) &&
            p->x + p->width > D_000D4D72 && p->x < D_000D4D72 + 80 &&
            p->y + p->height > D_000D4D74 && p->y < D_000D4D74 + 44) {
            x = (p->x - D_000D4D72) * 8;
            y = (p->y - D_000D4D74) * 8;
            if (p->type == 0) sprite = 0x220;
            else if (p->width > 1) sprite = 0x221;
            else sprite = p->sprite + 0x225;
            if (p->owner == 0) sprite += 14;
            else if (!func_00092270(p->owner, 0) && !func_00092270(0, p->owner)) sprite += 28;
            for (row = 0; row < p->height; row++) {
                for (col = 0; col < p->width; col++) {
                    if (x >= 0 && x < 640 && y >= 0 && y < 352) {
                        int offset;
                        offset = sprite * 4;
                        ((void (*)(char *, int, int))func_000487A0)(D_00182DB4 + *(int *)((char *)D_00182D68 + offset), x, y);
                    }
                    x += 8;
                    sprite++;
                }
                y += 8;
                x -= p->width * 8;
            }
        }
    }
}

void func_00047B70(u8 layers)
{
    s16 k;
    s16 row;
    s16 col;
    u16 *p;
    s16 s;

    p = *D_00182DFC + D_000D4D72 + D_000D4D74 * 100;
    D_000E7188 = D_000D5060 == 0 ? 0x1c5 : 5;
    for (k = 0; k < layers; k++) {
        for (row = D_000D4D74; row < D_000D4D74 + 44; row++) {
            for (col = D_000D4D72; col < D_000D4D72 + 80; col++, p++) {
                if (col < 100 && row < 100 && col >= 0 && row >= 0) {
                    if (*p != 0) {
                        s = D_0015309A[*p].sprite;
                        if (s != 0) {
                            func_00016F2B(D_00182DB4 + D_00182D68[s], (u16)((col - D_000D4D72) * 8), (u16)((row - D_000D4D74) * 8));
                        }
                    }
                } else if (k == 0) {
                    if (col == 120 || col == -20 || row == 120 || row == -20) {
                        func_00016F2B(D_00182DB4 + D_00182D68[D_000E7188], (u16)((col - D_000D4D72) * 8), (u16)((row - D_000D4D74) * 8));
                    } else {
                        func_00016F2B(D_00182DB4 + D_00182D68[D_000E7188], (u16)((col - D_000D4D72) * 8), (u16)((row - D_000D4D74) * 8));
                    }
                }
            }
            p += 20;
        }
        p += 5600;
    }
    if (D_000E0CCC != 0) {
        func_00049FC0();
    }
}

void func_00048250(s16 rows)
{
    s16 j;
    s16 col;
    u16 x;
    u16 *p;
    s16 s;

    if (D_000D4D74 > -38) {
        D_000D4D74--;
        func_00017C17();
        p = &D_00182DFC[D_000D4D74][D_000D4D72];
        for (j = 0; j < rows; j++) {
            for (col = D_000D4D72, x = 0; col < D_000D4D72 + 80; col++, p++, x += 8) {
                if (col < 100 && D_000D4D74 < 100 && col >= 0 && D_000D4D74 >= 0) {
                    if (*p != 0) {
                        s = D_0015309A[*p].sprite;
                        if (s != 0) {
                            func_00016F2B(D_00182DB4 + D_00182D68[s], x, 0);
                        }
                    }
                } else if (j == 0) {
                    func_00016F2B(D_00182DB4 + D_00182D68[D_000E7188], x, 0);
                }
            }
            p += 9920;
        }
    }
}

void func_000483A0(s16 rows)
{
    s16 j;
    s16 col;
    u16 x;
    u16 *p;
    s16 s;

    if (D_000D4D74 < 99) {
        D_000D4D74++;
        func_00017C79();
        p = &D_00182DFC[D_000D4D74 + 43][D_000D4D72];
        for (j = 0; j < rows; j++) {
            for (col = D_000D4D72, x = 0; col < D_000D4D72 + 80; col++, p++, x += 8) {
                if (col < 100 && D_000D4D74 + 43 < 100 && col >= 0 && D_000D4D74 + 43 >= 0) {
                    if (*p != 0) {
                        s = D_0015309A[*p].sprite;
                        if (s != 0) {
                            func_00016F2B(D_00182DB4 + D_00182D68[s], x, 344);
                        }
                    }
                } else if (j == 0) {
                    func_00016F2B(D_00182DB4 + D_00182D68[D_000E7188], x, 344);
                }
            }
            p += 9920;
        }
    }
}

void func_00017CC3(void);

void func_000484F0(s16 rows)
{
    s16 j;
    s16 row;
    u16 x;
    u16 *p;
    s16 s;

    if (D_000D4D72 < 81) {
        D_000D4D72++;
        func_00017CC3();
        p = *D_00182DFC + D_000D4D72 + 79 + D_000D4D74 * 100;
        for (j = 0; j < rows; j++) {
            for (row = D_000D4D74, x = 0; row < D_000D4D74 + 44; row++, p += 100, x += 8) {
                if (row < 100 && D_000D4D72 + 79 < 100 && row >= 0 && D_000D4D72 + 79 >= 0) {
                    if (*p != 0) {
                        s = D_0015309A[*p].sprite;
                        if (s != 0) {
                            func_00016F2B(D_00182DB4 + D_00182D68[s], 632, x);
                        }
                    }
                } else if (j == 0) {
                    func_00016F2B(D_00182DB4 + D_00182D68[D_000E7188], 632, x);
                }
            }
            p += 5600;
        }
    }
}
void func_00048640(int rows)
{
    s16 j;
    s16 row;
    u16 *p;
    s16 s;

    if (D_000D4D72 > -56) {
        D_000D4D72--;
        func_00017D0B();
        p = *D_00182DFC + D_000D4D72 + D_000D4D74 * 100;
        for (j = 0; j < rows; j++) {
            for (row = D_000D4D74; row < D_000D4D74 + 44; row++, p += 100) {
                if (row < 100 && D_000D4D72 < 100 && row >= 0 && D_000D4D72 >= 0) {
                    if (*p != 0) {
                        s = D_0015309A[*p].sprite;
                        if (s != 0) {
                            func_00016F2B(D_00182DB4 + D_00182D68[s], 0, (u16)((row - D_000D4D74) * 8));
                        }
                    }
                } else if (j == 0) {
                    func_00016F2B(D_00182DB4 + D_00182D68[D_000E7188], 0, (u16)((row - D_000D4D74) * 8));
                }
            }
            p += 5600;
        }
    }
}
extern char *D_00182DEC;

void func_000487A0(char *p1, u16 p2, u16 p3)
{
    char *src;
    s16 i;
    s16 j;

    src = D_00182DEC + (((s16)p2 >> 2) * 4) + (s16)p3 * 0x280;
    for (i = 0; i < 8; i++) {
        for (j = 0; j < 2; j++) {
            D_00182CAC->src = src;
            D_00182CAC->val = *(u32 *)src;
            D_00182CAC++;
            src += 4;
        }
        src += 0x278;
    }
    func_00016F2B(p1, p2, p3);
}
INCLUDE_ASM(func_00048830);

int func_00046400(int, int, int, int, int);

void func_00048860(void)
{
    func_00046400(244, 180, 324, 100, 115);
    func_00046400(324, 100, 412, 188, 115);
    func_00046400(412, 188, 332, 268, 115);
    func_00046400(332, 268, 244, 180, 115);
    return;
}

INCLUDE_ASM(func_000488E0);
INCLUDE_ASM(func_00048A10);

struct unk_02D4 {
    /* 0x000 */ u8 pad_000[4];
    /* 0x004 */ s16 x[10];
    /* 0x018 */ s16 y[10];
    /* 0x02c */ u8 pad_02c[0x14];
    /* 0x040 */ s16 kind[10];
    /* 0x054 */ u8 pad_054[0x280];
}; /* size: 0x2D4 */
extern struct unk_02D4 D_001439E0[];
extern s16 D_000E717C[];
extern s16 D_000E7184;

/*
 * Last in the unit: the original row is followed by an unaligned jump table (0x00048074), and
 * wcc386 pads a function to 16 bytes when another one follows it in the file.
 * void: EAX only holds a leftover value at ret.
 */
void func_00047FB0(void)
{
    struct unk_02D4 *p;
    s16 i, x, y, sprite;

    p = &D_001439E0[D_000D5060];
    for (i = 0; i < 10; i++) {
        if (p->kind[i] != -1) {
            x = p->x[i] - D_000D4D72;
            y = p->y[i] - D_000D4D74;
            if (x >= 0 && x < 80 && y >= 0 && y < 44) {
                sprite = D_000E717C[D_000E7184];
                ((void (*)(char *, s16, s16))func_000487A0)(D_00182DB4 + D_00182D68[sprite], x * 8, y * 8);
            }
        }
    }
}
