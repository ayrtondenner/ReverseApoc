/*
 * src/ufo2p/u_00092460.c: translation unit u_00092460 of UFO2P.EXE, 0x00092460..0x000940E0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00092460`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00092460);
INCLUDE_ASM(func_00092550);
INCLUDE_ASM(func_00092970);
INCLUDE_ASM(func_000932E0);
INCLUDE_ASM(func_00093C60);

extern signed char D_0016EC28[][0x1C];

unsigned int strlen(const char *s);
char *strcpy(char *dst, const char *src);
char *strcat(char *dst, const char *src);
#pragma intrinsic(strlen, strcpy, strcat)
char *func_00063800(unsigned short a, unsigned short b);
short func_000940E0(signed char v);

/* The result is not used: EAX holds nothing the bytes can name at the ret. */
void func_00093EE0(short a, short b, char *dst)
{
    strcpy(dst, func_00063800(9, a));
    if (D_0016EC28[a][b] > 0x4a) {
        strlen(dst);
        if (func_000940E0(D_0016EC28[a][b]) == func_000940E0(D_0016EC28[a][b])) {
            strcat(dst, func_00063800(0x25, 0x60));
        } else {
            strcat(dst, func_00063800(0x25, 0x61));
        }
    } else if (D_0016EC28[a][b] > 0x18) {
        strlen(dst);
        if (func_000940E0(D_0016EC28[a][b]) == func_000940E0(D_0016EC28[a][b])) {
            strcat(dst, func_00063800(0x25, 0x62));
        } else {
            strcat(dst, func_00063800(0x25, 0x63));
        }
    } else if (D_0016EC28[a][b] > -0x19) {
        strlen(dst);
        if (func_000940E0(D_0016EC28[a][b]) == func_000940E0(D_0016EC28[a][b])) {
            strcat(dst, func_00063800(0x25, 0x64));
        } else {
            strcat(dst, func_00063800(0x25, 0x65));
        }
    } else if (D_0016EC28[a][b] > -0x32) {
        strlen(dst);
        if (func_000940E0(D_0016EC28[a][b]) == func_000940E0(D_0016EC28[a][b])) {
            strcat(dst, func_00063800(0x25, 0x66));
        } else {
            strcat(dst, func_00063800(0x25, 0x67));
        }
    } else {
        strlen(dst);
        if (func_000940E0(D_0016EC28[a][b]) == func_000940E0(D_0016EC28[a][b])) {
            strcat(dst, func_00063800(0x25, 0x68));
        } else {
            strcat(dst, func_00063800(0x25, 0x69));
        }
    }
    strcat(dst, func_00063800(9, b));
}
