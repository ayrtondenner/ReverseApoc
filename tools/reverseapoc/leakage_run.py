# SPDX-License-Identifier: GPL-3.0-or-later
"""`reverseapoc leakage run`: the recall probe's runner (docs/research/leakage-controls.md 2.4,
2.7; pre-registered in docs/benchmarks/leakage-probe.md).

Each prompt file `leakage sample` wrote is sent once per arm, as one `claude -p` turn through the
driver's session runner (session.run_session, with backends.session_env's environment) and
parsed with streamjson. The session has no tools, no CLAUDE.md, skills, plugins, hooks or MCP
(`--safe-mode`, `--strict-mcp-config`), a fixed short system prompt in place of Claude Code's,
no saved session, and an empty working directory outside the checkout, so nothing of the repo
reaches it. Output is capped at MAX_OUTPUT_TOKENS (2.4); temperature is the harness default.

Only Claude-login arms run here: the owner's ruling of 2026-12-11 gives the probe a share of the
Claude weekly bar, and Codex, agy and Copilot may run only `reverseapoc drive` sessions
(CLAUDE.md), which would need a drive session kind this module does not build.

Records: answers/<arm>/<prompt stem>.json per answered prompt (a rerun skips it, so each prompt
is sent once), and failures.jsonl for a session that gave no answer (a rerun sends it again).
The run stops before a call once the cost of every record so far reaches `max_usd`, at an init
problem (fail closed), and at a LIMIT or STOP disposition. Nothing is written under progress/,
so no answer reaches a later session's earlier notes (2.7's hold-run rule).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from . import backends, session, streamjson
from .fileio import write_atomic

SYSTEM_PROMPT = "Answer the user's question from memory. You have no tools, files or network."
MAX_OUTPUT_TOKENS = 4000  # 2.4's output cap, through CLAUDE_CODE_MAX_OUTPUT_TOKENS
PER_CALL_USD = 1.0  # claude's --max-budget-usd per call: a runaway guard, far above one turn
TIMEOUT_S = 5 * 60  # one turn of at most MAX_OUTPUT_TOKENS
ANSWERS = "answers"
FAILURES = "failures.jsonl"
MARKER = "marker.json"
PROMPTS = "prompts"
TEMPERATURE = "harness default"  # 2.4: recorded, never set
POSITIVE_SET = "positive"
_PROMPT = re.compile(
    r"(?P<template>[WSN])-(?P<set>[a-z]+)-(?P<exe>[a-z0-9]+)-(?P<start>0x[0-9A-F]{8})")
_POSITIVE = re.compile(r"P-(?P<n>[1-9][0-9]*)")


class RunError(ValueError):
    """The probe directory or an arm cannot be run."""


@dataclass(frozen=True)
class RunResult:
    sent: int
    skipped: int
    stopped: str | None  # None: every prompt of every arm has an answer or a transient failure


# 2026-12-11, the first Haiku call: --safe-mode alone still loaded the user's plugins and three
# built-in ones, which init_problems refuses. No user settings (--setting-sources project, the
# temp cwd has none) and the built-ins off, as config/driver/claude-settings.json does.
# CLI 2.1.358 added the last four; their keys keep the cc-plugin- prefix.
SETTINGS = json.dumps({"enabledPlugins": {"agents-md@builtin": False, "telemetry@builtin": False,
                                          "plugin-authoring@builtin": False,
                                          "cc-plugin-privacy@builtin": False,
                                          "cc-plugin-flag-gate@builtin": False,
                                          "cc-plugin-flag@builtin": False,
                                          "cc-plugin-verbs@builtin": False},
                       "autoMemoryEnabled": False, "disableClaudeAiConnectors": True})  # fmt: skip


def build_argv(prompt: str, *, claude: str, model: str) -> list[str]:
    """One turn of `model` with no tools and no customizations; the prompt follows -p."""
    return [
        claude, "-p", prompt,
        "--output-format", "stream-json", "--verbose",
        "--max-turns", "1",
        "--model", model,
        "--tools", "",
        "--safe-mode",
        "--setting-sources", "project",
        "--settings", SETTINGS,
        "--strict-mcp-config",
        "--no-session-persistence",
        "--system-prompt", SYSTEM_PROMPT,
        "--max-budget-usd", str(PER_CALL_USD),
    ]  # fmt: skip


def prompt_meta(name: str) -> dict:
    """The template, set, EXE and start a prompt file's name carries (leakage._file, P-<n>)."""
    stem = name.removesuffix(".txt")
    found = _PROMPT.fullmatch(stem)
    if found is not None:
        return found.groupdict()
    positive = _POSITIVE.fullmatch(stem)
    if positive is None:
        raise RunError(f"{name} is not a probe prompt file")
    return {"template": "P", "set": POSITIVE_SET, "exe": "", "start": "",
            "positive": int(positive["n"])}  # fmt: skip


def init_problems(init: Mapping | None, model: str) -> list[str]:
    """Every way the session's init event differs from the probe's: a model not accepted for
    `model`, any tool, MCP server or plugin."""
    if init is None:
        return ["no system/init event"]
    problems = []
    if init.get("model") not in streamjson.ACCEPTED_INIT_MODELS.get(model, (model,)):
        problems.append(f"model {init.get('model')!r} is not {model}")
    for key in ("tools", "mcp_servers", "plugins"):
        if init.get(key) != []:
            problems.append(f"{key} not empty: {init.get(key)!r}")
    return problems


def _records(probe: Path) -> list[dict]:
    answers = [json.loads(p.read_text(encoding="utf-8"))
               for p in sorted((probe / ANSWERS).glob("*/*.json"))]  # fmt: skip
    failures = probe / FAILURES
    lines = failures.read_text(encoding="utf-8").splitlines() if failures.is_file() else []
    return answers + [json.loads(line) for line in lines if line.strip()]


def spent(probe: Path) -> float:
    """The cost_usd of every record under `probe`, answers and failures."""
    return sum(record.get("cost_usd", 0.0) for record in _records(probe))


def _result_text(events: Sequence[dict]) -> str | None:
    results = [e for e in events if e.get("type") == "result"]
    return results[-1].get("result") if results else None


def _usage(events: Sequence[dict], model: str) -> streamjson.Usage:
    results = [e for e in events if e.get("type") == "result"]
    return streamjson.usage(results[-1]) if results else streamjson.stream_usage(events, model)


def _record(arm: backends.Arm, name: str, commit: str, done: session.SessionResult,
            disposition: str, problems: Sequence[str]) -> dict:  # fmt: skip
    init = streamjson.init_event(done.events) or {}
    use = _usage(done.events, arm.model)
    return {
        "arm": arm.name, "model": arm.model, "prompt": name, **prompt_meta(name),
        "commit": commit, "answer": _result_text(done.events), "disposition": disposition,
        "problems": list(problems), "exit_code": done.exit_code, "timed_out": done.timed_out,
        "cost_usd": use.cost_usd, "input_tokens": use.input_tokens,
        "output_tokens": use.output_tokens, "cache_read_tokens": use.cache_read_tokens,
        "cache_creation_tokens": use.cache_creation_tokens, "duration_ms": use.duration_ms,
        "cli_version": init.get("claude_code_version"), "init_model": init.get("model"),
        "temperature": TEMPERATURE, "max_output_tokens": MAX_OUTPUT_TOKENS,
        "sent": datetime.now(UTC).isoformat(timespec="seconds"),
    }  # fmt: skip


def _fail(probe: Path, record: dict) -> None:
    with (probe / FAILURES).open("a", encoding="utf-8") as log:
        log.write(json.dumps(record, sort_keys=True) + "\n")


def _check(probe: Path, arms: Sequence[backends.Arm]) -> str:
    """The marker's commit; RunError for a probe directory or an arm the runner cannot take."""
    if not (probe / MARKER).is_file() or not (probe / PROMPTS).is_dir():
        raise RunError(f"{probe} has no {MARKER} and {PROMPTS}/: run `leakage sample` first")
    for arm in arms:
        if arm.harness != backends.CLAUDE or arm.backend != backends.ANTHROPIC:
            raise RunError(f"{arm.name} is not a Claude-login arm: the {arm.harness} harness "
                           "would need a drive session kind (docs/research/leakage-controls.md "
                           "2.7), not built")  # fmt: skip
    return json.loads((probe / MARKER).read_text(encoding="utf-8"))["commit"]


def _env(arm: backends.Arm, base_env: Mapping[str, str]) -> dict[str, str]:
    env = backends.session_env(arm, base_env)
    env[backends.MAX_OUTPUT_ENV] = str(MAX_OUTPUT_TOKENS)
    return env


def _one(probe: Path, arm: backends.Arm, prompt: Path, commit: str, *, claude: str,
         run: Callable[..., session.SessionResult],
         base_env: Mapping[str, str]) -> str | None:  # fmt: skip
    """Send one prompt and record it; the reason to stop the run, or None."""
    stem = prompt.name.removesuffix(".txt")
    cwd = Path(tempfile.mkdtemp(prefix="reverseapoc-leakage-"))
    try:
        done = run(build_argv(prompt.read_text(encoding="utf-8"), claude=claude, model=arm.model),
                   cwd=cwd, env=_env(arm, base_env),
                   transcript=probe / ANSWERS / arm.name / f"{stem}.jsonl",
                   timeout_s=TIMEOUT_S)  # fmt: skip
    finally:
        shutil.rmtree(cwd, ignore_errors=True)
    problems = init_problems(streamjson.init_event(done.events), arm.model)
    disposition = streamjson.classify(done.events, done.exit_code, done.timed_out)
    record = _record(arm, prompt.name, commit, done, disposition.value, problems)
    if problems:
        _fail(probe, record)
        return "init: " + "; ".join(problems)
    if disposition is not streamjson.Disposition.ATTEMPT_DONE:
        _fail(probe, record)
        return None if disposition is streamjson.Disposition.TRANSIENT else disposition.value
    write_atomic(probe / ANSWERS / arm.name / f"{stem}.json",
                 (json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return None


def run_probe(probe: Path, arms: Sequence[backends.Arm], *, max_usd: float, claude: str,
              run: Callable[..., session.SessionResult] | None = None,
              base_env: Mapping[str, str] | None = None) -> RunResult:  # fmt: skip
    """Send every unanswered prompt of `probe` to each arm in order (prompts sorted by name)."""
    commit = _check(probe, arms)
    run = run or session.run_session
    base_env = os.environ if base_env is None else base_env
    prompts = sorted((probe / PROMPTS).glob("*.txt"))
    sent = skipped = 0
    for arm in arms:
        for prompt in prompts:
            if (probe / ANSWERS / arm.name / prompt.with_suffix(".json").name).is_file():
                skipped += 1
                continue
            if spent(probe) >= max_usd:
                return RunResult(sent, skipped, "budget")
            stop = _one(probe, arm, prompt, commit, claude=claude, run=run, base_env=base_env)
            if stop is not None:
                return RunResult(sent, skipped, stop)
            sent += (probe / ANSWERS / arm.name / prompt.with_suffix(".json").name).is_file()
    return RunResult(sent, skipped, None)
