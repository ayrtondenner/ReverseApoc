---
paths:
  - "src/**"
  - "include/**"
---
# Decompiled C (matched source)

- Target compiler is Watcom C 10.x (C89). Declarations only at block start, `/* */` comments,
  no `//`, no mixed declarations and code, no VLAs, no `inline`, no C99 or C++ features.
- A matched function is byte-identical to the original. Never restructure, simplify, reorder
  declarations, or "modernize" a function that already matches: any shape change alters codegen.
  One exception (owner ruling 2026-12-08): a sibling's C in a `flags approve` landing, under the
  four conditions in docs/matching.md "Sibling C in a flags landing".
- The YAGNI section in `.claude/rules/tools.md` does not apply here, nor to any C or header file
  elsewhere: the original binary alone dictates the shape, and no edit simplifies, de-duplicates
  or reuses code.
- Allowed edits to matched code: renaming identifiers, comments, struct/field names in headers
  that do not change layout or packing (`-zp`), and documentation of original bugs as
  `/* BUG(original): ... */`.
- Never write inline assembly or `#pragma aux` to force a match; a function that cannot be
  matched in C stays an `INCLUDE_ASM` stub.
- Pragma policy (Phase 6 D-18): agents write no `#pragma` of any kind during the pilot
  (`#pragma aux`, and `#pragma on/off (check_stack)`, which changes code the way a flag does),
  and the matching hook blocks it. Calling-convention pragmas come only in human-reviewed
  commits. Default `__watcall` needs no pragma.
  One named exception (owner ruling 2026-12-30): `#pragma intrinsic(<names>)` for compiler
  library functions, in a unit and never in a header, where the original inlines the function
  (`sqrt`, `abs`). Write the prototype yourself (`double sqrt(double);`) and put the pragma below
  it, or wcc386 ignores it; Watcom's own headers stay banned. The names allowed are `hooks.INTRINSICS`.
- Never touch `orig/`, hash manifests under `config/`, or build scripts to make a check pass.
- Lint gate: `clang -fsyntax-only -std=gnu89 -Werror=declaration-after-statement` with the
  compat header and `-nostdlibinc`: C89's freestanding headers (`<stdarg.h>`, `<stddef.h>`,
  `<limits.h>`, `<float.h>`) are allowed, no system or Watcom header.
  clang's other built-in headers (`<stdint.h>`, `<stdbool.h>`, `<iso646.h>`, intrinsics) pass
  the lint but do not exist in Watcom 10.x: never include them.
  clang-format only with pragma masking; formatting must never change the build.
