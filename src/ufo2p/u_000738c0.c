/*
 * src/ufo2p/u_000738c0.c: translation unit u_000738c0 of UFO2P.EXE, 0x000738C0..0x00075630 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000738c0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000738C0);

extern char D_000F3DC6[];

void func_000738E0(short r_eax)
{
    *(short *)((D_000F3DC6)) = r_eax;
    return;
}

/* Element of the table at D_00160FD8, indexed by the s16 at D_000F3DC6. Stride 0x276 from the
 * imul/idiv by 0x276 in func_000738F0; only the fields it touches are known. */
struct unk_0276 {
    /* 0x000 */ s16 f00;
    /* 0x002 */ s16 f02;
    /* 0x004 */ s16 f04;
    /* 0x006 */ u8 f06[0x126];
    /* 0x12C */ s16 f12C;
    /* 0x12E */ u8 pad_12E[0x148];
}; /* size: 0x276 */

extern u8 D_000F3DE0;
extern u8 D_000F3DC8;
extern s16 D_000F3DC4;
extern s16 D_001A4816;
extern struct unk_0276 D_00160FD8[];
/* f02 and f12C of D_00160FD8[] by their own addresses: the loads at 0x00073947 and 0x00073953
 * fold the field offset into the fixup, which the target names D_00160FDA and D_00161104, so
 * the struct spelling scores below 100 in objdiff (name + addend) although the bytes match. */
extern u8 D_00160FDA[];
extern u8 D_00161104[];
extern struct unk_0276 *D_001A4748;
extern int D_001A47E8;
extern u8 D_00183B0A[];
extern u8 D_00170998[];
extern s16 D_00183AF4;
extern s16 D_00183AF6;
extern s16 D_000D4CD6;
extern s16 D_000D4CD8;
extern s16 D_000D4CDA;
extern s16 D_000D4CDC;
extern u8 D_000D4CF8;
extern int D_00170EA8;
extern u8 D_000D4CEA;
extern u8 D_000D4CEB;
extern s16 D_000D4D14;
extern s16 D_00183B00;
extern s16 D_00183B02;
extern u8 D_0016EF46;
extern u8 D_0016EF96;
extern int D_000F3DD0;
extern int D_000F3DD4;
extern s16 hover_info_changed;
extern s16 D_00183A80;

void func_000880F0(u8 *s, int n);
void func_00016F03(void);
void func_00016864(void);
void func_00073E60(void);
void func_000764C0(struct unk_0276 *p);
void func_00076370(void);
void func_00073EE0(void);
void func_000181A6(int a, int b, int c, int d);
void func_000780C0(void);
void func_0002E540(void);
void func_00075970(void);
void func_0006A230(void);
void func_00088150(u8 *s);
void func_000134C0(void);
void func_00075BD0(void);
void func_0006A410(void);
void func_00069BB0(void);
void func_00029910(u8 *p, int a, int b, int c, int d, int e, int f, int g, int h);
int func_000AC9B0(int a, int b);
void pager_screen_run(int a, s16 b);
void func_000881C0(u8 *s);
void func_000135A0(void);
struct unk_0006 *func_000755E0(int key);
u8 *func_00063800(u16 idx, u16 n);
void func_00088CD0(u8 *a, u8 *b, u8 *c, s16 x, s16 y);
void func_0002EA00(void);
int func_0002FAF0(void);
void func_0001695B(void);
void func_0002F720(void);
void func_0002EEB0(void);
void func_000B5E30(void);
void func_000B5FD0(void);
/* One register argument: the original keeps edx == 1 across this call for the stores after it. */
void func_0005E430(int a);
void func_0005EDF0(void);

/*
 * func_000738F0: a screen's main loop. Sets up, then loops until the byte at D_000F3DC8 is
 * set, handling two selections (D_001A4748, D_001A47E8) and redraws, then tears down.
 * EAX at ret is func_0005EDF0's result, so void.
 */
void func_000738F0(void)
{
    int r;

    D_000F3DE0 = 0;
    func_000880F0(D_00170998, 0);
    func_00016F03();
    func_00016864();
    D_000F3DC8 = 0;
    D_000F3DC4 = 1;
    D_001A4816 = 1;
    if (*(s16 *)&D_00160FDA[*(s16 *)D_000F3DC6 * 0x276] == -1 || *(s16 *)&D_00161104[*(s16 *)D_000F3DC6 * 0x276] != 0) {
        func_00073E60();
    }
    func_000764C0(&D_00160FD8[*(s16 *)D_000F3DC6]);
    func_00076370();
    func_00073EE0();
    func_000181A6(0, 0, 640, 480);
    func_000780C0();
    func_0002E540();
    D_00183AF4 = 0;
    D_00183AF6 = 0;
    func_00075970();
    func_0006A230();
    func_00016864();
    func_00088150(D_00170998);
    while (D_000F3DC8 == 0) {
        D_000D4CD8 = 0;
        D_000D4CD6 = 0;
        D_000D4CDA = 640;
        D_000D4CDC = 480;
        func_000134C0();
        func_00075BD0();
        func_0006A230();
        func_0006A410();
        func_00069BB0();
        if (D_000D4CF8 == 0) {
            if (D_00170EA8 == 0) {
                if (D_000D4CEA != 0) {
                    D_000D4D14 = 0x140;
                    if (D_00183B02 >= 6 && D_00183B02 < 0xB4 && D_00183B00 >= 0x94 && D_00183B00 < 0xA4) {
                        D_000D4D14 = 1;
                        func_00029910(D_00160FD8[*(s16 *)D_000F3DC6].f06, 6, 0x94, 0xB4, 0xA4, 0x19, 1, -1, 0);
                        D_0016EF46 = 1;
                    }
                }
                if (D_001A4748 != 0) {
                    if (D_000D4CEB != 0) {
                        if (func_000AC9B0(0, D_001A4748->f04) != 0) {
                            pager_screen_run(0, D_001A4748->f04);
                            func_000881C0(D_00170998);
                            func_000135A0();
                            D_000F3DE0 = 0;
                            func_00073EE0();
                            func_000181A6(0, 0, 640, 480);
                            func_00075970();
                            func_0006A230();
                            func_0006A410();
                            func_000780C0();
                            func_0002E540();
                            func_00016864();
                            func_00088150(D_00170998);
                        }
                    }
                    if (D_000D4CEA != 0) {
                        *(s16 *)D_000F3DC6 = D_001A4748 - D_00160FD8;
                        func_00076370();
                        func_00073EE0();
                        func_000181A6(0, 0, 640, 480);
                        func_00075970();
                        func_0006A230();
                        func_0006A410();
                        func_000780C0();
                        func_0002E540();
                        func_00016864();
                    }
                }
                if (D_001A47E8 != 0) {
                    if (D_000D4CEB != 0) {
                        if (D_00183B0A[D_001A47E8] == 0 && func_000AC9B0(2, D_001A47E8) != 0) {
                            pager_screen_run(2, D_001A47E8);
                            func_000881C0(D_00170998);
                            func_000135A0();
                            D_000F3DE0 = 0;
                            func_00073EE0();
                            func_000181A6(0, 0, 640, 480);
                            func_00075970();
                            func_0006A230();
                            func_0006A410();
                            func_000780C0();
                            func_0002E540();
                            func_00016864();
                            func_00088150(D_00170998);
                        }
                    }
                    if (D_000D4CEA != 0) {
                        if (D_00183B00 > 0x170) {
                            if (D_00183B0A[D_001A47E8] == 0) {
                                ((void (*)(void))func_000755E0)();
                            } else {
                                func_00088CD0(func_00063800(0x13, 0x11), func_00063800(0x14, 0x11),
                                              func_00063800(0x26, 1), D_00183B02, D_00183B00);
                                func_000181A6(0, 0, 640, 480);
                                func_00075970();
                                func_0006A230();
                                func_0006A410();
                                func_000780C0();
                                func_0002E540();
                                func_00016864();
                                func_000135A0();
                            }
                        }
                    }
                }
            }
            D_000F3DD4 = D_000F3DD0;
            func_0002EA00();
            r = func_0002FAF0();
            if (D_000F3DD4 != D_000F3DD0 || r != 0) {
                D_0016EF96 = 1;
                D_000D4CD6 = 0x238;
                D_000D4CD8 = 0x4E;
                D_000D4CDA = 0x24E;
                D_000D4CDC = 0x146;
                func_0001695B();
            }
            if (hover_info_changed != 0) {
                hover_info_changed = 0;
                D_000D4CD6 = 0x23A;
                D_000D4CDA = 0x280;
                D_000D4CD8 = 0x28;
                D_000D4CDC = 0x1E0;
                func_000181A6(0x23A, 0x28, 0x280, 0x1E0);
                func_0002E540();
                func_0002F720();
                D_000D4CD6 = 0x23A;
                D_000D4CDA = 0x280;
                D_000D4CD8 = 0x28;
                D_000D4CDC = 0x1E0;
                func_0002EEB0();
                func_0001695B();
            }
        }
        func_000B5E30();
        func_000B5FD0();
    }
    func_000881C0(D_00170998);
    func_00016F03();
    func_00016864();
    func_0005E430(1);
    func_00016864();
    D_00183A80 = 1;
    hover_info_changed = 1;
    func_0005EDF0();
}

INCLUDE_ASM(func_00073E60);
INCLUDE_ASM(func_00073EE0);
INCLUDE_ASM(func_000740F0);
INCLUDE_ASM(func_000741E0);
INCLUDE_ASM(func_00075310);

struct unk_0006 {
    /* 0x00 */ s16 a;
    /* 0x02 */ s16 b;
    /* 0x04 */ s16 key;
}; /* size: 0x6 */

extern struct unk_0006 D_001A474C[];
extern s16 D_00183B00;
extern s16 D_00183B02;
extern u8 D_000D4CF8;
extern s16 D_000D4CFA;
extern s16 D_000D4CFC;

struct unk_0006 *func_000755E0(int key)
{
    struct unk_0006 *rec;
    int i;
    s16 w;
    s16 ra;
    s16 k;

    rec = D_001A474C;
    i = 0;
    do {
        if (rec->key == key) {
            break;
        }
        i++;
        rec++;
    } while (i < 0x1a);
    k = key;
    w = D_00183B02;
    ra = rec->a;
    D_000D4CF8 = k;
    w -= ra;
    k = rec->b;
    D_000D4CFA = w;
    w = D_00183B00 - k;
    D_000D4CFC = w;
    return rec;
}
