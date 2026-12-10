/*
 * src/tacp/u_0005b360.c: translation unit u_0005b360 of TACP.EXE, 0x0005B360..0x0005E340 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0005b360`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_0005B3A0);
INCLUDE_ASM(func_0005B6D0);
INCLUDE_ASM(func_0005B6E0);
INCLUDE_ASM(func_0005C640);
INCLUDE_ASM(func_0005CA80);
INCLUDE_ASM(func_0005CD00);
INCLUDE_ASM(func_0005CDD0);

extern char *D_00292D18[];

/* Skips `count` NUL-terminated strings from string table entry `idx`; returns the pointer past them. */
char *func_0005B360(u16 idx, u16 count)
{
    char *p;
    char *q;
    char c;
    u16 i;

    p = D_00292D18[idx];
    q = p;
    i = 0;
    if (count > 0) {
        do {
            for (;;) {
                c = *p;
                q = p + 1;
                if (c == 0)
                    break;
                p = q;
            }
            i++;
            p = q;
        } while (i < count);
    }
    return q;
}

struct unk_015E {
    /* 0x000 */ s16 id;
    /* 0x002 */ u8 data[0x132];
    /* 0x134 */ s16 timer;
    /* 0x136 */ u8 pad_136[2];
    /* 0x138 */ s16 flag;
    /* 0x13A */ u8 pad_13A[0x24];
}; /* size: 0x15E */

extern struct unk_015E D_0012241C[];

void func_0005CDD0(struct unk_015E *p);
void func_0005CA80(void);

void func_0005CA10(void)
{
    struct unk_015E *p;
    s16 i;

    for (i = 0, p = D_0012241C; i < 50; i++, p++) {
        if (p->flag)
            p->id = -1;
        if (p->id != -1) {
            if (p->timer < 1)
                p->timer++;
            else
                func_0005CDD0(p);
        }
    }
    func_0005CA80();
}

struct unk_015E *func_0005C9E0(void)
{
    struct unk_015E *p;
    s16 i;

    p = D_0012241C;
    i = 0;
    do {
        if (p->id == -1) {
            break;
        }
        i++;
        p++;
    } while (i < 50);
    if (i == 50) {
        p = 0;
    }
    return p;
}
