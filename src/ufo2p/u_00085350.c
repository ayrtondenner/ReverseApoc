/*
 * src/ufo2p/u_00085350.c: translation unit u_00085350 of UFO2P.EXE, 0x00085350..0x000862C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00085350`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00085350);
INCLUDE_ASM(func_00085500);
INCLUDE_ASM(func_00085570);
INCLUDE_ASM(func_000855E0);

extern char D_000D28FC[];
extern int D_000F60FC;
extern void *D_00170EA0;
extern char D_001A697D[];
extern char D_001A69CD[];
extern int strcmp(const char *a, const char *b);
extern char *strcpy(char *dst, const char *src);
#pragma intrinsic(strcpy)
extern void *fopen(const char *name, const char *mode);
extern int fclose(void *fp);
extern unsigned int fread(void *buf, unsigned int size, unsigned int count, void *fp);
extern int fseek(void *fp, long offset, int whence);
extern char *func_000B26C0(char *name);
extern void func_0007B2E7(void *data, u16 x, u16 y);

void func_000859D0(char *name, int *offsets, unsigned int count, u16 index, u16 x, u16 y)
{
    void *fp;
    void *file;
    unsigned int size;

    if (index != D_000F60FC || strcmp(name, D_001A697D) != 0) {
        strcpy(D_001A69CD, func_000B26C0(name));
        D_001A697D[0] = 0;
        D_000F60FC = -1;
        file = fp = fopen(D_001A69CD, D_000D28FC);
        fseek(fp, offsets[0] * 4, 0);
        if (index < count - 1) {
            size = (offsets[1] - offsets[0]) * 4;
            if (size >= 0x4A38) {
                goto close;
            }
        } else if (index == count - 1) {
            size = 0x4A38;
        } else {
            goto close;
        }
        fread(D_00170EA0, 1, size, fp);
        func_0007B2E7(D_00170EA0, x, y);
        D_000F60FC = index;
        strcpy(D_001A697D, name);
close:
        fclose(file);
    } else {
        func_0007B2E7(D_00170EA0, x, y);
    }
}

INCLUDE_ASM(func_00085B30);
