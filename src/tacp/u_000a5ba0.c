/*
 * src/tacp/u_000a5ba0.c: translation unit u_000a5ba0 of TACP.EXE, 0x000A5BA0..0x000A5C10 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_000a5ba0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"


extern char D_002A18EC[];
extern char D_002A186C[];

int key_is_held(int r_eax)
{
    *(signed char *)((D_002A18EC + r_eax)) = 0;
    return (*(unsigned char *)((D_002A186C + r_eax))) & 255;
}

int key_take_released(int r_eax)
{
    int v;
    signed char z;

    v = 0;
    z = 0;
    v = *(unsigned char *)(D_002A18EC + r_eax);
    *(signed char *)(D_002A18EC + r_eax) = z;
    return v;
}
#define KEY_FLAG_COUNT 100

int func_000A5BE0(void)
{
    int code;
    int found;
    int flag;

    code = 1;
    found = 0;
    do {
        flag = D_002A18EC[code];
        D_002A18EC[code] = 0;
        if (flag != 0) {
            found = code;
            break;
        }
        code++;
    } while (code < KEY_FLAG_COUNT);
    return found;
}
