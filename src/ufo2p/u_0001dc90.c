/*
 * src/ufo2p/u_0001dc90.c: translation unit u_0001dc90 of UFO2P.EXE, 0x0001DC90..0x0001DE90 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0001dc90`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern int D_00183C00[];

/* Walks the line (x1, y1)..(x2, y2) and records an x per row. */
void func_0001DC90(int x1, int y1, int x2, int y2)
{
    int d;
    int x;
    int y;
    int dx;
    int dy;
    int sx;
    int sy;
    int c;
    int m;

    x = x1;
    y = y1;
    d = 0;
    dx = x2 - x1;
    dy = y2 - y1;
    sx = 1;
    sy = 1;
    if (dx < 0) {
        sx = -1;
        dx = -dx;
    }
    if (dy < 0) {
        sy = -1;
        dy = -dy;
    }
    if (dx > dy) {
        c = 2 * dx;
        m = 2 * dy;
        D_00183C00[y] = x;
        while (x != x2) {
            x += sx;
            d += m;
            if (d > dx) {
                y += sy;
                d -= c;
                D_00183C00[y] = x;
            }
        }
    } else {
        c = 2 * dy;
        m = 2 * dx;
        while (y != y2) {
            D_00183C00[c] = x;
            y += sy;
            d += m;
            if (d > dy) {
                x += sx;
                d -= c;
            }
        }
    }
}

extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern int D_00182DEC;
extern int D_00184600[];

void func_0001DB70(int y1, int x1, int y2, int x2);
void func_00018431(int offset, int color);

/* Draws the rectangle (x1, y1)..(x2, y2) from a source scaled through two lookup tables. */
void func_0001DD80(int x1, int y1, int x2, int y2)
{
    int x;
    int t;
    int offset;
    int source;

    func_0001DB70(D_000D4CD8, y1, D_000D4CDC, y2);
    func_0001DC90(D_000D4CD6, x1, D_000D4CDA, x2);
    if (y2 < y1) {
        t = y2;
        y2 = y1;
        y1 = t;
    }
    if (x2 < x1) {
        t = x2;
        x2 = x1;
        x1 = t;
    }
    offset = y1 * 640;
    while (y1 != y2) {
        source = D_00184600[y1];
        for (x = x1; x != x2; x++) {
            func_00018431(x + offset, *(unsigned char *)(D_00182DEC + source + D_00183C00[x]));
        }
        offset += 640;
        y1++;
    }
}
