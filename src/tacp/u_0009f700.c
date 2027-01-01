/*
 * src/tacp/u_0009f700.c: translation unit u_0009f700 of TACP.EXE, 0x0009F700..0x000A0C60 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0009f700`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_002C {
    /* 0x00 */ u8 reserved[0x15];
    /* 0x15 */ u8 attrib;
    /* 0x16 */ u16 wr_time;
    /* 0x18 */ u16 wr_date;
    /* 0x1A */ u32 size;
    /* 0x1E */ char name[13];
    /* 0x2B */ u8 pad_2B;
};
extern char D_000E32AC[];
extern char D_000E32C4[];
extern int D_0027985C;
extern u8 D_00330B2C[];
extern unsigned _dos_findfirst(const char *path, unsigned attributes, struct unk_002C *buffer);
extern unsigned _dos_findclose(struct unk_002C *buffer);
extern int rename(const char *old_name, const char *new_name);
extern int open(const char *path, int access, ...);
extern int read(int handle, void *buffer, unsigned len);
extern int write(int handle, const void *buffer, unsigned len);
extern int close(int handle);
extern void func_000AFDF0(void);
extern int func_000C3777(const char *file_path);

/*
 * Trims the oldest records (0x72 bytes each, 100 per block) from the D_000E32AC file once it
 * holds more than 10000, by copying the rest through the temporary file D_000E32C4.
 */
int func_0009F700(void)
{
    struct unk_002C info;
    int count;
    int limit;
    int dst;
    int src;
    int i;

    if (_dos_findfirst(D_000E32AC, 0, &info) != 0) {
        return -1;
    }
    count = info.size / 0x72;
    if (_dos_findclose(&info) != 0) {
        return -2;
    }
    if (count > 10000) {
        if (rename(D_000E32AC, D_000E32C4) != 0) {
            return -3;
        }
        src = open(D_000E32C4, 0x200);
        if (src == -1) {
            return -4;
        }
        dst = open(D_000E32AC, 0x221, 0x180);
        if (dst == -1) {
            return -5;
        }
        limit = count - 10000;
        i = 0;
        while ((count = read(src, D_00330B2C, 0x2C88)) > 0 ? 1 : 0) {
            if (i >= limit) {
                if (write(dst, D_00330B2C, count) < count) {
                    return -6;
                }
            }
            func_000AFDF0();
            i += 100;
        }
        if (close(src) != 0) {
            return -7;
        }
        if (close(dst) != 0) {
            return -8;
        }
        if (func_000C3777(D_000E32C4) != 0) {
            return -9;
        }
        D_0027985C = 1;
        return 0;
    }
    return 0;
}

INCLUDE_ASM(func_0009F8A0);
INCLUDE_ASM(func_0009FA40);
INCLUDE_ASM(func_000A06D0);
INCLUDE_ASM(func_000A0850);

/* The record _dos_findfirst fills (the C library's struct find_t). */
 /* size: 0x2C */
