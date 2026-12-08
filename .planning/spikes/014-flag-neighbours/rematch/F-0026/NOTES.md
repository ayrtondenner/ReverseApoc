# F-0026 rematch: ufo2p/u_00050d30

**No one rule under the 2026-12-08 ruling.** Two of the three hits (func_000510D0,
func_00051110) are exact under `wcc386@10.6 -4r -oneatx -s -fpi`, and so are the two matched
functions, but only with new, plain C for them, which is not exact under the unit's current
`-4r -s -fpi`. No shape tried (11 for func_00050D30, 4 for func_00050F50) is exact under both.
The third hit, func_00050EA0, is not a function and fits no rule as C (below). No candidate
unit is committed; the `-oneatx` unit's C is below.

## The -oneatx unit

HEAD's unit, func_000510D0 from its hit (`build/driver/20261204-fable-opus-claude-fable-5-1/
ufo2p/func_000510D0/attempt-1/checks/0003.c`), func_00051110 from its hit
(`build/driver/20261101-023246/ufo2p/func_00051110/attempt-3/checks/0006.c`, with the extern
renamed to its symbols.csv name `slot_table_records`, else the relocation check refuses it),
and the two matched functions in plain C:

```c
void func_00050F50(void)
{
    if (D_00182A20[D_000D5054] + 14 <= func_00050FB0(D_000D5054)) {
        hover_info_changed = 1;
        D_00182A20[D_000D5054]++;
    }
}

int func_00050D30(void)
{
    int i;

    i = D_000D5054;
    if (D_00183A52[i] > 0) {
        D_000D4E28 = 2;
        D_00183A80 = hover_info_changed = 1;
    }
    return i;
}
```

Container `check ufo2p/u_00050d30` under `src/ufo2p/u_00050d30.c  wcc386@10.6 -4r -oneatx -s -fpi`:

```
OK        func_00050D30  64 bytes  objdiff 100%  reloc ok  bytes ok
MISMATCH  func_00050F50  64 bytes  objdiff 76.92%  reloc FAILED (1)  bytes 13 differ from 0x00050F83
          0x00050F83: length differs: ours 64 bytes, original 51 bytes; ours is longer than the row
OK        func_000510D0  64 bytes  objdiff 100%  reloc ok  bytes ok
OK        func_00051110  62 bytes  objdiff 100%  reloc ok  bytes ok
```

func_00050F50's 51 code bytes are equal (the first difference is at its row end, 0x50F83).
The 13 extra bytes are our 16-byte function alignment filler. In the original the row is
followed at 0x50F84 by `D_00050F84` (data-in-code, 0x50F84..0x50FAC), the jump table of
func_00050FB0, which Watcom emits right before the function that uses it. With func_00050FB0
still `INCLUDE_ASM` no table is emitted, so our filler runs to 16 instead. That is an artefact
of the unmatched neighbour (or of gate rule 1b, spike 014 E1), not of the C: it would go
away once func_00050FB0 is compiled with its switch. It does not change the verdict, since
the ruling already rules this C out (it is not exact under `-4r`).

## Best per function and rule (host `reverseapoc judge`)

| Function | -4r (current) | -4r -oneatx | -4r -ot |
|---|---|---|---|
| func_00050D30 (matched), HEAD C (`keep - keep`) | exact | 66.67 (two/one in ecx/ebx, swapped) | 66.67 |
| func_00050D30, plain C above | 16.0 (`push esi`) | exact | |
| func_00050F50 (matched), HEAD C (`one`, `i`) | exact | 40.0, 62/51 B (`push ebx`, `add ebx, eax` for the `++`) | 55.17 |
| func_00050F50, plain C above | 64.0 | exact | |
| func_000510D0 (hit) | 94.55 (no loop-head `nop`) | exact | 94.74 |
| func_00051110 (hit) | 98.25 (no loop-head `nop`) | exact (with `slot_table_records`) | 98.25 |
| func_00050EA0 (hit), the candidate's layout stand-in | 66.67 | 15.38, 32/16 B | exact (stand-in only) |

## Shapes tried for the matched pair (each under -4r and -4r -oneatx)

func_00050D30: HEAD (`keep - keep` on both); plain constants; `two`/`one` locals without
`keep`; `one`/`two` declared and assigned the other way round; `keep` on `two` only; `keep` on
`one` only; constants with `keep`; `short` locals; two separate `keep`s; `one`/`two` set before
the `if`; the chained store split in two. Exact under -4r: HEAD and the split store only (both
swap ebx/ecx under -oneatx). Exact under -oneatx: plain constants and `short` locals only (both
`push esi`/`push edx` under -4r).

func_00050F50: HEAD; plain (above); `i` without `one`; `+= 1` with `one`; a pointer `q`.
Exact under -4r: HEAD only. Exact under -oneatx: plain and `i` without `one`.

So both matched functions match under `-4r` only through register-steering tricks (`keep -
keep`, a named `one`), while plain C matches under `-oneatx`; together with the two hits'
loop-head `nop` (only `-oneatx` emits it) the bytes point to the unit being a `-oneatx`
object, but the both-rules condition forbids moving the matched C.

## func_00050EA0 and the object boundary

func_00050EA0, func_00050EB0, func_00050EC0 (two entries, 50EC0 and 50ED0) and func_00050EE0
are 16-byte stubs `mov eax, N; jmp func_00050EE0+0x10`; the code at 50EF0 pushes ebx/edx,
stores eax to D_000D4E28 and jumps into func_00050D70 at +0x109 (its loop, 0x50E79) and +0x127
(its `pop edx; pop ebx; ret`). One C function per row cannot produce jumps into the middle of
another row: the 50EA0 "hit" under `-ot` exists only because the candidate's stand-ins for
50EB0/50EC0 pad the layout so that a tail call lands on 50EF0, as its own comment says. Each
stub is padded to 16 with Watcom filler, the way `-ot`/`-oneatx` align branch targets.

The frames agree with that code being one routine, not with the rows: 50D70's own exits pop
edi/esi/edx/ecx/ebx, but its block 0x50E58..0x50E99 (the loop and `pop edx; pop ebx; ret`)
matches the two pushes at 50EF0. So the code entered at 50EF0 has its loop physically inside
the 50D70 row, before its own entry. What the bytes suggest is a function boundary problem,
not an object one: 0x50D70..0x50F0B holds several entry points into shared code (from
fixups; func_00052150 refers to the stubs), a layout that one C function per row cannot
produce, so it may be one routine with several entries (possibly not compiled C). A
`functions.csv` boundary review comes before any unit split; this unit has no zero gap and no
second set of statics. F-0026 should drop func_00050EA0 from
its hits either way.
