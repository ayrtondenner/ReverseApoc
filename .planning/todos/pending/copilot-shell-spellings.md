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
