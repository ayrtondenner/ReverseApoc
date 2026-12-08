# F-0007 rematch: tacp/u_0001f9e0

**One rule found: `wcc386@10.6 -4r -ox -s -fpi`.** No matched C changes.

`u_0001f9e0.c` here is HEAD's unit plus func_000213A0 taken unchanged from the proposal's
candidate (`build/flags/F-0007/u_0001f9e0.c`). The two matched functions (func_00021370 and
func_00021410, matched since the proposal was written) keep HEAD's C byte for byte, so the
owner ruling of 2026-12-08 is met trivially: nothing matched moves.

## Container check (objdiff, relocation check, splice SHA-1)

`docker compose run --rm -T build uv run --frozen reverseapoc check tacp/u_0001f9e0 --cflags F`
with F = config/cflags.txt plus `src/tacp/u_0001f9e0.c  wcc386@10.6 -4r -ox -s -fpi`:

```
OK  func_00021370  36 bytes   objdiff 100%  reloc ok  bytes ok, 12 bytes of trailing filler kept
OK  func_000213A0  101 bytes  objdiff 100%  reloc ok  bytes ok, 11 bytes of trailing filler kept
OK  func_00021410  34 bytes   objdiff 100%  reloc ok  bytes ok, 14 bytes of trailing filler kept
splice OK UFO2P.EXE / TACP.EXE, ok
```

## Per function and rule (host `reverseapoc judge`, same C)

| Function | -4r (current) | -4r -ox | -4r -ot | -4r -oneatx |
|---|---|---|---|---|
| func_00021370 (matched) | exact | exact | exact | 73.68, 64/48 B, extra `push ebx` |
| func_000213A0 (hit) | 67.65 | **exact** | 71.43 | 50.57, 160/112 B |
| func_00021410 (matched) | exact | exact | exact | 66.67, extra `push ebx` |

So the proposal's "no rule in common" came from intersecting the sweeps' hit lists (21370:
`-ot` at 10.5/10.6/11.0; 213A0: `-oneatx` at 10.5/10.6), not from trying the rule set on the
unit. Under `-ox` 21370 and 21410 compile to the same bytes as under `-4r` (shorter than the
row, the rest trailing filler that check accepts), and the candidate's 213A0 is exact under
`-ox`. Why the 213A0 sweeps reported no `-ox` hit was not established here (their C may
differ from the candidate's; the candidate's 213A0 gives 160 B under `-oneatx`, so it is not
the C those sweeps hit with).

Landing: `flags` would need a rule `wcc386@10.6 -4r -ox -s -fpi` on F-0007 and the
candidate above; func_00021410 needs nothing (already matched).
