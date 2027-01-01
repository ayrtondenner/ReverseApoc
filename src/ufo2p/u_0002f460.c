/*
 * src/ufo2p/u_0002f460.c: translation unit u_0002f460 of UFO2P.EXE, 0x0002F460..0x0002F750 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002f460`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern char *D_00170EA8;

int func_0002F460(char *p)
{
    int result;
    float f;

    if (p != D_00170EA8)
        *(float *)(p + 0x2a) = (float)**(int **)(p + 0xc);
    f = (float)*(short *)(p + 0x20) * *(float *)(p + 0x2a);
    f = f / (float)(*(int *)(p + 0x14) - *(int *)(p + 0x10));
    if (*(unsigned char *)(p + 0x1d) == 1) {
        result = (int)((float)*(int *)(*(char **)(p + 4) + 0x10) - f);
        result += ((*(int *)(*(char **)p + 0x18) - *(int *)(*(char **)p + 0x10)) -
             (*(short *)(p + 0x28) - *(short *)(p + 0x24))) / 2;
    } else
        result = (int)((float)(*(int *)(*(char **)p + 0x18) - *(short *)(p + 0x24)) + f);
    return result;
}

extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;

struct unk_002E {
    /* 0x00 */ s32 unk_00;
    /* 0x04 */ s32 unk_04;
    /* 0x08 */ void *unk_08;
    /* 0x0C */ s32 unk_0C;
    /* 0x10 */ u8 pad_10[0x12];
    /* 0x22 */ s16 unk_22;
    /* 0x24 */ s16 unk_24;
    /* 0x26 */ s16 unk_26;
    /* 0x28 */ s16 unk_28;
    /* 0x2A */ u8 pad_2A[4];
}; /* size: 0x2E */

int func_0002F3C0(char *p);
void func_0007B2E7(void *data, u16 x, u16 y);

/* The result is void: eax only holds the last restored global at ret. */
void func_0002F510(int r_eax)
{
    struct unk_002E *p;
    int a;
    int c;
    int b;
    int d;
    int x;
    int y;

    p = (struct unk_002E *)r_eax;
    a = D_000D4CD6;
    b = D_000D4CDA;
    c = D_000D4CD8;
    d = D_000D4CDC;
    if (p->unk_08 != 0) {
        x = func_0002F3C0((char *)p);
        y = func_0002F460((char *)p);
        D_000D4CD6 = x;
        D_000D4CDA = x + p->unk_26 - p->unk_22;
        D_000D4CD8 = y;
        D_000D4CDC = y + p->unk_28 - p->unk_24;
        func_0007B2E7(p->unk_08, x, y);
    }
    D_000D4CD6 = a;
    D_000D4CDA = b;
    D_000D4CD8 = c;
    D_000D4CDC = d;
}

extern char *D_00182D60;
extern char *D_00182DEC;
extern char *D_001A1128;
void *memcpy(void *dst, const void *src, unsigned int n);
#pragma intrinsic(memcpy)

/* void or int: EAX is not set at ret, so void */
void func_0002F5E0(struct unk_002E *p)
{
    int a, b, c, d;

    a = D_000D4CD6;
    b = D_000D4CDA;
    c = D_000D4CD8;
    d = D_000D4CDC;
    if (p->unk_08 != 0) {
        int x, y, i, width;
        char *dst, *src;

        x = func_0002F3C0((char *)p);
        y = func_0002F460((char *)p);
        D_000D4CD6 = x;
        D_000D4CD8 = y;
        D_000D4CDA = x + p->unk_26 - p->unk_22;
        D_000D4CDC = p->unk_28 + y - p->unk_24;
        width = p->unk_26 - p->unk_22;
        dst = D_00182DEC + x + y * 640;
        if (D_001A1128 == 0) {
            src = D_00182D60 + x + (y - 352) * 640;
        } else {
            src = D_001A1128 + x + y * 640;
        }
        for (i = y; i < D_000D4CDC; i++) {
            memcpy(dst, src, width);
            dst += 640;
            src += 640;
        }
    }
    D_000D4CD6 = a;
    D_000D4CDA = b;
    D_000D4CD8 = c;
    D_000D4CDC = d;
}

extern char D_00170CD0[];
extern char D_00170E9C[];
void func_0002F510(int);

void func_0002F720(int r_eax)
{
    int r_edx;

    r_edx = (int)D_00170CD0;
    if (((unsigned)(int)D_00170CD0) >= ((unsigned)(int)D_00170E9C)) goto L2F74C;
L2F72E:;
    if ((*(int *)((char *)r_edx + 12)) == 0) goto L2F741;
    if ((*(int *)((char *)r_edx + 8)) == 0) goto L2F741;
    func_0002F510(r_edx);
L2F741:;
    r_edx = r_edx + 46;
    if (((unsigned)r_edx) < ((unsigned)(int)D_00170E9C)) goto L2F72E;
L2F74C:;
    return;
}
