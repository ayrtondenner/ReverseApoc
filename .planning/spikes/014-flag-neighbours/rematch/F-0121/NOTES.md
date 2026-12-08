# F-0121 rematch: ufo2p/u_0004e1c0, `-4r` -> `-4r -oneatx`

**Not exact under both.** No candidate unit file. The sibling func_0004E2F0 (192 B row,
185 B of code + filler) never matched under -oneatx. The hit func_0004E3B0 was not touched.

## Best figures (host `judge UFO2P 0x4E2F0`, score = judge's byte score; old exact = 95.31,
because the row includes 7 B of filler)

| C | `-4r` (committed) | `-4r -oneatx` |
|---|---|---|
| committed C (regate candidate) | **exact** 185/192 | 64.18, 206 B (regate objdiff 81.46%) |
| `extern volatile s16 D_00183A56;` | **exact** | 80.92, 192 B |
| `volatile` D_00183A56 and D_00183A60 | **exact** | 85.50, 192 B (best with old kept) |
| both `volatile`, loop 2 tests `i < D_00183A60` directly | 90.62 | **92.31**, 192 B (best new) |

## What differs under -oneatx

Committed C: D_00183A56 is promoted into SI for the whole function (loaded at entry, stored
back after loop 1, reloaded at the end), which costs a `push edi`. The original re-reads
`movsx ecx, word ptr [D_00183A56]` at every loop-1 test. Making D_00183A56 `volatile` gives
exactly that and keeps `-4r` exact. Then two differences are left:

1. **Loop 2 is rotated with a guard**: ours `test ecx, ecx; jle` and a bottom test, the original
   `jmp test` into a bottom test with no guard (the same shape as loop 1). This happens whenever
   the bound `n` is a register local loaded once (`n = D_00183A60;`). It does not change with `for`,
   `while (1) { if (i >= n) break; ... }`, `goto test` + `for (;;)`, `n > i`, `break` vs
   `goto done`, a flag test after the loop, or swapped compare operands. With the bound read
   in the condition and volatile, loop 2 is not rotated (92.31). But it then re-reads the
   global at every test, where the original loads it once before the loop.
2. **i/off register swap**: the original has `i` in EDX and `off` in EAX in both loops. Ours
   swaps them depending on the rest of the function. Assignment order (`off = 0; i = 0;`) and
   increment order (`i++, off += 4`) moved it in some combinations (loop 1 exact in the 92.31
   variant), never together with an unrotated loop 2.

Array indexing (`D_00182AD4[i]`, letting the compiler make the offset) breaks both rules
(old 66 to 79, new 57 to 83).

About 60 shapes in all. The guard on loop 2 with a once-loaded bound looks like a -oneatx
loop-rotation decision that no C form we tried avoids. A different optimisation set (an
alternative rule in the proposal) may be worth one sweep before more C work.
