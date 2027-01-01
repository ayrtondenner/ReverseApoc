/*
 * src/tacp/u_0009f4f0.c: translation unit u_0009f4f0 of TACP.EXE, 0x0009F4F0..0x0009F5F0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0009f4f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0072 {
    /* 0x00 */ u8 flag;
    /* 0x01 */ u8 pad_01;
    /* 0x02 */ u8 kind[4]; /* an unaligned dword */
    /* 0x06 */ u8 count[4]; /* an unaligned dword */
    /* 0x0A */ u8 data[0x68]; /* dwords */
}; /* size: 0x72 */

extern struct unk_0072 D_00276BD4[];
extern char D_002A179C[];

int func_0009F8A0(int kind, int *count, void *arg2);
int func_0009F680(void);
void func_00095850(void);

/* Stores a record in the first free slot; returns the slot, -1 or -2. */
int func_0009F4F0(int kind, int count, int *src)
{
    u8 *p;
    int *from;
    int slot;
    int i;
    char found;

    if (func_0009F8A0(kind, &count, D_002A179C) < 0) {
        return -1;
    }
    found = 0;
    for (i = 0; i < 100; i++) {
        if (D_00276BD4[i].flag == 0) {
            found = 1;
            break;
        }
    }
    if (!found) {
        if (func_0009F680() != 0) {
            return -2;
        }
        for (i = 0; i < 100; i++) {
            if (D_00276BD4[i].flag == 0) {
                found = 1;
                break;
            }
        }
        if (!found) {
            func_00095850();
            i = 0;
        }
    }
    slot = i;
    p = (u8 *)D_00276BD4 + i * 0x72;
    *p = 1;
    *(int *)(p + 2) = kind;
    *(int *)(p + 6) = count;
    from = src;
    p += 10;
    for (i = 0; i < count; i++) {
        *(int *)p = *from++;
        p += 4;
    }
    return slot;
}

/* void: EAX holds i * 0x72 at ret, not a result; the callers decide. */
void func_0009F5E0(int i)
{
    D_00276BD4[i].flag = 0;
}
