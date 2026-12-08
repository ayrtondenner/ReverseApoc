# F-0136 rematch: ufo2p/u_0005c940, `-4r` -> `-4r -oneatx`

**Exact under both rules.** `u_0005c940.c` here is the regate candidate
(`build/flags/F-0136/u_0005c940.c`) with one change in the matched sibling `func_0005C940`:

```c
    y += x;
    x = *(u16 *)y;                 /* was: return &D_00153068[*(u16 *)y]; */
    return &D_00153068[x];
```

The hit `func_0005D1B0` is the candidate's C, unchanged.

## Verdicts

Container `check ufo2p/u_0005c940` (objdiff + land + whole-EXE SHA-1), candidate copied to
`src/` in the clone, restored afterwards:

| Rule | func_0005C940 | func_0005D1B0 (hit) | Splice |
|---|---|---|---|
| `-4r -s -fpi` (committed) | OK, objdiff 100%, 52 B + 12 B filler kept | MISMATCH 83.14% (expected: needs the new rule) | UFO2P MISMATCH (the hit is refused), TACP OK |
| `-4r -oneatx -s -fpi` (cflags file with the F-0136 line) | OK, objdiff 100% | OK, objdiff 100%, 96 B | UFO2P OK `e7488bf3...`, TACP OK, `ok` |

`reverseapoc lint` (container): ok. Host `judge UFO2P 0x5C940 --cell "-4r -oneatx -s -fpi"`:
committed exact, new rule exact 64/64.

## What was wrong and what was tried

Under -oneatx the committed C (`x += x; y += (s32)p; y += x; *(u16 *)y`) gets x folded into
the load's addressing mode: x is moved to ECX at entry (`mov ecx, eax`) and read as
`[edx+ecx*2]` (judge 55.0). The original adds `x*2` to EDX and loads `[edx]`.

- Pure expression `*(D_00182DFC + D_001715F0[z] + D_001715F4[y] + x)` with a `u16 *` base:
  new 100, old 30 (59 B: old saves x in ECX and folds it).
- One-statement tails (`y = y + (s32)p + x`, and 5 reorderings): new 100, old 48.65 (49 B, folded).
- Two-statement tails, pointer forms, `x *= 2`, `x <<= 1`, `u16 *` stepwise forms (about 35 shapes):
  old exact or not, new 45 to 84.
- Reading the u16 into a variable before indexing (`x = *(u16 *)y;`) keeps both
  compilers from folding: exact under both. The same with `z` as the variable is 66.67/71.79.
