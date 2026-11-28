---
title: Let a clone commit with the commit-message idiom during a drive
created: 2026-11-28
closed: 2026-11-28
area: hooks
files: tools/reverseapoc/hooks.py, tests/test_hooks.py
source: lane SPL report (todo bash-splitter-escaped-separator, completed), 2026-11-28
---

# Let a clone commit with the commit-message idiom during a drive

**Why.** While a drive held the checkout's lock, the drive guard refused the usual commit form
`git commit -m "$(cat <<'EOF' ... EOF\n)"` from a clone (offender `git`), although the commit
writes only in the clone. Clone work during a drive commits that way. The cause: the -m value
`$(cat ...)` is a word the hook cannot read statically, and `_touches` reads such a word as a
path that may lie under the checkout, so a non-read `git` was refused. It predates today's
lanes (it reproduces on c980dc12 and earlier).

**Done (2026-11-28).** `_git_run` now judges `git commit`'s words without its message values
(`_messageless`): -m alone or ending a short bundle (-am), glued (-mTEXT), --message VALUE and
--message=VALUE. A message is text, never a path. The substitution's own commands are still
judged, and only commit's message is exempt.

Tests: `test_drive_guard_lets_a_clone_commit_with_the_message_idiom` and
`test_drive_guard_reads_every_spelling_of_the_commit_message`; 6 of the 7 cases failed before the
fix (a glued -m"..." already passed). `test_drive_guard_still_refuses_a_commit_that_reaches_the_checkout`
pins that these are still refused:
- a commit in the checkout itself, or moved there with -C;
- a pathspec naming the checkout;
- -F (a file);
- an rm inside the substitution;
- `git tag -m`.
