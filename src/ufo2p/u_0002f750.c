/*
 * src/ufo2p/u_0002f750.c: translation unit u_0002f750 of UFO2P.EXE, 0x0002F750..0x0002F7A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_0002f750`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_002E {
    /* 0x00 */ s32 id;
    /* 0x04 */ u8 pad_04[0x8];
    /* 0x0C */ s32 active;
    /* 0x10 */ u8 pad_10[0x8];
    /* 0x18 */ u32 time;
    /* 0x1C */ u8 flag;
    /* 0x1D */ u8 pad_1D[0x11];
}; /* size: 0x2E */

extern struct unk_002E D_00170CD0[];
extern struct unk_002E D_00170E9C[];
extern int D_001A1138;

unsigned int func_00011430(void);
void func_0002F9D0(struct unk_002E *p);

/* void: EAX at ret is only the clock value or the callee's result */
void func_0002F750(void)
{
    struct unk_002E *p;
    unsigned int now;

    now = func_00011430();
    for (p = D_00170CD0; p < D_00170E9C; p++) {
        if (p->active != 0 && p->id == D_001A1138) {
            if (now - p->time <= 4 && p->flag == 0)
                func_0002F9D0(p);
            return;
        }
    }
}
