/*
 * src/tacp/u_00099d40.c: translation unit u_00099d40 of TACP.EXE, 0x00099D40..0x0009B0E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00099d40`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

extern float D_00310838[];
extern char D_00310850[];
int func_00099DE0(int a, int b, int *handle, char *buf);
int func_0009F330(int a, int handle, char *buf, int count, float *out);

/* void: EAX only holds a callee's result at ret, so the bytes cannot tell. */
void func_00099D40(int a, int b, int row, float *out)
{
    int handle;
    int i;
    int j;
    float sum;
    float w;

    *out = 0.0f;
    if (func_00099DE0(a, b, &handle, D_00310850) != 0) {
        return;
    }
    func_0009F330(11, handle, D_00310850, 6, D_00310838);
    sum = 0.0f;
    i = 0;
    j = row * 12;
    do {
        w = *(float *)((char *)D_00310838 + j);
        *out += i * w;
        sum += w;
        i++;
        j += 4;
    } while (i < 3);
    *out /= sum;
}

INCLUDE_ASM(func_00099DE0);
INCLUDE_ASM(func_0009A0B0);
INCLUDE_ASM(func_0009A4D0);
INCLUDE_ASM(func_0009A890);
INCLUDE_ASM(func_0009AB70);
INCLUDE_ASM(func_0009AD80);
INCLUDE_ASM(func_0009AF20);
INCLUDE_ASM(func_0009AFD0);
