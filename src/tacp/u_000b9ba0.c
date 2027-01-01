/*
 * src/tacp/u_000b9ba0.c: translation unit u_000b9ba0 of TACP.EXE, 0x000B9BA0..0x000BB200 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000b9ba0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B9BA0);
extern int D_002B0014;

void func_000B9F40(void)
{
    D_002B0014 = 1;
}
INCLUDE_ASM(func_000B9F50);

extern int D_002B0010;

/* void: EAX is not set before ret. */
void func_000B9F60(void)
{
    D_002B0010 = 1;
}

INCLUDE_ASM(func_000B9F70);
INCLUDE_ASM(func_000BA060);
INCLUDE_ASM(func_000BA150);
INCLUDE_ASM(func_000BA240);
extern char D_000E4D7C[];
void func_00035C40(void);
void func_000BA340(void);
void func_0003D0B0(void);
void func_00011E00(char *);

/* void: the callee's result is the caller's; the tail jump leaves EAX as the argument. */
void func_000BA320(void)
{
    func_00035C40();
    func_000BA340();
    func_0003D0B0();
    func_00011E00(D_000E4D7C);
}

INCLUDE_ASM(func_000BA340);
INCLUDE_ASM(func_000BA640);
INCLUDE_ASM(func_000BA7F0);

void func_000A6100(void);
void func_000A61D0(void);
void func_000A6250(void);
void func_000A62C0(void);
void func_000A6300(void);
void func_000A6340(void);
void func_000A6380(void);
void func_000A63C0(void);
void func_000A6400(void);
void func_000A6440(void);
void func_000A6480(void);
void func_000A64C0(void);
void func_000A6500(void);
void func_000A6580(void);
void func_000A6E20(void);
void func_000A6640(void);
void func_000A6670(void);
void func_000A66A0(void);
void func_000A66D0(void);
void func_000A6740(void);
void func_000A67B0(void);
void func_000A6820(void);
void func_000A6850(void);
void func_000A6880(void);
void func_000A68B0(void);
void func_000A68E0(void);
void func_000B9F70(void);
void func_000BA060(void);
void func_000BA150(void);
void func_000BA240(void);

struct unk_0004 {
    /* 0x00 */ void (*handler)(void);
}; /* size: 0x04, only the first field is read here */

/* Nonzero when the object's handler is none of the listed ones. */
int func_000BA6A0(struct unk_0004 *p)
{
    void (*fn)(void);
    int r;

    if (!p) return 0;
    fn = p->handler;
    r = fn != func_000A6100 && fn != func_000A61D0 && fn != func_000A6250
        && fn != func_000A62C0 && fn != func_000A6300 && fn != func_000A6340
        && fn != func_000A6380 && fn != func_000A63C0 && fn != func_000A6400
        && fn != func_000A6440 && fn != func_000A6480 && fn != func_000A64C0
        && fn != func_000A6500 && fn != func_000A6580 && fn != func_000A6E20
        && fn != func_000A6640 && fn != func_000A6670 && fn != func_000A66A0
        && fn != func_000A66D0 && fn != func_000A6740 && fn != func_000A67B0
        && fn != func_000A6820 && fn != func_000A6850 && fn != func_000A6880
        && fn != func_000A68B0 && fn != func_000A68E0 && fn != func_000B9F60
        && fn != func_000B9F70 && fn != func_000BA060 && fn != func_000BA150
        && fn != func_000BA240;
    return r != 0;
}

struct unk_049C {
    u8 pad_000[0xaa];
    s16 f_0aa, f_0ac, f_0ae;
    u8 pad_0b0[0x22];
    s16 f_0d2, f_0d4, f_0d6, f_0d8, f_0da, f_0dc;
    u8 pad_0de[0xe];
    s16 f_0ec, f_0ee, f_0f0, f_0f2;
    u8 pad_0f4[4];
    s16 f_0f8;
    u8 pad_0fa[8];
    s16 f_102;
    u8 pad_104[6];
    s16 f_10a, f_10c, f_10e, f_110;
    u8 pad_112[6];
    s16 f_118;
    u8 pad_11a[0xb8];
    u8 f_1d2;
    u8 pad_1d3[0x41];
    s16 f_214, f_216, f_218;
    u8 pad_21a[0x3e];
    s16 f_258;
    u8 pad_25a[0x44];
    s16 f_29e;
    u8 pad_2a0[0x1de];
    u8 f_47e;
    u8 pad_47f[0x1d];
};
struct unk_0016 {
    u8 pad_00[4];
    u8 kind, owner;
    u8 pad_06[0x10];
};
extern struct unk_049C tacrec_table[];
extern struct unk_0016 D_0011F118[], D_0011FD8E[];
extern s16 D_001B24AC[], D_000E6D42;

/* void: EAX is not set as a return value. */
void func_000BAC50(void)
{
    int i, off, idx, c;
    s16 v;
    struct unk_049C *p;
    struct unk_0016 *e, *end;
    end = D_0011FD8E;
    i = 0;
    off = 0;
    for (; i < D_000E6D42; i++) {
        idx = *(s16 *)((u8 *)D_001B24AC + off);
        p = &tacrec_table[idx];
        if (p->f_47e) {
            p->f_0f8 = 0;
            p->f_102 = 0;
            p->f_0ec = 0;
            p->f_0f0 = 8;
            p->f_1d2 = 0;
            p->f_118 = -1;
            v = p->f_0aa;
            p->f_29e = -1;
            p->f_0d8 = v;
            p->f_10a = v;
            p->f_0d2 = v;
            p->f_214 = v;
            v = p->f_0ac;
            p->f_0da = v;
            p->f_10c = v;
            p->f_0d4 = v;
            p->f_216 = v;
            v = p->f_0ae;
            p->f_0dc = v;
            p->f_10e = v;
            p->f_0d6 = v;
            p->f_218 = v;
            p->f_110 = p->f_0f0;
            p->f_0f2 = p->f_0ee;
            e = D_0011F118;
            p->f_258 = -1;
            if (end > e) {
                do {
                    if (e->kind == 0x14) {
                        c = e->owner;
                        if (c == idx) e->kind = 0;
                    }
                    e++;
                } while (e < D_0011FD8E);
            }
            p->f_47e = 0;
        }
        off += 2;
    }
}

INCLUDE_ASM(func_000BADA0);
INCLUDE_ASM(func_000BB000);


 /* size: 0x49C */
 /* size: 0x16 */
