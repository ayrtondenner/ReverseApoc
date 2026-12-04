/*
 * src/ufo2p/u_00077f30.c: translation unit u_00077f30 of UFO2P.EXE, 0x00077F30..0x000784A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00077f30`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00077F60);
INCLUDE_ASM(func_00078010);
INCLUDE_ASM(func_000780C0);
INCLUDE_ASM(func_00078400);

extern short D_000F3DC4;
extern unsigned char D_0016EF86;
extern short D_001A4816;

/* void: EAX is not set before ret, the callers decide */
void func_000780C0(void);
void func_0002E480(void);

/* void: EAX only holds func_0002E480's result at ret */
void func_00077F30(void)
{
    D_000F3DC4 = 0;
    D_0016EF86 = 1;
    D_001A4816 = 1;
    func_000780C0();
    func_0002E480();
}
