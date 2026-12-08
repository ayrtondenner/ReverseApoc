# F-0098 rematch: tacp/u_0001eb30, `-4r` -> `-4r -oneatx`

**Not exact under both.** No candidate unit file. Two independent blockers:

1. **The hit func_0001EC20 cannot pass by C.** Under -oneatx it is 80 B against its 75 B row:
   the 5 B surplus is wcc386's alignment filler before the next function (spike 014 E1, `PASS`
   in `filler_tail.py`). Only the file's last function gets no filler, and the unit has two
   75 B functions with 5 B of original filler each (1EC20 and the hit 1EC70) plus 1F1F0 (2 B to
   the unit end), so at most one of the 75 B rows can pass. This needs the E1 gate rule (accept
   ours longer than the row when the surplus is the original's own filler).
2. **The sibling func_0001F1F0 (126 B)**: about 75 C shapes, none exact under the new rule
   with the old rule kept.

## Best figures (host `judge TACP 0x1F1F0`, score = judge's byte score)

| C | `-4r` (committed) | `-4r -oneatx` |
|---|---|---|
| committed C (regate candidate) | **exact** 126/126 | 89.29, 126/126 |
| best new-rule score with old kept exact | exact | 89.29 (every shape that kept old exact) |
| best new-rule score overall | 98.21, 128/126 | 96.43, 128/126 (`y` in the compare and `b = y - b`, `(short)e` in `b = b - (short)e`) |
| `#define y ((short)e)` style (no `y` local) | 80.00, 124 B | 94.64, 128 B |

Regate (container objdiff) for the committed C was 49.61%, partly because the candidate puts
1F1F0 first in the file, so it also gets 2 B of filler. Put it last when the gate rule exists.

## The three differences under -oneatx (committed C)

1. Prologue: ours loads `f` (`edi`, `[esp+0x10]`) before `e` (`esi`, `[esp+0xc]`); the
   original loads `e` first. The scheduler puts the first-used load first.
2. `(d*4 + a*2) / 2`: ours `movsx ecx,cx; movsx edx,ax; add edx,ecx`, original
   `movsx edx,cx; cwde; add edx,eax`.
3. `(a*4 + c*2) / 4`: ours `cwde; movsx edx,bx`, original `movsx edx,ax; movsx eax,bx`.

## What moved what (new rule)

- Load order (1): invariant to `short y = e; short z = f;` order, split declaration and
  assignment, `int`/`long`/`unsigned`/`short` types for e and f, and `(short)f` casts. It
  is fixed only when the `b` block reads `(short)e` directly and there is no `y` local. Under
  `-4r`, `e` is then loaded late (`mov ecx, [esp+8]` mid-function, 124 B), so old breaks.
- Middle (2): fixed under new by `hi = (d + a) / 2;` into a fresh short local (old: 91.07).
- Tail (3): fixed under new by fresh locals for the `c` abs value and the max (`hi`, `dz`),
  but that version breaks the `a` abs block and the middle (83.93).
- Operand order swaps (`(a + d)`, `(c + a)`), int temporaries (`t = d + a; a = t / 2`),
  `<<=`/`+=` forms: only move the register choice in other places, never all three.

Register allocation under -oneatx is very sensitive here. Fixing each difference on its own
was easy, but no shape fixed all three, and none kept `-4r` exact as well.
