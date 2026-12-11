/*
 * src/ufo2p/u_00051d00.c: translation unit u_00051d00 of UFO2P.EXE, 0x00051D00..0x00051E60 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00051d00`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

void func_0008A1E0(void);
void func_0005EDF0(void);
void func_00051DA0(void);
extern int D_000E12F8;
extern short D_00183A58;
extern short D_00183A42;
extern short D_0018396C[];
void func_000734F0(int a, int b);

/*
 * The guard is a 16-bit compare on D_00183A58; the call argument is the word at
 * D_0018396C indexed by D_00183A42. edx carries -1 into the first call and 1 into the second.
 */
void func_00051D00(void)
{
    if (D_00183A58 != 0) {
        func_000734F0(D_0018396C[D_00183A42], -1);
        func_0005EDF0();
        D_000E12F8 = 1;
    }
}

extern short D_00183A56;
extern short D_00183A40;
extern short D_00183952[];

/*
 * Guarded pair of calls: when D_00183A56 is nonzero, pass -1 and the word at
 * D_00183952[D_00183A40] to func_000734F0, then call func_0005EDF0 and store 1.
 */
void func_00051D40(void)
{
    if (D_00183A56 != 0) {
        func_000734F0(-1, D_00183952[D_00183A40]);
        func_0005EDF0();
        D_000E12F8 = 1;
    }
}

/*
 * The original ends with no ret: the last statement calls func_00051DA0, defined right
 * after it, so wcc386 drops the call and the code runs into that function (07-45 idiom).
 * The original's `mov edx, 1` before the second call reads as the store's value hoisted
 * across a call that preserves edx; whether func_0005EDF0 also takes it as an argument is
 * not decided by these bytes.
 */
void func_00051D80(void)
{
    func_0008A1E0();
    func_0005EDF0();
    D_000E12F8 = 1;
    func_00051DA0();
}

void func_00051DA0(void)
{
    return;
}

INCLUDE_ASM(func_00051DD0);

extern int D_000D5058;
extern short hover_info_changed;
extern short D_00183A80;

/* flags_set_d5058_and_pair: set three engine flags to one
 * Stores 1 into the 32-bit flag at 0x000D5058 and into the two 16-bit flags at
 * 0x00183A78 and 0x00183A80. The same 16-bit pair is also set by 0x00052060 and
 * 0x00052080, each next to a different 32-bit flag (0x000E12F0). What the flags
 * mean is not read yet: the name says what the code does, not why.
 * Address: UFO2P.EXE 0x00051DB0
 * Evidence: call: no direct caller; reached through a pointer only (fixup row, mechanics member)
 * Evidence: call: writes 1 to 0x000D5058 (dword) and to 0x00183A78 and 0x00183A80 (words)
 */
void flags_set_d5058_and_pair(void)
{
    D_000D5058 = 1;
    hover_info_changed = 1;
    D_00183A80 = 1;
}
