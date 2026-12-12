/*
 * src/tacp/u_0003a120.c: translation unit u_0003a120 of TACP.EXE, 0x0003A120..0x0003A780 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003a120`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 *
 * Screen hotspots of the tactical game: a hotspot is a rectangle on screen that reacts to the
 * mouse and to one hotkey. hotspot_update runs once per hotspot and folds three inputs into
 * its state and its return value:
 * - the hotkey, read from the keyboard tables the IRQ 1 handler 0x000A5C10 fills (port 0x60
 *   scan codes; a key counts only while neither Ctrl nor Alt is held);
 * - a mouse click: the per-frame button flags 0x00013AB0 copies from the mouse driver
 *   callback 0x00013690, and the pointer position the callback saved at the press;
 * - the pointer resting or moving over the rectangle.
 * Each case stamps the hotspot with the BIOS tick count (clock_read_ticks).
 */
#include "common.h"

INCLUDE_ASM(func_0003A2B0);
INCLUDE_ASM(func_0003A430);
INCLUDE_ASM(func_0003A680);

/* make codes of the keys that block a hotkey (0x000A5C10 stores the table by scan code) */
#define KEY_SCAN_CTRL 0x1d
#define KEY_SCAN_ALT 0x38

/* hotspot.state: what the hotspot last saw */
#define HOTSPOT_STATE_CLICKED 2
#define HOTSPOT_STATE_KEYED 3

/* hotspot_update's results */
#define HOTSPOT_RESULT_IDLE 1
#define HOTSPOT_RESULT_PRESSED 2
#define HOTSPOT_RESULT_KEY_HELD 3

/* byte offsets of the two fields read by cast (0x2A is not 4-aligned, so no s32 member) */
#define HOTSPOT_TICK_OFFSET 0x2A
#define HOTSPOT_HAS_LAST_OFFSET 0x2E

struct hover_info {
    /* 0x00 */ s16 x;          /* pointer x, copied from 0x000D4CE0 */
    /* 0x02 */ s16 y;          /* pointer y, copied from 0x000D4CE2 */
    /* 0x04 */ s32 rest_time;  /* the clock (0x00011430) when the pointer stopped */
    /* 0x08 */ void *target;   /* what lies under the pointer, 0 for nothing */
};
extern short D_000E6CC0;
extern struct hover_info hover_info_current; /* src: GHIDRA 0x002CCA9C (confidence: medium) */
/* 0x000E6CC0 keeps its placeholder: 98 functions touch it and no single role is proven */

/* mouse button flags for this frame, copied by 0x00013AB0 from the callback's latches */
extern unsigned char mouse_left_pressed; /* src: GHIDRA 0x001B25C0 (confidence: high) */
extern unsigned char mouse_right_pressed; /* src: GHIDRA 0x001B25C1 (confidence: high) */
/* pointer position the mouse callback 0x00013690 saved when the button went down */
extern volatile short mouse_left_press_y; /* src: GHIDRA 0x001B25C2 (confidence: high) */
extern volatile short mouse_left_press_x; /* src: GHIDRA 0x001B25C4 (confidence: high) */
extern volatile short mouse_right_press_y; /* src: GHIDRA 0x001B25C6 (confidence: high) */
extern volatile short mouse_right_press_x; /* src: GHIDRA 0x001B25C8 (confidence: high) */
extern unsigned char mouse_left_released; /* src: GHIDRA 0x001B25CA (confidence: high) */
extern unsigned char mouse_right_released; /* src: GHIDRA 0x001B25CB (confidence: high) */

int key_is_held(int key); /* src: GHIDRA 0x000A5BA0 (confidence: high) */
int key_take_released(int flag); /* src: GHIDRA 0x000A5BC0 (confidence: high) */
int clock_read_ticks(void); /* src: GHIDRA 0x00011500 (confidence: high) */

struct hotspot {
    /* 0x00 */ u8 unread_00[0x0C]; /* lit: the bytes before the rectangle; this unit reads none */
    /* 0x0C */ s32 left;
    /* 0x10 */ s32 top;
    /* 0x14 */ s32 right;   /* exclusive */
    /* 0x18 */ s32 bottom;  /* exclusive */
    /* 0x1C */ u8 unread_1C[0x04];
    /* 0x20 */ s32 state;   /* HOTSPOT_STATE_* */
    /* 0x24 */ s8 hotkey;   /* scan code of the hotspot's key */
    /* 0x25 */ u8 unread_25;
    /* 0x26 */ s16 last_x;  /* pointer position last seen over the hotspot */
    /* 0x28 */ s16 last_y;
    /* 0x2A */ u8 tick_2A[0x08];  /* tick at 0x2A, has_last at 0x2E: read by cast */
}; /* size: 0x32 */

/* hotspot_update: update one screen hotspot from keyboard and mouse input
 * Unless the hotspot already holds a key event: a release of its hotkey (with Ctrl and Alt up)
 * sets state 3, and a left or right click pressed inside the rectangle sets state 2. The
 * result is 2 while a button is held with the pointer over the rectangle, else 3 while the
 * hotkey is held, else 1. With the pointer over the rectangle and no button held, it returns
 * without a new stamp when the word at 0x2E is 0 or the pointer has not moved; every other
 * path stamps the hotspot with the current tick.
 * Address: TACP.EXE 0x0003A120
 * Evidence: call: 0x0003A050 builds a hotspot and calls it with pointer x, y (0x001B25BC/BE) and buttons 0x001B25B4
 * Evidence: call: calls 0x000A5BA0 with scan codes 0x1D and 0x38 (Ctrl, Alt) and with the hotspot's key byte
 * Evidence: call: calls 0x00011500, which reads the BIOS tick count (int386 0x1A), before each stamp
 */
int hotspot_update(struct hotspot *spot, int x, int y, int buttons_held) /* src: GHIDRA 0x0003A120 (confidence: high) */
{
    int result;
    int tick;

    result = HOTSPOT_RESULT_IDLE;
    if (spot->state != HOTSPOT_STATE_KEYED) {
        if (key_is_held(KEY_SCAN_CTRL) == 0 && key_is_held(KEY_SCAN_ALT) == 0 &&
            key_take_released(spot->hotkey) != 0) {
            tick = clock_read_ticks();
            spot->state = HOTSPOT_STATE_KEYED;
            *(s32 *)((u8 *)spot + HOTSPOT_TICK_OFFSET) = tick;
        }
        if (mouse_left_pressed != 0 && mouse_left_released != 0 &&
            mouse_left_press_x >= spot->left && mouse_left_press_x < spot->right &&
            mouse_left_press_y >= spot->top && mouse_left_press_y < spot->bottom) {
            tick = clock_read_ticks();
            spot->state = HOTSPOT_STATE_CLICKED;
            result = HOTSPOT_RESULT_IDLE;
            *(s32 *)((u8 *)spot + HOTSPOT_TICK_OFFSET) = tick;
        }
        if (mouse_right_pressed != 0 && mouse_right_released != 0 &&
            mouse_right_press_x >= spot->left && mouse_right_press_x < spot->right &&
            mouse_right_press_y >= spot->top && mouse_right_press_y < spot->bottom) {
            tick = clock_read_ticks();
            spot->state = HOTSPOT_STATE_CLICKED;
            result = HOTSPOT_RESULT_IDLE;
            *(s32 *)((u8 *)spot + HOTSPOT_TICK_OFFSET) = tick;
        }
    }
    if (key_is_held(KEY_SCAN_CTRL) == 0 && key_is_held(KEY_SCAN_ALT) == 0 &&
        key_is_held(spot->hotkey) != 0) {
        tick = clock_read_ticks();
        result = HOTSPOT_RESULT_KEY_HELD;
        *(s32 *)((u8 *)spot + HOTSPOT_TICK_OFFSET) = tick;
    }
    if (x >= spot->left && x < spot->right && y >= spot->top && y < spot->bottom) {
        if (buttons_held != 0) {
            tick = clock_read_ticks();
            result = HOTSPOT_RESULT_PRESSED;
            goto store_tick;
        } else if (*(s32 *)((u8 *)spot + HOTSPOT_HAS_LAST_OFFSET) == 0 ||
                   (spot->last_x == x && spot->last_y == y)) {
            /* the pointer rests where it was: keep the old stamp */
            return result;
        } else {
            spot->last_x = x;
            spot->last_y = y;
        }
    }
    tick = clock_read_ticks();
store_tick:
    *(s32 *)((u8 *)spot + HOTSPOT_TICK_OFFSET) = tick;
    return result;
}

/* hover_info_set: store the given record as the current hover info
 * Sets the flag 0x000E6CC0 (written by many screens; its meaning is not pinned down yet),
 * then copies the 12-byte record into the current hover info.
 * Address: TACP.EXE 0x0003A760
 * Evidence: call: writes 1 to 0x000E6CC0, then copies its argument into 0x002CCA9C
 * Evidence: call: 0x0003A430 also copies a record into 0x002CCA9C and 0x0003A900 reads its x
 */
void hover_info_set(struct hover_info *info) /* src: GHIDRA 0x0003A760 (confidence: medium) */
{
    D_000E6CC0 = 1;
    hover_info_current = *info;
}
