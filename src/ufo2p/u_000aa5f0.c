/*
 * src/ufo2p/u_000aa5f0.c: translation unit u_000aa5f0 of UFO2P.EXE, 0x000AA5F0..0x000AB080 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_000aa5f0`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_0030 {
    /* 0x00 */ u8 pad_00[0x2C];
    /* 0x2C */ u16 kind;
    /* 0x2E */ s16 index;
};
struct unk_0018 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x17];
};
struct unk_0012 {
    /* 0x00 */ u8 value;
    /* 0x01 */ u8 pad_01[0x11];
};
extern struct unk_0018 D_001296BA[];
extern struct unk_0012 D_0013A012[];
extern short D_000DD53C[];
int func_0005F230(int);

int func_000AA5F0(s16 x, struct unk_0030 *p)
{
    switch (p->kind) {
    case 0:
        return func_0005F230(x) >= D_001296BA[p->index].value;
    case 1:
        return func_0005F230(x) >= D_0013A012[p->index].value;
    case 2:
        return func_0005F230(x) >= D_000DD53C[p->index];
    }
    return 1;
}

INCLUDE_ASM(func_000AA690);

extern int list_screen_is_closed;

/* list_screen_on_close: button callback that closes the list screen
 * The screen loop at 0x000A99D0 clears this flag, then redraws until it is set
 * (or a key test passes) and returns the selection held in D_0012F4CC.
 * Address: UFO2P.EXE 0x000AAD20
 * Evidence: call: 0x000A96B0 passes it as the callback of the button it builds with 0x0002E640 at 0x000A99A8
 * Evidence: call: 0x000A99D0 clears list_screen_is_closed at 0x000A99E1 and leaves its loop at 0x000A9AA2 when it is set
 */
void list_screen_on_close(void)
{
    list_screen_is_closed = 1;
}

INCLUDE_ASM(func_000AAD30);

 /* size: at least 0x30 */

 /* size: 0x18 */

 /* size: 0x12 */
