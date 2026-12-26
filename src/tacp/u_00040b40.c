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
INCLUDE_ASM(func_00040BF0);
INCLUDE_ASM(func_00040CB0);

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
