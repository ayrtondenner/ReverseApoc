/*
 * src/tacp/u_00098c00.c: translation unit u_00098c00 of TACP.EXE, 0x00098C00..0x00098D70 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00098c00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern unsigned char D_000EA08B;
extern int D_002A178C;
extern int D_00310364;
extern float D_00310018[];
extern float D_00310030[];
extern char D_00310094[];
extern char D_00310184[];
extern char D_00310274[];

void func_0009CAC0(int a, int b, int *count);
int func_00098D70(int a, int b, int index, int e, int *p5, char *p6, char *p7, char *p8, int *p9,
                  float *p10);
void func_0009F330(int a, int b, float *c, int n, float *out);

int func_00098C00(int a, int b, int c, int d, int e, int *out, float *mean)
{
    int i;
    float sum;
    int other;
    int handle;
    float w;

    if (D_000EA08B != 0 || a == 0x1b) {
        D_002A178C = -1;
        return 0;
    }
    if (D_002A178C == -1) {
        func_0009CAC0(a, 1, &D_00310364);
        if (D_00310364 == 0) {
            *out = -1;
            *mean = 0;
            return 0;
        }
        D_002A178C = 0;
    }
    *out = D_002A178C;
    *mean = 0;
    if (func_00098D70(a, b, D_002A178C, e, &other, D_00310274, D_00310184, D_00310094, &handle,
                      D_00310030) == 0) {
        func_0009F330(d, handle, D_00310030, 6, D_00310018);
        sum = 0;
        for (i = 0; i < 3; i++) {
            w = D_00310018[c * 3 + i];
            *mean += i * w;
            sum += w;
        }
        *mean /= sum;
    }
    D_002A178C++;
    if (D_002A178C < D_00310364) {
        return 1;
    }
    D_002A178C = -1;
    return 0;
}
