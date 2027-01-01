/*
 * src/ufo2p/u_00010010.c: translation unit u_00010010 of UFO2P.EXE, 0x00010010..0x00010590 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00010010`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00010010);

extern char D_00170998[];
extern char D_000D0040[];
extern s32 D_000D4CBC;
extern void *D_00182E0C;
void func_00016F03(void);
void func_00016864(void);
void func_000880F0(char *p, s32 a);
void func_000BFF90(void);
void func_00016110(void);
void func_000B5DE0(void);
void func_00013890(void);
void func_000B7280(void);
void func_00018A00(char *name);
char *func_00063800(int a, int b);
void func_0002F160(char *text);
void func_00088150(char *p);
void func_000131C0(void);
void free(void *ptr);

/* The result is not visible in the bytes (eax holds what free leaves), so it is void here. */
void func_00010300(void)
{
    func_00016F03();
    func_00016864();
    func_000880F0(D_00170998, 0);
    func_000BFF90();
    func_00016110();
    func_000B5DE0();
    func_00013890();
    func_000B7280();
    if (D_000D4CBC == 4) {
        func_00018A00(D_000D0040);
        func_00016864();
        func_0002F160(func_00063800(0x16, 0x6b));
        func_00088150(D_00170998);
    }
    func_000880F0(D_00170998, 0);
    func_000131C0();
    free(D_00182E0C);
}

struct unk_0276 {
    /* 0x000 */ s16 unk_000;
    /* 0x002 */ s16 unk_002;
    /* 0x004 */ u8 pad_004[0xCB];
    /* 0x0CF */ u8 unk_0CF;
    /* 0x0D0 */ s16 unk_0D0;
    /* 0x0D2 */ u8 pad_0D2[0x94];
    /* 0x166 */ u8 unk_166;
    /* 0x167 */ u8 pad_167[0x10F];
};
extern struct unk_0276 D_00160FD8[];
extern s16 D_00170FA0;
extern s16 D_00170FC2;
extern s16 D_00183A68;
extern s16 D_00183A6E;
extern s16 D_00183A70;
int func_00010550(void);
int func_00010590(void);
s16 func_0004DB40(struct unk_0276 *a, s16 b);
void func_00058040(s16 a);
s16 func_0005CD00(s16 a);
s16 func_0005D1B0(s16 a, s16 b, s16 c);
void func_0005DAA0(struct unk_0276 *a);
s16 func_00092460(s16 a);

void func_00010390(void)
{
    struct unk_0276 *p;
    s16 i;
    s16 count;
    s16 idx;
    s16 v;

    count = 0;
    for (i = 0; i < D_00183A70; i++) {
        if (func_00010550()) {
            if (D_00170FA0 != 0) {
                D_00170FA0--;
                if (func_00092460(3) != -1) {
                    idx = func_0005D1B0(10, func_0005CD00(D_00183A68 - 1), 3);
                    if (idx >= 0) {
                        p = &D_00160FD8[idx];
                        p->unk_166 = 6;
                        count++;
                        func_0005DAA0(p);
                    }
                }
            }
        } else {
            count = D_00183A70;
            break;
        }
    }
    D_00183A70 -= count;

    count = 0;
    for (i = 0; i < D_00183A6E; i++) {
        if (func_00010590()) {
            if (D_00170FC2 != 0) {
                D_00170FC2--;
                if (func_00092460(3) != -1) {
                    idx = func_0005D1B0(27, func_0005CD00(D_00183A68 - 1), 3);
                    if (idx >= 0) {
                        v = func_0005CD00(D_00183A68 - 1);
                        p = &D_00160FD8[idx];
                        if (func_0004DB40(p, v)) {
                            p->unk_0CF = 0;
                            p->unk_0D0 = v;
                            count++;
                        } else if (p->unk_002 != -1) {
                            func_00058040(idx);
                        }
                    }
                }
            }
        } else {
            count = D_00183A6E;
            break;
        }
    }
    D_00183A6E -= count;
}
INCLUDE_ASM(func_00010550);
