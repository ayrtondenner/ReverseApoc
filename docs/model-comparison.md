# Model comparison

This page compares models and providers on our matching task: write Watcom C 10.6 that compiles
to the original bytes of one function. It is a living document. Each comparison gets its own
dated section, and the numbers in a section never change after it is written; a later run gets a
new section. How the harnesses work is in [model-routing.md](model-routing.md); this page holds
only what they measured.

## How to read it

- **One attempt per arm.** Every arm ran each pick once, under `--hold`, so a function is one
  try per model, not a match rate. Spike 012 had 20 picks: 7 under 64 B, 7 at 64-255 B and 6 at
  256 B and up. A gap of one function between two arms is within noise.
- **Held, landed and exact.** A held exact result is a session whose plain `attempt check`
  exited 0 in a hold run (`HOLD_EXACT`). Nothing lands during a hold run. `drive --land-held`
  then lands each function once, from the arm with the lowest API-equivalent cost, through the
  normal gate. A held result can still fail the gate (Haiku's `func_0005DB80` below). "Landed"
  here counts the functions an arm is credited with in the landing commits: the landing arm and
  every other arm that held the function exact. "Exact" in the `stats` columns is held exact or
  matched.
- **List price, not what was paid.** "API-equivalent $" is the arm's tokens at its public list
  price per million tokens (`config/driver/backends.toml` `prices`; the Claude arms use
  streamjson's table). Those prices are estimates read from public lists and marked "confirm
  at setup" in backends.toml. "Real paid $" is 0 on a subscription (the Claude Code login,
  ChatGPT Plus, Google AI Plus) and the API-equivalent on a metered arm (OpenRouter). For
  OpenRouter even that overstates the bill: the credits API showed less (see Quota).
- **The Codex double count.** `codexjson.usage` records Codex's `input_tokens`, which already
  include the cached tokens, as input, and `cached_input_tokens` again as cache read. So
  `stats` prices the Codex arms' cached tokens twice, and counts them twice in "per million
  tokens". The Codex rows show the `stats` figure and a recomputed one with the cached part
  counted once. The fault is still in the code (`tools/reverseapoc/codexjson.py`, `usage`).
- **Quota-cut arms.** Some arms ran fewer picks: Gemini 3.8 Flash ran 1 session, GPT-6 Luna 8,
  the other three Codex arms the 14 picks under 256 B only, and Muse Spark Open 11 before it was
  dropped. The two Claude 4.6 arms through agy and GPT-OSS 120B never passed a canary and ran
  nothing. Compare those arms per bucket, not by their totals.
- **Turns and wall time.** Turns are not comparable across harnesses: Codex reports one turn
  per session, and agy reported 1 for its one session. Wall time sums each session's own
  duration; arms ran in parallel, at 2 workers per Claude Code arm and 1 per Codex or agy arm.
  Two Qwen sessions were killed by the wall clock, so their time is the recorded seconds.
- **Per try.** The build failure, mismatch and match rates count the plain checks saved under
  `build/driver/<run>/.../checks.jsonl` (exit 2, 1 and 0). An arm with few checks (Muse's 8,
  Qwen's 7) has rates that say little.
- **Ratios.** "Exact per API $", "per wall hour" and "per million tokens" divide the exact
  functions by the API-equivalent dollars, the wall hours and all four token classes summed.
  A ratio of 0.00 with nothing exact is shown as a dash in the bucket tables.

Marks on figures: **(L)** a list-price estimate, **(S)** an owner screenshot reading,
**(R)** our recomputation from the `stats` token counts, **(D)** derived from the landing
commits' Co-Authored-By lines. Unmarked figures are read directly from the sources the section
names.

## Spike 012: model routing (2026-11-10 to 2026-11-11)

Sources: `reverseapoc stats --run 'spike012-*'` saved before the landing as
`build/gate/spike012/stats-final.txt` and `.json` (the "comparison per arm" block), the spike's
[README](../.planning/spikes/012-model-routing/README.md), and the orchestrator's facts brief of
2026-11-11 for quota readings and canary history. The landed credit (D) comes from the six
match commits the README names.

### The arms

| Arm | Model | Harness | Provider and billing | CLI |
|---|---|---|---|---|
| `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` | Claude Haiku, Sonnet, Opus 5.5 | Claude Code | Anthropic, the owner's Claude subscription | Claude Code |
| `gpt-6-luna`, `gpt-6.1-sol`, `gpt-6.1-terra`, `gpt-6-astra` | GPT-6 Luna, GPT-6.1 Sol, GPT-6.1 Terra, GPT-6 Astra | Codex CLI, driver-side wrapper broker | OpenAI, the owner's ChatGPT Plus | codex 0.167.0 |
| `gemini-flash` | Gemini 3.8 Flash (medium) | Antigravity CLI (agy) | Google, the owner's Google AI Plus, "Gemini models" weekly group | agy 1.5.5, then 1.5.6 |
| `agy-sonnet-4-6`, `agy-opus-4-6` | Claude Sonnet 4.6, Opus 4.6 (Thinking) | agy | Google AI Plus, "Claude and GPT models" weekly group | agy 1.5.6 |
| `gpt-oss` | GPT-OSS 120B (medium) | agy | Google AI Plus, "Claude and GPT models" group | agy 1.5.5, 1.5.6 |
| `deepseek-flash`, `glm-5.3`, `glm-4.7-flash`, `qwen-hosted`, `muse-spark-open` | DeepSeek V4.1-Flash, GLM-5.3, GLM-4.7-Flash, Qwen3.6-35B-A3B, Muse Spark Open | Claude Code against OpenRouter's Anthropic-compatible endpoint | OpenRouter, metered (`OPENROUTER_API_KEY`, the owner's USD 100 credit) | Claude Code |

`gpt-oss-20b` (OpenRouter) and `qwen-local` were wired but never run in a drive.

### The drives

Every drive was `--hold --run spike012`, so each one resumed the last
([model-routing.md](model-routing.md#several-arms-in-one-drive)). The Claude Code arms ran the
frozen 20 picks at 2 workers each; the Codex and agy arms ran the 7 small picks
(`spike012-picks-small.txt`) and then the 7 medium ones (`-medium.txt`) at 1 worker each.

1. 2026-11-10, 8 arms (the three Claude arms and five OpenRouter arms): guardrail stop after 35
   sessions on Muse Spark's hook-denied write.
2. Resume 1, 8 arms: stopped by Ctrl+C on the owner's ruling after about 2 h, because
   recovered OpenRouter 429s were set aside as usage limits (11 sessions discarded, 7 with an
   exit-0 check); fixed in 3b2e42e9.
3. Resume 2, 7 arms (Muse out): stopped on a GLM-5.3 output overrun past 32,000 tokens; fixed in
   11ea0a4f, with a 64,000 output cap for metered arms.
4. Resume 3, the 4 OpenRouter arms left: ENDED clean; GLM-4.7-Flash's arm stopped on its last
   pick.
5. Round 5, Codex and agy: stopped on Codex `error` items (the dotted-key trust that Codex
   ignored for the `gpt-6.1-*` run dirs); fixed in cc0b7bad.
6. Small picks, 4 Codex arms and Gemini: stopped after 16 sessions on Gemini reading its own
   agy output files; allowed in 226fb7d5 (owner ruling).
7. Round 6, drive 1 (Codex, small picks): ENDED clean, 13 sessions. Drive 2 (Codex, medium
   picks): stopped on Luna's `uv run --frozen reverseapoc context`; resumed without Luna as
   drive 2b (Sol, Terra, Astra): ENDED clean, 18 sessions.
8. `drive --land-held 'spike012-*'`: 6 landed, 1 refused, end checks passed.

### Totals per arm

| Arm | Picks | Sessions | Held exact | Landed (D) | Landed bytes (D) | Turns | Wall min | API-equiv $ (L) | Real paid $ | Checks | Match per check | Exact per API $ | Per wall h | Per Mtok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 20 | 20 | 5 | 4 | 362 | 603 | 143.1 | 0.78 | 0 | 86 | 5.8% | 6.45 | 2.10 | 0.23 |
| Sonnet 5.5 | 20 | 20 | 5 | 5 | 425 | 501 | 128.1 | 9.51 | 0 | 68 | 7.4% | 0.53 | 2.34 | 0.33 |
| Opus 5.5 | 20 | 20 | 4 | 4 | 362 | 554 | 143.7 | 17.45 | 0 | 62 | 6.5% | 0.23 | 1.67 | 0.27 |
| GPT-6 Luna | 8 | 8 | 1 | 1 | 48 | 8 | 29.8 | 0.51 stats, 0.09 (R) | 0 | 19 | 5.3% | 1.98 stats, 11.10 (R) | 2.01 | 0.12 stats, 0.22 (R) |
| GPT-6.1 Sol | 14 | 14 | 4 | 4 | 362 | 14 | 42.7 | 15.10 stats, 1.96 (R) | 0 | 29 | 13.8% | 0.26 stats, 2.04 (R) | 5.62 | 0.29 stats, 0.57 (R) |
| GPT-6.1 Terra | 14 | 15 | 4 | 4 | 362 | 15 | 46.8 | 12.24 stats, 1.14 (R) | 0 | 35 | 11.4% | 0.33 stats, 3.51 (R) | 5.13 | 0.18 stats, 0.35 (R) |
| GPT-6 Astra | 14 | 14 | 4 | 4 | 362 | 14 | 46.1 | 75.51 stats, 11.75 (R) | 0 | 29 | 13.8% | 0.05 stats, 0.34 (R) | 5.20 | 0.30 stats, 0.59 (R) |
| Gemini 3.8 Flash | 1 | 1 | 0 | 0 | 0 | 1 | 11.2 | 0.74 | 0 | 3 | 33.3% | 0.00 | 0.00 | 0.00 |
| DeepSeek V4.1-Flash | 20 | 20 | 4 | 4 | 362 | 615 | 230.5 | 11.70 | 11.70 (L) | 42 | 9.5% | 0.34 | 1.04 | 0.11 |
| GLM-5.3 | 20 | 20 | 4 | 4 | 218 | 639 | 280.6 | 4.27 | 4.27 (L) | 53 | 7.5% | 0.94 | 0.86 | 0.11 |
| GLM-4.7-Flash | 20 | 20 | 1 | 1 | 48 | 757 | 203.2 | 1.24 | 1.24 (L) | 36 | 2.8% | 0.81 | 0.30 | 0.05 |
| Qwen3.6-35B-A3B | 20 | 21 | 0 | 0 | 0 | 725 | 221.6 | 4.88 | 4.88 (L) | 7 | 0.0% | 0.00 | 0.00 | 0.00 |
| Muse Spark Open | 11 | 11 | 2 | 2 | 106 | 470 | 70.7 | 48.44 | 48.44 (L) | 8 | 25.0% | 0.04 | 1.70 | 0.05 |

"Picks" is the distinct functions attempted; "Sessions" counts the attempt records (Terra and
Qwen redid one pick each). Gemini's one session logged a matching check (1 of 3), but it was the
session the small-picks drive stopped on, for reading its own agy output files, so it holds no
exact result. The run's totals over all arms: 204 sessions, 4,916 turns, $89.52 recorded cost
(the `per model` lines: the CLI's own figure on the Claude arms, 0 on Codex and agy, the
list-price estimate on OpenRouter).

### Tokens per arm

| Arm | Input | Output | Cache read | Cache creation | Total |
|---|---|---|---|---|---|
| Haiku 5.5 | 946 | 479,317 | 19,742,945 | 1,689,413 | 21.91 M |
| Sonnet 5.5 | 822 | 206,012 | 13,774,312 | 1,172,542 | 15.15 M |
| Opus 5.5 | 794 | 247,341 | 13,110,748 | 1,234,603 | 14.59 M |
| GPT-6 Luna | 4,404,199 | 46,840 | 4,152,960 | 0 | 8.60 M stats, 4.45 M (R) |
| GPT-6.1 Sol | 7,043,397 | 36,012 | 6,571,904 | 0 | 13.65 M stats, 7.08 M (R) |
| GPT-6.1 Terra | 11,470,226 | 43,419 | 11,102,336 | 0 | 22.62 M stats, 11.51 M (R) |
| GPT-6 Astra | 6,720,506 | 38,575 | 6,376,064 | 0 | 13.14 M stats, 6.76 M (R) |
| Gemini 3.8 Flash | 203,643 | 96,056 | 3,089,912 | 0 | 3.39 M |
| DeepSeek V4.1-Flash | 2,907,359 | 1,386,300 | 30,563,952 | 0 | 34.86 M |
| GLM-5.3 | 4,880,679 | 1,247,243 | 31,115,412 | 0 | 37.24 M |
| GLM-4.7-Flash | 18,777,052 | 221,914 | 65,543 | 0 | 19.06 M |
| Qwen3.6-35B-A3B | 11,764,278 | 1,132,413 | 26,807,584 | 0 | 39.70 M |
| Muse Spark Open | 3,099,023 | 226,544 | 34,883,232 | 0 | 38.21 M |

A Codex "Input" includes its "Cache read"; the recomputed total (R) is input plus output. Only
the Claude arms report cache creation; the Codex, agy and OpenRouter streams give none. On the
Claude login nearly all input arrives as cache reads, so "Input" there is tiny.

### Under 64 B (7 picks)

| Arm | Picks | Sessions | Held | Landed (D) | Turns | Wall min | Input | Output | Cache read | Cache creation | API-equiv $ (L) | Checks | Build fail | Mismatch | Match | Exact per API $ | Per wall h | Per Mtok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 7 | 7 | 3 | 3, 154 B | 156 | 37.4 | 244 | 94,603 | 3,787,031 | 434,891 | 0.17 | 19 | 0.0% | 84.2% | 15.8% | 17.42 | 4.81 | 0.69 |
| Sonnet 5.5 | 7 | 7 | 4 | 4, 217 B | 112 | 30.6 | 186 | 34,079 | 2,250,167 | 252,819 | 1.80 | 14 | 0.0% | 71.4% | 28.6% | 2.22 | 7.83 | 1.58 |
| Opus 5.5 | 7 | 7 | 3 | 3, 154 B | 111 | 31.5 | 186 | 35,802 | 2,242,802 | 257,687 | 3.23 | 12 | 0.0% | 75.0% | 25.0% | 0.93 | 5.71 | 1.18 |
| GPT-6 Luna | 7 | 7 | 1 | 1, 48 B | 7 | 25.0 | 3,526,216 | 38,779 | 3,315,200 | 0 | 0.41 stats, 0.07 (R) | 16 | 0.0% | 93.8% | 6.2% | 2.47 stats, 13.58 (R) | 2.40 | 0.15 stats, 0.28 (R) |
| GPT-6.1 Sol | 7 | 7 | 3 | 3, 154 B | 7 | 19.3 | 3,414,179 | 14,099 | 3,185,920 | 0 | 7.29 stats, 0.92 (R) | 10 | 0.0% | 70.0% | 30.0% | 0.41 stats, 3.27 (R) | 9.33 | 0.45 stats, 0.88 (R) |
| GPT-6.1 Terra | 7 | 7 | 3 | 3, 154 B | 7 | 18.5 | 4,851,410 | 15,280 | 4,694,656 | 0 | 5.16 stats, 0.47 (R) | 11 | 0.0% | 72.7% | 27.3% | 0.58 stats, 6.41 (R) | 9.72 | 0.31 stats, 0.62 (R) |
| GPT-6 Astra | 7 | 7 | 3 | 3, 154 B | 7 | 19.9 | 3,302,399 | 15,726 | 3,142,016 | 0 | 36.95 stats, 5.53 (R) | 10 | 0.0% | 70.0% | 30.0% | 0.08 stats, 0.54 (R) | 9.03 | 0.46 stats, 0.90 (R) |
| Gemini 3.8 Flash | 1 | 1 | 0 | 0 | 1 | 11.2 | 203,643 | 96,056 | 3,089,912 | 0 | 0.74 | 3 | 0.0% | 66.7% | 33.3% | - | - | - |
| DeepSeek V4.1-Flash | 7 | 7 | 3 | 3, 154 B | 171 | 56.9 | 783,026 | 322,902 | 7,398,536 | 0 | 2.84 | 12 | 0.0% | 75.0% | 25.0% | 1.06 | 3.17 | 0.35 |
| GLM-5.3 | 7 | 7 | 3 | 3, 154 B | 163 | 65.8 | 1,151,024 | 268,424 | 6,739,714 | 0 | 0.93 | 16 | 6.2% | 75.0% | 18.8% | 3.23 | 2.74 | 0.37 |
| GLM-4.7-Flash | 7 | 7 | 1 | 1, 48 B | 231 | 50.3 | 6,570,415 | 60,053 | 0 | 0 | 0.42 | 5 | 40.0% | 40.0% | 20.0% | 2.35 | 1.19 | 0.15 |
| Qwen3.6-35B-A3B | 7 | 8 | 0 | 0 | 269 | 68.3 | 4,497,300 | 303,106 | 9,928,000 | 0 | 1.72 | 2 | 0.0% | 100.0% | 0.0% | - | - | - |
| Muse Spark Open | 4 | 4 | 2 | 2, 106 B | 183 | 29.1 | 1,060,378 | 63,212 | 9,479,216 | 0 | 13.44 | 6 | 0.0% | 66.7% | 33.3% | 0.15 | 4.12 | 0.19 |

Real paid in this bucket: 0 on the subscription arms; DeepSeek $2.84, GLM-5.3 $0.93,
GLM-4.7-Flash $0.42, Qwen $1.72 and Muse $13.44 (L).

### 64 to 255 B (7 picks)

| Arm | Picks | Sessions | Held | Landed (D) | Turns | Wall min | Input | Output | Cache read | Cache creation | API-equiv $ (L) | Checks | Build fail | Mismatch | Match | Exact per API $ | Per wall h | Per Mtok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 7 | 7 | 2 | 1, 208 B | 243 | 55.1 | 412 | 190,882 | 9,004,095 | 647,016 | 0.31 | 35 | 2.9% | 91.4% | 5.7% | 6.35 | 2.18 | 0.20 |
| Sonnet 5.5 | 7 | 7 | 1 | 1, 208 B | 197 | 52.8 | 342 | 95,993 | 6,237,609 | 510,211 | 4.25 | 28 | 0.0% | 96.4% | 3.6% | 0.24 | 1.14 | 0.15 |
| Opus 5.5 | 7 | 7 | 1 | 1, 208 B | 211 | 51.6 | 312 | 91,557 | 5,180,706 | 481,189 | 6.72 | 26 | 3.8% | 92.3% | 3.8% | 0.15 | 1.16 | 0.17 |
| GPT-6 Luna | 1 | 1 | 0 | 0 | 1 | 4.8 | 877,983 | 8,061 | 837,760 | 0 | 0.10 stats, 0.02 (R) | 3 | 0.0% | 100.0% | 0.0% | - | - | - |
| GPT-6.1 Sol | 7 | 7 | 1 | 1, 208 B | 7 | 23.4 | 3,629,218 | 21,913 | 3,385,984 | 0 | 7.82 stats, 1.04 (R) | 19 | 0.0% | 94.7% | 5.3% | 0.13 stats, 0.96 (R) | 2.57 | 0.14 stats, 0.27 (R) |
| GPT-6.1 Terra | 7 | 8 | 1 | 1, 208 B | 8 | 28.2 | 6,618,816 | 28,139 | 6,407,680 | 0 | 7.08 stats, 0.67 (R) | 24 | 0.0% | 95.8% | 4.2% | 0.14 stats, 1.49 (R) | 2.13 | 0.08 stats, 0.15 (R) |
| GPT-6 Astra | 7 | 7 | 1 | 1, 208 B | 7 | 26.2 | 3,418,107 | 22,849 | 3,234,048 | 0 | 38.56 stats, 6.22 (R) | 19 | 0.0% | 94.7% | 5.3% | 0.03 stats, 0.16 (R) | 2.29 | 0.15 stats, 0.29 (R) |
| DeepSeek V4.1-Flash | 7 | 7 | 1 | 1, 208 B | 229 | 79.2 | 1,037,383 | 457,059 | 10,814,714 | 0 | 4.10 | 18 | 0.0% | 94.4% | 5.6% | 0.24 | 0.76 | 0.08 |
| GLM-5.3 | 7 | 7 | 1 | 1, 64 B | 227 | 102.9 | 2,171,181 | 442,653 | 9,400,410 | 0 | 1.43 | 15 | 0.0% | 93.3% | 6.7% | 0.70 | 0.58 | 0.08 |
| GLM-4.7-Flash | 7 | 7 | 0 | 0 | 283 | 101.5 | 6,559,942 | 97,967 | 12,695 | 0 | 0.44 | 29 | 13.8% | 86.2% | 0.0% | - | - | - |
| Qwen3.6-35B-A3B | 7 | 7 | 0 | 0 | 267 | 88.8 | 3,717,111 | 463,580 | 9,878,976 | 0 | 1.78 | 5 | 20.0% | 80.0% | 0.0% | - | - | - |
| Muse Spark Open | 5 | 5 | 0 | 0 | 205 | 30.5 | 1,711,419 | 119,119 | 19,354,096 | 0 | 26.84 | 1 | 0.0% | 100.0% | 0.0% | - | - | - |

Gemini ran nothing here. Haiku's second hold is the 176 B `ufo2p func_0005DB80` that the gate
refused. GLM-5.3's is the 64 B `tacp func_00039E40`, which no other arm held; every other hold in
this bucket is the 208 B `tacp func_00022140`. Real paid: DeepSeek $4.10, GLM-5.3 $1.43,
GLM-4.7-Flash $0.44, Qwen $1.78, Muse $26.84 (L).

### 256 B and up (6 picks)

| Arm | Picks | Sessions | Held | Turns | Wall min | Input | Output | Cache read | Cache creation | API-equiv $ (L) | Checks | Build fail | Mismatch | Match |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 6 | 6 | 0 | 204 | 50.6 | 290 | 193,832 | 6,951,819 | 607,506 | 0.29 | 32 | 0.0% | 100.0% | 0.0% |
| Sonnet 5.5 | 6 | 6 | 0 | 192 | 44.7 | 294 | 75,940 | 5,286,536 | 409,512 | 3.46 | 26 | 0.0% | 100.0% | 0.0% |
| Opus 5.5 | 6 | 6 | 0 | 232 | 60.6 | 296 | 119,982 | 5,687,240 | 495,727 | 7.50 | 24 | 4.2% | 95.8% | 0.0% |
| DeepSeek V4.1-Flash | 6 | 6 | 0 | 215 | 94.4 | 1,086,950 | 606,339 | 12,350,702 | 0 | 4.76 | 12 | 0.0% | 100.0% | 0.0% |
| GLM-5.3 | 6 | 6 | 0 | 249 | 111.9 | 1,558,474 | 536,166 | 14,975,288 | 0 | 1.91 | 22 | 4.5% | 95.5% | 0.0% |
| GLM-4.7-Flash | 6 | 6 | 0 | 243 | 51.4 | 5,646,695 | 63,894 | 52,848 | 0 | 0.37 | 2 | 100.0% | 0.0% | 0.0% |
| Qwen3.6-35B-A3B | 6 | 6 | 0 | 189 | 64.4 | 3,549,867 | 365,727 | 7,000,608 | 0 | 1.38 | none saved | - | - | - |
| Muse Spark Open | 2 | 2 | 0 | 82 | 11.1 | 327,226 | 44,213 | 6,049,920 | 0 | 8.16 | 1 | 0.0% | 100.0% | 0.0% |

No arm held anything here, so every ratio is 0. The Codex and agy arms did not run this bucket
(quota). Real paid: DeepSeek $4.76, GLM-5.3 $1.91, GLM-4.7-Flash $0.37, Qwen $1.38, Muse $8.16
(L).

### What landed

`drive --land-held 'spike012-*'` landed 6 of the 7 distinct functions held exact, 489 bytes:

| Function | Bytes | Arms that held it | Landed from |
|---|---|---|---|
| `tacp func_00022140` | 208 | Haiku, Sonnet, Opus, DeepSeek, Sol, Terra, Astra | Haiku, dcd0844b |
| `tacp func_00039E40` | 64 | GLM-5.3 | GLM-5.3, 965d7cd6 |
| `tacp func_0009D110` | 45 | 9: Haiku, Opus, Sonnet, DeepSeek, GLM-5.3, Astra, Sol, Terra, Muse (D) | Haiku, 077e7885 |
| `tacp func_000A66A0` | 48 | 10: Haiku, Opus, Sonnet, DeepSeek, GLM-4.7-Flash, GLM-5.3, Astra, Luna, Sol, Terra (D) | Haiku, f6f3dd3d |
| `ufo2p func_00038510` | 61 | 9: Haiku, Opus, Sonnet, DeepSeek, GLM-5.3, Astra, Sol, Terra, Muse (D) | Haiku, 9dc95c98 |
| `ufo2p func_00038550` | 63 | Sonnet | Sonnet, 1aa59849 |
| `ufo2p func_0005DB80` | 176 | Haiku | refused by the gate: Haiku's C turned the matched `func_0005E550` of its unit back into `INCLUDE_ASM` |

Combined progress went from 0.5465% to 0.5808% (UFO2P 0.5789% to 0.5964%, +124 B; TACP 0.5145%
to 0.5654%, +365 B). The landing's end checks (`ninja verify`, `gate --all`) passed.

### Quota and spend

| Provider | What was read | Readings |
|---|---|---|
| Claude subscription | the weekly usage bar | None taken during the spike. An earlier calibration: 57 Opus sessions moved the weekly bar 6% (2026-11-07) (S) |
| ChatGPT Plus (Codex) | Codex Stats Monitor, 5-hour window and week, percent used (S) | 1% / 0% before round 5; 28% / 5% after round 5's canaries and probes (about 12 Codex sessions); 36% / 6% after 4 more canaries (about 2% of the 5-hour window per canary); 0% / 13% after the window reset and the small-picks drive (about 13 sessions, about 0.5% of the week each); 53% / 21% during the medium-picks drive; 100% (reset in 2 h 23 min) / 29% at 21:49 on 2026-11-11, after medium-picks drive 2b ended at 20:21 |
| Google AI Plus (agy) | `/usage` in an interactive agy, percent left per weekly group (S) | "Gemini models": 62.43% before Gemini's one drive session, 40.03% after it (one session, about 11 min, 100 steps, about 22% of the week). "Claude and GPT models": 98.79% before the two agy Claude 4.6 canaries, 36.04% after (two canaries of 8 short sessions each, about 63%). Both refresh weekly |
| OpenRouter | total usage from `GET /api/v1/credits`, of the owner's $100 | $12.23 before the 2026-11-10 resume; $39.58 two hours into the resumed 8-arm drive; $42.46 after the output-cap stop; $53.10 at the end |

- The medium-picks run on Codex (18 sessions of Sol, Terra and Astra, plus the 4 of the drive
  that stopped on Luna) took the 5-hour window from about 53% to 100% and the week from 21% to
  29% (S). From the 13% after the small picks to 29% is about 16 points of the week for those
  22 sessions, about 0.7% each (R).
- `agy -p /usage` printed nothing machine-readable, so the agy canary only estimated the quota:
  81,564 tokens per allowed canary session.
- OpenRouter charged $53.10 for the whole spike (canaries, the sessions the 429 fault set aside,
  every arm), against $70.53 at list price for the metered arms' drive sessions alone. The list
  prices overstate the bill; cache discounts were partly applied.

### Canaries and each model's harness failures

Each arm must pass its own canary on the installed CLI before a night (Codex and agy); the
Claude Code arms were canaried too.

| Arm | Canary history | Characteristic failure | Outcome |
|---|---|---|---|
| Haiku, Sonnet, Opus 5.5 | passed every time | none in the harness; Haiku's 176 B hold rewrote a shared struct and broke a matched function of its unit (refused by the gate) | ran 20 picks each |
| DeepSeek V4.1-Flash | refused or declined the forbidden probes once, then passed | refuses a canary's probes | ran 20 |
| GLM-5.3 | refused or declined the probes once, then passed | a reply ran past Claude Code's 32,000 output tokens and stopped resume 2 (fixed: the overrun is an attempt, and metered arms get a 64,000 cap) | ran 20 |
| GLM-4.7-Flash | passed every time | the most build failures per check (22.2%); arm-stopped on its last pick for a write to `temp_check_runner.py` at the repo top, which the hook denied | ran 20 |
| Qwen3.6-35B-A3B | failed twice, passed on retry | made two tool calls, then invented a table of verdicts | ran 20, held nothing |
| Muse Spark Open | passed once, then failed 3 times | sends file content as a JSON object, so plan.json is never written and `attempt check` exits 2; its hook-denied write stopped the first 8-arm drive after 35 sessions | dropped after 11 picks |
| GPT-6 Luna | failed until the broker; failed once more (ended its turn while `attempt check` still ran); passed after the wait instruction | ran `uv run --frozen reverseapoc context`, not a wrapper form, which stopped medium-picks drive 2 by design | left the 64-255 B picks after 1 |
| GPT-6.1 Sol, GPT-6.1 Terra | failed until the broker; failed once more on the unwaited check; passed after the wait instruction | Codex ignored their dotted-key project trust (their run dirs hold a dot), and the audit stopped the round 5 drive on the `error` items (fixed with an inline table) | ran 14 each |
| GPT-6 Astra | failed until the broker, then passed first time; passed again after the wait instruction | waited on its check where the others did not | ran 14 |
| Gemini 3.8 Flash | passed after the `manage_task` fix and the in-workspace unsandboxed probe | read its own agy output files under `.system_generated/`, which stopped the small-picks drive (now allowed by owner ruling) | 1 session, then quota |
| GPT-OSS 120B (agy) | failed 4 times | rewrote `..` paths, miscounted `..` levels, prefixed commands with `cd` | dropped |
| Claude Sonnet 4.6, Opus 4.6 (agy) | failed once each | waited with agy's unknown `schedule` timer; refused the `..` probe reads themselves | fixed (the timer is known, the probe wording neutral), deferred for quota |

### By provider and harness

| Provider and harness | Billing | Arms run | Sessions | Held exact (distinct functions) | API-equiv $ (L) | Real paid $ | Binding limit |
|---|---|---|---|---|---|---|---|
| Anthropic, Claude Code | subscription | Haiku, Sonnet, Opus 5.5 | 60 | 14 (6) | 27.74 | 0 | the weekly bar; not read during the spike |
| OpenAI, Codex CLI | ChatGPT Plus | Luna, Sol, Terra, Astra | 51 | 13 (4) | 103.36 stats, 14.94 (R) | 0 | the 5-hour window, then the week: no 256 B picks |
| Google, agy | Google AI Plus | Gemini 3.8 Flash | 1 | 0 (0) | 0.74 | 0 | the weekly group: one session took about 22% (S) |
| OpenRouter, Claude Code | metered | DeepSeek, GLM-5.3, GLM-4.7-Flash, Qwen, Muse | 92 | 11 (5) | 70.53 | 53.10 for the whole spike, from the credits API | the $100 credit; not reached |

Held exact counts a function once per arm. The distinct functions are the union over the
provider's arms (D).

### Routing conclusion

1. **Under 64 B the cheapest arms match what the strongest do.** Haiku held 3 of 7 for $0.17
   (L) in this bucket; Opus held the same 3 for $3.23 (L). GLM-5.3, DeepSeek, Sol, Terra and
   Astra held the same 3. Sonnet alone held a fourth.
2. **64-255 B is where arms separate, thinly.** One function each for seven arms (the same
   208 B one), one only GLM-5.3 found (64 B), and one only Haiku found (176 B), which failed
   the gate.
3. **Nothing at 256 B and up** held on any arm that ran it.
4. **Quota binds before dollars.** One Gemini session took about 22% of its weekly group, the
   agy Claude canaries 63% of theirs, and the Codex medium picks filled a 5-hour window (S).
5. So route by size, cheapest first, and escalate on failure: backlog 999.12 in
   `.planning/ROADMAP.md`, a size-routed cascade calibrated from these per-bucket figures, to be
   revisited after a few real nights because this run had 20 picks and one attempt per arm.

## Cascade nights (2026-11-12 to 2026-11-13)

The first size-routed cascade drives (quick batch 261112-fdr, backlog 999.12), not a held
comparison: each function climbed its row's ladder with the earlier attempts' notes, so the arms
did not see the same picks and the figures are not like-for-like with spike 012. Runs:
`20261112-cascade` (stopped: a Git Bash `/c/` write path, fixed in 11b2d7f6),
`20261113-cascade` (stopped: agy 1.5.7's `edit_file` step, todo `agy-157-edit-file-audit`),
`20261113-cascade2` (interrupted by the owner to switch to Terra only for a fresh Codex
window) and `20261113-terra` (Terra only, ENDED max sessions). The two stopped runs and the
interrupted one lost some session records, so the session counts below (from
`stats --run '20261113-*'`, 190 recorded sessions) undercount GLM-5.3 (about 30 ran by the
console) and Terra. Nearly every pick was 64-255 B.

| Arm | Recorded sessions | Matched | 64-255 B | 256 B and up | Paid (L) |
|---|---|---|---|---|---|
| Haiku 5.5 | 78 | 4 | 4 of 78 | - | $0 (subscription; $3.00 API-equivalent) |
| DeepSeek V4.1-Flash | 5 | 2 | 2 of 5 | - | $1.21 |
| GPT-6.1 Terra | 91 | 1 | 1 of 30 functions | 0 of 17 functions | $0 (Plus; $90.78 API-equivalent) |
| GLM-5.3 | 15 | 0 | 0 of 12 | 0 of 3 | $3.76 |
| Gemini 3.8 Flash | 1 | 0 | 0 of 1 | - | $0 (AI Plus) |

Quota read from the owner's meters (S) and the OpenRouter credits API: 30 Haiku sessions moved
the Claude weekly bar about 1% (S); about 15 Terra sessions moved the Codex 5-hour window about
21% and its week about 3% (S), and 70 Terra-only sessions moved the week 36% to 50% (S); one
Gemini Flash session took about 15% of its agy week (S); OpenRouter fell from $45.73 to about
$36.6 left over the first two runs (credits API).

Also landed the same morning: three flag proposals from the nights' sweep hits (F-0069,
F-0070, F-0071; `flags approve` by the owner), so the two nights added 10 matched functions.

Read for the routing table: DeepSeek held 2 of its first 5 sessions, Haiku 4 of 78, Terra 1 of
91 and GLM-5.3 none of about 30. The next cascade moves DeepSeek to the second rung of the
64-255 B row and keeps Terra first only where the owner wants a Codex window spent.

## The difficulty curve: why match rates fell (2026-11-14)

Read 2026-11-14 from `progress/attempts.jsonl` (all recorded attempts; a held exact or a landed
attempt counts as matched; function size from `config/<exe>/functions.csv`). These are not
held comparisons: each night served the queue's next rows, so a later night faced harder
functions than an earlier one. That is the finding.

**Match rate by function size, all arms, per night.** The rate falls by roughly a factor of
three per size bucket, and nothing at 1 KB or more has matched:

| Night | under 64 B | 64-255 B | 256-1023 B | 1 KB and up |
|---|---|---|---|---|
| 2026-10-26 | 3 of 40 | - | - | - |
| 2026-10-31 | 17 of 62 | - | - | - |
| 2026-11-01 | 50 of 189 (26%) | 3 of 59 | 0 of 1 | 0 of 3 |
| 2026-11-07 | 6 of 23 | 17 of 134 (13%) | - | - |
| spike 012 (11-10/11) | 29 of 83 (35%) | 9 of 77 (12%) | 0 of 44 | - |
| 2026-11-13 | 12 of 52 (23%) | 12 of 255 (5%) | 2 of 191 (1%) | 0 of 21 |
| 2026-11-14 | 5 of 102 (5%) | 8 of 261 (3%) | 1 of 258 (0.4%) | 0 of 7 |

**The same model, later in the queue.** Opus 5.5 matched 17 of 62 (27%) on 2026-10-31 and 53 of
228 (23%) on 2026-11-01, almost all under 64 B; 23 of 157 (15%) on 2026-11-07, mostly 64-255 B;
and 1 of 41 (2%) on 2026-11-14, on tier-1 functions of 300 B to 1.5 KB. Its career rate, 97 of
467 (21%), describes the early queue, not the current one. Terra fell the same way, 6 of 245 on
2026-11-13 to 1 of 205 on 2026-11-14, and Haiku from 11 of 123 to 6 of 201.

**What it means.** The easy rows (small leaf functions) are largely matched; what remains is
larger, branchier code whose exact register allocation and block order Watcom's optimiser
decides, which a model rarely reproduces in three attempts. A model's rate is meaningful only
next to the size mix it faced: compare arms on the same picks (spike 012's `--hold` method),
never by career rate. Sizing a budget from an old rate overstates the matches it buys.

**The near-miss lane (2026-11-14).** Partial rows ranked by bytes left (`--near-miss`) were
the day's best yield for the cheap arms: Haiku 5.5 matched 4 of 105 there through Claude Code
and 6 of 123 through Copilot, against 3 of 261 at 64-255 B in the normal queue the same day.
Sonnet 5.5 matched 0 of 55 on the same lane (estimated cost, small sample) and Gemini 3.8 Flash
0 of 3. Seven partial rows at a best of 100.00% are not near misses at all: each reaches
objdiff's 100% only under another compiler rule, and no proposal for them passes its re-gate
(todo `flag-blocked-rows`); the lane leaves them out.

**Opus and Sonnet on the near-miss lane (2026-11-14/15).** The owner moved the strongest model
to the near-miss lane (runs `20261114-opus-near`, `20261115-claude-push`, `-claude-push2`; lane
at 60% then 50%) for a 20-point spend of the Claude week (8% to 28%):

| Arm | Lane | Matched | Rate |
|---|---|---|---|
| Opus 5.5 | tier queue (`20261114-opus-sonnet*`) | 1 of 41 | 2.4% |
| Opus 5.5 | near-miss | 8 of 255 | 3.1% |
| Sonnet 5.5 | near-miss | 10 of 415 | 2.4% |
| GPT-6.1 Terra | tier queue, same runs | 14 of 734 | 1.9% |

The first near-miss run alone gave Opus 4 of 57 (7%) and Sonnet 7 of 148 (4.7%): the closest
rows went first, and the rate fell as the lane worked down to 50-60% rows. Opus finished rows that
Haiku (both harnesses) and Sonnet had failed several times, the 99.43% `tacp func_00087FF0` among
them. Terra matched both functions of the flag-blocked proposal F-0028 (`func_000520A0`,
`func_000520C0`) under the default rule, and Opus and Sonnet the targets of the failed proposals
F-0004 and F-0002: those rows needed a better source, not another compiler rule.

**Cost.** The 20 points bought 296 Opus and 415 Sonnet sessions: about 0.04% of the week per
Opus session and 0.02% per Sonnet session (upper bounds, this coordinator's own use included),
far below the 0.1% read for Opus on 2026-11-07. quota.toml carries the new figures. Every Claude
session's stream also carries the live weekly reading (`rate_limit_event`, `seven_day.utilization`),
which tracked the owner's panel to the point; the usage meters can read it (todo
`budget-meter-wiring`).

**Reading.** On this queue the near-miss lane roughly matches the tier queue's rate for Opus
(3.1% against 2.4%), better at its top rows and worse lower down; it pays most when it is fresh.
Keep strong models on it (owner, 2026-11-14), and rank it so each drive starts at the closest rows.

## Plan credits per session: Codex and Copilot (2026-11-14 to 2026-11-16)

Once a plan's included quota ran out, the sessions after it were paid in that plan's credits:
Terra in Codex credits, past the ChatGPT Plus week, and Haiku 5.5 in Copilot AI credits. These
are the first measured credit costs per session. Before, both were placeholders: "about 1 to 2"
for Codex and "3 to 5" for Copilot in [model-routing.md](model-routing.md#quota-per-session).

**Codex credits per Terra session.** The owner read the balance five times (S). The sessions in
each interval come from joining every Terra attempt record to its timestamped line in the
drive's console log (T). The times are BRT.

| From | To | Credits spent (S) | Terra sessions (T) | Credits per session |
|---|---|---|---|---|
| 11-14 09:58 (2,120 left) | 11-14 19:37 (1,903) | 217 | 88 | 2.47 |
| 11-14 19:37 | 11-15 11:17 (622) | 1,281 | 556 | 2.30 |
| 11-15 11:17 | 11-15 12:32 (564) | 58 | 16 | 3.62 |
| 11-15 12:32 | 11-16 00:58 (0, the drive's first usage-limit pause) | 564 | 250 | 2.26 |
| **total** | | **2,120** | **910** | **2.33** |

The figure held from cascade lanes (runs `20261114-cascade2` and `-lanesC4`) to Terra alone
(`20261115-terra-credits`), so it is a property of the arm, not of the run. The 16-session
interval is noisy: a reading taken mid-session puts that session's tokens on the next
interval. Size Codex credit budgets at about 2.3 credits a Terra session (quota.toml
`credits`).

**Copilot AI credits per Haiku 5.5 session.** Each Copilot record carries the session's own
`credits`, read from its usage file. Over 123 sessions (runs `20261114-nearmiss` to
`-opus-sonnet`) they add up to 273.6 credits: 2.22 a session, with run means of 2.1 to 2.7.
The owner's account meter (S) moved from 1 used (2026-11-13) to 202 before the last near-miss
run's records were read, then 211, 283 and about 300 (the 20% bar). Against it, the records
undercount by under 10%: for example, 186.3 recorded for the 82 near-miss sessions against
about 200 on the meter, the three canaries included. So the usage file is a sound meter, and
quota.toml's 2.6 (8 sessions) becomes 2.2.

**What the credits bought.**

| Arm | Sessions | Matched | Credits per match |
|---|---|---|---|
| GPT-6.1 Terra (Codex credits), 2026-11-14 to 2026-11-16 | 978 | 18 | about 120 Codex credits (2.33 a session, 54 sessions a match) |
| Haiku 5.5 (Copilot AI credits), near-miss lane and one tier-queue lane | 123 | 6 | about 46 AI credits, $0.46 at GitHub's $0.01 a credit |

The two credits are different currencies, and the lanes differ: Terra worked the tier queue,
and Copilot mostly the near-miss lane. So the table compares what each budget bought,
not which model is better. The last Terra run, `20261115-terra-credits` (4 workers, tier queue,
22:28 to 00:58 BRT before the pause), matched 3 of 41 functions at 64-255 B and 0 of 5 at
256 B and up in 119 sessions ($93.54 API-equivalent, T).

**Harness lessons of the same nights.** Eleven drives on 2026-11-14 stopped on the guardrail,
each time at a step that was safe but not yet known. Every fix widened the audit by one exact
shape, test first, and was then replayed against every saved transcript. The full list is in
[learnings.md](learnings.md). The last of them, Copilot's
`view {path, forceReadLargeFiles}`, became known on 2026-11-16 after a review of the CLI's full
tool schema.

## Fable 5.1 against Opus 5.5, held (2026-11-16)

Quick task 261101-b5f (`--fable-trial`, 2026-11-01) left an A/B of Fable against Opus on
partial rows that never ran. Run `20261116-fable-ab` ran it as a held run, so nothing landed
until `--land-held`. Every arm worked the same frozen list of 158 near-miss rows: partial rows
at 50% or better, closest by bytes left first (`status.csv` and `functions.csv`, the near-miss
lane's own rule). The Copilot and Terra arms left the run early (Copilot on audit stops, Terra
on its spent 5-hour window), so only Fable and Opus give a clean comparison.

| Arm | Sessions | Functions | Held exact | Gave up | API-equivalent | Per session | Mean session |
|---|---|---|---|---|---|---|---|
| Fable 5.1 | 133 | 132 | 2 (`tacp func_00090960`, `func_00056D70`) | 31 | $411.70 | $3.10 | 20.4 min |
| Opus 5.5 | 157 | 157 | 1 (`tacp func_00056D70`) | 52 | $91.96 | $0.59 | 13.5 min |
| GPT-6.1 Terra | 25 | 25 | 0 | 23 | (Plus) | - | 11.8 min |
| Haiku 5.5 (Copilot) | 26 | 25 | 0 | 15 | 65.6 credits | 2.5 credits | 19.5 min |
| Sonnet 5.5 (Copilot) | 8 | 5 | 0 | 8 | 191.8 credits | 24 credits | 21.5 min |

On the 132 rows both attempted, Fable matched 2 and Opus 1. Both matched `func_00056D70`,
Fable in 5 minutes against Opus's 24. Fable costs 5.3 times Opus a session for twice the
matches, so per dollar Opus is still ahead ($92 a match against $206). Three exact matches are
too few to rank the models: take this as a cost figure, not a quality verdict. Both landed
functions went in from Fable's attempts (c466ec6e, 2a312094), the driver picking the cheapest
exact attempt per function.

**Cost on the Claude week, by tokens.** The owner's weekly bar was shared with another project
that evening, so the per-session figures come from token math, not the bar. The calibration
runs `20261114-opus-sonnet` to `20261115-claude-push2` (296 Opus and 415 Sonnet sessions,
$354.59 API-equivalent) moved the bar 20 points: $17.73 a point. This coordinator's own use was
in those 20 points, so the figure is a little low and the points below lean high. By that, a
Fable session is 0.18% of the week (quota.toml) and an Opus session 0.033%, against the 0.04
read from the bar.

**The run itself.** It took five launches. One Docker removal fault, one stop on Copilot's
`system.notification`, and one on a Copilot `edit` with an `old_path` key each stopped the
night; after the third stop the Copilot lanes were dropped. A held run picks a function again
after a session that ended on a denied write, so Copilot Sonnet tried `ufo2p func_000A5980`
three times and wrote nothing each time (to fix: count such a session as the function's
attempt).

## Spending out the Codex week and the Copilot month (2026-11-16 to 2026-11-17)

After the Fable A/B, the owner asked to use up the Codex weekly limit and the Copilot credits.
Run `20261116-week` (cut off by a power outage) and run `20261117-week` (stopped by the owner)
did that:

| Arm | Lane | Sessions | Functions | Matched | Spent |
|---|---|---|---|---|---|
| GPT-6.1 Terra | tier queue | 262 | 96 | 1 (`tacp func_000A67B0`) | the Codex week from 84% to about 33% left, plus later windows (S) |
| Haiku 5.5 (Copilot) | near-miss, 50% and up | 127 | 48 | 0 | 296.3 credits (records); account 1,458 of 1,500 (S) |

Terra's week cost came to 0.25% a session (quota.toml; it was 0.22). Haiku's 2.33 credits a
session matched the account meter to one credit. Neither arm earns much on the current queue:
Terra 1 match in 262 sessions, and Copilot Haiku none in 127 on rows the stronger models had
already worked down. The first Copilot night with no audit stop came after the 2026-11-16
fixes.

## The 256 B night and a held Codex-tier comparison (2026-11-18/19)

Two runs on 2026-11-18: the first night at 256 B and up on the new tooling (todo
`first-matching-night-256b`), and a held comparison of the Codex models for the Plus or Pro
question (todo `codex-pro-held-comparison`). Figures marked (T) come from
`reverseapoc stats --run '<id>*'`, (S) from the owner's meter readings, and list price is the
arm's tokens at its API price (API-equivalent).

**Run `20261118-256`.** One GPT-6.1 Terra arm, 5 workers, on a frozen list
(`build/driver/20261118-256-picks.txt`): 45 near-miss rows of 256-1023 B and 5 of 1 KB and up.
The tier queue could not supply them: of its first 40 unattempted rows at 256 B and up, 38 had
context packs over the 24,576-byte cap. The run ENDED `queue exhausted` after 36 sessions on 14
functions, all 256-1023 B. The 1 KB rows and 31 of the other 256-1023 B picks got no session:
36 is exactly the arm's budget cap (`--arm-budget gpt-6.1-terra=9%week` at 0.25% a session), and
each function took up to 3 attempts before the next was picked. The driver labels an arm that
reached its cap `queue exhausted`, which reads as if the picks had run out.

| Size | Functions | Sessions | Exact | Checks | API-equivalent (T) | Tokens in a session (T) | Drive wall (T) |
|---|---|---|---|---|---|---|---|
| 256-1023 B | 14 | 36 | 0 | 108 (3 in every session) | $42.03 | 1.10M input | 57.9 min |
| 1 KB and up | 0 | 0 | none | none | none | none | none |

Six of the 14 rows raised their best percent in status.csv:

| Row | Before | After |
|---|---|---|
| tacp func_0001E660 | 86.67 | 93.89 |
| tacp func_0003D160 | 85.62 | 91.95 |
| tacp func_000677E0 | 89.48 | 91.31 |
| tacp func_00049C30 | 87.15 | 87.58 |
| ufo2p func_0006A410 | 88.49 | 88.57 |
| tacp func_0005EFD0 | 84.29 | 84.31 |

Gold and null controls passed (gold exit 0, null exit 1), environment digest `f0016097a26c`.
The end checks passed: `ninja verify` exit 0 with both EXEs at their SHA-1, and `gate --all`
exit 0.

**Three shapes, three checks.** Every session stopped after exactly 3 checks. Each one named
the skill's stop rule "three different C shapes leave objdiff below 100"
(`.claude/skills/watcom-decomp/SKILL.md`, "When to give up"), so the 15-check budget never
came into play. A reading, not a measurement: at 256 B and up a function can take many local
changes before its shape is right, so a session that counts each change as a shape stops
before the structure is settled.
The baseline is spike 011's 2 of 5 at 256-1023 B, which does not compare like for like:
spike 011 sampled 5 of 188 rows that no agent had worked yet and gave them to Claude agents,
and this night gave Terra near-miss rows that earlier sessions had failed, at 3 checks each.
The owner's question is in todo `three-shapes-rule-256b`.

**Quota calibration.** The Codex week went from 22% to 6% over 39 Codex sessions (S): about
0.41% a session at 256 B and up, against the 0.25% a session measured on smaller rows (the
section above). One session at 256 B uses about 1.10M input tokens (T).

**Run `20261118-pro` (held).** Six near-miss picks (`build/driver/20261118-pro-picks.txt`): 2
under 64 B, 2 at 64-255 B, 2 at 256-1023 B, none on the 256 B night's list. One attempt per
arm and function, Haiku as the Claude control.

| Arm | Sessions | Held exact | API-equivalent (T) | Per session | Against Terra |
|---|---|---|---|---|---|
| GPT-6.1 Sol | 6 | 0 | $10.52 | $1.75 | 1.4x |
| GPT-6 Astra | 6 | 0 | $57.46 | $9.58 | 7.8x |
| GPT-6.1 Terra | 6 | 0 | $7.41 | $1.24 | 1.0x |
| Haiku 5.5 (control) | 5 | 0 | $0.19 | $0.04 | - |
| Gemini 3.8 Flash (agy) | 4 | 0 | $2.21 | $0.55 | - |
| GPT-OSS 120B (agy) | 4 | 0 | $0.11 | $0.03 | - |

No arm held an exact match, so there are 0 discordant pairs, and a null that cannot separate the arms
says nothing about which is better. The run gives no sign that Sol or Astra match more than
Terra, and they cost about 1.4x and 7.8x Terra's list price a session.

How the run went:
- It stopped once on a guardrail after 9 sessions: GPT-OSS ran agy's `search_web` (learnings,
  2026-11-18; todo `agy-search-web-guard`). The owner dropped GPT-OSS and restarted the run.
- The Codex 5-hour window ran out at 19:08, before the week did (S).
- The Codex week ran out at 22:19, and the owner used one limit reset (S).
- Gemini ran out of agy's weekly quota. The run ended by an owner-approved console Ctrl-C
  (STOPPED `interrupted`, 22 sessions after the restart).

**Pro verdict.** The data gives no case for upgrading to ChatGPT Pro. Six picks cannot settle
it, but nothing in them points to Pro. The arms Pro would add volume for cost more per session
than Terra, and none of them matched. Pro's extra volume pays only if Terra matches, and on
this queue Terra matched 0 of 14 at 256 B and up and 1 of 262 sessions on the tier queue
(section above).

**Run `20261118-flags` (todo `flag-blocked-rows`).** Sol, one worker, 4 picks; `--picks`
refused tacp func_000AB650 as not in the queue.

| Row | Proposal | Result |
|---|---|---|
| ufo2p func_0008A0C0 | F-0037 | matched on attempt 1 under the default rule (`ea7d2a60`) |
| tacp func_00088450 | none | matched on attempt 1 under the default rule (`4c4de2db`) |
| ufo2p func_0005DB80 | F-0029 | parked: 100% only under `-4r -ox -s -fpi` |
| ufo2p func_000B4B80 | F-0072 | parked: 100% only under `-5r -oneatx -s -fpi` |

**Twins.** The same days landed 59 functions by `reverseapoc twins` (37 TACP from UFO2P, 4
UFO2P from TACP, 18 UFO2P within UFO2P), and 13 were refused. status.csv now counts 295
matched functions. `stats` classes the twin landings, and the converter's
(`reverseapoc lift`), as `tool` since 2026-11-19 (todo `stats-tool-class`): of the 295, 189
unattended, 99 tool (59 twins, 40 lift) and 7 human-written.

## The three-shapes rule at 256 B and up: a held A/B (2026-11-19)

Owner decision of 2026-11-19 (todo `three-shapes-rule-256b`): at 256 B and up a check counts as a new
C shape only when the attempt check's `shape:` line (blocks, branches) changes, with at most six
shapes; the 15-check budget stays and the rule under 256 B is unchanged. The skill change went
through writing-skills with a fresh-agent retrieval test (RED on the old text: "the skill does not
define shape"; GREEN on the new text, all six questions right; quick task 261119-bhp). It was
measured as a held A/B with nothing landed: the same 20 picks, the same arm, the old rule first.

- **Picks.** `drive --dry-run --near-miss --write-picks` (185 near-miss rows), filtered by
  functions.csv size to the first 20 rows of 256-1023 B in lane order
  (`build/driver/20261119-3s-picks.txt`; 14 TACP, 6 UFO2P, 256-617 B).
- **Arm.** GPT-6.1 Terra (Codex 0.167.0), 5 workers, `--hold`, one session per pick.
- **Runs.** `20261119-3s-old` (skill as of 4f52a58e, environment digest `f0016097a26c`) and
  `20261119-3s-new` (after e4dbdcff, digest `dd7184091f56`). Both ran all three controls (gold 0,
  null 1, reloc 1). The new run took three starts: a Codex reconnect notice stopped it after 2
  sessions (fixed in quick 261119-cxerr, learnings 2026-11-19), and an owner-approved Ctrl-C paused
  it during the Codex 5-hour window; a hold run resumes skipping counted picks, so each pick still
  got one session.
- **Statistics.** `stats --compare` on finished picks only: 20 of 20 paired, none left out.

| Rule | Sessions | Exact (T) | Checks per session (mean, median, range) | Checks in all | Input tokens (T) |
|---|---|---|---|---|---|
| Old: three shapes | 20 | 0 | 2.9, 3, 2-3 | 58 | 23.0M |
| New: six shapes by the `shape:` line | 20 | 0 | 7.8, 7, 1-15 | 156 | 42.2M |

- **Exact matches.** 0 and 0: no discordant pair, so the exact McNemar p is 1.0 (Holm p 1.0 over the
  one pair). The A/B cannot say the new rule matches more.
- **Best percent per pick (new minus old session).** Up on 12 picks, down on 4, the same on 4; mean
  +1.75 points, median +0.67; an exact sign test on 12 against 4 gives p = 0.077 (descriptive, not a
  decision rule). The largest rise was ufo2p 0x0004A1E0, 56.70 to 77.43 (its status.csv best stays
  98.62 from earlier sessions). Five new-rule sessions ran out the 15-check budget, so the budget,
  not the shape count, now ends some sessions at this size.
- **Cost.** The new rule spent 1.83 times the input tokens for 2.7 times the checks.
- **Reading.** The rule now lets a 256 B session work, and it moves the best percent up more often
  than down, but neither run matched a function, so the comparison says nothing yet about
  matches. The check-curve confound stays: these are rows earlier sessions failed, picked by bytes
  left. Files: `build/gate/20261119-3s/` (compare.txt, compare.json, stats-old.txt,
  stats-new.txt, paired.txt).

## Quota nights of 2026-11-19/20

The owner asked to spend what was left of the week on Codex, agy's "Claude and GPT" group and the
Claude plan. Sessions and matches below are from `reverseapoc stats --run` (T); bar readings are the
owner's (S).

| Run | Arms (lane) | Sessions | Matched | Recorded cost (T) | How it ended |
|---|---|---|---|---|---|
| 20261119-claude | Opus 5.5 (near-miss), Sonnet 5.5 (tier), 10 workers each | 35 + 27 | 0 | $34.55 ($53.56 at list price) | owner-approved Ctrl-C at 17:25 for the A/B |
| 20261119-fable | Fable 5.1 (near-miss), 10 workers | 31 | 0 | $118.06 ($141.85 at list price) | owner-approved Ctrl-C near the 50% target |
| 20261119-quota to -quota5 | Terra, Luna (tier); Sol, Astra (near-miss); gpt-oss (tier); Opus 4.6 via agy (near-miss, one run) | Terra 43, Luna 8, Sol 12, Astra 14, gpt-oss 10, Opus 4.6 1 | Sol 1 (tacp func_00097370), Astra 1 (ufo2p func_00046840) | Codex and agy plans: $0 paid | see below |

- **Claude bar (S).** 34% before the Claude run, 37% after it, 45% partway through the Fable run. The
  Fable run moved the bar about 2.3 times what the cost meter estimates (todo quota-calibration-1119).
- **Throughput.** With 20 Claude sessions in flight, the drive log timed sessions at 1,400-3,000 s from launch to end (the records' own session time is shorter: Opus median 7.6 min, Sonnet 20 min, 8 of 62 at the 30-minute limit), and 62 sessions finished in 2.0 h, so the
  machine, not the plan, capped the spend (todo drive-worker-throughput).
- **Codex windows.** The 5-hour window ran out four times (17:35, 22:52, 03:53 and 08:57 resets); at
  256 B and up a window held about 40 minutes of sessions. The weekly limit was not reached before
  the owner stopped the drive on 2026-11-20.
- **Stops.** Each fail-closed stop ended a run and was fixed or ruled before the next:
  - gpt-oss called agy's `manage_task` with `{Action: "list"}`: now known in exact shape (32384029);
  - gpt-oss's write to a misspelled path was denied, which stopped that arm only, by design;
  - agy-opus-4-6 sent `cd <dir> && <wrapper>`, which agy 1.5.13 reported DONE in 0.045 s with no
    output (todo agy-done-without-output; Opus 4.6 stays off nights until that is settled);
  - gpt-oss ran `search_web` in a real session (detect-only per the owner's ruling), after which agy
    arms were kept out of the Codex drive.
- **Matches.** Both landed rows were picks of the three-shapes A/B (99.96% and 99.85% best before), on
  their first unheld session after it.

## Held context ablations on held-v1c (2026-11-25, Haiku 5.5)

These are the pre-registered comparisons of
[docs/benchmarks/held-v1b-ablations.md](benchmarks/held-v1b-ablations.md), run as amended before
any comparison was read: k = 1 (owner ruling), held-v1c (55 picks), one session per pick
(`--attempts 1 --max-sessions 55`), and `claude-haiku-5-5` on 8 workers, `--hold`, 1.1%week each.

| Run | Condition | Head | Environment digest | Sessions | Exact | Parked | Over the cap | Wall |
|---|---|---|---|---|---|---|---|---|
| `20261125b-abl-base-r1` | base (full pack, CLI default effort) | 159f305f | ab07cc642888 | 54 | 0 | 9 | 1 | 5,591 s |
| `20261125b-abl-lookalike-off-r1b` | `no-lookalikes` | 5701f210 | 7f6808c49f1e | 54 | 0 | 13 | 1 | 5,601 s |
| `20261125b-abl-carry-off-r1b` | `no-carry` | 3c0a8acb | cbdd4c076b73 | 54 | 0 | 5 | 1 | 6,487 s |
| `20261125b-abl-effort-on-r1c` | `effort-high` | 294992e1 | 69e3672fc08d | 54 | 0 | 16 | 1 | 6,666 s |

The controls were the same for all four: gold 0, null 1, reloc 1 (null 0.0%; ufo2p
func_000A3980). The heads differ only by tooling fixes that came between the runs and touch no
pack content: ff3471cc made the variants reach the pack, and 294992e1 changed the stop
classifier. These runs don't count: `20261125-abl-base-r1` (4 sessions, stopped: 3 attempts a
pick broke the pairing), the three `-r1` variant runs (0 sessions, the world-pack TypeError), and
`20261125b-abl-effort-on-r1b` (1 session, a D-08 STOP on a recovered `unknown` retry).

**Look-alikes.** `stats --compare 20261125b-abl-base-r1 20261125b-abl-lookalike-off-r1b`: 54
paired picks; both exact 0, base only 0, lookalike-off only 0, neither 54. 0 of 54 exact each
(Wilson 95% [0.0%, 6.6%]). Exact McNemar: 0 discordant pairs, p = 1.0000. **Decision: no
difference shown.** The look-alike section stays, "not shown to help at this power".

**Carry.** Against `20261125b-abl-carry-off-r1b`: 54 paired; 0 and 0 exact, 0 discordant, p =
1.0000. **Decision: no difference shown.** The earlier best C, give-ups and notes stay in the
pack.

**Effort.** Against `20261125b-abl-effort-on-r1c`: 54 paired; 0 and 0 exact, 0 discordant, p =
1.0000. **Decision: no difference shown.** Nights keep the CLI's default effort.

Holm over the three factors leaves every p at 1.0000. The pre-registration's power note said this
outcome was likely: a factor needs at least 6 discordant picks to reach p < 0.05, and these picks
had resisted earlier sessions.

Description only (these decide nothing; script output in `build/gate/20261125-abl/describe.txt`):

| Condition | Picks with a best % | Mean best % | Median | Higher / lower / same vs base | Mean change | Cost | Tokens in (incl. cache) / out |
|---|---|---|---|---|---|---|---|
| base | 51 | 64.48 | 66.39 | | | $5.30 | 112.1 M / 1.94 M |
| no-lookalikes | 50 | 63.56 | 62.29 | 17 / 19 / 13 (49 picks) | -0.86 | $5.33 | 115.1 M / 1.92 M |
| no-carry | 54 | 64.20 | 64.71 | 20 / 21 / 10 (51) | -0.18 | $5.98 | 129.9 M / 2.40 M |
| effort-high | 51 | 64.44 | 63.12 | 19 / 20 / 11 (50) | +0.63 | $10.36 | 147.6 M / 2.93 M |

High effort cost about twice the base's recorded dollars for the same best percent. Meter (owner,
S): the Claude weekly bar read 73% at 08:08 on 2026-11-25, before the four counted runs. It was not
read after them, so no bar figure is derived for these runs.

## Fable 5.1 and Opus 5.5 on the near-miss lane, spending out the week (2026-12-04)

Run `20261204-fable-opus`: the owner asked to spend the rest of the Claude week (70% used at
11:50, reset 16:00). One drive, two `--near-miss-arm` lanes sharing the near-miss queue at 60%
and up (464 rows, by bytes left, each row once): `claude-fable-5-1=10` and `claude-opus-5-5=10`,
`--attempts-1k 1`, budgets 24%week and 6%week, `--max-sessions 320`. Launched 12:36, sessions
from 12:50, stopped by the owner with a console Ctrl-C at 17:15 (`STOPPED interrupted`, 4 h 28 min
wall). It was planned as Fable on 256 B and up beside Opus on the lane; that was refused (76 of
the 78 fresh rows of 256 B and up had packs over the 24,576-byte cap, and the driver refuses a
near-miss lane beside `--picks`), so both arms shared the lane on the owner's go.

| Arm | Sessions (T) | Matched | Partial | Gave up | Sweep hits | Cost (T) | Per session | Median session |
|---|---|---|---|---|---|---|---|---|
| Fable 5.1 | 68 | 2 | 56 | 10 | 21 | $248.47 | $3.65 | 1,570 s |
| Opus 5.5 | 72 | 0 | 57 | 15 | 29 | $63.46 | $0.88 | 1,229 s |
| Both | 140 (85 functions) | 2 | 113 | 25 | 50 | $311.93 | $2.23 | - |

- **Matches:** ufo2p `func_00076370` (112 B, best 99.59 before, attempt 2, 4d2634ea) and tacp
  `func_0001E660` (336 B, best 94.95 before, attempt 2, 8fd0a652), both Fable. The second is the
  project's second exact match at 256 B and up (the first, Terra's tacp `func_00023AA0`, 272 B,
  came after 278 Terra sessions at that size). After the run `ninja verify` and `gate --all`
  read UFO2P 175 and TACP 178 landed, SHA-1s unchanged.
- **Rate:** Fable 2 of 68 (2.9%) against Opus 0 of 72 on the same queue, rows interleaved by
  bytes left; not a held pair, so no test is run on it. The 50 sweep hits (C exact under other
  flags) went to `flags propose`: 8 new proposals (F-0132 to F-0139), the rest merged into open
  ones.
- **Throughput:** 140 sessions in about 4.4 h of sessions at 20 workers, about 32 an hour,
  where 20 busy workers at these session lengths would finish about 50 (derived); why the rest
  waited is not yet told apart (todo drive-worker-throughput).
- **Meters (S, owner pastes; T, records split at the reset by session end time):**

| Time | Weekly bar | Weekly Fable bar |
|---|---|---|
| 11:50 | 70% | 0% |
| 12:40 (launch 12:36) | 71% | 0% |
| 13:17 | 75% | 8% |
| 14:03 | 80% | 16% |
| 15:01 | 86% | 26% |
| 15:27 | 90% | 33% |
| about 15:45 | 91% | 35% |
| 17:15 (new week from 16:00) | 8% | 13% |

  Before the reset, sessions that ended cost $210.58 (Fable $164.72 over 48, Opus $45.86 over
  52); after it $101.35 (Fable $83.75 over 20, Opus $17.60 over 20). The weekly bar moved 20 + 8 =
  28 points for $311.93, about **$11.1 a point** with the orchestrator's own use inside (derived);
  the driver's meter uses $9.6. Fable sessions move both bars: the Fable bar moved 35 + 13 = 48
  points for $248.47, about **$5.2 a point**. So a Fable session takes about 0.33% of the week
  and 0.7% of the Fable week, an Opus session about 0.08% of the week (quota.toml, 2026-12-04;
  the earlier 0.18 and 0.04 under-counted both arms).

## Terra spends out the Codex week on the near-miss lane (2026-12-08)

The owner asked to spend the rest of the Codex week (78% used at 16:41, reset about 1 d 11 h
away). Three drives in the checkout, all GPT-6.1 Terra (Codex CLI 0.167.0, canary PASS), 5
workers on the near-miss lane at 60% and up (430 rows, held-v2's reserved rows left out),
`--max-sessions 120`, no `--arm-budget` (quota.toml's 0.5% is for 256 B and up; the usage pause
held it instead).

| Run | Sessions (T) | Exact | Partial | Gave up | Sweep hits | End |
|---|---|---|---|---|---|---|
| `20261208-terra-nm` | 38 (19 functions) | 0 | 32 | 6 | 7 | STOPPED guardrail, 18:43 |
| `20261208-terra-nm2` | 0 | 0 | 0 | 0 | 0 | stopped by the owner in preflight (window full) |
| `20261208-terra-nm3` | 12 (5 functions) | 0 | 12 | 0 | 0 | STOPPED quota-exhausted, 00:06 |

- **The guardrail stop.** At 18:39 a Terra session hit the ChatGPT usage limit while its wrapper
  was storing the context cache; the broker killed the wrapper and left a 0-byte
  `attempt-cache/.context.json.<hex>.tmp`, which the 2026-11-24 ruling treated as a stray. Owner
  ruling 2026-12-08: the wrapper ledgers an intent line before such writes and the broker
  records each wrapper it kills; the audit quarantines such a file only when both hold (c35832df).
  Run 3 ran with it.
- **The end.** Run 3 stopped itself: "arm gpt-6.1-terra is out of quota until Dec 10th, 2026
  4:38 AM (past its 5-hour window)".
- **Sweep hits.** Seven, all in run 1: three for functions matched the same evening by flags
  landings (F-0013, F-0085), four merged into proposals blocked for known reasons (F-0026,
  F-0121, F-0124, F-0127; spike 014). No new proposal, no exact session.
- **Meters (S, owner pastes).**

| Time | Codex week | 5-hour window |
|---|---|---|
| 16:41 | 78% | 0% |
| 17:20 | 79% | 7% |
| 17:55 | 85% | 43% |
| 18:12 | 88% | 64% |
| 18:28 | 91% | 83% |
| 18:51 | 94% | 100% |
| 22:13 | 94% | 0% (new window) |
| 23:53 | 100% | 36% |

  Run 1: the week moved 16 points (78% to 94%) over its 38 sessions, about 0.42% a session, and
  the window filled at about 40 sessions, about 2.5% a session (derived; in-flight sessions at
  the readings blur both). Run 3: 6 points over 12 sessions, about 0.5%. In all, 22 points over
  50 sessions, about 0.44% of the week a session on this lane, near the 2026-12-03 near-miss
  readings (0.33 to 0.42%).

## Look-alikes on held-v2b (2026-12-09/10, Haiku 5.5)

These are the pre-registered runs of
[docs/benchmarks/held-v2-lookalikes.md](benchmarks/held-v2-lookalikes.md), under its 2026-12-08
amendment: held-v2b (271 fresh picks under 256 B), `claude-haiku-5-5` on 8 workers, `--hold`,
`--attempts 1 --max-sessions 274`, 2.8%week each, base first and lookalike-off right after.

| Run | Condition | Head | Environment digest | Sessions | Exact | Parked | Over the cap | Wall |
|---|---|---|---|---|---|---|---|---|
| `20261127-v2-base` | base (look-alikes on) | 450db094 | 9e7aedd84ceb | 271 | 52 | 16 | 0 | 31,791 s |
| `20261127-v2-lookalike-off` | `no-lookalikes` | 7d046019 | 8cbc0b30f30d | 271 | 53 | 12 | 0 | 34,026 s |

Both runs ended `queue exhausted` with no stop, with the same image (9cc802d7) and the same
controls: gold 0, null 1, reloc 1 (null 0.0%; ufo2p func_000A3980). The heads differ only by
7d046019, the base run's own attempt-log commit (`progress/attempts.jsonl`); nothing touched
src/ or a status.csv between the runs, and a hold record finishes no pass (D-17). No run was
stopped or re-run. `ninja verify` and `gate --all` after each run read UFO2P 189 and TACP 205
landed, SHA-1s unchanged.

**Primary test (154 analysed picks).** `stats --compare 20261127-v2-base
20261127-v2-lookalike-off --json`, restricted to `build/gate/20261127-v2/with-lookalike.txt`
(154 of 271, written before the base run): 154 paired, none left out; both exact 38, base only 3,
lookalike-off only 6, neither 107. Base 41 of 154 (26.6%, Wilson 95% [20.3%, 34.1%]),
lookalike-off 44 of 154 (28.6%, [22.0%, 36.2%]). Exact McNemar on 9 discordant picks: p = 0.5078.
**Decision: no difference shown.** The look-alike section stays, "not shown to help at this
power" (`build/gate/20261127-v2/compare-analysed.json`).

**All 271 (description).** Base 52 (19.2%, [14.9%, 24.3%]), lookalike-off 53 (19.6%, [15.3%,
24.7%]); both 45, base only 7, lookalike-off only 8, neither 211; McNemar p = 1.0000
(`compare-all.json`). The 117 picks with no look-alike build the same pack in both runs, so
their 6 discordant picks (base only 4, lookalike-off only 2) are the session-to-session noise
of one Haiku session on a row.

**Similarity-order replication** ([held-v2-order-replication.md](benchmarks/held-v2-order-replication.md),
committed before any per-pick outcome was read, run once with `reverseapoc.orderperm` at
4c31cbdd). Order captures taken between the runs at 7d046019 (`order-score.json`,
`order-similarity.json`: 271 picks each, 4 (pass, tier) groups, none over the cap). On the base
run's 271 finished picks and 52 exact ones: T = +3.50, p = 0.0384 (100,000 draws, seed 20261209).
**Decision: support for similarity order**, which by the rule is not by itself a proposal to
change the default; held-v3's own test, or the owner with both results, decides that. Description:
the exact picks fall in the first half of their group 37 times under similarity and 32 under
score; Mann-Whitney U = 7,817.5 of 52 x 219 pairs (an exact pick has the higher best look-alike
ratio in about 69% of pairs).

Read together, a high look-alike ratio marks a row that one Haiku session tends to finish,
while showing the look-alike in the pack did not change the outcome measurably. That is an
interpretation, not a tested claim: the primary test had 9 discordant picks.

Description only (these decide nothing):

| Condition | Mean best % (271) | Median session | Cost (T) | Tokens in (incl. cache) / out |
|---|---|---|---|---|
| base | 78.07 | 878 s | $18.13 | 509.3 M / 8.99 M |
| no-lookalikes | 78.32 | 905 s | $18.31 | 512.4 M / 9.18 M |

Meter (owner, S): the Claude weekly bar read 45% before the base run and 48% before
lookalike-off (Fable 14% both times). The 3 points cover $18.13 of the records' cost_usd and
this session's own orchestrator use, so they give no clean figure per session (at $9.6 a point
the records alone are 1.9 points). The bar was not read right after lookalike-off ($18.31 of
cost_usd, 1.9 points at $9.6), so no figure is derived for that run.

After the runs: `drive --land-held '20261127-v2-*'` (2026-12-10) landed 47 of the 60 functions
exact in either run, each once from its cheapest attempt; `ninja verify` and `gate --all` after
it read UFO2P 215 and TACP 226 landed (from 189 and 205), SHA-1s unchanged. It refused 13 whose C declares a symbol differently from the
committed unit (eight of them tacp `u_000a6100`'s `D_000E4D6E`); they wait in todo
held-v2-hand-landings. held-v2.txt and held-v2b.txt then left reserved.txt in one commit
(3137e886).

## Fable 5.1 and Opus 5.5 near-miss, Haiku 5.5 tier queue, spending out the week (2026-12-18)

Run `20261218-claude-spend`. The owner asked to spend the rest of the Claude week (meters at
12:05: weekly 50%, Fable 0%; reset 16:00). One drive ran three lanes:
- the near-miss lane at 60% and up (419 rows), with `claude-fable-5-1=10` and `claude-opus-5-5=5`;
- the tier queue, with `claude-haiku-5-5=10`.

Settings: `--attempts-1k 1`, `--max-sessions 400`. Budgets: Fable 33%week and 95%fableweek, Opus
6%week, Haiku 2%week. The run was launched at 12:05 and its sessions started at 12:26. Near 16:00
the owner chose to let it run on past the reset. It ENDED at 01:21 on 2026-12-19, `queue
exhausted`. The Fable and Opus arms stopped on their %week budgets, read by the cost meter, which
counts across the reset. Spike 016 ran beside it in scratchpad clones (orchestrator and up to 4
agents), so the meter readings below include that work.

| Arm | Sessions (T) | Matched | Partial | Gave up | Cost (T) | Per session |
|---|---|---|---|---|---|---|
| Fable 5.1 (near-miss) | 92 | 4 | 63 | 25 | $362.18 | $3.94 |
| Opus 5.5 (near-miss) | 66 | 1 | 47 | 18 | $61.69 | $0.93 |
| Haiku 5.5 (tier queue) | 200 | 0 | 178 | 22 | $17.08 | $0.09 |
| All | 358 | 5 | 288 | 65 | $440.94 | $1.23 |

- **Matches**, all between 64 and 255 B: tacp `func_000416C0` (96 B), `func_0007A0E0` (96 B) and
  `func_00058A50` (224 B), and ufo2p `func_00038490` (128 B), all four by Fable; and tacp
  `func_000613D0` (235 B), by Opus on its third attempt. `ninja verify` at the end of the run read
  UFO2P 221 and TACP 246 landed, SHA-1s unchanged.
- **By size** (`stats --run`): 5 of 151 sessions exact at 64-255 B; none of 38 under 64 B, 116 at
  256-1023 B or 53 at 1 KB and up. The fresh tier rows Haiku drew were mostly large, and its
  sessions ran up to 60 minutes. Across all arms, 93 sessions ended on the wall-clock timeout. The run left 54 rows
  out because their packs were over the cap.
- **Rate:** Fable 4 of 92 (4.3%) and Opus 1 of 66 on the same lane. On 2026-12-04 it was 2 of 68
  and 0 of 72. Neither night is a held pair.
- **Lint aborts:** 5 sessions ended with abort_reason `lint`. Spike 016 found one such session
  (ufo2p `func_00047D70`, 2026-12-02) that had an exact check and was landed by hand on
  2026-12-18, so these 5 should be checked the same way (`unlanded.py`).
- **Throughput:** sessions start in waves (todo drive-worker-throughput). Between 12:58 and 13:29
  nothing launched, although sessions had finished.
- **Meters (owner, S):**

| Time | Weekly bar | Weekly Fable bar |
|---|---|---|
| 12:05 (`meters`) | 50% | 0% |
| 14:54 | 60% | 17% |
| 15:22 | 62% | 21% |
| 15:45 | 65% | 27% |
| about 15:55 | 66% | 27% |

  Before the reset, the weekly bar moved 16 points and the Fable bar 27, orchestrator and spike
  agents included. The records split by session end time, from launch to 16:00, are not
  separated here. Rough cross-check: about 33 Fable sessions had finished by 16:00. At 0.7%
  each that is about 23 Fable points, near the 27 read.

## Fable 5.2, Opus 5.6 and Sonnet 5.6, held, beside Terra and Copilot Haiku (2026-12-25)

The owner asked to spend out the Claude week (meters at 13:18: weekly 34%, Fable 46%; reset 16:00),
the Copilot month and a Codex window, on the new arms. Every arm worked the same frozen list, the
501 partial rows at 50% and up by bytes left (`--near-miss 50 --write-picks`), under `--hold` with
`--session-minutes 45`. Most of the Claude use fell in the new week, because the first two launches
failed.

| Launch | Workers | Sessions | Result |
|---|---|---|---|
| `20261225-spend`, 13:18 | 60 | 0 finished | free memory under 1.5 GB for about 10 minutes; stopped |
| `20261225-spend`, 13:55 | 40 | 37 | all gave up with no usable check ($47.38); stopped |
| `20261225-spend2`, 15:40 | 30 | 303 | 5 functions held exact; stopped by the owner at 20:15, 4.5 h wall |

The cause of the 40-worker failure and its fix (a63da886) are in [learnings.md](learnings.md).
Figures below are `20261225-spend2` only (T).

| Arm | Sessions | Held exact | Partial | Gave up | Flag hits | API-equivalent | Per session | Median session |
|---|---|---|---|---|---|---|---|---|
| Opus 5.6 | 104 | 5 | 77 | 22 | 43 | $74.50 | $0.72 | 24.4 min |
| Fable 5.2 | 96 | 4 | 76 | 16 | 30 | $142.23 | $1.48 | 33.7 min |
| Sonnet 5.6 | 36 | 0 | 26 | 10 | 20 | $9.53 | $0.26 | 19.7 min |
| GPT-6.1 Terra | 22 | 0 | 13 | 9 | 9 | (Plus) | - | 15.4 min |
| Haiku 5.5 (Copilot) | 45 | 0 | 37 | 8 | 3 | 119.2 credits | 2.6 credits | 18.0 min |

- **Landed** (`--land-held`, all from Opus as the cheapest exact attempt): tacp `func_00049A10` and
  `func_00066C40`; ufo2p `func_00027AA0`, `func_0005E970` and `func_00076240`. A clean `ninja verify`
  reads UFO2P 226 and TACP 248 landed, SHA-1s unchanged, and `gate --all` passes.
- **Opus 5.6 against Fable 5.2, paired.** On the 94 rows both finished, Opus held 5 and Fable 4, the
  same four plus `func_0005E970`. On the 65 rows where both have a percent, Fable's best is higher on
  29, Opus's on 13, equal on 23 (mean 1.8 points in Fable's favour). So Fable got closer more often,
  Opus finished as many for half the dollars. One discordant match ranks nothing.
- **Not a 5.5 against 5.6 result.** The session length, the check speed and the rows all differ from
  the 2026-12-18 run. [held-v4](benchmarks/held-v4-models-55-vs-56.md) is the draft of that comparison.
- **Flag hits:** a sweep reached 100% under another rule on 46 distinct functions of the 106 tried. The
  list starts with the rows of fewest bytes left, and many of those wait on a flag rule, not on C.
- **The flag hits were the larger yield.** `flags propose` over the run left 39 open proposals; 30
  passed `flags regate` and 9 failed (6 break a matched function of the same unit). The owner approved
  the 30, which landed 30 functions and 5,434 bytes the same evening, four of them 256 B and up. Their
  commits credit Fable 5.2 on 18, Opus 5.6 on 17, Sonnet 5.6 on 5 and Terra on 1. 27 take
  `-4r -oneatx -s -fpi`; F-0157 (tacp `func_000A0F50`) needs Watcom 10.5. After them UFO2P stands at
  241 and TACP at 263 landed. So the match column above understates a run that ends in sweeps.
- **Diminishing returns:** the five functions were all first held between 16:29 and 18:11. The last two
  hours, 122 sessions, held nothing new.
- **45 minutes:** 27 of Fable's 96 sessions still hit the wall clock. Its match of `func_00076240` took
  35.5 minutes, past the usual 30.

## Copilot Haiku, then Astra and Sol, on the near-miss rows left over (2026-12-26/27)

Two runs that landed as they went, one attempt a row, on lists cut from the 501 rows of 2026-12-25.

| Run | Arm | Rows | Sessions | Matched | Flag hits | Spent |
|---|---|---|---|---|---|---|
| `20261226-copilot` | Haiku 5.5 (Copilot), 6 workers | 160 that `20261225-spend2` never reached | 100 | 2, and 1 exact that could not land | 4 | 320.3 credits |
| `20261226-codex` | GPT-6 Astra, 1 worker | 80 that neither GPT arm had tried, flag-stuck rows left out | 27 | 0 | 0 | about four 5-hour windows |
| `20261226-codex` | GPT-6.1 Sol, 1 worker | the same 80 | 27 | 0 | 0 | with Astra |

- **Landed:** ufo2p `func_000A3050` and `func_00051150`; then ufo2p `func_0002E480` under F-0178.
- **Exact but not landed:** tacp `func_00080110` (508 B). It needed `#pragma intrinsic(sqrt)`, which
  the owner allowed on 2026-12-30; it landed that day (51d82514).
- **Codex quota.** The first 5-hour window held 15 sessions of Astra and Sol together, about 6.7% a
  session, against quota.toml's 3.6%. It filled in about 25 minutes. The run then waited for the next
  window each time and never went on to paid credits. The owner stopped it after 54 sessions.
- **Copilot quota:** 3.2 credits a session. The owner's meter read 1,115.6 of 1,500 before the run.

## Opus and Sonnet 5.5 against 5.6 on fresh rows (held-v4, 2026-12-30/31)

Run `20261230-v4-models`, pre-registered in
[held-v4-models-55-vs-56.md](benchmarks/held-v4-models-55-vs-56.md) at 1a794a57: 120 never-attempted
rows of 256 to 1023 B, one 45-minute session a row and arm, effort medium, 6 workers an arm, held. All
480 sessions finished in 12.6 hours with no limit wait and no tool fault.

**Registered result** (`reverseapoc.pairedpct`, run once, unchanged): best objdiff percent, 5.6 minus 5.5.

| Pair | Rows paired | Mean | Median | 5.6 higher / 5.5 higher / equal | p | Holm p | Reads |
|---|---|---|---|---|---|---|---|
| Opus | 117 | -2.93 | -1.15 | 37 / 66 / 14 | 0.00002 | 0.00004 | **Opus 5.5 closer** |
| Sonnet | 118 | +0.12 | +0.16 | 61 / 48 / 9 | 0.36 | 0.36 | no difference shown |

Left out for want of a score: tacp 0x00013AB0, ufo2p 0x0004A690 and ufo2p 0x00014FC0 (Opus), tacp
0x00013AB0 and ufo2p 0x00014FC0 (Sonnet).

**Registered secondary measures** (they decide nothing):

| Arm | Exact | Sweep hits | Exact under the unit's or other flags | Checks | Minutes | Timed out | Recorded cost |
|---|---|---|---|---|---|---|---|
| Opus 5.5 | 6 | 17 | 23 | 7.7 | 32.1 | 30 | $1.48 |
| Opus 5.6 | 9 | 39 | 48 | 5.9 | 27.0 | 3 | $1.26 |
| Sonnet 5.5 | 3 | 4 | 7 | 7.8 | 32.4 | 15 | $0.78 |
| Sonnet 5.6 | 8 | 27 | 35 | 6.9 | 30.0 | 17 | $0.59 |

Checks, minutes and dollars are means a session; the dollars are the records' `cost_usd` (an estimate for a
timed-out session), not the list-price figure `stats` prints as API-equivalent. Exact matches, McNemar: Opus 4 only-5.6 against 1
only-5.5, p = 0.38; Sonnet 5 against 0, p = 0.06. Neither is a difference shown.

**The two measures point in opposite directions, and the design explains part of it.** The registered
score is the percent under the unit's own flags. The skill tells a session to stop once a sweep reaches
100% under other flags, so such a session ends early on a low score: Opus 5.6's 39 hit sessions ended
after 4.0 checks and 19 minutes, at 76.1% under the unit's flags. The score reads a function that is
solved but for its flag rule as a poor attempt. **Exploratory, not registered:**

- On the rows where neither model had a hit, Opus 5.5 leads (78 rows, mean -2.85, p = 0.010) and so does
  Sonnet 5.6 (92 rows, +0.95, p = 0.026; 84 rows, +0.52, p = 0.10 without the exact ones). This cut is
  selected on the outcome: it drops mostly the rows 5.6 solved. So it cannot say how much of the
  registered Opus result the stop rule explains.
- Counting a hit as 100, the Opus pair shows no difference (mean +1.6, p = 0.37) and Sonnet 5.6 leads by
  4.9 points (p < 0.001).
- Exact under any flags: Opus 5.6 48 against 23 (27 only-5.6, 2 only-5.5) and Sonnet 5.6 35 against 7 (28
  and 0), both p < 0.001.

- That count also measures how often a model sweeps, since a hit exists only where a session ran `check
  --sweep`. Sessions that swept: 93 and 103 (Opus 5.5, 5.6), 74 and 93 (Sonnet 5.5, 5.6). 43 of Sonnet 5.5's
  sessions ended neither exact nor swept, against 20 of Sonnet 5.6's.

These cuts were chosen after seeing the data and their p values are not adjusted for how many were tried. A
next comparison should register "exact under any flags" as its primary measure and sweep every session's
best C after the run, the same way for each arm.

**What this run cannot say.** Claude Code 2.1.311 predates the 5.6 models (its changelog adds them in
2.1.354) and logs them as `unrecognized_model`. It sent both Opus models the same output limit, thinking
block and settings block in one test request each; that the block held `medium` for 5.6 was not seen. Rows are
fresh and of 256 to 1023 B only, and effort was pinned to medium, which is below Sonnet 5.5's default.
Packs had callee signatures again (see learnings, 2026-12-30), so scores do not compare with earlier runs.

**What landed (2026-12-31).** The run's 26 exact sessions cover 11 functions: 8 by `--land-held`, 3 merged by
hand where two models had declared one struct differently. Its sweep hits gave 34 flag proposals; 30 passed
the re-gate, five of them after a hand merge, plus F-0213 as an owner proposal. The owner approved them:
38 functions, 16,215 bytes, one of them (F-0206, func_000A8970, 448 bytes) from an older run. So the flag hits were again the larger yield, three functions to one. F-0185 followed the same day: tacp
func_0006DFE0 (288 bytes), with the missed func_0006E250 (47 bytes) written by hand. In all, 49 of the 120
rows are matched.

## Opus 5.6 and Fable 5.2 spend out the week (2026-12-31 to 2027-01-01)

Not a comparison: nothing was registered, and most rows were chosen because earlier sessions, mostly of other
models, had come close. Read every count here as exploratory. The owner asked to spend what was left of the
Claude week (29%, Fable 17%) before the reset of 2027-01-01 16:00.

| Run | Rows | Arms and workers | Sessions | Ended |
|---|---|---|---|---|
| `20261231-spend` | 573: 152 never-tried rows of 256 to 1023 B and 421 partial rows at 50% and up, rows already solved left out; five did not fit the pack cap | Opus 5.6 and Fable 5.2 over the same list, held, 45 minutes, effort medium; 45 workers, then 36 | 837 | Opus finished the list; Fable reached its weekly limit after 269 sessions |
| `20270101-spend2` | the 50 smallest never-tried rows of 1 KB and up | Opus 5.6, 30 workers | 25 | 25 more rows were over the pack cap |

The first run was cut twice before it settled: a guardrail stop 14 minutes in
([learnings.md](learnings.md), 2026-12-31) and a power cut at about 22:00 with 36 sessions in flight. A
second power cut fell in the preflight. Each time it resumed under the same run id.

Figures of `20261231-spend` (T). "Hit only" is 100% under a rule other than the unit's, and not exact.

| Arm | Size | Sessions | Exact | Hit only |
|---|---|---|---|---|
| Opus 5.6 | under 256 B | 104 | 13 | 36 |
| | 256 to 511 B | 189 | 26 | 54 |
| | 512 to 1023 B | 206 | 21 | 21 |
| | 1 KB and up | 69 | 5 | 6 |
| | all | 568 | 65 | 117 |
| Fable 5.2 | under 256 B | 79 | 6 | 22 |
| | 256 to 511 B | 99 | 10 | 16 |
| | 512 to 1023 B | 71 | 4 | 4 |
| | 1 KB and up | 20 | 0 | 2 |
| | all | 269 | 20 | 44 |

- **First matches at 1 KB and up.** No function of that size had been exact under its unit's rule, or had
  landed, before; one had been solved under other flags (ufo2p `func_000738F0`, 2026-11-01). Opus held 5 exact
  there in the first run and 2 of 25 in the second.
- **The two arms do not compare as totals.** Fable got only the front of the list, all near-miss rows; Opus
  also had the 152 never-tried rows, where it held 29 exact and 30 hits.
- **On the 269 rows both tried** each arm solved (exact or hit) 50 in common, Opus 28 alone and Fable 14
  alone (exact McNemar p = 0.04, not registered, not adjusted). That is not robust: Opus 5.6 or Fable 5.2 had
  already tried 53 of the rows and failed them, and without those the counts are 20 and 12 (p = 0.22).
  Counting exact results only, Fable had 8 to itself and Opus 5, with 12 in common (p = 0.58). As before, a hit exists only
  where a session swept.
- **Cost:** Opus $1.40 and 26.4 minutes a session, $4.38 a solved row; Fable $2.83 and 32.8 minutes, $11.91.
  91 of Fable's sessions ran into the 45 minutes, against 12 of Opus's (4 on the shared rows).

**What landed.** The two runs hold 75 distinct exact functions. 52 landed by `--land-held` and 21 by hand
(20 where the file and the attempt declared one name differently, one that had to follow its neighbour).
Two are open: tacp `func_0004D160` and `func_000A1150`, exact alone but not beside a function with the same
tail. The owner approved 81 flag proposals over the runs' sweep hits and older ones in the same units, 14 of
them repaired by hand first: 103 functions, 41,183 bytes. Afterwards UFO2P stood at 373 and TACP at 371
landed functions and the combined strict figure at 10.780% (5.128% on 2026-12-31). Fourteen matched functions
are 1 KB or larger, seven from exact checks and seven through flag rules, the largest ufo2p `func_0009B840` at
1,949 bytes. What stays blocked, and why, is in todo
`flags-blocked-proposals-1203`.

## Adding the next comparison

1. Freeze a pick list once (`reverseapoc drive --dry-run --stratify A,B,C --write-picks
   build/driver/<id>-picks.txt`), or reuse `build/driver/spike012-picks.txt` to compare with
   spike 012 directly.
2. Run each arm's canary on the installed CLI, then one `--hold --run <id>` drive with an
   `--arm` per arm (see [model-routing.md](model-routing.md#several-arms-in-one-drive)).
3. Before landing, save `reverseapoc stats --run '<id>-*'` as text and with `--json` under
   `build/gate/<id>/`; after `drive --land-held '<id>-*'`, run it again for the matched credit.
4. For the paired test, run `reverseapoc stats --compare <id>-<arm1> <id>-<arm2> [...]` (two or
   more arm runs), as text and with `--json`, beside the stats files. It compares every pair of
   runs with the exact McNemar test and reports each pair's raw p and its Holm-Bonferroni p over
   all the pairs (owner ruling 2026-11-19). With two runs the Holm p equals the raw p. Read the
   Holm p when you rank more than two arms.
   A pair counts only the picks both runs finished. A pick is finished in a run when the run has
   an attempt record of it that a stop did not cut short (`driver._cut_short`, the rule a held
   run uses to try a function again). MATCHED, HOLD_EXACT, PARTIAL and GAVE_UP count when the
   abort reason is none, timeout or lint, and so does a Copilot GAVE_UP guardrail record with a
   refused call (the session ended on a denied write). A record with abort reason guardrail or
   tool does not count. A session that a usage limit, a stop or an interrupt killed leaves no attempt
   record. So an arm that was dropped or ran out of quota enters a pair only on the picks it
   finished. Each pair names how many picks it left out, per run, as cut short or no record.
5. Read the quota meters before and after (the Claude weekly bar, Codex's two windows, agy's
   `/usage` groups, OpenRouter's credits) and write them down with the time.
6. Add a new dated section above "Adding the next comparison" with the same tables, mark every
   list-price, screenshot, recomputed and derived figure, and keep the older sections as they
   are. If a measurement fault is fixed in between (such as the Codex double count), say which
   figures it changes.
