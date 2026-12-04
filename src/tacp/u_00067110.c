/*
 * src/tacp/u_00067110.c: translation unit u_00067110 of TACP.EXE, 0x00067110..0x00067930 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00067110`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00067110);
INCLUDE_ASM(func_000673A0);

struct unk_049C {
    /* 0x000 */ s16 active;
    /* 0x002 */ u8 pad_002[0x1e];
    /* 0x020 */ s16 team;
    /* 0x022 */ u8 pad_022[0x42];
    /* 0x064 */ s16 health;
    /* 0x066 */ u8 pad_066[0x1a];
    /* 0x080 */ s16 limit;
    /* 0x082 */ u8 pad_082[0x28];
    /* 0x0AA */ s16 x;
    /* 0x0AC */ s16 y;
    /* 0x0AE */ s16 z;
    /* 0x0B0 */ u8 pad_0b0[0x1a8];
    /* 0x258 */ s16 target;
    /* 0x25A */ u8 pad_25a[4];
    /* 0x25E */ u8 visible[0x28];
    /* 0x286 */ u8 unk_286;
    /* 0x287 */ u8 pad_287;
    /* 0x288 */ s8 unk_288;
    /* 0x289 */ s8 unk_289;
    /* 0x28A */ u8 pad_28A[0x212];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern short func_0001F1F0(short, short, short, short, int, int);
extern unsigned char func_00021B30(int, int);

int func_00067760(int a, int b)
{
    struct unk_049C *pa;
    struct unk_049C *pb;
    int result;

    result = 0;
    pa = &tacrec_table[a];
    pb = &tacrec_table[b];
    if (pb->visible[pa->team] != 0) {
        result = 1;
    }
    if (pa->target == b) {
        result = 1;
    }
    if (pa->unk_289 == b) {
        result = 1;
    }
    if (pa->unk_286 != 0 && pa->unk_288 == b) {
        result = 1;
    }
    return result;
}

int func_000677E0(int index)
{
    struct unk_049C *record;
    struct unk_049C *candidate;
    struct unk_049C *target;
    int distance;
    int value;
    int i;

    record = &tacrec_table[index];
    distance = 20;
    if (record->target != -1) {
        target = &tacrec_table[record->target];
        if (target->active != -1 && target->health > target->limit) {
            distance = func_0001F1F0(record->x, record->y, record->z,
                                      target->x, target->y, target->z) / 2;
        }
    }
    if (distance >= 20) {
        candidate = tacrec_table;
        for (i = 0; i < 60; i++, candidate++) {
            if (candidate->active != -1 && candidate->limit < candidate->health &&
                (func_00021B30(candidate->team, record->team) ||
                 func_00021B30(record->team, candidate->team)) &&
                candidate->visible[record->team]) {
                value = func_0001F1F0(record->x, record->y, record->z,
                                       candidate->x, candidate->y, candidate->z) / 2;
                if (value < distance)
                    distance = value;
            }
        }
    }
    return distance;
}
