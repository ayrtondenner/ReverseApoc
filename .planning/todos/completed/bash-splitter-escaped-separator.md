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

## Resolution (2026-11-28)

- **Method: a small lexer** in place of shlex in `_bash_tokens` (`_bash_word`, `_bash_word_step`,
  `_bash_double`, `_bash_blanks_end`, `_bash_operators_end`). Only a run of bare
  `_BASH_OPERATORS` characters is an operator; an escaped or quoted `;`, `&` or `|` is a word, and
  a word glued to quotes (`a';'b`) stays one word. Words keep posix shlex's rules (a backslash in
  a double-quoted run escapes only `"` and `\`, `$'...'` is `$` then a single-quoted run, no
  comments) and its two errors, under the same HookError message. Position tracking around shlex
  was rejected: shlex's `read_token` consumes one character past each token and pushes punctuation
  back into a private list, so mapping a token to its source needs shlex internals. Lane A's
  `_quoted_end` does not fit: it raises `_Uncertain` and reads `$'...'` with escapes, as Bash does,
  which shlex did not.
- **One deliberate change beyond the todo:** an unquoted backslash-newline is removed, as Bash
  removes it. shlex kept it as a newline, so `true &&\` + newline + ` python x.py` gave a lone
  newline token (then an operator) and `;\` + newline + `python` gave the program word
  `\npython`.
- **Pinned:** 63 commands and 4 error cases recorded with the shlex splitter before the change
  (`SPLITTER_PINS`, `SPLITTER_ERRORS` in tests/test_hooks.py), plus a 300 000-command random
  differential against the shlex splitter (scratchpad, not committed): every difference was an
  operator flipped to a word for escaped or quoted text, or a command holding a
  backslash-newline. All existing hook tests pass unchanged.
- **Fallback kept** (owner's default): `_cut_find_runs_script` still gives a segment led by `-` or
  find's `,` the broad test, now as defence in depth; no `\;` cuts a find any more, so the second
  `-exec` of `find . -exec true \; -exec python x.py \;` is refused by find's own -exec reading.
  The owner may still rule to remove it.
- **Left:** the container run of the tests (lane ran them on the host only); `_powershell_tokens`
  is unchanged (out of scope).
- **Follow-up commit (review of c980dc12 against Git Bash).** The review approved c980dc12 and
  found two older fail-open holes in the same code, both now closed:
  - `$'...'` is read as Bash reads it, a backslash escaping the next character, both in the
    splitter (`_bash_word_step`) and in the substitution walker (`_bash_walk`), through
    `_ansi_quote_end`. So `echo $'\'' ; python x.py ; echo '\'` splits at both `;`, and
    `echo $'\'' $(python x.py) '\'` shows its substitution. The word stays as written, `$`
    included. The pin `echo $'it\'s'`, which shlex could not close, is now one word; it became
    `echo $'it\'s` (still unclosed).
  - A `#` at a word start in bare text whose line holds `'`, `"` or a backtick blocks
    (`_bash_comment`). Ruling 2 is kept: no comment hides a word, so the split would pair that
    quote with one on a later line and hide the lines between. A `#` inside quotes or mid-word
    does not trigger it, and the commit-message idiom still splits (its body is dropped first).
  - A backslash-newline inside an operator run is removed (`&\` + newline + `&` is `&&`).
  - Not changed: a `git commit -m "$(cat <<'EOF' ... EOF\n)"` run under a live drive is refused
    with the drive denial (offender `git`) from a clone cwd, before and after both commits.
