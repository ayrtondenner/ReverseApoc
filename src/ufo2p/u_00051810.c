/*
 * src/ufo2p/u_00051810.c: translation unit u_00051810 of UFO2P.EXE, 0x00051810..0x00051A90 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00051810`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0052 {
    /* 0x00 */ int id;
    /* 0x04 */ char pad_04[14];
    /* 0x12 */ short x;
    /* 0x14 */ short y;
    /* 0x16 */ short id2;
    /* 0x18 */ char pad_18[58];
}; /* size: 0x52 */
struct unk_0276 {
    /* 0x00 */ unsigned short id;
    /* 0x02 */ char pad_02[628];
}; /* size: 0x276 */
extern struct unk_0052 D_001716B4[];
extern struct unk_0276 D_00160FD8[];
extern int D_00182770, D_00182CDC, D_00182CE0;
extern int D_000D4D58, D_000D4D5C, D_000E12F8;
extern short D_000D4CD2, D_000D4CD4, D_000D4D42, D_000D4D72, D_000D4D74;
extern short D_00183B04, D_00183B06, D_00183B08;
extern unsigned char D_000DEEFD;
void func_0004DFD0(void);
void func_000515B0(struct unk_0276 *);
void func_0005EDF0(void);
extern char D_00183A56[];
extern char D_000D4E28[];
extern char hover_info_changed[];
extern char D_00183A80[];

/* void or int: EAX is not set before ret, so void */
void func_00051810(void)
{
    struct unk_0052 *p;
    struct unk_0276 *q;
    int i, x, y, a, b, k;
    short j;

    p = D_001716B4;
    i = 0;
    while (i < 120 && p->id != D_00182770) {
        i++;
        p++;
    }
    if (p->x != -1) {
        x = p->x << 5;
        D_000D4D58 = 0;
        D_000D4D5C = 0;
        y = p->y << 5;
        D_00182770 = D_00182770;
        if (x - y - 320 != D_00182CDC || (x + y) / 2 - D_00183B08 * 16 - 176 != D_00182CE0) {
            *(short *)hover_info_changed = 1;
            *(short *)D_00183A80 = 1;
            x = p->x << 5;
            y = p->y << 5;
            D_00182CDC = x - y - 320;
            D_00182CE0 = (x + y) / 2 - D_00183B08 * 16 - 176;
            b = D_00182CE0 - D_00182CDC / 2 - 480;
            a = D_00182CDC + b + 320;
            D_00183B06 = a / 32;
            D_000D4CD2 = a % 32;
            D_00183B04 = b / 32;
            D_000D4CD4 = b % 32;
            D_000D4D42 = D_00182CDC % 2;
            D_000D4D72 = D_00183B06 - 25;
            D_000D4D74 = D_00183B04 - 6;
        }
    } else {
        k = p->id2;
        D_00182770 = D_00182770;
        if (k != -1) {
            for (j = 0; j <= 80 && D_00160FD8[j].id != k; j++) {
            }
            D_00182770 = D_00182770;
            if (j != 81) {
                q = &D_00160FD8[j];
                if (D_000DEEFD) {
                    if (D_000D4D58 == 600) func_0004DFD0();
                    D_000D4D58 = 0;
                    D_000D4D5C = 0;
                    *(short *)hover_info_changed = 1;
                    *(short *)D_00183A80 = 1;
                }
                func_000515B0(q);
            }
        }
    }
    func_0005EDF0();
    D_000E12F8 = 1;
    D_00182770 = D_00182770;
}

void func_00051A60(void)
{
    if ((*(short *)((D_00183A56))) <= 0) goto L51A8B;
    *(short *)((D_000D4E28)) = 9;
    *(short *)((hover_info_changed)) = 1;
    *(short *)((D_00183A80)) = 1;
L51A8B:;
    return;
}
