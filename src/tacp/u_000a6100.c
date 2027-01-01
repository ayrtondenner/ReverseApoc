/*
 * src/tacp/u_000a6100.c: translation unit u_000a6100 of TACP.EXE, 0x000A6100..0x000A6D10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a6100`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_000E4C18;
extern short D_000E4D6E;
extern char D_000E6CC0[];
extern char D_001EBDDC[];
void func_0003D0B0(void);
void func_000A72F0(void);
void func_000A73D0(void);
int func_000AF990(int, int, int, int, int);
extern char D_000E6CC0[];
extern char D_001EBDDC[];
int func_000AF990(int, int, int, int, int);
extern char D_000E6CC0[];
extern char D_000E6CC0[];
extern char D_000E6CC0[];
extern char D_000E6CC0[];
extern char D_000E6CC0[];
extern char D_000E6CC0[];
extern char D_000E6CC0[];
extern char D_000E6CC0[];
extern char D_001EBDDC[];
int func_000AF990(int, int, int, int, int);

void func_000A61D0(void)
{
    int lim;
    short one;

    lim = D_000E4C18 - 1;
    if (lim >= 8) {
        lim = 8;
    }
    if (D_000E4D6E < lim) {
        one = 1;
        D_000E4D6E = D_000E4D6E + 1;
        func_0003D0B0();
        func_000A73D0();
        func_000A72F0();
        *(short *)D_000E6CC0 = one;
    } else {
        func_000AF990(185, -11, -1, -1, 0);
    }
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
}
INCLUDE_ASM(func_000A6250);

/* void: EAX holds a callee's result at ret, and no caller of this row is read here. */
void func_000A62C0(void)
{
    D_000E4D6E = 0;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    func_000A72F0();
    *(short *)D_000E6CC0 = 1;
}

/* void: the final store is of ebx, which holds the constant 1 across the last call. */
void func_000A6300(void)
{
    short v;

    D_000E4D6E = 1;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    v = 1;
    func_000A72F0();
    *(short *)D_000E6CC0 = v;
}

/* void: EAX and EDX are not read here; the callees' results are not used. */
void func_000A6340(void)
{
    short v;

    D_000E4D6E = 2;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    v = 1;
    func_000A72F0();
    *(short *)D_000E6CC0 = v;
}

/* void: EAX at ret is the result of func_000A72F0, which no caller here reads. */
void func_000A6380(void)
{
    D_000E4D6E = 3;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    func_000A72F0();
    *(short *)D_000E6CC0 = 1;
}

/* void: EAX is not read at ret; the callers of this row are not read. */
void func_000A63C0(void)
{
    s16 v;

    D_000E4D6E = 4;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    v = 1;
    func_000A72F0();
    *(short *)D_000E6CC0 = v;
}

/* void: EAX holds the last callee's result at ret; no caller reads it in this unit. */
void func_000A6400(void)
{
    D_000E4D6E = 5;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    func_000A72F0();
    *(short *)D_000E6CC0 = 1;
}

void func_000A6440(void)
{
    short v;

    D_000E4D6E = 6;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    v = 1;
    func_000A72F0();
    *(short *)D_000E6CC0 = v;
}

/* void: EAX is not read at ret; the constant 1 lives in EBX across the call to func_000A72F0. */
void func_000A6480(void)
{
    short one;

    D_000E4D6E = 7;
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_000A73D0();
    one = 1;
    func_000A72F0();
    *(short *)D_000E6CC0 = one;
}

INCLUDE_ASM(func_000A64C0);
extern char D_000E6CCC[];
extern char D_001EC594[];
extern char D_001ED294[];
void func_000A7200(void);
struct unk_0034 {
    /* 0x00 */ s32 handler;
    /* 0x04 */ u8 pad_04[0x1C];
    /* 0x20 */ s32 active;
    /* 0x24 */ u8 pad_24[0x10];
};

void func_000A6500(void)
{
    struct unk_0034 *p;
    struct unk_0034 *end;

    *(u8 *)D_000E6CCC = *(u8 *)D_000E6CCC + 1;
    if (*(u8 *)D_000E6CCC == 3) {
        *(u8 *)D_000E6CCC = 0;
    }
    func_0003D0B0();
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    p = (struct unk_0034 *)D_001EC594;
    end = (struct unk_0034 *)D_001ED294;
    for (; p < end; p++) {
        if (p->active != 0 && p->handler == (s32)func_000A6500) {
            p->active = 0;
        }
    }
    func_000A7200();
    *(short *)D_000E6CC0 = 1;
}

void func_00027841(int, int, int, int, int);
void func_000260A0(void);
void func_000267BB(char *);
void func_0002673F(void);
extern char D_000E4D7C[];
extern char D_000E6C38[];
extern char D_000E6CD6[];
extern char D_000E6CD8[];
extern char D_002B6F6A[];
extern char D_002B6F68[];

/* void: EAX is not read at ret; the two paths end in calls whose results are unused. */
void func_000A6100(void)
{
    short flag;

    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    flag = *(short *)D_000E6C38 == 0;
    *(short *)D_000E6CC0 = 1;
    *(short *)D_000E6C38 = flag;
    if (flag == 0) {
        func_00027841(0, 0, 640, 352, 0);
        func_000260A0();
        func_000267BB(D_000E4D7C);
        *(short *)D_002B6F6A = *(short *)D_000E6CD6 + 11;
        *(short *)D_002B6F68 = *(short *)D_000E6CD8 - 7;
        func_0003D0B0();
        *(short *)D_000E6C38 = 0;
    } else {
        func_0002673F();
        *(short *)D_000E6CD6 = *(short *)D_002B6F6A - 11;
        *(short *)D_000E6C38 = 1;
        *(short *)D_000E6CD8 = *(short *)D_002B6F68 + 7;
        func_0003D0B0();
    }
}

extern char D_000E6D4E[];
extern char D_00284CEE[];

/* void: EAX holds only the toggled word at ret; callers not read. */
void func_000A6580(void)
{
    *(short *)D_000E6D4E = *(short *)D_000E6D4E == 0;
    *(short *)D_00284CEE = 1;
    *(short *)D_000E6CC0 = 1;
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
}

struct unk_0010 {
    /* 0x00 */ u8 pad_00[4];
    /* 0x04 */ u8 kind;
    /* 0x05 */ u8 unit;
    /* 0x06 */ u8 pad_06[8];
    /* 0x0E */ s16 field_0E;
}; /* size: 0x10 */

extern char D_000E6D42[];
extern char D_001B24AC[];
extern struct unk_0010 *func_00021180(void);

/* int with no return: the matched callers in this unit read EAX through int func_000A65D0(int, int). */
int func_000A65D0(int a, int b)
{
    struct unk_0010 *p;
    int i;
    int j;

    if (*(short *)D_000E6D42 != 0) {
        for (i = 0, j = 0; i < *(short *)D_000E6D42; i++) {
            p = func_00021180();
            if (p != 0) {
                p->unit = *(u8 *)((char *)D_001B24AC + j);
                p->field_0E = b;
                p->kind = a;
            }
            j += 2;
        }
    } else {
        func_000AF990(185, -11, -1, -1, 0);
    }
}

int func_000A65D0(int, int);
extern char D_00284CEE[];

int func_000A6640(void)
{
    int r_eax;

    r_eax = func_000A65D0(4, 0);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
    return r_eax;
}


int func_000A65D0(int, int);
extern char D_00284CEE[];

int func_000A6670(void)
{
    int r_eax;

    r_eax = func_000A65D0(4, 1);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
    return r_eax;
}

int func_000A65D0(int, int);
extern char D_00284CEE[];

void func_000A66A0(void)
{
    func_000A65D0(4, 2);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
}

int func_000A65D0(int, int);
extern char D_00284CEE[];
extern unsigned char D_0027A0EA;
extern unsigned char D_0027A0EB;
extern unsigned char D_0027A0EC;
extern short D_000E6D62;
extern short D_000E6D60;
extern char D_000E6D42[];
void func_000BAC50(void);

void func_000A66D0(void)
{
    func_000A65D0(3, 0);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
    if (D_0027A0EA != 0 && D_0027A0EB == D_000E6D62 && D_0027A0EC == D_000E6D60
            && *(short *)((D_000E6D42)) > 0) {
        func_000BAC50();
    }
}

void func_000A6740(void)
{
    func_000A65D0(3, 1);
    *(short *)D_00284CEE = 1;
    *(short *)D_000E6CC0 = 1;
    if (D_0027A0EA != 0 && D_0027A0EB == D_000E6D62 && D_0027A0EC == D_000E6D60
            && *(short *)D_000E6D42 > 0) {
        func_000BAC50();
    }
}
/* void: EAX is not a definite return value; callers not read. */
void func_000A67B0(void)
{
    func_000A65D0(3, 2);
    *(short *)D_00284CEE = 1;
    *(short *)D_000E6CC0 = 1;
    if (D_0027A0EA != 0 && D_0027A0EB == D_000E6D62 && D_0027A0EC == D_000E6D60
            && *(short *)D_000E6D42 > 0) {
        func_000BAC50();
    }
}
int func_000A65D0(int, int);
extern char D_00284CEE[];

int func_000A6820(void)
{
    int r_eax;

    r_eax = func_000A65D0(22, 0);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
    return r_eax;
}

int func_000A65D0(int, int);
extern char D_00284CEE[];

int func_000A6850(void)
{
    int r_eax;

    r_eax = func_000A65D0(22, 3);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
    return r_eax;
}

int func_000A65D0(int, int);
extern char D_00284CEE[];

int func_000A6880(void)
{
    int r_eax;

    r_eax = func_000A65D0(22, 2);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
    return r_eax;
}

int func_000A65D0(int, int);
extern char D_00284CEE[];

int func_000A68B0(void)
{
    int r_eax;

    r_eax = func_000A65D0(22, 1);
    *(short *)((D_00284CEE)) = 1;
    *(short *)((D_000E6CC0)) = 1;
    return r_eax;
}

extern char D_0010A0FA[];
extern char D_000E6D44[];

void func_000A68E0(void)
{
    int i;
    int j;
    int key;
    int sel;
    u8 u;
    struct unk_0010 *p;

    if (*(short *)D_000E6D42 != 0) {
        sel = *(short *)D_000E6D44;
        sel = ((short *)D_001B24AC)[sel];
        key = *(short *)(D_0010A0FA + sel * 0x49c);
        for (i = 0, j = 0; i < *(short *)D_000E6D42; j += 2, i++) {
            if (*(short *)(D_0010A0FA + *(short *)(D_001B24AC + j) * 0x49c) == key) {
                p = func_00021180();
                if (p != 0) {
                    u = *(u8 *)(D_001B24AC + j);
                    p->kind = 13;
                    p->field_0E = 0;
                    p->unit = u;
                }
            }
        }
        *(short *)D_00284CEE = 1;
        *(short *)D_000E6CC0 = 1;
        if (D_0027A0EA != 0 && D_0027A0EB == D_000E6D62 && D_0027A0EC == D_000E6D60) {
            func_000BAC50();
        }
    } else {
        func_000AF990(185, -11, -1, -1, 0);
    }
}

extern char D_000E6D42[];
extern char D_000E6D44[];
extern char D_001B24AC[];
extern char D_00109EFE[];

int func_000A69C0(void)
{
    int r_eax;

    if ((*(short *)((D_000E6D42))) == 0) goto LA6A0E;
    r_eax = *(signed char *)((D_00109EFE + ((((short *)D_001B24AC)[*(short *)((D_000E6D44))]) * 1180)));
    if ((*(signed char *)((D_00109EFE + ((((short *)D_001B24AC)[*(short *)((D_000E6D44))]) * 1180)))) != -1) goto LA6A0E;
    if ((*(int *)((D_001EBDDC))) == 0) goto LA6A00;
    *(int *)((D_001EBDDC)) = r_eax;
    return r_eax;
LA6A00:;
    *(int *)((D_001EBDDC)) = 2;
    return r_eax;
LA6A0E:;
    r_eax = func_000AF990(185, -11, -1, -1, 0);
    return r_eax;
}

extern char D_0010A188[];
extern char D_00109F02[];
extern char D_00109F04[];
extern char D_0010A180[];
extern char D_0010A184[];
extern char D_0010A349[];
extern int D_001B25E4;
extern short D_001EF050;
extern short D_0027A860;
void func_00021E30(int);

/* void: EAX is the callee's result on the fallback path only; callers not read. */
void func_000A6A30(void)
{
    int ok;
    int off;

    ok = 0;
    if (*(short *)D_000E6D42 != 0) {
        off = ((short *)D_001B24AC)[*(short *)D_000E6D44] * 0x49c;
        if (D_0010A188[off] != 0) {
            if (D_0027A860 == 0) {
                if (*(short *)(D_00109F02 + off) != -1 && D_0010A349[off] != 5) {
                    D_0027A860 = 1;
                    func_00021E30(D_001B25E4 + 0x240);
                    ok = 1;
                    if (D_001EF050 != 0) {
                        off = ((short *)D_001B24AC)[*(short *)D_000E6D44] * 0x49c;
                        if (*(short *)(D_0010A180 + off) == D_001EF050 - 1) {
                            *(short *)(D_0010A180 + off) = -1;
                        } else {
                            *(short *)(D_0010A184 + off) = -1;
                        }
                        D_001EF050 = 0;
                    }
                }
            } else {
                D_0027A860 = 0;
                func_00021E30(D_001B25E4);
                ok = 1;
            }
        }
    }
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_0003D0B0();
    if (ok == 0) {
        func_000AF990(185, -11, -1, -1, 0);
    }
}

/* void: EAX is the callee's result on the fallback path only; callers not read. */
void func_000A6B60(void)
{
    int ok;
    int off;

    ok = 0;
    if (*(short *)D_000E6D42 != 0) {
        off = ((short *)D_001B24AC)[*(short *)D_000E6D44] * 0x49c;
        if (D_0010A188[off] != 0) {
            if (D_0027A860 == 0) {
                if (*(short *)(D_00109F04 + off) != -1 && D_0010A349[off] != 5) {
                    D_0027A860 = 2;
                    func_00021E30(D_001B25E4 + 0x240);
                    ok = 1;
                    if (D_001EF050 != 0) {
                        off = ((short *)D_001B24AC)[*(short *)D_000E6D44] * 0x49c;
                        if (*(short *)(D_0010A180 + off) == D_001EF050 - 1) {
                            *(short *)(D_0010A180 + off) = -1;
                        } else {
                            *(short *)(D_0010A184 + off) = -1;
                        }
                        D_001EF050 = 0;
                    }
                }
            } else {
                D_0027A860 = 0;
                func_00021E30(D_001B25E4);
                ok = 1;
            }
        }
    }
    if (*(int *)D_001EBDDC != 0) {
        *(int *)D_001EBDDC = -1;
    }
    func_0003D0B0();
    if (ok == 0) {
        func_000AF990(185, -11, -1, -1, 0);
    }
}

/* void: EAX is the callee's result on the fallback path only, and no caller reads it here. */
void func_000A6C90(void)
{
    int ok;
    int off;
    struct unk_0010 *p;

    ok = 0;
    if (*(short *)D_000E6D42 != 0) {
        off = ((short *)D_001B24AC)[*(short *)D_000E6D44] * 0x49c;
        if (D_0010A188[off] != 0 && *(short *)(D_00109F02 + off) != -1) {
            p = func_00021180();
            if (p != 0) {
                p->kind = 0x20;
                p->unit = *(u8 *)((char *)D_001B24AC + *(short *)D_000E6D44 * 2);
            }
            ok = 1;
        }
    }
    if (ok == 0) {
        func_000AF990(185, -11, -1, -1, 0);
    }
}
