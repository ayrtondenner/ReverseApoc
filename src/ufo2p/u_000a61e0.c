/*
 * src/ufo2p/u_000a61e0.c: translation unit u_000a61e0 of UFO2P.EXE, 0x000A61E0..0x000A6340 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000a61e0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

typedef struct __iobuf FILE;

extern FILE *fopen(const char *name, const char *mode);
extern int fclose(FILE *fp);
extern int fread(void *buf, int size, int n, FILE *fp);
extern int fwrite(const void *buf, int size, int n, FILE *fp);

extern char *func_000B26C0(char *path);

extern char D_000D3198[];
extern char D_000D31CC[];
extern char D_000D32D4[];
extern char D_000D32E8[];
extern char D_000D32FC[];
extern char D_000D3314[];
extern char D_000D332C[];
extern char D_000D3340[];
extern char D_001A9E70[];

void func_000A61E0(void)
{
    FILE *in;
    FILE *out;
    int n;

    in = fopen(func_000B26C0(D_000D3314), D_000D3198);
    out = fopen(D_000D32D4, D_000D31CC);
    while ((n = fread(D_001A9E70, 1, 0x19000, in)) > 0 ? 1 : 0) {
        fwrite(D_001A9E70, 1, n, out);
    }
    fclose(in);
    fclose(out);

    in = fopen(func_000B26C0(D_000D332C), D_000D3198);
    out = fopen(D_000D32E8, D_000D31CC);
    while ((n = fread(D_001A9E70, 1, 0x19000, in)) > 0 ? 1 : 0) {
        fwrite(D_001A9E70, 1, n, out);
    }
    fclose(in);
    fclose(out);

    in = fopen(func_000B26C0(D_000D3340), D_000D3198);
    out = fopen(D_000D32FC, D_000D31CC);
    while ((n = fread(D_001A9E70, 1, 0x19000, in)) > 0 ? 1 : 0) {
        fwrite(D_001A9E70, 1, n, out);
    }
    fclose(in);
    fclose(out);
}
