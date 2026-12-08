# F-0124 rematch: ufo2p/u_0005e910

**No one rule under the 2026-12-08 ruling.** `wcc386@10.6 -4r -oneatx -s -fpi` fits every
function of the unit, the two hits included, but only when matched func_0005F3B0 takes a new
loop shape, and no shape tried (10) is exact under both the old `-4r -ox` and `-oneatx`.
No candidate unit is committed for that reason; the `-oneatx` unit's C is below.

Not an 11.0 case after all: the proposal's "func_0005F3E0 only under 11.0" was the C, not the
compiler. 10.6 `-oneatx` emits the 8-byte loop-head filler of 5F3E0; only the registers were
swapped (p in edx, i in eax), and returning p puts p in eax.

## Container check of the -oneatx unit

HEAD's unit + func_0005F110 from the candidate (`build/flags/F-0124/u_0005e910.c`) + the two
changes below, under `src/ufo2p/u_0005e910.c  wcc386@10.6 -4r -oneatx -s -fpi`:

```
OK  func_0005EDA0  16 bytes   objdiff 100%  reloc ok  bytes ok
OK  func_0005EDB0  64 bytes   objdiff 100%  reloc ok  bytes ok
OK  func_0005F110  112 bytes  objdiff 100%  reloc ok  bytes ok
OK  func_0005F3B0  48 bytes   objdiff 100%  reloc ok  bytes ok     <- new C, not exact under -ox
OK  func_0005F3E0  33 bytes   objdiff 100%  reloc ok  bytes ok, 15 bytes of trailing filler kept
splice OK UFO2P.EXE / TACP.EXE, ok
```

The changes:

```c
/* func_0005F3B0: test at the loop head (HEAD has a do-while) */
    p = D_00143F88;
    i = 0;
    while (i < 50) {
        if (p->f_00 == 0) {
            break;
        }
        i++;
        p++;
    }
    if (i == 50) {
        p = 0;
    }
    return p;

/* func_0005F3E0: returns p (callers decide void/int); void puts p in edx */
struct unk_0008 *func_0005F3E0(void)
{
    struct unk_0008 *p;
    s16 i;

    p = D_00143F88;
    i = 0;
    do {
        i++;
        p->f_00 = 0;
        p++;
    } while (i < 50);
    return p;
}
```

The same unit under the current rule (`-4r -ox`, container `check ufo2p/u_0005e910`):
EDA0 and EDB0 OK; F110 REFUSED (11 bytes differ from 0x5F13A); F3B0 MISMATCH, objdiff
57.65%, 36 B against 48 ("the original's tail is not alignment filler"); F3E0 MISMATCH,
66.67%, 25 B against 48 (no loop-head filler). So the new F3B0 fails the old rule, which the
ruling forbids.

## Best per function and rule (host `reverseapoc judge`; container where marked)

| Function | -4r -ox (current) | -4r -oneatx | other |
|---|---|---|---|
| func_0005EDA0 (matched) | exact | exact (container) | -ot exact |
| func_0005EDB0 (matched) | exact | exact (container) | -ot 80.0 |
| func_0005F110 (hit) | 76.09 | exact (container) | -otlr, -otmilr exact; -ot 54.95, -otl 79.57, -otr 54.35 |
| func_0005F3B0 (matched), HEAD do-while | exact | 66.67 (extra `push ebx`, first test hoisted) | -ot/-otr/-otm/-oti/-ote exact; any `t`+`l` set (-otl, -otlr, -otx, -oatx, -ontx, -oetx, -onatx) 66.67 |
| func_0005F3B0, head-test loop (while/for) | 75.0 / 81.25 (`cmp` or `jmp` to a bottom test) | exact (container) | |
| func_0005F3E0 (hit), void | 80.0 (no loop-head filler, 25/48 B) | 60.0 (registers swapped) | |
| func_0005F3E0, returns p | 80.0 | exact (container) | |

## Shapes tried for func_0005F3B0 (each judged under -ox and -oneatx)

| Shape | -ox | -oneatx |
|---|---|---|
| HEAD do-while, `if (p->f_00 == 0) break;` | exact | push ebx |
| `while (p->f_00 != 0) { i++; p++; if (i >= 50) break; }` | exact | push ebx |
| goto loop (`if (p->f_00 == 0) goto done; ... if (i < 50) goto loop;`) | exact | push ebx |
| do-while, `p++; i++;` and `if (i == 50) return 0;` | 83.87 under -4r, exact under -ox | push ebx |
| do-while, `int i` with `(s16)i` compares | exact | push ebx |
| do-while, `if (p->f_00 != 0) { i++; p++; } else break;` | exact | push ebx |
| do-while, `p++; } while (++i < 50);` | exact | push ebx |
| do-while, `return i == 50 ? 0 : p;` | exact | 35.0, 64 B |
| `while (i < 50) { ... }` | 75.0 | **exact** |
| `for (i = 0; i < 50; i++) { ...; p++; }` / `for (p = ..., i = 0; ...; i++, p++)` | 81.25 / 87.5 | **exact** |

The split is clean: under `t` with `l` (part of `x`) Watcom duplicates the loop's head test
into the preheader. A head `i < 50` folds away there (0 < 50), which gives the original's
bytes; a head `p->f_00 == 0` is hoisted as `mov bx, [D_00143F88]`, the extra `push ebx`. Without
`t` the same head test becomes a bottom test reached by a `jmp`. So the original's bytes come
from a bottom-tested C loop under `-ox` and from a head-tested one under `-oneatx`, and no C
gives both. F110 needs `l` and `r` with `t` (`-otlr` or `-oneatx`) and 5F3E0 needs `t` for its
loop-head alignment, so no `-o` set without that duplication fits the unit either.

## Object boundary

Nothing in the bytes asks for a split: F110, F3B0 and F3E0 all fit one 10.6 `-oneatx` object,
and the 11.0 hint is gone. The likelier reading is that the unit was built with `-oneatx`
and HEAD's F3B0 (do-while, matched under `-ox` by F-0087) is not the original's loop form.
That needs the owner to relax the both-rules condition for F3B0; the bytes do not decide it.
