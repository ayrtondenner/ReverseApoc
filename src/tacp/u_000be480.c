/*
 * src/tacp/u_000be480.c: translation unit u_000be480 of TACP.EXE, 0x000BE480..0x000C1380 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000be480`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000BE9C0);
INCLUDE_ASM(func_000BEC00);

/* One record of tacrec_table (stride 0x49C); only the fields the hits read are named. */
struct unk_049C {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[0x4];
    /* 0x006 */ char unk_006[0x1A];
    /* 0x020 */ s16 unk_020;
    /* 0x022 */ u8 pad_022[0x2];
    /* 0x024 */ s16 unk_024;
    /* 0x026 */ u8 pad_026[0xC];
    /* 0x032 */ s16 unk_032;
    /* 0x034 */ s16 unk_034;
    /* 0x036 */ u8 pad_036[0x24];
    /* 0x05A */ u8 unk_05A;
    /* 0x05B */ u8 pad_05B[0x9];
    /* 0x064 */ s16 unk_064;
    /* 0x066 */ u8 pad_066[0xC];
    /* 0x072 */ u8 unk_072;
    /* 0x073 */ u8 pad_073[0x9];
    /* 0x07C */ u8 unk_07C;
    /* 0x07D */ u8 unk_07D;
    /* 0x07E */ u8 pad_07E[0x2];
    /* 0x080 */ s16 unk_080;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 unk_0AA;
    /* 0x0AC */ s16 unk_0AC;
    /* 0x0AE */ s16 unk_0AE;
    /* 0x0B0 */ s32 unk_0B0;
    /* 0x0B4 */ s32 unk_0B4;
    /* 0x0B8 */ s16 unk_0B8;
    /* 0x0BA */ u8 pad_0BA[0x10];
    /* 0x0CA */ u16 unk_0CA;
    /* 0x0CC */ u16 unk_0CC;
    /* 0x0CE */ u8 pad_0CE[0x20];
    /* 0x0EE */ s16 unk_0EE;
    /* 0x0F0 */ u8 pad_0F0[0x2];
    /* 0x0F2 */ s16 unk_0F2;
    /* 0x0F4 */ s16 unk_0F4;
    /* 0x0F6 */ u8 pad_0F6[0xC];
    /* 0x102 */ s16 unk_102;
    /* 0x104 */ u8 pad_104[0x2];
    /* 0x106 */ u8 unk_106;
    /* 0x107 */ u8 pad_107[0x10D];
    /* 0x214 */ s16 unk_214;
    /* 0x216 */ s16 unk_216;
    /* 0x218 */ s16 unk_218;
    /* 0x21A */ u8 pad_21A[0x2];
    /* 0x21C */ s16 unk_21C;
    /* 0x21E */ s16 unk_21E;
    /* 0x220 */ u8 pad_220[0x2];
    /* 0x222 */ s16 unk_222;
    /* 0x224 */ u8 pad_224[0x4];
    /* 0x228 */ s16 unk_228;
    /* 0x22A */ u8 pad_22A[0x34];
    /* 0x25E */ u8 unk_25E[0x42];
    /* 0x2A0 */ s16 unk_2A0;
    /* 0x2A2 */ s16 unk_2A2;
    /* 0x2A4 */ s16 unk_2A4;
    /* 0x2A6 */ u8 pad_2A6[0x1D8];
    /* 0x47E */ u8 unk_47E;
    /* 0x47F */ u8 pad_47F[0x1D];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern int D_000E6C24;

u32 clock_read_ticks(void);
void func_00013AB0(void);
void func_00036DE0(void);
void func_0003A430(void);
void func_00047310(int idx);
void func_000473E0(int idx);
void func_0005CA10(void);
void func_0005EFD0(void);
void func_00080440(void);
void func_000AD130(struct unk_049C *p);
void func_000AFC50(void);
void func_000AFDF0(void);
void func_000B9BA0(void);

/* Returns nothing the bytes can show: eax is not set before ret. */
void func_000BF7C0(struct unk_049C *p, int draw)
{
    s16 idx;
    u32 start;

    idx = p - tacrec_table;
    start = clock_read_ticks();
    while (p->unk_0EE != p->unk_0F2 && p->unk_064 > p->unk_080) {
        if (p->unk_0F4 != 0) {
            if (p->unk_0F4 <= D_000E6C24) {
                p->unk_0F4 = 0;
            } else {
                p->unk_0F4 -= D_000E6C24;
            }
        } else if (p->unk_21C != p->unk_228) {
            func_00047310(idx);
        } else if (p->unk_0EE != p->unk_0F2) {
            func_000473E0(idx);
        }
        func_0005EFD0();
        func_0005CA10();
        func_00080440();
        func_000AD130(p);
        if (draw) {
            func_00036DE0();
            func_00013AB0();
            func_000B9BA0();
            func_0003A430();
            while (clock_read_ticks() < start + 1) {
            }
        }
        func_000AFDF0();
        func_000AFC50();
    }
}

INCLUDE_ASM(func_000BF8D0);
INCLUDE_ASM(func_000BF930);
INCLUDE_ASM(func_000BF980);

extern short D_000E4D50;
extern short D_000E4D52;
extern unsigned char D_000E4D54;
extern short D_000E4D6E;
extern short D_000E6CC0;
extern short D_000E6D64;
extern short D_000E9E40;
extern unsigned char D_0027A0EB;
extern unsigned char D_0027A0EC;
extern int D_0027EFC4;
extern int D_002B0024;
extern int D_002B004C;
extern short D_002B6F68;
extern short D_002B6F6A;

void func_0003D0B0(void);
void func_000BFB90(short index);

/* void: EAX holds nothing meaningful at ret. */
void func_000BFA00(void)
{
    struct unk_049C *p;
    int i;
    int z;
    int y;
    int x;

    p = tacrec_table;
    x = D_002B6F6A;
    y = D_002B6F68;
    z = D_000E4D6E;
    D_002B0024 = D_0027A0EB == D_000E6D64;
    D_0027EFC4 = 1;
    D_002B004C = 1;
    for (i = 0; i < 0x3C; i++, p++) {
        if (p->id != -1 && p->unk_064 > p->unk_080
                && p->unk_020 == D_0027A0EC && p->unk_024 == D_0027A0EB) {
            func_000BFB90(i);
        }
    }
    if (x != D_002B6F6A || y != D_002B6F68 || z != D_000E4D6E) {
        D_002B6F6A = x;
        D_002B6F68 = y;
        D_000E4D6E = z;
        if (D_0027A0EB != D_000E6D64) {
            func_0003D0B0();
        }
    }
    if (D_0027A0EB != D_000E6D64 && D_002B0024) {
        D_000E4D52 = D_000E4D54 == 0;
        D_000E4D50 = D_000E9E40 == -1 && D_000E4D54 == 0;
        D_000E6CC0 = 1;
    }
    D_0027EFC4 = 0;
    D_002B004C = 0;
}

INCLUDE_ASM(func_000BFB90);

extern char D_000E452C[];
extern char D_000E4C28[];
extern s16 D_000E4D74;
extern s16 D_000E4D76;
extern s16 D_000E4D78;
extern s16 D_000E4D7A;
extern u8 D_000E4D7C[];
extern u8 D_000E597C[];
extern int D_000E6CDC;
extern s16 D_000E6D60;
extern s16 D_000E6D62;
extern s16 D_00284CEE;
extern int D_002B0000;

void *memcpy(void *dst, const void *src, unsigned int n);
char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(memcpy, strcpy, strcat)

void func_00013E40(int arg0, char *arg1);
void func_000260A0(void);
void func_000267BB(u8 *arg0);
void func_00037400(char *arg0, s8 arg1, s8 arg2, s8 arg3, int arg4, int arg5);
void func_0003BC00(void);
void func_000406E0(s16 arg0, s16 arg1, s16 arg2);
char *func_0005B360(u16 idx, u16 count);
void func_000BA340(void);

void func_000BFD40(s16 idx)
{
    struct unk_049C *p;
    int n;
    u32 t;

    p = &tacrec_table[idx];
    if (p->unk_020 == D_000E6D60 && p->unk_024 == D_000E6D62) {
        strcpy(D_000E4C28, func_0005B360(0x18, 9));
        strcat(D_000E4C28, p->unk_006);
        func_00037400(D_000E4C28, p->unk_0AA, p->unk_0AC, p->unk_0AE, -1, 9);
    }
    p->unk_07C = 4;
    if (p->unk_020 == D_000E6D60 || p->unk_25E[D_000E6D60] != 0) {
        func_000406E0(p->unk_0AA, p->unk_0AC, p->unk_0AE);
        D_000E4D74 = 0;
        D_000E4D78 = 0x280;
        D_000E4D76 = 0;
        D_000E4D7A = 0x1e0;
        D_00284CEE = 0;
        func_000BA340();
        if (D_002B0024 == 0) {
            func_00013E40(D_000E6CDC, D_000E452C);
        }
        D_002B0024 = 1;
        func_0003BC00();
        memcpy(D_000E4D7C, D_000E597C, 0x300);
        func_000267BB(D_000E4D7C);
        func_000260A0();
        D_002B0000 = 1;
        n = 0x50;
        do {
            func_00013AB0();
            t = clock_read_ticks();
            func_00036DE0();
            func_000B9BA0();
            func_0003A430();
            t++;
            while (clock_read_ticks() < t) {
            }
            func_000AFDF0();
            func_000AFC50();
            n -= D_000E6C24;
        } while (n != 0);
    }
    p->unk_05A = 0;
}

struct unk_000E {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ u8 pad_02[0xC];
};
extern struct unk_000E D_00127D90[];
extern struct unk_000E D_001300D0[];
extern int D_000E6BF8;
extern int D_000E6BFC;
void func_000581C0(void);
void func_0006CAE0(struct unk_049C *p);
void func_000BF930(int count);

void func_000BE780(struct unk_049C *p, int idx)
{
    struct unk_049C *q;
    struct unk_000E *r;
    int seen;
    int visible;
    int done;
    int y;
    int x;
    int w;
    int h;
    u32 t;

    q = &tacrec_table[idx];
    seen = p->unk_020 == D_000E6D60 || p->unk_25E[D_000E6D60] != 0
        || q->unk_020 == D_000E6D60 || q->unk_25E[D_000E6D60] != 0;
    if (seen) {
        visible = 0;
        x = q->unk_0B0;
        y = q->unk_0B4 - q->unk_0B8;
        w = q->unk_0CA;
        h = q->unk_0CC;
        if (x > D_000E6BF8 && D_000E6BF8 + 0x280 > x + w
                && y > D_000E6BFC && y + h < D_000E6BFC + 0x160
                && q->unk_0AE == D_000E4D6E) {
            visible = 1;
        }
        if (!visible) {
            func_000406E0(q->unk_0AA, q->unk_0AC, q->unk_0AE);
        } else {
            func_0003D0B0();
        }
        D_000E4D74 = 0;
        D_000E4D78 = 0x280;
        D_000E4D76 = 0;
        D_000E4D7A = 0x1e0;
        D_00284CEE = 0;
        func_000BA340();
        if (D_002B0024 == 0) {
            func_00013E40(D_000E6CDC, D_000E452C);
        }
        D_002B0024 = 1;
        func_0003BC00();
        memcpy(D_000E4D7C, D_000E597C, 0x300);
        func_000267BB(D_000E4D7C);
        func_000260A0();
        D_002B0000 = 1;
    }
    t = clock_read_ticks() + 1;
    while (clock_read_ticks() < t) {
    }
    func_0006CAE0(p);
    do {
        func_00013AB0();
        t = clock_read_ticks();
        if (seen) {
            func_00036DE0();
            func_000B9BA0();
            func_0003A430();
        }
        func_000581C0();
        func_0005EFD0();
        func_0005CA10();
        func_00080440();
        t++;
        while (clock_read_ticks() < t) {
        }
        func_000AFDF0();
        func_000AFC50();
        done = 1;
        for (r = D_00127D90; r < D_001300D0; r++) {
            if (r->unk_00 != 0) {
                done = 0;
                break;
            }
        }
    } while (!done);
    if (seen) {
        func_000BF930(9);
    }
}


extern int D_00336024;

void func_0004F0E0(struct unk_049C *p, s16 x, s16 y, s16 z);
int func_000BADA0(struct unk_049C *p, int arg1, int arg2, int arg3);
void func_000BEC00(int idx);

/* void: EAX holds nothing meaningful at ret. */
void func_000BE480(struct unk_049C *p, int target)
{
    u32 t;
    int moving;
    int d;
    int w;
    int h;
    int y;
    int x;
    int visible;
    int onscreen;
    int idx;
    struct unk_049C *q;

    onscreen = 0;
    q = &tacrec_table[target];
    idx = p - tacrec_table;
    visible = p->unk_020 == D_000E6D60 || p->unk_25E[D_000E6D60] != 0;
    if (visible) {
        x = p->unk_0B0;
        y = p->unk_0B4 - p->unk_0B8;
        w = p->unk_0CA;
        h = p->unk_0CC;
        if (x > D_000E6BF8 && x + w < D_000E6BF8 + 0x280
                && y > D_000E6BFC && y + h < D_000E6BFC + 0x160
                && p->unk_0AE == D_000E4D6E) {
            onscreen = 1;
        }
        if (onscreen) {
            func_0003D0B0();
            D_000E4D74 = 0;
            D_000E4D78 = 0x280;
            D_000E4D76 = 0;
            D_000E4D7A = 0x1e0;
            D_00284CEE = 0;
            func_000BA340();
            if (D_002B0024 == 0) {
                func_00013E40(D_000E6CDC, D_000E452C);
            }
            D_002B0024 = 1;
            func_0003BC00();
            memcpy(D_000E4D7C, D_000E597C, 0x300);
            func_000267BB(D_000E4D7C);
            func_000260A0();
            D_002B0000 = 1;
            func_000BF930(9);
        }
    }
    t = clock_read_ticks();
    func_0004F0E0(p, q->unk_0AA, q->unk_0AC, q->unk_0AE);
    if (p->unk_0EE > p->unk_0F2) {
        d = p->unk_0EE - p->unk_0F2;
        if (d > 4) {
            d = 8 - d;
        }
    } else {
        d = p->unk_0F2 - p->unk_0EE;
        if (d > 4) {
            d = 8 - d;
        }
    }
    if (func_000BADA0(p, 0, d, 0)) {
        while (clock_read_ticks() < t + 1) {
        }
        D_00336024 = 1;
        moving = D_00336024;
        do {
            func_00013AB0();
            t = clock_read_ticks();
            if (visible) {
                func_00036DE0();
                func_000B9BA0();
                func_0003A430();
            }
            func_0005EFD0();
            func_0005CA10();
            func_00080440();
            if (p->unk_064 <= p->unk_080 || p->id == -1) {
                break;
            }
            if (D_000E6C24 != 0) {
                func_000BEC00(idx);
            }
            if (p->unk_064 <= p->unk_080 || p->id == -1) {
                break;
            }
            func_000AD130(p);
            if (p->unk_0EE == p->unk_0F2) {
                moving = 0;
            }
            if (moving) {
                if (p->unk_106 != 0) {
                    moving = 0;
                }
                if (D_00336024 == 0) {
                    moving = 0;
                }
            }
            while (clock_read_ticks() < t + 1) {
            }
            func_000AFDF0();
            func_000AFC50();
        } while (moving);
        if (visible && onscreen) {
            func_000BF930(9);
        }
    } else {
        p->unk_0F2 = p->unk_0EE;
    }
}

INCLUDE_ASM(func_000BFF00);
INCLUDE_ASM(func_000C0770);
void func_00040440(s16 arg0, s16 arg1, s16 arg2, s16 arg3);
void func_0004E940(void);
void func_00067110(s16 idx);
void func_000673A0(s16 idx);
void func_0006D5D0(struct unk_049C *p);
void func_000BF8D0(int arg0);

void func_000C0E10(s16 idx)
{
    struct unk_049C *p;
    int visible;
    int saved;
    int active;
    int n;
    u32 t;

    p = &tacrec_table[idx];
    visible = 0;
    p->unk_07D = p->unk_222;
    saved = p->unk_21E;
    p->unk_222 = 0;
    p->unk_21E = 2;
    if (p->unk_020 == D_000E6D60 && p->unk_024 == D_000E6D62) {
        strcpy(D_000E4C28, func_0005B360(0x18, 0xb));
        strcat(D_000E4C28, p->unk_006);
        func_00037400(D_000E4C28, p->unk_0AA, p->unk_0AC, p->unk_0AE, -1, 0xb);
    }
    p->unk_07C = 1;
    if (p->unk_020 == D_000E6D60 || p->unk_25E[D_000E6D60] != 0) {
        visible = 1;
    }
    func_00067110(idx);
    func_000673A0(idx);
    if (p->unk_2A4 != -1) {
        func_00040440(idx, p->unk_2A0, p->unk_2A2, p->unk_2A4);
        if (visible) {
            func_000406E0(p->unk_0AA, p->unk_0AC, p->unk_0AE);
            D_000E4D74 = 0;
            D_000E4D78 = 0x280;
            D_000E4D76 = 0;
            D_000E4D7A = 0x1e0;
            D_00284CEE = 0;
            func_000BA340();
            if (D_002B0024 == 0) {
                func_00013E40(D_000E6CDC, D_000E452C);
            }
            D_002B0024 = 1;
            func_0003BC00();
            memcpy(D_000E4D7C, D_000E597C, 0x300);
            func_000267BB(D_000E4D7C);
            func_000260A0();
            D_002B0000 = 1;
            func_000BF8D0(9);
        }
        D_00336024 = 1;
        active = 1;
        do {
            t = clock_read_ticks();
            func_00013AB0();
            if (visible) {
                func_00036DE0();
                func_000B9BA0();
                func_0003A430();
            }
            func_0004E940();
            func_0005EFD0();
            func_0005CA10();
            func_00080440();
            if (p->unk_064 <= p->unk_080 || p->id == -1) {
                break;
            }
            if (D_000E6C24 != 0) {
                func_000BEC00(idx);
            }
            if (p->unk_064 <= p->unk_080 || p->id == -1) {
                break;
            }
            func_000AD130(p);
            func_0006D5D0(p);
            if (p->unk_0AA == p->unk_2A0 && p->unk_0AC == p->unk_2A2
                    && p->unk_0AE == p->unk_2A4 && p->unk_0EE == p->unk_0F2) {
                active = 0;
            }
            if (active) {
                if (p->unk_102 == 0 && p->unk_0EE == p->unk_0F2) {
                    active = 0;
                }
                if (p->unk_106 != 0) {
                    active = 0;
                }
                if (D_00336024 == 0) {
                    active = 0;
                }
            }
            if (visible) {
                func_00036DE0();
                func_00013AB0();
                func_000B9BA0();
                func_0003A430();
                t++;
                while (clock_read_ticks() < t) {
                }
            }
            func_000AFDF0();
            func_000AFC50();
        } while (active);
    } else if (visible) {
        func_000406E0(p->unk_0AA, p->unk_0AC, p->unk_0AE);
        D_000E4D74 = 0;
        D_000E4D78 = 0x280;
        D_000E4D76 = 0;
        D_000E4D7A = 0x1e0;
        D_00284CEE = 0;
        func_000BA340();
        if (D_002B0024 == 0) {
            func_00013E40(D_000E6CDC, D_000E452C);
        }
        D_002B0024 = 1;
        func_0003BC00();
        memcpy(D_000E4D7C, D_000E597C, 0x300);
        func_000267BB(D_000E4D7C);
        func_000260A0();
        D_002B0000 = 1;
        n = 0x50;
        do {
            func_00013AB0();
            t = clock_read_ticks();
            func_00036DE0();
            func_000B9BA0();
            func_0003A430();
            t++;
            while (clock_read_ticks() < t) {
            }
            func_000AFDF0();
            func_000AFC50();
            n -= D_000E6C24;
        } while (n != 0);
    }
    p->unk_05A = 0;
    p->unk_21E = saved;
    p->unk_222 = p->unk_07D;
}

INCLUDE_ASM(func_000C1280);
INCLUDE_ASM(func_000C1340);
