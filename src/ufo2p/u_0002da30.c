/*
 * src/ufo2p/u_0002da30.c: translation unit u_0002da30 of UFO2P.EXE, 0x0002DA30..0x0002E430 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002da30`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0002DA30);
INCLUDE_ASM(func_0002DCE0);
struct unk_0006 {
    /* 0x000 */ s16 x;
    /* 0x002 */ s16 y;
    /* 0x004 */ s16 state;
};
struct unk_0104 {
    /* 0x000 */ s32 unk_000[64];
    /* 0x100 */ s32 unk_100[1];
};
extern struct unk_0104 *D_00182D78;
extern s32 *D_00182D5C;
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
void func_0007B2E7(s32 *a, unsigned short b, unsigned short c);

void func_0002DFA0(struct unk_0006 *p)
{
    struct unk_0104 *t = D_00182D78;
    int index;
    int *base;

    D_000D4CD6 = p->x;
    D_000D4CD8 = p->y;
    D_000D4CDA = D_000D4CD6 + 0x12;
    D_000D4CDC = D_000D4CD8 + 0x10;
    func_0007B2E7((index = t->unk_100[p->state], base = D_00182D5C, base += index), D_000D4CD6, D_000D4CD8);
}

INCLUDE_ASM(func_0002E020);
INCLUDE_ASM(func_0002E030);
INCLUDE_ASM(func_0002E100);
INCLUDE_ASM(func_0002E280);


struct unk_0242 {
    /* 0x000 */ struct unk_0006 entries[96];
    /* 0x240 */ s16 count;
}; /* size: 0x242 */


extern volatile short D_000D4CE0;
extern volatile short D_000D4CE2;
extern volatile short D_00183AF2;
void func_000B5B70(int a, int b, int c, int d, int e);
void func_0001695B(void);
void func_000B5E30(void);
void func_000B5FD0(void);

short func_0002DDF0(struct unk_0242 *p)
{
    short x;
    short result;
    short y;
    short i;
    short flag;
    struct unk_0006 *entry;

    result = 0;
    entry = p->entries;
    x = D_000D4CE0;
    y = D_000D4CE2;
    if (D_00183AF2 == 1) {
        for (i = 0; i < p->count; i++, entry++) {
            if (x > entry->x && x < entry->x + 18 && y > entry->y && y < entry->y + 16) {
                func_000B5B70(49, -11, -1, -1, 0);
                result = i + 1;
                entry->state ^= 1;
                D_000D4CD6 = entry->x;
                D_000D4CD8 = entry->y;
                D_000D4CDA = D_000D4CD6 + 18;
                D_000D4CDC = D_000D4CD8 + 16;
                func_0007B2E7(&D_00182D5C[D_00182D78->unk_100[entry->state]], D_000D4CD6, D_000D4CD8);
                func_0001695B();
                do {
                    func_000B5E30();
                    func_000B5FD0();
                    flag = 1;
                    if (D_000D4CE0 > entry->x && D_000D4CE0 < entry->x + 18
                        && D_000D4CE2 > entry->y && D_000D4CE2 < entry->y + 16)
                        flag ^= 1;
                } while (D_00183AF2 == 1 && flag == 0);
            }
        }
    }
    return result;
}

struct unk_0009 {
    /* 0x00 */ s16 unk_00;
    /* 0x02 */ s16 unk_02;
    /* 0x04 */ s16 unk_04;
    /* 0x06 */ s16 unk_06;
    /* 0x08 */ u8 unk_08;
};
void func_00018005(int a, int b, int c, int d, int e);

/* void or int: EAX only holds the callee's result at ret, so void. */
void func_0002E310(short a, short b, short c, short d, unsigned char e, struct unk_0009 *p)
{
    p->unk_00 = a;
    p->unk_02 = c;
    p->unk_04 = b;
    p->unk_06 = d;
    p->unk_08 = e;
    func_00018005(a, b, c, d, e);
}

INCLUDE_ASM(func_0002E350);

