---
title: Keep an escaped \; as a word in the hooks' Bash splitter
created: 2026-11-28
area: hooks
files: tools/reverseapoc/hooks.py, tests/test_hooks.py
source: quick 261128-f4x lane C review and fix round (fa0c62eb; todo drive-hook-gaps-3, completed)
---

# Keep an escaped \; as a word in the hooks' Bash splitter

**Why.** `_bash_tokens` splits a Bash command with shlex (posix, `punctuation_chars`). shlex
returns an escaped `\;`, a quoted `';'` and a real `;` as the same token, `";"`, with no flag
saying it was quoted or escaped. So `find . -exec true \; -exec python x.py \;` splits into
segments, and the second `-exec python x.py` reaches the guard as a segment whose program word is
`-exec`. In quick 261128-f4x this let a second find -exec run any program during a drive, which
the independent review rated critical. Lane C closed it in fa0c62eb with a fallback rather than
at the root: a segment whose program word starts with `-` (or is find's `,`) gets the broad
fail-closed test, and its -exec programs go through `_script_run`. The splitter itself is
unchanged. `_separated` feeds every hook layer (worktree allowlist, matching guard, drive guard),
so any other construct whose meaning depends on an escaped or quoted separator is still read
wrong by all of them.

**Do.** Test first: make the splitter tell an escaped or quoted `;`, `&` or `|` from an operator.
Either track positions around shlex (`instream` and its pushback) or write a small lexer that
reuses lane A's quote-aware scanner. Pin every hook layer's current results before the change, so
nothing else moves, then remove or keep the `-`-program fallback as defence in depth (owner's
call).

**Done when.** `find ... -exec a \; -exec b \;` splits as one command with two -exec programs; a
quoted `';'` is a word; the existing hook tests pass unchanged; and the tests and ruff are green,
in the container too.

**Effort / value.** M / medium (the fallback holds today; this removes a class of differential).
