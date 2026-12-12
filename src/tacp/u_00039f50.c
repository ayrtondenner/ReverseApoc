/*
 * src/tacp/u_00039f50.c: translation unit u_00039f50 of TACP.EXE, 0x00039F50..0x0003A120 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00039f50`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00039F50);
INCLUDE_ASM(func_0003A010);

struct unk_0032 {
    /* 0x00 */ s32 h;
    /* 0x04 */ s32 e;
    /* 0x08 */ s32 f;
    /* 0x0C */ s32 a;
    /* 0x10 */ s32 b;
    /* 0x14 */ s32 c;
    /* 0x18 */ s32 d;
    /* 0x1C */ s32 flag;
    /* 0x20 */ s32 r;
    /* 0x24 */ u8 g;
    /* 0x25 */ u8 pad_25;
    /* 0x26 */ s16 x;
    /* 0x28 */ s16 y;
    /* 0x2A */ s32 v2a;
    /* 0x2E */ s32 i;
    /* 0x32 */ s8 z;
    /* 0x33 */ u8 pad_33;
}; /* size: 0x34 */

extern struct unk_0032 D_001EC594[];
extern struct unk_0032 D_001ED294[];
extern short D_001B25BC;
extern short D_001B25BE;
extern unsigned short D_001B25B4;

int clock_read_ticks(void);
int hotspot_update(struct unk_0032 *p, int x, int y, int pressed);

struct unk_0032 *func_0003A050(int a, volatile int b, int c, int d, int e, int f, signed char g, int h, int i)
{
    struct unk_0032 *p;
    struct unk_0032 *q;
    struct unk_0032 *result;
    int fl;
    int ee;
    int vb;

    q = D_001EC594;
    p = 0;
    if (q < D_001ED294) {
        do {
            if (q->r == 0) {
                p = q;
                break;
            }
            q++;
        } while (q < D_001ED294);
    }
    result = p;
    if (p != 0) {
        ee = e;
        result->a = a;
        result->c = c;
        vb = b;
        result->d = d;
        result->b = vb;
        result->g = g;
        result->x = D_001B25BC;
        result->y = D_001B25BE;
        result->v2a = clock_read_ticks();
        result->i = i;
        result->r = hotspot_update(result, D_001B25BC, D_001B25BE, D_001B25B4);
        result->e = ee;
        result->f = f;
        if (ee == 0 && f == 0) {
            fl = 1;
        } else {
            fl = 0;
        }
        result->z = 0;
        result->flag = fl;
        result->h = h;
    }
    return result;
}
