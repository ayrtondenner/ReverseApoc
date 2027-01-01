/*
 * src/ufo2p/u_000b0f70.c: translation unit u_000b0f70 of UFO2P.EXE, 0x000B0F70..0x000B1A00 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000b0f70`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_000B0F70);

extern char *strcpy(char *dst, const char *src);
extern char *strcat(char *dst, const char *src);
#pragma intrinsic(strcpy, strcat)
extern void func_000120D0(int code);
extern short func_00013E30(void *dst, char *name);
extern char *func_000B26C0(char *path);
extern char D_000D4040[];
extern char D_000D4050[];
extern char D_000D4CA4[];
extern char D_00130858[];
extern int D_00244558[];
extern int D_0024455C;
extern int D_00244560;

/* Loads a file into D_00244558, trying the D_000D4CA4 path when the first one fails. */
int func_000B1310(char *name)
{
    char path[256];
    char full[256];
    int rc;

    strcpy(path, D_00130858);
    strcat(path, name);
    strcat(path, D_000D4040);
    rc = func_00013E30(D_00244558, func_000B26C0(path));
    if (rc == 0) {
        strcpy(full, D_000D4CA4);
        if (path[0] != '/') {
            strcat(full, D_000D4050);
        }
        strcat(full, path);
        rc = func_00013E30(D_00244558, func_000B26C0(full));
        if (rc == 0) {
            func_000120D0(8);
        }
    }
    if (D_00244558[0] < 0 || D_0024455C < 0 || D_00244560 < 0) {
        rc = 0;
    }
    return rc;
}

struct unk_002C {
    /* 0x00 */ u8 unk_00[0x1E];
    /* 0x1E */ char name[0xE];
};
extern char D_000D4054[];
extern char D_000D405C[];
extern char D_000D4064[];
extern char D_000D4CA8;
unsigned _dos_findfirst(const char *path, unsigned attributes, struct unk_002C *buffer);
unsigned _dos_findnext(struct unk_002C *buffer);
unsigned _dos_findclose(struct unk_002C *buffer);
void exit(int status);
void debug_log_printf(const char *format, ...);
void func_000B16C0(char *dir, char *name);
void func_000C0020(void);

/* Returns 1 when the first search finds a file, else 0. */
int func_000B14D0(char *arg0)
{
    char path[256];
    char source[256];
    struct unk_002C find;
    int status;
    int found;

    strcpy(path, D_00130858);
    strcat(path, arg0);
    strcat(path, D_000D4054);
    status = _dos_findfirst(path, 1, &find);
    found = (status == 0);
    if (!found) {
        strcpy(source, D_000D4CA4);
        if (path[0] != '/') {
            strcat(source, D_000D4050);
        }
        strcat(source, D_000D405C);
        strcat(source, path);
        if (D_000D4CA8) {
            func_000C0020();
        }
        status = _dos_findfirst(source, 1, &find);
        found = (status == 0);
        if (!found) {
            debug_log_printf(D_000D4064, path);
            exit(1);
        }
    }
    while (status == 0) {
        func_000B16C0(arg0, find.name);
        status = _dos_findnext(&find);
    }
    _dos_findclose(&find);
    return found;
}

unsigned int strlen(const char *s);
#pragma intrinsic(strlen)
struct unk_0014 {
    /* 0x00 */ char unk_00[0x14];
};
extern char D_000D4084[];
extern int D_00243FE4;
extern struct unk_0014 D_002440D8[];
extern char D_00244D02[];
extern char D_00244D06[][255];

/* Builds a path from the directory, name and extension strings and adds it to the list of
 * at most 55 entries; the last four characters of the stored name are cut off.
 * The bytes do not show a result, so void is assumed. */
void func_000B16C0(char *dir, char *name)
{
    char path[256];
    int len;

    strcpy(path, D_00130858);
    strcat(path, dir);
    strcat(path, D_000D4084);
    strcat(path, name);
    if (D_00243FE4 < 55) {
        func_00013E30(&D_002440D8[D_00243FE4], func_000B26C0(path));
        strcpy(D_00244D06[D_00243FE4], func_000B26C0(path));
        len = strlen(D_00244D06[D_00243FE4]);
        D_00244D02[len + D_00243FE4 * 255] = 0;
        D_00243FE4++;
    }
}

INCLUDE_ASM(func_000B1820);




/* The DOS find record that _dos_findfirst fills. */
 /* size: 0x2C */




 /* size: 0x14 */

/* D_00244D02 is D_00244D06 - 4: the same rows, addressed four characters back. */
