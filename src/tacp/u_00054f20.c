/*
 * src/tacp/u_00054f20.c: translation unit u_00054f20 of TACP.EXE, 0x00054F20..0x00056D70 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00054f20`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

int strcmp(const char *a, const char *b);
char *strcpy(char *dst, const char *src);
#pragma intrinsic(strcpy)
void *fopen(const char *name, const char *mode);
int fseek(void *fp, long offset, int whence);
unsigned int fread(void *buf, unsigned int size, unsigned int count, void *fp);
int fclose(void *fp);
char *func_00015AE0(char *name);
void func_000281D7(void *data, u16 x, u16 y);
extern char D_000E2824[];
extern int D_0028DF8C;
extern void *D_002B6D40;
extern char D_002D164C[];
extern char D_002D169C[];

/*
 * func_00054F20: draws entry `index` of the file `name` at x, y. The entry is read from the
 * file unless D_0028DF8C and D_002D164C say it is the one already in the buffer D_002B6D40.
 * Declared void: EAX only holds a callee's result at both returns.
 */
void func_00054F20(char *name, int *offsets, unsigned int count, u16 index, u16 x, u16 y)
{
    void *fp;
    void *file;
    unsigned int size;

    if (index != D_0028DF8C || strcmp(name, D_002D164C) != 0) {
        strcpy(D_002D169C, func_00015AE0(name));
        D_002D164C[0] = 0;
        D_0028DF8C = -1;
        file = fp = fopen(D_002D169C, D_000E2824);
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
        fread(D_002B6D40, 1, size, fp);
        func_000281D7(D_002B6D40, x, y);
        D_0028DF8C = index;
        strcpy(D_002D164C, name);
close:
        fclose(file);
    } else {
        func_000281D7(D_002B6D40, x, y);
    }
}

int clock_read_ticks(void);
extern int D_0028DF70;

/*
 * func_00055080: calls clock_read_ticks and stores its result in D_0028DF70. Neither name is
 * known yet.
 *
 * Declared void because the body only stores: wcc386 gives the same 11 bytes for
 * `void f(void) { D = g(); }` and `int f(void) { return D = g(); }`, so the bytes cannot
 * tell them apart. It stays void until a caller that reads EAX after the call shows
 * otherwise (docs/learnings.md, 2026-10-24, the first TACP match).
 */
void func_00055080(void)
{
    D_0028DF70 = clock_read_ticks();
}

INCLUDE_ASM(func_000550C0);
INCLUDE_ASM(func_00056070);
INCLUDE_ASM(func_000560E0);

void func_00050E40(void);
void func_00050EF0(void);
void func_00051180(void);
void func_000516E0(void);
void func_00051840(void);
void func_00051DB0(void);
void func_000528C0(void);
void func_00053620(void);
void func_000550C0(void);
extern short D_001B8E50;
extern short D_001B8E52;
extern short D_001B8E54;
extern short D_001B8E56;
extern short D_001B8E58;
extern void (*D_001B8E5A)(void);
extern unsigned char D_001B8E5E;
extern unsigned char D_001B8E5F;
extern short D_001B8E60;
extern short D_001B8E62;
extern short D_001B8E64;
extern short D_001B8E66;
extern short D_001B8E68;
extern void (*D_001B8E6A)(void);
extern unsigned char D_001B8E6E;
extern unsigned char D_001B8E6F;
extern short D_001B8E70;
extern short D_001B8E72;
extern short D_001B8E74;
extern short D_001B8E76;
extern short D_001B8E78;
extern void (*D_001B8E7A)(void);
extern unsigned char D_001B8E7E;
extern unsigned char D_001B8E7F;
extern short D_001B8E80;
extern short D_001B8E82;
extern short D_001B8E84;
extern short D_001B8E86;
extern short D_001B8E88;
extern void (*D_001B8E8A)(void);
extern unsigned char D_001B8E8E;
extern unsigned char D_001B8E8F;
extern short D_001B8E90;
extern short D_001B8E92;
extern short D_001B8E94;
extern short D_001B8E96;
extern short D_001B8E98;
extern void (*D_001B8E9A)(void);
extern unsigned char D_001B8E9E;
extern unsigned char D_001B8E9F;
extern short D_001B8EA0;
extern short D_001B8EA2;
extern short D_001B8EA4;
extern short D_001B8EA6;
extern short D_001B8EA8;
extern void (*D_001B8EAA)(void);
extern unsigned char D_001B8EAE;
extern unsigned char D_001B8EAF;
extern short D_001B8EB0;
extern short D_001B8EB2;
extern short D_001B8EB4;
extern short D_001B8EB6;
extern short D_001B8EB8;
extern void (*D_001B8EBA)(void);
extern unsigned char D_001B8EBE;
extern unsigned char D_001B8EBF;
extern short D_001B8EC0;
extern short D_001B8EC2;
extern short D_001B8EC4;
extern short D_001B8EC6;
extern short D_001B8EC8;
extern int D_001B8ECA;
extern unsigned char D_001B8ECE;
extern unsigned char D_001B8ECF;
extern short D_001B8ED0;
extern short D_001B8ED2;
extern short D_001B8ED4;
extern short D_001B8ED6;
extern short D_001B8ED8;
extern void (*D_001B8EDA)(void);
extern unsigned char D_001B8EDE;
extern unsigned char D_001B8EDF;
extern void (*D_001B8F7A)(void);

/*
 * func_000562B0: fills a table of 16-byte-stride records at D_001B8E50 with constants and
 * handler addresses; no arguments, no result read by the bytes.
 */
void func_000562B0(void)
{
    D_001B8E50 = 0;
    D_001B8E52 = 0;
    D_001B8E54 = 0x280;
    D_001B8E56 = 0x1e0;
    D_001B8E58 = -1;
    D_001B8E5A = func_00053620;
    D_001B8E5E = 1;
    D_001B8E5F = 1;

    D_001B8E60 = 0xc0;
    D_001B8E62 = 0x40;
    D_001B8E64 = 0x1c2;
    D_001B8E66 = 0x142;
    D_001B8E68 = -1;
    D_001B8E6A = func_00050EF0;
    D_001B8E6E = 1;
    D_001B8E6F = 0;

    D_001B8E70 = 0xc0;
    D_001B8E72 = 0x40;
    D_001B8E74 = 0x1c2;
    D_001B8E76 = 0x142;
    D_001B8E78 = -1;
    D_001B8E7A = func_000528C0;
    D_001B8E7E = 1;
    D_001B8E7F = 1;

    D_001B8E80 = 0xbe;
    D_001B8E82 = 0x141;
    D_001B8E84 = 0x1c3;
    D_001B8E86 = 0x162;
    D_001B8E88 = -1;
    D_001B8E8A = func_00051DB0;
    D_001B8E8E = 1;
    D_001B8E8F = 1;

    D_001B8E90 = 0xb;
    D_001B8E92 = 0x16c;
    D_001B8E94 = 0x24a;
    D_001B8E96 = 0x1bc;
    D_001B8E98 = -1;
    D_001B8E9A = func_00051840;
    D_001B8E9E = 1;
    D_001B8E9F = 1;

    D_001B8EA0 = 0x1cd;
    D_001B8EA2 = 0x3c;
    D_001B8EA4 = 0x234;
    D_001B8EA6 = 0x156;
    D_001B8EA8 = -1;
    D_001B8EAA = func_00051180;
    D_001B8EAE = 1;
    D_001B8EAF = 1;

    D_001B8EB0 = 0x1cd;
    D_001B8EB2 = 0x3b;
    D_001B8EB4 = 0x1f2;
    D_001B8EB6 = 0x3c;
    D_001B8EB8 = -1;
    D_001B8EBA = func_000516E0;
    D_001B8EBE = 1;
    D_001B8EBF = 1;

    D_001B8EC0 = 0xc8;
    D_001B8EC2 = 0x64;
    D_001B8EC4 = 0x162;
    D_001B8EC6 = 0xc8;
    D_001B8EC8 = -1;
    D_001B8ECA = 0;
    D_001B8ECE = 0;
    D_001B8ECF = 0;

    D_001B8ED0 = 0xa;
    D_001B8ED2 = 0x3c;
    D_001B8ED4 = 0xb8;
    D_001B8ED6 = 0x154;
    D_001B8ED8 = -1;
    D_001B8EDA = func_000550C0;
    D_001B8EDE = 1;
    D_001B8EDF = 1;

    D_001B8F7A = func_00050E40;
}

INCLUDE_ASM(func_00056590);
INCLUDE_ASM(func_00056940);
INCLUDE_ASM(func_00056A10);
INCLUDE_ASM(func_00056BB0);
INCLUDE_ASM(func_00056D20);
