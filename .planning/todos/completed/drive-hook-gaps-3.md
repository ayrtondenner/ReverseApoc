---
title: Drive guard gaps left after the 2026-11-24 hook batch
created: 2026-11-24
area: hooks
files: tools/reverseapoc/hooks.py, tests/test_hooks.py
source: unit C report (hook-script-files, drive-hook-read-verbs-2, image-guard-other-retags), 2026-11-24
---

# Four gaps the batch found and did not close

**Why.** Working on the three hook todos of 2026-11-24, the agent and an independent reviewer
found these, outside the rulings it had:
1. **High.** A `<<` that is not a heredoc (`<<<`, a quoted `"<<EOF"`, `$((1<<x))`) makes the
   heredoc stripper drop the lines after it, so they are never judged. It needs a quote-aware
   heredoc reader.
2. Script runs that are not PowerShell still pass from a clone: `bash x.sh`, `cmd /c x.bat`, a
   `.ps1` run directly, `python x.py` (the documented `uv run --no-project python -I <script
   outside>` excepted). The owner's rule for PowerShell (refuse except the drive helpers) may
   extend to these; that is the owner's call.
3. `docker rmi reverseapoc-build:local` (and `docker image rm`) passes during a drive.
4. Over-refusal: the launcher rule refuses `find`, `env` and the like whenever a word contains
   `pwsh` or `powershell`, e.g. `find . -exec grep powershell {} +`.

**Do.** Test first: fix 1 and 3, and narrow 4 to a launcher whose program word is PowerShell.
For 2, ask the owner whether the PowerShell rule extends to other interpreters' scripts, write the
question with options here, and implement the ruling.

**Done when.** A non-heredoc `<<` no longer hides commands, `docker rmi` of the shared image is
refused during a drive, `find ... grep powershell` passes, the owner's ruling on 2 is pinned, and
tests cover each.

## Added 2026-11-24: a whitespace-padded tool path

Run 20261124-ladder-w6-b stopped on the guardrail because a Haiku session's Edit had
`file_path` = "\nC:/.../view/src/tacp/u_00048350.c". Claude Code trimmed it and edited the
session's own unit. The drive audit did not trim, so it read the path as a repo path the session
may not write. The audit now trims the same ASCII whitespace JavaScript's `trim()` removes
(c1a069d5). Still open: the write guard allowed that call. Check whether Claude Code passes hooks
the trimmed path or the raw one. If it is the raw one, test how `hooks.py` judges a
newline-prefixed `file_path` on Edit and Write, and make it trim the same way, so the guard and
the audit agree.

## Owner rulings (2026-11-28)

- **Gap 2, script runs of other interpreters:** extend to all. Under a live drive, a script run
  of any interpreter is refused from any cwd, a clone included, as PowerShell already was (todo
  hook-script-files, 2026-11-24): bash/sh with a script or stdin, cmd /c with a script or no
  text, a script path as the program (a script suffix, or ./ .\ ../), `.`/`source`, python,
  pyw, pypy, node, perl, ruby, deno, bun, cscript, wscript, mshta, uvx, wsl, `uv tool run` and
  `uv run python|node`. Allowed: `uv run --no-project python -I <script outside>` and the
  drive-stop / drive-status helpers. Not an allowlist of safe programs.
- **Gap 3, image removal:** include prune. rmi and image rm/remove naming the shared image (or
  by an id, an id prefix or sha256:), and image or system prune with -a/--all or a --filter,
  are refused like a build or retag.

## Resolution (quick 261128-f4x, 2026-11-28)

Four lanes in worktrees, each reviewed (an independent reviewer for A and C, the background
security review for all), fix rounds merged on main:
- Gap 1: a quote-aware heredoc scanner with a certainty rule: a body is dropped only when the
  scan is sure Bash reads it so (strict closing line; any case in $(...), $[, unclosed [, unsure
  arithmetic, backtick heredoc, nested-frame newline, line continuation, unbalanced end drop
  nothing).
- Gap 3: removal and prune refused (above).
- Gaps 2 and 4: a launcher is judged by the program it starts (find's `grep powershell` passes),
  with a broad fail-closed test when the program cannot be placed; the script-run rule above.
- Padded path: `_target` trims Claude Code's ASCII set and refuses a path still padded with a
  Unicode space or BOM, as the driver audit does.

Left open (noted, not built): Read/Glob/Grep paths are still judged untrimmed; the shared Bash
splitter still reads an escaped `\;` as a separator (defended by the `-`-program fallback);
bare `cmd /c x` (PATHEXT lookup) passes; zsh, dash, busybox, nodejs, npx, `watch`/`flock`/`ionice`
and `Import-Module` are not counted; `def _sort_offender` is defined twice (pre-existing).
