/*
 * src/tacp/u_00040b40.c: translation unit u_00040b40 of TACP.EXE, 0x00040B40..0x00040E30 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00040b40`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00040B40);
INCLUDE_ASM(func_00040B70);

extern u8 *D_000E6080;
extern int func_00063C90(u8 *unit, int side, int target);

/* void: EAX holds nothing meaningful at ret. */
void func_00040BF0(int side, u8 *unit)
{
    int step;
    int x;
    int n;
    int i;
    u8 *dst;
    u8 color;

    if (side == 0) {
        n = func_00063C90(unit, 0, -1);
        x = 0x106;
        step = 1;
    } else {
        n = func_00063C90(unit, 1, -1);
        x = 0x179;
        step = -1;
    }
    n = n / 2;
    if (n > 50)
        n = 49;
    n = 50 - n;
    dst = D_000E6080 + 474 * 640 + x;
    for (i = 0; i < 50; i++) {
        if (i >= n)
            color = 0;
        else
            color = 0xd9 - i * 7 / n;
        dst[0] = color;
        dst[640] = color;
        dst += step;
    }
}

extern short D_000E4D74;
extern short D_000E4D76;
extern short D_000E4D78;
extern short D_000E4D7A;

extern void func_00026197(void);

/* void: EAX only holds the last restored value at ret. */
void func_00040CB0(int side, void *unit)
{
    int x1;
    int y1;
    int x2;
    int y2;

    x1 = D_000E4D74;
    y1 = D_000E4D76;
    x2 = D_000E4D78;
    y2 = D_000E4D7A;
    D_000E4D76 = 0x1da;
    D_000E4D7A = 0x1dc;
    if (side == 0) {
        D_000E4D74 = 0x106;
        D_000E4D78 = 0x138;
    } else {
        D_000E4D74 = 0x148;
        D_000E4D78 = 0x17a;
    }
    func_00040BF0(side, unit);
    func_00026197();
    D_000E4D74 = x1;
    D_000E4D76 = y1;
    D_000E4D78 = x2;
    D_000E4D7A = y2;
}

extern void func_00027841(int x1, int y1, int x2, int y2, int color);

/* void: EAX holds nothing meaningful at ret. */
void func_00040D50(int count, int total, int x)
{
    int step;
    int y;
    int i;
    int height;
    u8 color;

    color = 0xa3;
    func_00027841(x, 0x17d, x + 2, 0x1d7, 0xeb);
    if (count == 0 || total == -1)
        return;
    if (total < count)
        count = total;
    step = 90 / total;
    if (step > 1) {
        y = 0x1d7;
        for (i = 0; i < count; i++) {
            func_00027841(x, y, x + 2, y - step + 1, color);
            y -= step;
        }
    } else {
        height = count * 90 / total;
        func_00027841(x, 0x1d7, x + 2, 0x1d7 - height, color);
    }
}
