---
title: Judge Read, Glob and Grep paths trimmed, as Claude Code opens them
created: 2026-11-28
area: hooks
files: tools/reverseapoc/hooks.py, tests/test_hooks.py
source: quick 261128-f4x lane D report (todo drive-hook-gaps-3, completed)
---

# Judge Read, Glob and Grep paths trimmed, as Claude Code opens them

**Why.** Quick 261128-f4x (lane D, 8ad4c497 and d4d8dab9) made `_target` judge an edit's
`file_path` the way Claude Code opens it: trimmed of the ASCII whitespace JavaScript's trim
removes, and refused when a Unicode space or BOM still pads it. The read side was left out. In
`_read` (hooks.py, the matching layer's Read/Glob/Grep rule, `raw = tool_input.get("file_path")
if tool == "Read" else tool_input.get("path")`) and in the egress rule (`_egress_problem`, which
keeps orig/ and third_party/ away from non-Anthropic arms), the raw path is judged. A path such
as "\n<checkout>/orig/UFO2P.EXE" may then be judged in a different form from the file the tool
reads. Until this is checked, the egress guard is not proven against padding.

**Do.** Test first:
- Trim Read/Glob/Grep paths with driver.py's and `_target`'s set (`_CLAUDE_TRIMMED`), and refuse
  a path still padded with a Unicode space or BOM. Reuse `_target`'s check rather than copying it.
- Check whether Glob's `pattern` and Grep's `glob` need the same treatment, and how Claude Code
  reads them.
- Pin that the egress rule refuses a padded orig/ path for an egress session.

**Done when.** A padded Read of orig/ is refused in an egress session; a padded own-unit Read is
allowed in a matching session; a Unicode-padded path is refused; and the tests and ruff are green,
in the container too.

**Effort / value.** S / medium (it closes a parser differential on the egress guard).
