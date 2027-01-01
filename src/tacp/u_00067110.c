/*
 * src/tacp/u_00067110.c: translation unit u_00067110 of TACP.EXE, 0x00067110..0x00067930 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_00067110`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00067110);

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
    /* 0x0B0 */ u8 pad_0b0[0xa];
    /* 0x0BA */ s16 unk_0BA;
    /* 0x0BC */ s16 unk_0BC;
    /* 0x0BE */ s16 unk_0BE;
    /* 0x0C0 */ u8 pad_0C0[0xe];
    /* 0x0CE */ s16 unk_0CE;
    /* 0x0D0 */ u8 pad_0D0[2];
    /* 0x0D2 */ s16 unk_0D2;
    /* 0x0D4 */ s16 unk_0D4;
    /* 0x0D6 */ u8 pad_0D6[0x182];
    /* 0x258 */ s16 target;
    /* 0x25A */ u8 pad_25a[4];
    /* 0x25E */ u8 visible[0x28];
    /* 0x286 */ u8 unk_286;
    /* 0x287 */ u8 pad_287;
    /* 0x288 */ s8 unk_288;
    /* 0x289 */ s8 unk_289;
    /* 0x28A */ u8 pad_28A[0x16];
    /* 0x2A0 */ s16 unk_2A0;
    /* 0x2A2 */ s16 unk_2A2;
    /* 0x2A4 */ s16 unk_2A4;
    /* 0x2A6 */ u8 unk_2A6;
    /* 0x2A7 */ u8 pad_2A7[0x1f5];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern short func_0001F1F0(short, short, short, short, int, int);
extern unsigned char func_00021B30(int, int);
extern short func_00063100(short, short, short, short, short, short, struct unk_049C *);
extern short func_0001F100(short, short, short, short);
extern short func_000214E0(short, short, short, short, short, short);
extern int func_00067760(int a, int b);
extern unsigned char D_00292DFC[][9];
extern short D_00292E4E;
extern short D_00292E50;
extern short D_00292E52;
extern short D_00292E54;

void func_000673A0(short index)
{
    struct unk_049C *self;
    struct unk_049C *other;
    short x;
    short y;
    short z;
    short best_z;
    short best_x;
    short best_y;
    short best;
    short i;
    short j;
    short k;
    short score;
    short found;
    short distance;
    short minimum;
    short value;

    self = &tacrec_table[index];
    best = 0;
    z = D_00292E52;
    x = D_00292E4E;
    for (i = 0; i < D_00292E54; i++, x++) {
        y = D_00292E50;
        for (j = 0; j < D_00292E54; j++, y++) {
            if (D_00292DFC[i][j] != 0) {
                score = 0;
                minimum = 39;
                distance = 15;
                found = 0;
                other = tacrec_table;
                for (k = 0; k < 60; k++, other++) {
                    if (other->active != -1 && other->health != 0 &&
                        other->health > other->limit &&
                        (func_00021B30(other->team, self->team) ||
                         func_00021B30(self->team, other->team)) &&
                        func_00067760(index, k) &&
                        func_00063100(other->unk_0BA, other->unk_0BC,
                                      other->unk_0BE + other->unk_0CE * 4 / 5,
                                      self->unk_0BA, self->unk_0BC,
                                      self->unk_0BE + self->unk_0CE * 4 / 5,
                                      other)) {
                        value = func_0001F100(other->x, other->y, self->x, self->y);
                        if (value <= 44) {
                            distance = value / 3;
                            found = 1;
                            value = func_000214E0(other->x, other->y, other->z, x, y, z);
                            if (value != -1) {
                                if (value < minimum) {
                                    minimum = value;
                                }
                                if (minimum == 0) {
                                    break;
                                }
                            }
                        }
                    }
                }
                if (minimum != 0 && found != 0) {
                    if (minimum > self->unk_0CE) {
                        score = 39;
                    } else {
                        score = minimum;
                    }
                    score *= 2;
                    score += (20 - func_0001F100(x, y, self->x, self->y)) * 5;
                    score += distance * 2;
                    score += (30 - func_0001F100(x, y, self->unk_0D2, self->unk_0D4) * 2) * 2;
                    if (self->unk_2A6 != 0 && self->unk_2A4 == z &&
                        self->unk_2A2 == y && self->unk_2A0 == x) {
                        score = score * 130 / 100;
                    }
                }
                if (score > best) {
                    best_x = x;
                    best_y = y;
                    best_z = z;
                    best = score;
                }
            }
        }
    }
    if (best > 0) {
        self->unk_2A0 = best_x;
        self->unk_2A2 = best_y;
        self->unk_2A4 = best_z;
    } else {
        self->unk_2A4 = -1;
    }
}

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
