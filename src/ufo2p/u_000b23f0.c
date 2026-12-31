/*
 * src/ufo2p/u_000b23f0.c: translation unit u_000b23f0 of UFO2P.EXE, 0x000B23F0..0x000B26C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b23f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

/* DOS find block, as _dos_findfirst fills it */
struct unk_002C {
    /* 0x00 */ u8 reserved[21];
    /* 0x15 */ u8 attrib;
    /* 0x16 */ u16 wr_time;
    /* 0x18 */ u16 wr_date;
    /* 0x1A */ u16 size_lo;
    /* 0x1C */ u16 size_hi;
    /* 0x1E */ char name[13];
    /* 0x2B */ u8 pad_2B;
}; /* size: 0x2C */

char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)

unsigned _dos_findfirst(const char *path, unsigned attr, struct unk_002C *buf);
unsigned _dos_findnext(struct unk_002C *buf);
unsigned _dos_findclose(struct unk_002C *buf);

void func_000C0020(void);
void func_000B2900(char *dir, char *name);

extern int D_00243FE4;
extern char D_00130858[];
extern char D_000D4098[];
extern char D_000D40A4[];
extern char D_000D4CA4[];
extern unsigned char D_000D4CA8;

/* EAX at ret holds only _dos_findclose's result: void, the callers decide */
void func_000B23F0(char *a, char *b)
{
    char dir[256];
    char path[256];
    struct unk_002C find;
    unsigned rc;

    D_00243FE4 = 0;
    strcpy(path, D_00130858);
    strcat(path, a);
    strcat(path, D_000D4098);
    strcat(path, b);
    strcpy(dir, D_00130858);
    strcat(dir, a);
    strcat(dir, D_000D4098);
    if (D_000D4CA8 != 0) {
        func_000C0020();
    }
    rc = _dos_findfirst(path, 1, &find);
    if (rc != 0) {
        strcpy(path, D_000D4CA4);
        strcat(path, D_000D40A4);
        strcat(path, D_00130858);
        strcat(path, a);
        strcat(path, D_000D4098);
        strcat(path, b);
        rc = _dos_findfirst(path, 1, &find);
    }
    while (rc == 0) {
        func_000B2900(dir, find.name);
        rc = _dos_findnext(&find);
    }
    _dos_findclose(&find);
}
