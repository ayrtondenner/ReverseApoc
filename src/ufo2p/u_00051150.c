/*
 * src/ufo2p/u_00051150.c: translation unit u_00051150 of UFO2P.EXE, 0x00051150..0x000514A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00051150`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00051250);

extern char D_00182AD4[];
extern short D_00183A56;
extern short hover_info_changed;
extern char D_00182A6C[];
extern int D_000D5054;
extern unsigned char D_000D9443[];
extern char D_000D942E[];
extern short D_00183A52[];

void func_00051250(void *p);
int func_0004E420(struct unk_009A *p);

struct unk_009A {
    /* 0x00 */ u8 pad_00[0x21];
    /* 0x21 */ u8 flag_21;
    /* 0x22 */ u8 pad_22[2];
    /* 0x24 */ s16 index_24;
    /* 0x26 */ u8 pad_26[0x48];
    /* 0x6E */ u8 flag_6e;
    /* 0x6F */ u8 pad_6f[5];
    /* 0x74 */ s16 field_74;
    /* 0x76 */ u8 pad_76[7];
    /* 0x7D */ u8 mode_7d;
    /* 0x7E */ u8 pad_7e[2];
    /* 0x80 */ s16 field_80;
    /* 0x82 */ s16 field_82;
    /* 0x84 */ s16 field_84[10];
    /* 0x98 */ s16 field_98;
}; /* size: 0x9A or more (not read) */

void func_00051150(void)
{
    struct unk_009A *p;
    int i;
    int off;
    int v;

    for (i = 0, off = 0; i < D_00183A52[D_000D5054]; off += 4, i++) {
        p = *(struct unk_009A **)(D_00182A6C + off + D_000D5054 * 0x34);
        if (D_000D9443[p->index_24 * 0x2BE] != 0 && p->flag_21 == 0) {
            p->flag_6e = 1;
            if (func_0004E420(p) != 0)
                hover_info_changed = 1;
            v = *(short *)(D_000D942E + p->index_24 * 0x2BE);
            p->field_80 = v;
            p->field_74 = -1;
            if (p->mode_7d == 1) {
                p->field_98 = 0;
                p->field_82 = -1;
            } else {
                p->field_84[p->field_98] = -1;
            }
        }
    }
}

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
