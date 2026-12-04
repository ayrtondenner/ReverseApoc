/*
 * src/tacp/u_0009f5f0.c: translation unit u_0009f5f0 of TACP.EXE, 0x0009F5F0..0x0009F700 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0009f5f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0009F5F0);

extern int open(const char *path, int oflag, ...);
extern int write(int fd, void *buf, unsigned len);
extern int close(int fd);

extern char D_000E32AC[];
extern unsigned char D_00276BD4[];
extern int D_0027985C;

int func_0009F680(void)
{
    int fd;
    int i;
    unsigned char *rec;

    fd = open(D_000E32AC, 0x231, 0x180);
    if (fd == -1) {
        return fd;
    }
    rec = D_00276BD4;
    for (i = 0; i < 100; i++, rec += 0x72) {
        if (*rec == 2) {
            if ((unsigned)write(fd, rec, 0x72) < 0x72) {
                return -2;
            }
            *rec = 0;
            D_0027985C = 1;
        }
    }
    if (close(fd) == -1) {
        return -3;
    }
    return 0;
}
