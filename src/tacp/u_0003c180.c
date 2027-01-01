/*
 * src/tacp/u_0003c180.c: translation unit u_0003c180 of TACP.EXE, 0x0003C180..0x0003C3C0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units TACP.EXE --write-src u_0003c180`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

struct unk_049C {
    /* 0x00 */ s16 id;
    /* 0x02 */ u8 pad_02[0x22];
    /* 0x24 */ s16 f24;
    /* 0x26 */ s16 f26;
    /* 0x28 */ u8 pad_28[0x3c];
    /* 0x64 */ s16 f64;
    /* 0x66 */ u8 pad_66[0x436];
}; /* size: 0x49C */

/* One s16 field of a tacrec_table record, seen from its own symbol with the record's stride. */
struct unk_049C_field {
    /* 0x00 */ s16 value;
    /* 0x02 */ u8 pad_02[0x49a];
}; /* size: 0x49C */

extern struct unk_049C tacrec_table[];
extern struct unk_049C_field D_00109EF4[]; /* tacrec_table + 0x24 */
extern struct unk_049C_field D_00109EF6[]; /* tacrec_table + 0x26 */
extern struct unk_049C_field D_00109F34[]; /* tacrec_table + 0x64 */
extern s16 D_000E6D42;
extern s16 D_000E6D44;
extern s16 D_000E6D46;
extern s16 D_000E6D62;
extern s16 D_001B24AC[];
extern int *D_000E6D1C;
extern int *D_000E6D18;

s16 func_0003D010(int);
void func_000281D7(int *, int, int);
void func_000513A0(struct unk_049C *, int, int, int);
s16 tacrec_count_live_slots(struct unk_049C *);

/* void: EAX at ret holds only a callee's result. */
void func_0003C180(void)
{
    s16 row;
    s16 i;
    s16 k;
    s16 total;
    s16 live;
    s16 j;
    s16 found;
    s16 cnt;
    s16 n;
    int sel;
    u16 xa;
    u16 xb;
    u16 xc;
    int y;
    struct unk_049C *rec;

    xa = 0x41;
    xb = 0x4a;
    y = 0x186;
    row = 0;
    do {
        live = 0;
        total = 0;
        i = 0;
        do {
            if (tacrec_table[i].id != -1 && D_00109EF4[i].value == D_000E6D62
                && row == D_00109EF6[i].value) {
                total++;
                if (D_00109F34[i].value != 0)
                    live++;
            }
            i++;
        } while (i < 60);
        if (row == D_000E6D46) {
            func_000281D7(D_000E6D18 + D_000E6D1C[0], xa, y);
        } else if (total != 0 && func_0003D010(row) != 0) {
            func_000281D7(D_000E6D18 + D_000E6D1C[1], xa, y);
        }
        if (live != 0)
            func_000281D7(D_000E6D18 + D_000E6D1C[live + 41], xb, 0x193);
        row++;
        xa += 0x20;
        xb += 0x20;
    } while (row < 6);

    cnt = 0;
    k = 0;
    rec = tacrec_table;
    xc = 0x181;
    do {
        if (rec->id != -1 && rec->f24 == D_000E6D62 && rec->f26 == D_000E6D46) {
            found = 0;
            j = 0;
            if (D_000E6D42 > 0) {
                do {
                    if (k == D_001B24AC[j]) {
                        found = 1;
                        break;
                    }
                    j++;
                } while (j < D_000E6D42);
            }
            sel = (j == D_000E6D44 && found) ? 1 : 0;
            func_000513A0(rec, cnt * 32 + 0x180, 0x186, found + sel);
            if (rec->f64 != 0) {
                n = tacrec_count_live_slots(rec);
                if (n > 0)
                    func_000281D7(D_000E6D18 + D_000E6D1C[n + 6], xc, 0x17a);
            }
            xc += 0x20;
            cnt++;
            if (cnt == 6)
                break;
        }
        k++;
        rec++;
    } while (k < 60);
}
