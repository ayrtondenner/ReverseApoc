/*
 * src/ufo2p/u_00076240.c: translation unit u_00076240 of UFO2P.EXE, 0x00076240..0x00077F30 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00076240`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000764C0);
INCLUDE_ASM(func_000768D0);
INCLUDE_ASM(func_00076EF0);
INCLUDE_ASM(func_000772A0);
INCLUDE_ASM(func_00077560);

struct unk_0008 {
    /* 0x00 */ int x;
    /* 0x04 */ int y;
}; /* size: 0x8 */

struct unk_0008 func_00076240(u8 *a, u8 *b)
{
    int r[2];
    int x;
    int y;

    if (b[5] != 0) {
        switch (b[6]) {
        case 0:
            x = b[0] * 16 + 192;
            break;
        case 1:
            x = b[0] * 16 + 192 + b[2] * 16 / 2;
            x -= a[14] * 16 / 2;
            break;
        case 2:
            x = (b[0] + b[2]) * 16 + 192;
            x -= a[14] * 16;
            break;
        }
        switch (b[7]) {
        case 0:
            y = b[1] * 16 + 52;
            break;
        case 1:
            y = b[1] * 16 + 52 + b[3] * 16 / 2;
            y -= a[15] * 16 / 2;
            break;
        case 2:
            y = (b[1] + b[3]) * 16 + 52;
            y -= a[15] * 16;
            break;
        }
    } else {
        x = b[0] * 16 + 192;
        y = b[1] * 16 + 52;
    }
    r[0] = x;
    r[1] = y;
    return *(struct unk_0008 *)r;
}

struct unk_02BE {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 pad_002[0x2BC];
}; /* size: 0x2BE */

struct unk_010C {
    /* 0x000 */ u8 pad_000[0x10A];
    /* 0x10A */ s16 id;
}; /* size: 0x10C */

extern struct unk_02BE D_000D942E[];

/* Index (0..15) of the D_000D942E record whose id equals a->id, else -1. */
s16 func_000763E0(struct unk_010C *a)
{
    struct unk_02BE *p;
    s16 i;
    s16 r;

    p = D_000D942E;
    r = -1;
    if (a->id != -1) {
        for (i = 0; i < 16; i++, p++) {
            if (p->id == a->id) {
                r = i;
                break;
            }
        }
    }
    return r;
}

extern char D_00160FD8[];
extern short D_000F3DC6;
extern short D_000F3DCA;

/*
 * Stores in D_000F3DCA the index (0..15) of the D_000D942E record whose id equals the id of
 * the 630-byte D_00160FD8 record at index D_000F3DC6, else -1. One s16 holds the -1 sentinel
 * and the loop's loaded id, and p is assigned before the sentinel: that order puts the -1 in
 * ebx (eax holds the key, edx holds p) as the original does.
 */
void func_00076370(void)
{
    struct unk_02BE *p;
    struct unk_010C *rec;
    s16 id;
    s16 i;

    rec = (struct unk_010C *)(D_00160FD8 + D_000F3DC6 * 630);
    p = D_000D942E;
    id = -1;
    D_000F3DCA = id;
    if (rec->id != -1) {
        for (i = 0; i < 16; i++, p++) {
            id = p->id;
            if (id == rec->id) {
                D_000F3DCA = i;
                return;
            }
        }
    }
}

extern char *D_00182DEC;

/* Clears alternate bytes of a w x h rectangle at (x, y) in the 640-wide buffer D_00182DEC. */
void func_00076430(short x, short y, short w, short h)
{
    char *p;
    short i;
    short j;

    p = x + (y * 640 + D_00182DEC);
    if (w & 1) {
        w--;
    }
    if (w > 1) {
        for (i = 0; i < h; i += 2) {
            for (j = 0; j < w;) {
                j += 2;
                *p = 0;
                p += 2;
            }
            p += 640 - w;
            for (j = 0; j < w; j += 2) {
                p[1] = 0;
                p += 2;
            }
            p += 640 - w;
        }
    }
}

extern char D_000F3DC8[];
extern short D_000F3DC4;
extern unsigned char D_0016EF86;
extern short D_001A4816;

void func_000780C0(void);
void func_0002E480(void);

/* void: EAX is not set before the ret. */
void func_00077EC0(void)
{
    *(signed char *)((D_000F3DC8)) = 1;
    return;
}

/* void: EAX holds only scratch (ah) at the ret. */
void func_00077ED0(void)
{
    short s;
    unsigned char c;

    s = 1;
    c = 1;
    D_000F3DC4 = s;
    D_0016EF86 = c;
    D_001A4816 = s;
    func_000780C0();
    func_0002E480();
}

/* void: EAX holds only scratch (ah) at the ret. */
void func_00077F00(void)
{
    D_000F3DC4 = 2;
    D_0016EF86 = 1;
    D_001A4816 = 1;
    func_000780C0();
    func_0002E480();
}
