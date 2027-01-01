/*
 * src/ufo2p/u_00060c50.c: translation unit u_00060c50 of UFO2P.EXE, 0x00060C50..0x000623A0 (D-11).
 *
 * Scaffolded by `uv run reverseapoc units UFO2P.EXE --write-src u_00060c50`, which never
 * overwrites this file. Each INCLUDE_ASM marker stands for a function that is not matched
 * yet (D-12); a matched function replaces its marker with its C.
 */
#include "common.h"

INCLUDE_ASM(func_00060C50);

struct unk_0008 {
    /* 0x00 */ int field_00;
    /* 0x04 */ int field_04;
};
char *strcpy(char *, const char *);
char *strcat(char *, const char *);
#pragma intrinsic(strcpy, strcat)
char *itoa(int, char *, int);
void *memmove(void *, const void *, unsigned int);
extern short D_000D4CD6;
extern short D_000D4CD8;
extern short D_000D4CDA;
extern short D_000D4CDC;
extern short D_000D4D12;
extern short D_000D4D14;
extern short D_000D4D60;
extern short D_000D4D62;
extern short D_000D4D64;
extern short D_000D4D66;
extern short D_00183ADE;
extern short D_00183A80;
extern short hover_info_changed;
extern char D_00170998[];
extern char D_000D23CC[];
extern char D_000D23E0[];
extern char D_000D23E8[];
extern struct unk_0008 D_000E0C60[];
extern struct unk_0008 stat_tally_table[];
extern char *D_00182CB0;
extern char *D_00182DEC;
extern int *D_00182D5C;
extern int *D_00182D78;
extern int D_001A1138;
void func_000134C0(void);
void func_000135A0(void);
void func_00016864(void);
void func_00016F03(void);
int func_00018A00(char *);
void func_00027020(char *, int, int, int, int);
void func_0002E430(void);
void func_0002E470(char *);
void func_0002E640(int, int, int, int, int, int *, int, void (*)(void), int);
void func_0002EA00(void);
void func_0004DFD0(void);
void func_00050970(void);
char *func_00063800(int, int);
void func_000880F0(char *, int);
void func_00088150(char *);
char *func_000988C0(int, int, int, int);
void func_000B5E30(void);
void func_000B5FD0(void);
signed char func_000B7800(char *);

void func_00060C80(int mode)
{
    char text[0x3c];
    char num[8];
    int total;
    short i;

    total = 0;
    D_000D4CD8 = 0;
    D_000D4CD6 = 0;
    D_000D4CDA = 0x280;
    D_000D4CDC = 0x1e0;
    func_00016F03();
    func_000880F0(D_00170998, 0);
    func_000135A0();
    for (i = 0; i < 7; i++)
        total += D_000E0C60[i].field_00 + stat_tally_table[i].field_00;
    func_00018A00(D_000D23CC);
    memmove(D_00182CB0, D_00182DEC, 0x4b000);
    D_000D4D14 = 0x140;
    func_00027020(func_00063800(0x2c, 0x11), 0xe6, 0, 6, 2);
    D_000D4D12 = 0x240;
    func_00027020(func_000988C0(D_000D4D64, D_000D4D66, D_000D4D62, D_000D4D60), 0, 0x18, 0x184, 0);
    D_000D4D12 = 0x240;
    itoa(total, num, 10);
    strcpy(text, func_00063800(0x2c, 0x13));
    strcat(text, num);
    func_00027020(text, 0, 0x18, (short)(D_00183ADE + 4), 0);
    D_000D4D12 = 0x240;
    switch (mode) {
    case 1:
        func_00027020(func_00063800(0x2c, 0x14), 0, 0x18, (short)(D_00183ADE + 4), 0);
        break;
    case 2:
        func_00027020(func_00063800(0x2c, 0x15), 0, 0x18, (short)(D_00183ADE + 4), 0);
        break;
    }
    func_0002E430();
    func_0002E470(D_00182CB0);
    func_0002E640(0x25a, 0x1bb, 0x280, 0x1e0, 0, D_00182D5C + D_00182D78[5],
                  func_000B7800(D_000D23E0), 0, 0);
    func_0002E640(0x25a, 0x1bb, 0x280, 0x1e0, 0, D_00182D5C + D_00182D78[5],
                  func_000B7800(D_000D23E8), 0, 0);
    func_00016864();
    func_00088150(D_00170998);
    D_001A1138 = 0;
    do {
        func_000134C0();
        func_0002EA00();
        func_000B5E30();
        func_000B5FD0();
    } while (D_001A1138 == 0);
    func_00050970();
    hover_info_changed = 1;
    D_00183A80 = 1;
    func_0004DFD0();
}

extern char D_000D23F0[];

/* Nothing sets EAX on purpose before the return, so it is written as void. */
void func_00060F50(void)
{
    char text[60];
    char number[8];
    int total = 0;
    short i;

    D_000D4CD8 = 0;
    D_000D4CD6 = 0;
    D_000D4CDA = 0x280;
    D_000D4CDC = 0x1e0;
    func_00016F03();
    func_000880F0(D_00170998, 0);
    func_000135A0();
    for (i = 0; i < 7; i++)
        total += D_000E0C60[i].field_00 + stat_tally_table[i].field_00;
    func_00018A00(D_000D23F0);
    memmove(D_00182CB0, D_00182DEC, 0x4b000);
    D_000D4D14 = 0x140;
    func_00027020(func_00063800(0x2c, 0x12), 0xe6, 0, 6, 2);
    D_000D4D12 = 0x240;
    func_00027020(func_000988C0(D_000D4D64, D_000D4D66, D_000D4D62, D_000D4D60), 0, 0x18, 0x184, 0);
    D_000D4D12 = 0x240;
    itoa(total, number, 10);
    strcpy(text, func_00063800(0x2c, 0x13));
    strcat(text, number);
    func_00027020(text, 0, 0x18, (short)(D_00183ADE + 4), 0);
    D_000D4D12 = 0x240;
    func_00027020(func_00063800(0x2c, 0x16), 0, 0x18, (short)(D_00183ADE + 4), 0);
    func_0002E430();
    func_0002E470(D_00182CB0);
    func_0002E640(0x25a, 0x1bb, 0x280, 0x1e0, 0, D_00182D5C + D_00182D78[5],
                  func_000B7800(D_000D23E0), 0, 0);
    func_0002E640(0x25a, 0x1bb, 0x280, 0x1e0, 0, D_00182D5C + D_00182D78[5],
                  func_000B7800(D_000D23E8), 0, 0);
    func_00016864();
    func_00088150(D_00170998);
    D_001A1138 = 0;
    do {
        func_000134C0();
        func_0002EA00();
        func_000B5E30();
        func_000B5FD0();
    } while (D_001A1138 == 0);
    func_00050970();
    hover_info_changed = 1;
    D_00183A80 = 1;
    func_0004DFD0();
}

INCLUDE_ASM(func_00061200);
INCLUDE_ASM(func_00061550);
INCLUDE_ASM(func_00061F30);
INCLUDE_ASM(func_00061F50);
INCLUDE_ASM(func_00061FA0);

 /* size: 0x8 */





extern int D_000E7304;

int func_000A31E0(int);
void func_00061550(void);
void func_00061F50(void);

/* The tail calls leave no independently determined return value. */
void func_00061FC0(void)
{
    D_000E7304 = func_000A31E0(2);
    if (D_000E7304 != 0)
        func_00061F50();
    else
        func_00061550();
}

/* Six-byte entries of the table at D_00182FAE; D_001831EE counts them. */
struct unk_0006 {
    /* 0x00 */ s16 x;
    /* 0x02 */ s16 y;
    /* 0x04 */ s16 index;
}; /* size: 0x06 */

s16 func_00088720(char *, char *, char *, char *, int, int);
void func_00010300(void);
void exit(int);
void func_000181A6(int, int, int, int);
int func_0002E540(void);
void func_0002F720();
void func_0002DFA0(struct unk_0006 *);

extern struct unk_0006 D_00182FAE[];
extern s16 D_001831EE;

/* Returns nothing: EAX holds only func_00016864's result at ret. */
void func_00061FE0(void)
{
    struct unk_0006 *p;
    int i;

    if (func_00088720(func_00063800(0x2c, 0x33), func_00063800(0x2c, 0x3a),
                      func_00063800(0x26, 0x0b), func_00063800(0x26, 0x0c),
                      0x140, 0xf0) != 0) {
        func_00010300();
        exit(3);
        return;
    }
    D_000D4CD6 = 0;
    D_000D4CDA = 0x280;
    D_000D4CD8 = 0;
    D_000D4CDC = 0x1e0;
    func_000181A6(0, 0, 0x280, 0x1e0);
    func_0002F720(func_0002E540());
    p = D_00182FAE;
    for (i = 0; i < D_001831EE; i++) {
        func_0002DFA0(p);
        p++;
    }
    func_00016864();
}

/* EAX holds only callee leftovers at both returns, so the type is written void. */
void func_000620C0(void)
{
    int i;

    if (func_00088720(func_00063800(0x2c, 0x38), func_00063800(0x2c, 0x3a),
            func_00063800(0x26, 0xb), func_00063800(0x26, 0xc), 0x140, 0xf0)) {
        func_00010300();
        exit(0);
    } else {
        D_000D4CD6 = 0;
        D_000D4CDA = 0x280;
        D_000D4CD8 = 0;
        D_000D4CDC = 0x1e0;
        func_000181A6(0, 0, 0x280, 0x1e0);
        func_0002E540();
        func_0002F720();
        for (i = 0; i < D_001831EE; i++)
            func_0002DFA0(&D_00182FAE[i]);
        func_00016864();
    }
}

s16 func_0005CD00(int);
void func_000B5B70(int, int, int, int, int);

/* EAX holds only the callee's result at ret, so the return type is not determined. */
void func_000621A0(void)
{
    s16 r;

    r = func_0005CD00(0xC1);
    func_000B5B70(r, -14, 0, 0, 0);
}

/* EAX is left as func_000B5B70 set it, so the bytes do not tell void from int. */
void func_000621D0(void)
{
    short r;

    r = func_0005CD00(0xC1);
    func_000B5B70(r, -13, 0, 0, 0);
}

void func_000B7170(int);

void func_00062200(int r_eax)
{
    func_000B7170(r_eax); return;
}

/* flag_e7304_set: set the flag at 0x000E7304
 * Stores 1 to the 32-bit global and returns; EAX is not set, so it returns nothing.
 * No direct caller is known; what the flag means is not read yet.
 * Address: UFO2P.EXE 0x00062210
 * Evidence: call: no direct caller; the body is one store of 1 to 0x000E7304, then ret
 */
void flag_e7304_set(void)
{
    D_000E7304 = 1;
}

extern char D_000D2418[];
extern char D_000D2424[];
extern char D_000D2428[];
extern char D_000D4C82[];
extern char D_000D4C83[];
extern char D_000D4CAA[];
extern char D_000D4CAC[];
extern char D_000D4CAE[];
extern char D_000D4CB0[];
extern char D_000D4CB2[];
extern char D_000E0E80[];
extern char D_000E0E88[];
extern char D_000E12F4[];
extern char D_00135834[];

unsigned _dos_findfirst(char *, unsigned, void *);
unsigned _dos_findclose(void *);
void *fopen(char *, char *);
int fclose(void *);
unsigned fwrite(void *, unsigned, unsigned, void *);
int fseek(void *, long, int);

int func_00062220(void)
{
    char find[44];
    int zero = 0;
    int created;
    void *file;

    if (_dos_findfirst(D_000D2418, 0, find) != 0) {
        created = 1;
        file = fopen(D_000D2418, D_000D2424);
    } else {
        _dos_findclose(find);
        created = 0;
        file = fopen(D_000D2418, D_000D2428);
    }
    if (file != 0) {
        fwrite(D_000D4CAA, 2, 1, file);
        fwrite(D_000D4C83, 1, 1, file);
        fwrite(D_000D4CAC, 2, 1, file);
        fwrite(D_000D4CAE, 1, 1, file);
        fwrite(D_000D4CB0, 2, 1, file);
        fwrite(D_000D4CB2, 1, 1, file);
        fwrite(D_00135834, 1, 1, file);
        fwrite(D_000E0E80, 4, 1, file);
        fwrite(D_000E12F4, 4, 1, file);
        if (created)
            fwrite(&zero, 4, 1, file);
        else
            fseek(file, 4, 1);
        fwrite(D_000D4C82, 1, 1, file);
        fwrite(D_000E0E88, 36, 1, file);
        return fclose(file);
    }
    return 1;
}
