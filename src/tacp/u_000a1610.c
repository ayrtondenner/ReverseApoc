/*
 * src/tacp/u_000a1610.c: translation unit u_000a1610 of TACP.EXE, 0x000A1610..0x000A2500 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a1610`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0016 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ s8 type;
    /* 0x05 */ s8 id;
    /* 0x06 */ s8 last;
    /* 0x07 */ u8 pad_07;
    /* 0x08 */ s16 x;
    /* 0x0A */ s16 y;
    /* 0x0C */ s16 arg;
    /* 0x0E */ s16 v0;
    /* 0x10 */ s16 v1;
    /* 0x12 */ s16 v2;
    /* 0x14 */ s16 v3;
};
struct unk_049C {
    /* 0x000 */ s16 value;
    /* 0x002 */ u8 pad_002[0x49A];
};
extern int D_001ED2CC;
extern int D_001ED2F4;
extern char D_000E3394[];
extern s16 D_000E6D62;
extern struct unk_049C D_00109EF4[];
void func_000A19D0(int n, void *ids, int x, int y, int arg, short *count, short *buf);
struct unk_0016 *func_00021180(void);
signed char func_000A5CD0(char *p);
int key_is_held(int key);

void func_000A1610(short n, short *ids, int x, int y, int p)
{
    short out[60];
    short count;
    short lim;
    struct unk_0016 *obj;

    if (D_001ED2CC == 1 && D_001ED2CC == D_001ED2F4) {
        n = n < 6 ? n : 6;
    }
    lim = n < 6 ? n : 6;
    func_000A19D0(lim, ids, x, y, p, &count, out);
    if (count == 0) {
        return;
    }
    obj = func_00021180();
    if (obj == 0) {
        return;
    }
    obj->type = 0x18;
    if (key_is_held(func_000A5CD0(D_000E3394))) {
        if (D_000E6D62 == D_00109EF4[out[0]].value) {
            obj->type = 0x25;
        }
    }
    obj->id = (s8)out[0];
    obj->v0 = count > 1 ? out[1] : -1;
    obj->v1 = count > 2 ? out[2] : -1;
    obj->v2 = count > 3 ? out[3] : -1;
    obj->v3 = count > 4 ? out[4] : -1;
    obj->last = count > 5 ? out[5] : -1;
    obj->x = (s16)x;
    obj->y = (s16)y;
    obj->arg = (s16)p;
}

void func_000A1760(short n, void *ids, int x, int y, int arg)
{
    short buf[60];
    short count;
    short t;
    struct unk_0016 *e;

    if (D_001ED2CC == 1 && D_001ED2CC == D_001ED2F4)
        n = n < 6 ? n : 6;
    t = n < 6 ? n : 6;
    func_000A19D0(t, ids, x, y, arg, &count, buf);
    if (count != 0) {
        e = func_00021180();
        if (e != 0) {
            e->type = 0x19;
            if (key_is_held(func_000A5CD0(D_000E3394)) && D_000E6D62 == D_00109EF4[buf[0]].value)
                e->type = 0x26;
            e->id = buf[0];
            e->v0 = count > 1 ? buf[1] : -1;
            e->v1 = count > 2 ? buf[2] : -1;
            e->v2 = count > 3 ? buf[3] : -1;
            e->v3 = count > 4 ? buf[4] : -1;
            e->last = count > 5 ? buf[5] : -1;
            e->x = x;
            e->y = y;
            e->arg = arg;
        }
    }
}

INCLUDE_ASM(func_000A18B0);
INCLUDE_ASM(func_000A19D0);
INCLUDE_ASM(func_000A1AE0);
INCLUDE_ASM(func_000A1F60);
INCLUDE_ASM(func_000A2440);
INCLUDE_ASM(func_000A2460);
