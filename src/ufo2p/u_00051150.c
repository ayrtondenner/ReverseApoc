/*
 * src/ufo2p/u_00051150.c: translation unit u_00051150 of UFO2P.EXE, 0x00051150..0x000514A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00051150`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00051150);
INCLUDE_ASM(func_00051250);

extern char D_00182AD4[];
extern short D_00183A56;
extern short hover_info_changed;

void func_00051250(void *p);

/* void: EAX only holds the loop count at ret */
void func_00051210(void)
{
    void *value;
    int offset;
    int i;

    value = 0;
    for (i = 0, offset = 0; i < D_00183A56; ) {
        value = *(void **)(D_00182AD4 + offset);
        offset += 4;
        i++;
        func_00051250(value);
    }
    if (value != 0)
        hover_info_changed = 1;
}
