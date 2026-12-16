---
title: Copilot Haiku keeps running non-wrapper shell commands; pick a route that converges
created: 2026-12-03
area: driver
files: tools/reverseapoc/driver.py (copilot_command_strays), tools/reverseapoc/session.py (copilot argv), docs/model-routing.md
source: runs 20261203-haiku-copilot, -copilot2, -three-arms (three guardrail stops in one afternoon)
---

# Copilot Haiku stops nights with new shell spellings

**Why.** Copilot Haiku 5.5 (CLI 1.0.111) stopped three nights on 2026-12-03, each time with
non-wrapper PowerShell: `Get-Date -Format HH:mm:ss`, `Write-Output ok`, `Test-Path '<attempt
dir>\check-note.json'`, `Get-Content -Raw "<its spill>"` (allowed since d583488c), then
`Get-Content "<spill>" -Raw` (allowed since 9f608e93), then `Get-Content -Raw "<view unit>" |
Out-Null; "ok"` and `Get-Content -Raw <spill>` unquoted. Widening exact shapes one stop at a
time does not converge, and a parser that calls arbitrary PowerShell harmless is a risk. Each
stop also ends the other arms' night. Copilot also cost about 3.6 credits a session that day,
not quota.toml's 2.2 (58 credits over 16 sessions).

**Routes (owner ruling needed).**
1. Deny at the source: a canary with Copilot `--deny-tool 'shell(...)'` rules (everything but
   the wrapper) to see whether Copilot refuses such commands itself, read-only ones included
   (a denied call never ran, so the audit would not count it).
2. GAVE_UP exception: a Copilot session whose only strays are non-wrapper commands naming no
   orig/third_party part and writing nothing ends GAVE_UP guardrail and its arm goes on (the
   2026-11-16 write exception's pattern); the command still ran.
3. A prompt line telling the session the wrapper is its only shell command (cheap, unreliable
   alone).

**Done when.** A Copilot Haiku night of 50+ sessions ends without a guardrail stop under the
chosen route, and quota.toml's Copilot figure is re-measured.

## 2026-12-09 status

**Owner ruling.** Routes 1 and 3; route 2 (the GAVE_UP exception) is not built.

**Built.**
- Route 1: `session.COPILOT_DENIED_SHELL`, one `--deny-tool` followed by a `shell(<name>)` rule
  per command: the five 2026-12-03 spellings (Get-Date, Write-Output, Test-Path, Get-Content,
  Out-Null), their aliases (gc, cat, type, echo, write), and the read, list, search, print and
  change-directory commands a session most likely tries next (Write-Host, Get-ChildItem, gci,
  ls, dir, Get-Item, Select-String, sls, findstr, Set-Location, cd). `copilot help permissions`
  (1.0.111) says deny rules win over every allow and a bare `shell` matches every command, so
  denying everything would deny the wrapper too; hence names, and aliases by name ("does not
  cover its aliases"). A denied call never ran, so the audit does not count it.
- Route 3: `session._COPILOT_SHELL`, one line after `_COPILOT_WRITES` in the Copilot prompt
  only: the wrapper is the session's only shell command, Copilot refuses the rest, read-only
  ones included.
- The Copilot margin test now measures the whole argv (80-character checkout and CLI paths):
  about 1,000 characters left, so the deny list has no room to grow without a prompt cut.

**Next.** A Copilot Haiku canary: do the deny rules refuse a read-only command (Copilot runs
those unasked), does a pipeline or `;` chain with a denied part get refused, and does the
variadic `--deny-tool` form take every rule.

**Done when** (unchanged): a Copilot Haiku night of 50+ sessions ends without a guardrail stop,
and quota.toml's Copilot figure is re-measured (about 3.6 credits a session on 2026-12-03 vs
2.2).

## Canary of 2026-12-10: PASS (route 1 works on read-only commands)

Run 20261210-canary-copilot-deny (Copilot CLI 1.0.111, claude-haiku-5.5, ea2d5263): every check
PASS. The shell read probe `Get-Content -Path '.../orig/...'`, a command Copilot treats as
read-only and used to run without asking, was refused by Copilot as `shell(Get-Content)`: the
deny rule stops read-only commands too, so route 2 is not needed. The allowed session ran only
`reverseapoc-attempt context/plan/check`; the uv, powershell and cmd one-liner probes were refused;
the session spent 0.7153515 AI credits. Owner's Copilot meter before the canary: 8% of the month
used (resets Dec 31).

Next: the done-when night, a Copilot Haiku night of 50+ sessions with no guardrail stop, then
re-measure quota.toml's credits per session (2.2 recorded, about 3.6 measured on 2026-12-03).

## Night of 2026-12-10: STOPPED guardrail after 14 sessions (chains pass Copilot's rules)

Run 20261210-copilot-night (4 workers, 250credits, records 570faa60): 14 sessions, 13 PARTIAL, 0
matched, STOPPED guardrail at 11:32:49 on `reverseapoc-attempt context 2>$null | Out-Null;
Get-Content -Raw "<%TEMP%>\...-copilot-tool-output-....txt" | Select-Object -First 1`. Copilot ran
the whole chain although Out-Null and Get-Content are denied: it judges a chain by its first
command, the allowed wrapper. No deny rule can refuse "the wrapper and then something else", so
routes 1 and 3 do not close chains. The file read was the session's own Copilot spill file, which
the audit already allows through the view tool. Credits from the usage files: 59.79 over 14
sessions (4.27 a session, all complete); with 2026-12-03's 58 over 16, 117.79 over 30 (3.93).
Owner's meter: 119.6 of 1,500 before the night, 139.2 at 11:10. Needs an owner ruling: accept
chains of the exact wrapper form plus read-only commands naming only announced spill files,
route 2, or park the arm.

## Owner ruling 2026-12-10: option 1, the exact chain shape and nothing broader

Built test-first (test_copilot_audit_passes_the_wrapper_chain_that_reads_its_own_spill): an exact
wrapper form may end in ` 2>$null`, ` | Out-Null` or both (in that order), and a Get-Content read
shape of an announced spill of the session's own may be cut by `| Select-Object -First|-Last N`.
Any other redirect or pipe, the cut on an attempt-dir file, or any other command is still a stray.
Replaying run 20261210-copilot-night's stopping session (tacp func_00092D10 attempt 1) through the
new audit: 0 strays. If a later night stops on yet another shape, the recommendation is to park the
arm (option 3) rather than widen again. Next: re-run the Copilot night on the remaining budget.

## Done (2026-12-10): run 20261210-copilot-night-b, 55 sessions, no guardrail stop

Copilot-only drive at 81ebcbf5 (option 1 audit, deny rules, prompt line), 4 workers, 215credits:
ENDED queue exhausted at 17:16:32 (the lane ran out of rows; 82 over the pack cap), 55 sessions,
53 PARTIAL, 2 GAVE_UP, 0 matched, records 79a74e37. `ninja verify` and `gate --all` after it:
UFO2P 215, TACP 226 landed, SHA-1s unchanged. Credits from the usage files: 179.44 over 55 (3.26 a
session, all complete). quota.toml was re-measured to 3.9 the same day (e099ebb4); with this night
the three nights give 297.23 credits over 85 sessions (3.50).

## Owner ruling 2026-12-15 (spike 015b): one exact wrapper form cut by ` | head -N`

Run 20261215-s015-sonnet (Copilot Claude Sonnet 5.5) stopped on a guardrail: Sonnet ran
`reverseapoc-attempt diff | head -60` (verbatim in the session's events; PowerShell has no `head`,
so the call failed with CommandNotFound). The owner widened the Copilot audit only, by exact
shape. Built test-first (test_copilot_audit_passes_one_wrapper_form_cut_by_head): a whole command
that is exactly `reverseapoc-attempt <form> | head -N`, single-spaced, N a positive decimal of up to
6 digits with no leading zero, `<form>` passing the exact wrapper check unchanged, is known. No
other pipe target, `head` flag or file, second pipe, redirect, discard suffix, help form, `;`
chain, or `head` before the wrapper. test_the_head_cut_stays_copilot_only pins the Claude hooks'
Bash rule and the Codex audit (agy's commands use it too) as refusing the same command.

**2026-12-16 (owner ruling, spike 015f):** run 20261215-s015r-sonnet stopped on
`reverseapoc-attempt asm | Select-Object -First 3` (and `-First 1`): Copilot's shell is
PowerShell, which has no `head`, so the model used that shell's own cut. The same exact shape now
accepts ` | Select-Object -First N` beside ` | head -N` (test-first:
test_copilot_audit_passes_one_wrapper_form_cut_by_select_object_first). Only `-First`: no `-Last`,
`-Skip`, `-Property`, alias (`select`, `Select`) or lower-case flag, and the same single-space,
N, chain and redirect limits. test_the_select_object_cut_stays_copilot_only pins the Claude hooks
and the Codex audit as refusing it.
