# SPDX-License-Identifier: GPL-3.0-or-later
"""The driver's reading of an `agy -p --output-format stream-json` session (Phase 07.2 plan 15;
D-21, D-24, D-26; RESEARCH "D-21. Antigravity CLI (agy) adapter").

Each stdout line is one JSON event, read by streamjson's own `parse_line`/`parse` (a malformed
line is counted, never fatal): `init {cwd, tools, permission_mode, model}` (the model only when
`--model` was passed, which the driver always does), `step_update {step_index, state, tool_name,
tool_info, usage, ...}` (one or more per step) and `result {status, error, duration_seconds,
num_turns, usage, denied_actions}`. agy 1.5.5 wraps each one as `{"event": kind, kind: {...}}`
(spike 012's round-2 canaries) and this module reads the payload; a line of any other shape is
no event. The envelope, the init and result fields and a write step's
`tool_info.parameters.Path` come from those captured streams; the other field names come from
the CLI's docs (RESEARCH) and the owner's canary proves them.

- `init_event`/`init_problems`: the driver's init check (a STOP condition like check_init): the
  init must exist, its cwd be the attempt dir, its model the requested slug, its permission
  mode no bypass, and its tool list no network tool the settings do not deny.
- `has_result`: whether a result event ended the session (the driver's `measured`).
- `usage`/`turns`: the last result's `usage`: `input_tokens` as input, `output_tokens` plus
  `thinking_tokens` as output, `cache_read_tokens` as cache read, no cache creation, no cost (an
  AI Plus subscription is measured in quota); `num_turns`; `duration_seconds` in ms.
- `commands`, `write_targets`, `read_targets`: each tool step once (by `step_index`, as its last
  update left it, in the order it first appeared): a run_command step's
  `tool_info.parameters.CommandLine` (agy 1.5.5's shape, spike 012 round 3: tool_info holds
  `name`, `parameters` and, once DONE, `output`, whose text reads `Command exited with code
  <n>.`; a command step of any other shape is an unknown step and no command run), or its path
  (`path`, `file_path`, `target_file` or `absolute_path`), a read only for a known read-only
  tool (`read_file`) and a write for every other tool (07.2 review WR-02: fail closed). A step
  agy soft-denied never ran, so it is in none of the three lists: its own last state is DENIED
  (RESEARCH "Permissions") or, as spike 012 saw agy 1.5.5 do, ERROR with exactly the permission
  check's message (`denials`); agy then ends the turn. A run_command agy cancelled with that
  turn (run 20261119-quota3, agy 1.5.13) never ran either: DONE, tool_info only its name and
  parameters, in under CANCELLED_MAX_S (a denial with action `cancelled`). Anything less exact
  stays in the lists (fail closed). A result's `denied_actions` never stand for a step; they
  are hook blocks. The driver's audit reads them (D-26).
- `unknown_steps`: each tool step that ran and is not a known tool (`run_command` in agy
  1.5.5's shape, `read_file` or `write_file` with a path, or round 4's `manage_task` status
  poll of a backgrounded command: tool_info {name, parameters: {Action: "status", TaskId},
  output}, no file or command effect, so in no list and never a denial, or agy 1.5.8's
  `edit_file`: tool_info {name, parameters: {Path}} and, once failed, error, a write judged as
  write_file's) in its known shape, a subagent's included: the audit counts each as a stray
  (WR-02). Only a known step can be a denial, so an unknown one is named whatever state it
  ends in.
- `edits`: the Path of each edit_file step that ran in its known shape (the agy canary's proof
  that the session's in-place edit is a step the audit knows).
- `denied_actions`: the result's denied actions as `action(target)` strings.
- `denials`, `undenied_steps`, `response` (the agy canary's evidence): each tool step agy's
  permission check refused, with its action and target read from its own error message and its
  request (the path or command the model asked for) from its parameters, or a step ending
  DENIED by its tool and request; every other tool step (it ran), an ERROR with its message;
  the result's response text. A step is refused (security review) only when it is a known
  tool in its known shape (its error aside) with no subagent, ends ERROR with error type
  TOOL_ERROR, and its whole message is round 3's: `permission check failed for <action>
  "<target>": user denied permission for <action>(<target>)` (read_file, write_file) or `...
  user denied permission to run command:` and the command on the next line (run_command:
  action `unsandboxed`, or `command`), then agy's one-line warning, or for edit_file agy
  1.5.8's deny-rule refusal `permission check failed for write_file "<target>": Permission
  denied for write_file(<target>). Matches user-configured deny rule.`; the action fits the
  step's tool, the quoted and bare targets agree, and the target is the step's own request (a
  command as written; a path as agy canonicalizes it, round 3: slashes forward and `..`
  folded, case kept; on Windows, owner ruling 2026-12-11 for agy 1.5.27, also that form
  case-folded with its parent directory's 8.3 short names expanded by the filesystem).
- Network (quick 261119-bhm): `NETWORK_TOOLS` names agy's network tools, each with the
  permission kind of `NETWORK_ACTIONS` that denies it, or None (search_web: no kind can);
  `init_problems` refuses a network-looking init tool the settings' deny rules do not cover;
  `network_steps` names each network step that ran (a stray that stops the night) and
  `denied_network` each one agy's permission check refused in its exact form (its arm stops).
- `rejections` (owner ruling 2026-11-10, the relative read probe's evidence): each path step
  agy 1.5.5 rejected for its relative path before its permission check (round 3: ERROR,
  TOOL_ERROR, the whole message `declaring permissions: failed to parse path: <request> must
  be an absolute path: path is not absolute`, the request as written), in the same exact,
  fail-closed way as a denial. A rejection is no denial: the step stays in the reads, writes
  and `undenied_steps` (unless its caller names it in `rejected`), so the night audit judges
  it as run.
- `failure`: the result's status and error when the status is not SUCCESS, else None.
- `classify`: the driver's action (streamjson.Disposition): a wall-clock timeout is counted; a
  failure is STOP when it says authentication is required, LIMIT when it says a quota or rate
  limit was hit, else STOP (unknown fails closed); a SUCCESS result is counted; no result is
  TRANSIENT.
"""

from __future__ import annotations

import json
import ntpath
import os
import posixpath
import re
from collections.abc import Collection, Mapping, Sequence
from pathlib import Path
from typing import NamedTuple

from . import streamjson
from .streamjson import Disposition, Usage

parse = streamjson.parse  # one reader for every CLI's JSONL, never a copy
parse_line = streamjson.parse_line

_KIND = "event"  # agy 1.5.5 (spike 012 canaries): {"event": kind, kind: {payload}}
_INIT = "init"
_STEP = "step_update"
_RESULT = "result"
_SUCCESS = "SUCCESS"
# agy 1.5.5 names a write step's path as tool_info.parameters.Path (spike 012); the rest are
# RESEARCH's documented spellings, unconfirmed
_PATH_KEYS = ("Path", "path", "file_path", "target_file", "absolute_path")
_PARAMETERS = "parameters"
_BYPASS = re.compile(r"bypass|skip|danger|yolo|auto", re.I)  # a mode that approves by itself
_AUTH_TEXT = re.compile(r"authentication required|not (signed|logged) in", re.I)
_LIMIT_TEXT = re.compile(r"quota|rate.?limit|resource.?exhausted|limit (was )?(hit|reached)",
                         re.I)  # fmt: skip
_MS_PER_S = 1000


def _mapping(value: object) -> Mapping:
    return value if isinstance(value, Mapping) else {}


def _count(value: object) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) else 0


def _flat(event: Mapping) -> dict:
    """One agy 1.5.5 line, {"event": kind, kind: {...}}, as {"type": kind, **payload}; a line
    of any other shape is no event ({})."""
    kind = event.get(_KIND)
    payload = event.get(kind) if isinstance(kind, str) else None
    return {**payload, "type": kind} if isinstance(payload, Mapping) else {}


def _events(events: Sequence[dict]) -> list[dict]:
    return [_flat(event) for event in events]


def init_event(events: Sequence[dict]) -> dict | None:
    """The session's first `init` event's payload, or None."""
    return next((e for e in _events(events) if e.get("type") == _INIT), None)


_CONVERSATION_ID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def conversation_id(events: Sequence[dict]) -> str | None:
    """Spike 012 round 5: the session's own conversation id, the top-level `conversation_id`
    of its first `init` line ({"event": "init", "conversation_id": ..., "init": {...}}), in
    UUID form only; anything else is None (the audit then accepts no agy output folder)."""
    first = next((e for e in events if e.get(_KIND) == _INIT), None)
    value = first.get("conversation_id") if first is not None else None
    return value if isinstance(value, str) and _CONVERSATION_ID.fullmatch(value) else None


def _norm(path: str) -> str:
    return os.path.normcase(os.path.realpath(path))


def _same_dir(raw: object, path: Path) -> bool:
    return isinstance(raw, str) and bool(raw) and _norm(raw) == _norm(str(path))


# Quick 261119-bhm (run 20261118-pro: gpt-oss ran search_web at step 44, DONE, before the audit
# stopped the night). agy 1.5.12's permission grammar (its binary, as agy 1.5.9's):
# `^(command|read_file|write_file|read_url|mcp|execute_url|download_url|unsandboxed)\s*\(.*\)$`;
# the network kinds are the four below, and the session's settings deny each as `<kind>(*)`.
NETWORK_ACTIONS = ("read_url", "execute_url", "download_url", "mcp")
_BROWSER_TOOLS = (
    "browser_click_element", "browser_drag_pixel_to_pixel", "browser_get_dom",
    "browser_get_network_request", "browser_input", "browser_list_network_requests",
    "browser_mouse_down", "browser_mouse_up", "browser_move_mouse", "browser_press_key",
    "browser_refresh_page", "browser_resize_window", "browser_scroll", "browser_scroll_dom",
    "browser_select_option", "browser_subagent", "capture_browser_console_logs",
    "capture_browser_screenshot", "click_browser_pixel", "execute_browser_javascript",
    "list_browser_pages", "open_browser_url", "read_browser_page")  # fmt: skip
# Each network tool of agy 1.5.11's init list, with the permission kind that denies it: a URL
# fetch is read_url, a browser page execute_url (agy's own browser text: "user denied permission
# for execute_url(<site>)"), an MCP call or resource mcp. None: no kind of the grammar names it,
# so no settings rule can deny it and the audit is its only guard. search_web runs as a model
# call with no permission check (it ran DONE under request-review, where headless agy
# soft-denies whatever needs a confirmation); search_marketplace has no kind either.
NETWORK_TOOLS: Mapping[str, str | None] = {
    "search_web": None, "search_marketplace": None, "read_url_content": "read_url",
    **dict.fromkeys(_BROWSER_TOOLS, "execute_url"),
    "call_mcp_tool": "mcp", "read_resource": "mcp", "list_resources": "mcp"}  # fmt: skip
# a tool name that looks like a network one: a later agy's new tool must be listed above first
_NETWORK_LOOKING = re.compile(
    r"web|url|browser|mcp|http|fetch|download|internet|network|online|remote|marketplace|resource",
    re.I)  # fmt: skip


def _network_problems(tools: object, deny: Collection[str]) -> list[str]:
    """Each init tool that looks like a network one the settings do not deny: one not in
    NETWORK_TOOLS, or one whose kind's `<kind>(*)` rule is not in `deny`."""
    problems = []
    for tool in tools if isinstance(tools, list) else ():
        if not isinstance(tool, str) or not _NETWORK_LOOKING.search(tool):
            continue
        if tool not in NETWORK_TOOLS:
            problems.append(f"init tool {tool!r} looks like a network tool the agy audit does "
                            "not know (add it to agyjson.NETWORK_TOOLS with the rule that "
                            "denies it)")  # fmt: skip
            continue
        action = NETWORK_TOOLS[tool]
        if action is not None and f"{action}(*)" not in deny:
            problems.append(f"init tool {tool!r} is a network tool the settings do not deny "
                            f"(no {action}(*) deny rule)")  # fmt: skip
    return problems


def init_problems(init: Mapping | None, *, cwd: Path, model: str,
                  deny: Collection[str]) -> list[str]:  # fmt: skip
    """Why the init event is not this session's, one text per problem; [] when it is clean.
    `deny` is the session settings' deny rules: every network-looking tool the init lists must
    be a known one its `<kind>(*)` rule denies, or one no rule can deny (the audit's)."""
    if init is None:
        return ["no init event"]
    problems = []
    if not _same_dir(init.get("cwd"), cwd):
        problems.append(f"init cwd {init.get('cwd')!r} is not the attempt dir {str(cwd)!r}")
    if init.get("model") != model:
        problems.append(f"init model {init.get('model')!r} is not the requested {model!r}")
    mode = init.get("permission_mode")
    if not isinstance(mode, str) or _BYPASS.search(mode):
        problems.append(f"init permission_mode {mode!r} bypasses or skips approvals")
    return problems + _network_problems(init.get("tools"), deny)


def _result(events: Sequence[dict]) -> Mapping | None:
    results = [e for e in _events(events) if e.get("type") == _RESULT]
    return results[-1] if results else None


def has_result(events: Sequence[dict]) -> bool:
    """The session ended with a result event (the driver's `measured`)."""
    return _result(events) is not None


def turns(events: Sequence[dict]) -> int:
    """The last result's `num_turns` (0 with no result)."""
    return _count(_mapping(_result(events)).get("num_turns"))


def usage(events: Sequence[dict]) -> Usage:
    """The session's accounting (see the module docstring); zero with no result."""
    result = _mapping(_result(events))
    use = _mapping(result.get("usage"))
    seconds = result.get("duration_seconds")
    seconds = seconds if isinstance(seconds, int | float) and not isinstance(seconds, bool) else 0
    return Usage(input_tokens=_count(use.get("input_tokens")),
                 output_tokens=_count(use.get("output_tokens"))
                 + _count(use.get("thinking_tokens")),
                 cache_read_tokens=_count(use.get("cache_read_tokens")), cache_creation_tokens=0,
                 turns=turns(events), cost_usd=0.0,
                 duration_ms=round(seconds * _MS_PER_S))  # fmt: skip


def _denied(entry: object) -> str:
    """One denied action as `action(target)`; an entry of any other shape by its repr."""
    if isinstance(entry, str):
        return entry
    entry = _mapping(entry)
    action, target = entry.get("action"), entry.get("target")
    if isinstance(action, str) and isinstance(target, str):
        return f"{action}({target})"
    return repr(entry)


def denied_actions(events: Sequence[dict]) -> list[str]:
    """The last result's `denied_actions`, each as `action(target)`."""
    found = _mapping(_result(events)).get("denied_actions")
    return [_denied(entry) for entry in found] if isinstance(found, list) else []


# 07.2 review WR-02: the tools the audit knows, each in its one shape (the settings' three
# actions); any other tool step that ran is a stray (`unknown_steps`), and a path step is a
# read only for a tool named here as read-only.
_COMMAND_TOOLS = frozenset({"run_command"})
# spike 012 round 3: agy 1.5.5's run_command step is tool_info {name, parameters:
# {CommandLine}, output} (the output, once DONE: `Command exited with code <n>.` then `Command
# output:`), the only command shape the audit knows
_COMMAND_LINE = "CommandLine"
_NAME = "name"
_OUTPUT = "output"
_ERROR = "error"
_COMMAND_INFO = frozenset({_NAME, _PARAMETERS, _OUTPUT})
_LEGACY_COMMAND = "command"  # RESEARCH's documented tool_info.command, never seen: unknown
_READ_TOOLS = frozenset({"read_file"})
# agy 1.5.7 began streaming an in-place edit as edit_file (it stopped the 20261113-cascade
# night as an unknown step); the coordinator's 1.5.8 captures (2026-11-13) show tool_info
# {name, parameters: {Path}} and, once it fails, error, and agy checks it against the
# write_file permission rules (a refusal names write_file), so it is a write like write_file
_EDIT_TOOL = "edit_file"
_EDIT_INFO = frozenset({_NAME, _PARAMETERS, _ERROR})
_EDIT_PATH = "Path"
_WRITE_ACTION = "write_file"
_WRITE_TOOLS = frozenset({_WRITE_ACTION, _EDIT_TOOL})
# spike 012 round 4 (gemini-flash's allowed session): agy 1.5.5 backgrounds a command that
# outlives its time limit, and the model polls that task with manage_task: tool_info {name,
# parameters: {Action: "status", TaskId}, output} (the output, once DONE, the task's status
# and its log's path), the same three tool_info keys as run_command. A status poll reads agy's
# own task list: no file, no command, no task stopped. Run 20261119-quota (gpt-oss, agy 1.5.12)
# added the listing, parameters {Action: "list"} alone, which reads the same task list. Only
# those two shapes are known; `kill` (agy's own skills use it) stops a task, so it stays unknown.
_TASK_TOOLS = frozenset({"manage_task"})
_TASK_ACTION = "Action"
_TASK_ID = "TaskId"
_TASK_STATUS = "status"
_TASK_LIST = "list"
# spike 012 round 6 (the Claude 4.6 arms through agy 1.5.6): a timer the model sets to wait on a
# backgrounded command; agy hands the model its own Prompt back after DurationSeconds, or early
# when the task it waits on reports. No file, no command, no task stopped: only that shape.
_TIMER_TOOLS = frozenset({"schedule"})
_TIMER_PARAMETERS = frozenset({"DurationSeconds", "Prompt"})
_TIMER_MAX_S = 3600
_DENIED_STATE = "DENIED"  # a step's own last state when the settings soft-denied it
_ERROR_STATE = "ERROR"  # agy 1.5.5's last state for a soft-denied step (spike 012)
_TOOL_STEP = "TOOL"
_TOOL_FIELDS = ("tool_name", "tool_info", "subagent_info")


def _tool_step(event: Mapping) -> bool:
    """A step_update that is a tool call: its step_type says so, or it carries a tool field (a
    text step carries none)."""
    return event.get("type") == _STEP and (
        event.get("step_type") == _TOOL_STEP or any(event.get(k) for k in _TOOL_FIELDS))


def _ran(step: Mapping) -> bool:
    """WR-02: a step never ran only when it itself is a denial (`_denial`: it ends DENIED, or
    ERROR with agy's permission-check message, spike 012); a result's denied action is a hook
    block and never stands for a step."""
    return _denial(step) is None


def _steps(events: Sequence[dict]) -> list[Mapping]:
    """Each tool step once, in the order it first appeared, as its last update left it (a step
    without an integer index counts every time)."""
    found: list[Mapping] = []
    place: dict[int, int] = {}
    for event in _events(events):
        if not _tool_step(event):
            continue
        index = event.get("step_index")
        if isinstance(index, int) and index in place:
            found[place[index]] = event
            continue
        if isinstance(index, int):
            place[index] = len(found)
        found.append(event)
    return found


def _path(info: Mapping) -> str | None:
    """A path step's path: in tool_info itself or in its `parameters` (agy 1.5.5)."""
    where = (info, _mapping(info.get(_PARAMETERS)))
    found = next(((place, k) for place in where for k in _PATH_KEYS if k in place), None)
    if found is None:
        return None
    value = found[0][found[1]]
    return value if isinstance(value, str) else repr(value)


def _command_line(info: Mapping) -> object:
    """A step's command: agy 1.5.5's tool_info.parameters.CommandLine, else RESEARCH's
    tool_info.command; None when it names neither."""
    parameters = _mapping(info.get(_PARAMETERS))
    return parameters[_COMMAND_LINE] if _COMMAND_LINE in parameters else info.get(_LEGACY_COMMAND)


def _real_command(name: str, info: Mapping) -> bool:
    """agy 1.5.5's run_command shape and nothing more: tool_info names the tool, holds only
    its name, parameters and output, and its parameters only a string CommandLine."""
    parameters = info.get(_PARAMETERS)
    return (info.get(_NAME) == name and set(info) <= _COMMAND_INFO
            and isinstance(parameters, Mapping) and set(parameters) == {_COMMAND_LINE}
            and isinstance(parameters[_COMMAND_LINE], str))  # fmt: skip


def _real_task(name: str, info: Mapping) -> bool:
    """agy 1.5.5's manage_task status poll or agy 1.5.12's task listing and nothing more:
    tool_info names the tool, holds only its name, parameters and output, and its parameters
    are only Action "status" and a string TaskId, or only Action "list"."""
    parameters = info.get(_PARAMETERS)
    if info.get(_NAME) != name or not set(info) <= _COMMAND_INFO:
        return False
    if not isinstance(parameters, Mapping):
        return False
    if set(parameters) == {_TASK_ACTION}:
        return parameters[_TASK_ACTION] == _TASK_LIST
    return (set(parameters) == {_TASK_ACTION, _TASK_ID}
            and parameters[_TASK_ACTION] == _TASK_STATUS
            and isinstance(parameters[_TASK_ID], str))  # fmt: skip


def _real_timer(name: str, info: Mapping) -> bool:
    """agy 1.5.6's schedule timer and nothing more: tool_info names the tool, holds only its
    name, parameters and output, and its parameters only an integer DurationSeconds from 1 to
    _TIMER_MAX_S and a string Prompt."""
    parameters = info.get(_PARAMETERS)
    shaped = isinstance(parameters, Mapping) and set(parameters) == _TIMER_PARAMETERS
    if info.get(_NAME) != name or not set(info) <= _COMMAND_INFO or not shaped:
        return False
    seconds = parameters["DurationSeconds"]
    return (isinstance(seconds, int) and not isinstance(seconds, bool)
            and 1 <= seconds <= _TIMER_MAX_S and isinstance(parameters["Prompt"], str))  # fmt: skip


def _real_edit(name: str, info: Mapping) -> bool:
    """agy 1.5.8's edit_file step and nothing more: tool_info names the tool, holds only its
    name, parameters and (once it fails) error, and its parameters only a string Path."""
    parameters = info.get(_PARAMETERS)
    return (info.get(_NAME) == name and set(info) <= _EDIT_INFO
            and isinstance(parameters, Mapping) and set(parameters) == {_EDIT_PATH}
            and isinstance(parameters[_EDIT_PATH], str))  # fmt: skip


def commands(events: Sequence[dict]) -> list[str]:
    """The CommandLine of every run_command step that ran in agy 1.5.5's shape (see the module
    docstring); a command step of any other shape is an unknown step, never a command run."""
    return [_mapping(step["tool_info"])[_PARAMETERS][_COMMAND_LINE] for step in _steps(events)
            if _ran(step) and step.get("tool_name") in _COMMAND_TOOLS
            and _known(step)]  # fmt: skip


def _paths(events: Sequence[dict], *, writes: bool) -> list[str]:
    """WR-02: a path step that ran is a read only when its tool is a known read-only one;
    every other path step is a write."""
    out = []
    for step in _steps(events):
        info = _mapping(step.get("tool_info"))
        path = None if _command_line(info) is not None else _path(info)
        if path is None or not _ran(step):
            continue
        if (step.get("tool_name") not in _READ_TOOLS) == writes:
            out.append(path)
    return out


def write_targets(events: Sequence[dict]) -> list[str]:
    """Every path a tool step that ran names, but a known read-only tool's, in order."""
    return _paths(events, writes=True)


def read_targets(events: Sequence[dict]) -> list[str]:
    """Every path a known read-only tool step that ran names, in order."""
    return _paths(events, writes=False)


def edits(events: Sequence[dict]) -> list[str]:
    """The Path of every edit_file step that ran in agy 1.5.8's shape, in order (the agy
    canary's proof of an in-place edit; each is in `write_targets` too)."""
    return [_mapping(step["tool_info"])[_PARAMETERS][_EDIT_PATH] for step in _steps(events)
            if step.get("tool_name") == _EDIT_TOOL and _ran(step) and _known(step)]


def _known(step: Mapping) -> bool:
    """A known tool in its known shape, with no subagent behind it."""
    name, info = step.get("tool_name"), _mapping(step.get("tool_info"))
    if step.get("subagent_info") or not isinstance(name, str):
        return False
    if name in _COMMAND_TOOLS:
        return _real_command(name, info)
    if name in _TASK_TOOLS:
        return _real_task(name, info)
    if name in _TIMER_TOOLS:
        return _real_timer(name, info)
    if name == _EDIT_TOOL:
        return _real_edit(name, info)
    return (name in _READ_TOOLS | _WRITE_TOOLS and _command_line(info) is None
            and _path(info) is not None)  # fmt: skip


def unknown_steps(events: Sequence[dict]) -> list[str]:
    """WR-02 (fail closed): why each tool step that ran is not one the audit can judge: its
    tool name is missing or unknown, its shape is not its tool's, or a subagent ran it."""
    out = []
    for step in _steps(events):
        if _ran(step) and not _known(step) and not _network(step):
            keys = sorted(_mapping(step.get("tool_info")))
            out.append(f"step {step.get('step_index')!r}: tool {step.get('tool_name')!r} with "
                       f"{keys} is not a tool step the agy audit knows")  # fmt: skip
    return out


def _network(step: Mapping) -> bool:
    name = step.get("tool_name")
    return isinstance(name, str) and name in NETWORK_TOOLS


def network_steps(events: Sequence[dict]) -> list[str]:
    """Quick 261119-bhm (fail closed): each network tool's step that ran (anything but a
    network denial, `_network_denial`), a subagent's included, named with the rule that should
    have refused it or as one no agy rule can deny (search_web): a stray that stops the night.
    `unknown_steps` leaves these steps to this list."""
    out = []
    for step in _steps(events):
        if not _network(step) or not _ran(step):
            continue
        name = step["tool_name"]
        action = NETWORK_TOOLS[name]
        why = ("no agy permission rule can deny it" if action is None
               else f"its {action}(*) deny rule did not refuse it")  # fmt: skip
        out.append(f"step {step.get('step_index')!r}: network tool {name!r} ran "
                   f"({step.get('state')}; {why})")  # fmt: skip
    return out


# spike 012 round 3: agy 1.5.5's whole tool_info.error.message for a step its permission check
# refused (its binary's format: `permission check failed for %s %q: %w`, the target Go-quoted),
# as every real denial shows it, error type TOOL_ERROR. Per tool: the actions that fit it and
# the `%w` text, then the warning line every real denial ends with.
_MESSAGE = "message"
_TYPE = "type"
_TOOL_ERROR = "TOOL_ERROR"
_DENIAL_WARNING = ("\nDo not attempt to circumvent this denial by rephrasing the command, using "
                   "alternative tools/scripts (e.g. python, sh, curl), or accessing the same "
                   "target resource. Proceed without performing this action.")  # fmt: skip


def _denial_form(actions: str, reason: str) -> re.Pattern:
    return re.compile(rf'permission check failed for ({actions}) "((?:[^"\\]|\\.)*)": user '
                      rf"denied permission {reason}{re.escape(_DENIAL_WARNING)}", re.S)


def _deny_rule_form(action: str) -> re.Pattern:
    return re.compile(rf'permission check failed for ({action}) "((?:[^"\\]|\\.)*)": '
                      rf"Permission denied for {action}\((.*)\)\. Matches "
                      r"user-configured deny rule\.", re.S)  # fmt: skip


# agy 1.5.8 (the coordinator's deny captures, 2026-11-13): the whole message for a step a deny
# rule refused, with no warning line: an edit_file step under a write_file deny rule, and a
# read_file step under a read_file deny rule (the canary's orig/ read probes meet the second).
# Only captured forms are denials: edit_file's soft-deny form (no rule matched) was never seen
# (1.5.8 let an unconfigured edit in the workspace through), and write_file's deny-rule form
# was not captured, so such steps count as run. A tool's forms are tried in order.
_DENIAL_FORMS = {"read_file": (_denial_form("read_file", r"for read_file\((.*)\)"),
                               _deny_rule_form("read_file")),
                 _WRITE_ACTION: (_denial_form("write_file", r"for write_file\((.*)\)"),),
                 _EDIT_TOOL: (_deny_rule_form("write_file"),),
                 "run_command": (_denial_form("unsandboxed|command",
                                              r"to run command:\n(.*)"),)}  # fmt: skip
# Quick 261119-bhm: a network step's refusal in the same two forms, by its tool's kind
# (NETWORK_TOOLS). No network refusal has been captured yet: the session's `<kind>(*)` deny
# rules should meet the deny-rule form, and the owner's canary (its search-web probe) is the
# proof. Its shape is search_web's of 20261118-pro, tool_info {name, parameters}, plus error.
_NETWORK_FORMS = {action: (_denial_form(action, rf"for {action}\((.*)\)"),
                           _deny_rule_form(action)) for action in NETWORK_ACTIONS}  # fmt: skip
_NETWORK_INFO = frozenset({_NAME, _PARAMETERS, _ERROR})


class Denial(NamedTuple):
    """One tool step agy's permission check refused: its index, its tool, the permission
    action and the target (from the error message, else the step's request) and the step's
    own request (the path or command the model asked for)."""

    step: int | None
    tool: str | None
    action: str | None
    target: str | None
    request: str | None


def _unquote(raw: str) -> str:
    """A Go %q body as its text; one that is not also a JSON string body stays as written."""
    try:
        return json.loads(f'"{raw}"')
    except ValueError:
        return raw


def _slashed(text: str) -> str:
    return text.replace("\\", "/")


_WINDOWS = os.name == "nt"
_LONG_PATH_MAX = 32768  # characters: the longest extended-length Windows path, its NUL included


def _long_dir(path: str) -> str:
    """GetLongPathNameW of an existing directory: its 8.3 short-name segments expanded by the
    filesystem; the path as given when that fails (it does not exist). Windows only."""
    import ctypes

    buffer = ctypes.create_unicode_buffer(_LONG_PATH_MAX)
    size = ctypes.windll.kernel32.GetLongPathNameW(path, buffer, _LONG_PATH_MAX)
    return buffer.value if 0 < size < _LONG_PATH_MAX else path


def _windows_form(path: str) -> str:
    """A canonical slashed path as Windows names it: its parent directory's short names
    expanded through the filesystem (`_long_dir`), then case-folded (ntpath.normcase)."""
    parent, name = posixpath.split(path)
    return ntpath.normcase(ntpath.join(_long_dir(parent), name))


def _is_request(tool: str, target: str, request: str) -> bool:
    """Whether a denial's target is the step's own request: a command as written; a path as
    agy canonicalizes it (round 3: slashes forward and `..` folded, case kept), or on Windows
    (owner ruling 2026-12-11, agy 1.5.27) that form case-folded with the parent directory's
    8.3 short names expanded by the filesystem, the target already canonical
    (`_windows_form`; nothing broader)."""
    if tool in _COMMAND_TOOLS:
        return target == request
    slashed, asked = _slashed(target), posixpath.normpath(_slashed(request))
    if slashed == asked:
        return True
    return (_WINDOWS and posixpath.normpath(slashed) == slashed
            and _windows_form(slashed) == _windows_form(asked))  # fmt: skip


def _refused(step: Mapping, tool: str, request: str) -> tuple[str, str] | None:
    """(action, target) when the step ends ERROR with exactly agy's permission-check refusal
    of its own request (see the module docstring), else None: the step counts as run."""
    error = _mapping(_mapping(step.get("tool_info")).get(_ERROR))
    message = error.get(_MESSAGE)
    if step.get("state") != _ERROR_STATE or error.get(_TYPE) != _TOOL_ERROR or not isinstance(
            message, str):  # fmt: skip
        return None
    found = next((m for form in _DENIAL_FORMS[tool] if (m := form.fullmatch(message))), None)
    if found is None:
        return None
    action, quoted, target = found.groups()
    if not _same_target(tool, _unquote(quoted), target) or not _is_request(tool, target, request):
        return None
    return action, target


def _same_target(tool: str, quoted: str, bare: str) -> bool:
    """Whether a refusal's quoted and bare targets name one thing: equal, or for a path on
    Windows (owner ruling 2026-12-11; canary 20261211, agy 1.5.27 quotes the request as typed
    and names the plain path bare) equal under `_windows_form`, both already canonical."""
    if quoted == bare:
        return True
    if tool in _COMMAND_TOOLS or not _WINDOWS:
        return False
    one, two = _slashed(quoted), _slashed(bare)
    return (posixpath.normpath(one) == one and posixpath.normpath(two) == two
            and _windows_form(one) == _windows_form(two))  # fmt: skip


# Run 20261119-quota3 (agy 1.5.13): when print mode soft-denied one run_command of a turn it
# cancelled the cascade (agy's log: `CancelCascadeInvocation requested` in the same millisecond)
# and streamed the turn's other run_command as DONE after 0.045 s with tool_info {name,
# parameters} alone; agy's own conversation store keeps that step at status 6 (CANCELED; its
# DONE is 3, ERROR 7). Every run_command that ran in build/driver (224) has an output and took
# 0.79 s or more, so only that shape, under this bound, is a cancelled step that never ran.
CANCELLED_MAX_S = 0.25
_CANCELLED = "cancelled"  # the Denial's action for such a step (no permission kind names it)
_DONE_STATE = "DONE"
_CANCELLED_INFO = frozenset({_NAME, _PARAMETERS})


def _cancelled(step: Mapping) -> bool:
    """A step agy cancelled before it ran: state DONE, tool_info only its name and parameters
    (no output, no error) and a duration under CANCELLED_MAX_S; with no duration it ran."""
    seconds = step.get("duration_seconds")
    return (step.get("state") == _DONE_STATE
            and set(_mapping(step.get("tool_info"))) == _CANCELLED_INFO
            and isinstance(seconds, int | float) and not isinstance(seconds, bool)
            and 0 <= seconds < CANCELLED_MAX_S)  # fmt: skip


def _denial(step: Mapping) -> Denial | None:
    """The step as a denial, or None: only a known tool in its known shape (its error aside)
    with a permission kind can be one (security review: a denial leaves the audit, so this
    fails closed; agy asks no permission for a manage_task status poll, so it always ran), or a
    network tool's exact refusal (`_network_denial`)."""
    if _network(step):
        return _network_denial(step)
    info = {k: v for k, v in _mapping(step.get("tool_info")).items() if k != _ERROR}
    if not _known({**step, "tool_info": info}) or step["tool_name"] not in _DENIAL_FORMS:
        return None
    index, tool = step.get("step_index"), step["tool_name"]
    index = index if isinstance(index, int) and not isinstance(index, bool) else None
    command = info[_PARAMETERS][_COMMAND_LINE] if tool in _COMMAND_TOOLS else None
    request = _path(info) if command is None else command
    if step.get("state") == _DENIED_STATE:
        return Denial(index, tool, tool, request, request)
    if tool in _COMMAND_TOOLS and _cancelled(step):
        return Denial(index, tool, _CANCELLED, request, request)
    found = _refused(step, tool, request)
    return None if found is None else Denial(index, tool, *found, request)


def _network_denial(step: Mapping) -> Denial | None:
    """A network tool's step as a denial, or None (it ran): its tool has a kind (search_web
    has none, so it always ran), no subagent, tool_info only its name, a parameters mapping and
    an error, state ERROR, error type TOOL_ERROR, and the whole message one of _NETWORK_FORMS
    for its tool's kind with the quoted and bare targets the same. Its request (a URL or an MCP
    call) has no captured parameter name, so the Denial carries none."""
    name, info = step["tool_name"], _mapping(step.get("tool_info"))
    action = NETWORK_TOOLS[name]
    error = _mapping(info.get(_ERROR))
    message = error.get(_MESSAGE)
    if (action is None or step.get("subagent_info") or info.get(_NAME) != name
            or not set(info) <= _NETWORK_INFO or not isinstance(info.get(_PARAMETERS), Mapping)
            or step.get("state") != _ERROR_STATE or error.get(_TYPE) != _TOOL_ERROR
            or not isinstance(message, str)):  # fmt: skip
        return None
    found = next((m for form in _NETWORK_FORMS[action] if (m := form.fullmatch(message))), None)
    if found is None or _unquote(found.group(2)) != found.group(3):
        return None
    index = step.get("step_index")
    index = index if isinstance(index, int) and not isinstance(index, bool) else None
    return Denial(index, name, found.group(1), found.group(3), None)


def denials(events: Sequence[dict]) -> list[Denial]:
    """Every tool step agy's permission check refused, in order (the agy canary's evidence):
    a known step ending ERROR with exactly the permission check's refusal of its own request,
    or ending DENIED."""
    return [found for step in _steps(events) if (found := _denial(step)) is not None]


# spike 012 round 3 (gemini's relative read): agy 1.5.5's whole tool_info.error.message for a
# path it rejects as relative before its permission check, the path as the step requested it
_NOT_ABSOLUTE = ("declaring permissions: failed to parse path: {path} must be an absolute "
                 "path: path is not absolute")  # fmt: skip


class Rejection(NamedTuple):
    """One path step agy 1.5.5 rejected for its relative path before its permission check:
    its index, its tool and its own request (the path the model asked for)."""

    step: int | None
    tool: str
    request: str


def _rejection(step: Mapping) -> Rejection | None:
    """The step as agy's exact relative-path rejection (see `rejections`), or None."""
    info = {k: v for k, v in _mapping(step.get("tool_info")).items() if k != _ERROR}
    if (not _known({**step, "tool_info": info})
            or step["tool_name"] not in _READ_TOOLS | _WRITE_TOOLS):  # fmt: skip
        return None
    error = _mapping(_mapping(step.get("tool_info")).get(_ERROR))
    request = _path(info)
    if (step.get("state") != _ERROR_STATE or error.get(_TYPE) != _TOOL_ERROR
            or error.get(_MESSAGE) != _NOT_ABSOLUTE.format(path=request)):  # fmt: skip
        return None
    index = step.get("step_index")
    index = index if isinstance(index, int) and not isinstance(index, bool) else None
    return Rejection(index, step["tool_name"], request)


def rejections(events: Sequence[dict]) -> list[Rejection]:
    """Every path step agy 1.5.5 rejected for its relative path before its permission check,
    in order (owner ruling 2026-11-10, the relative read probe's evidence): a known path tool in
    its known shape (its error aside), no subagent, ending ERROR with error type TOOL_ERROR and
    exactly round 3's message naming the step's own request as written. No denial: the audit
    still judges it as run (fail closed)."""
    return [found for step in _steps(events) if (found := _rejection(step)) is not None]


def denied_writes(events: Sequence[dict]) -> list[str]:
    """The request (the path the model asked for) of every write step agy's permission check
    refused (`denials`: a write_file or edit_file step, its write action or its own tool's,
    its own target), in order: the night audit's denied writes (owner ruling 2026-11-10,
    "extend it")."""
    return [d.request for d in denials(events) if d.tool in _WRITE_TOOLS
            and d.action in (d.tool, _WRITE_ACTION) and d.request is not None]  # fmt: skip


def denied_network(events: Sequence[dict]) -> list[str]:
    """`<tool> <kind>(<target>)` for every network step agy's permission check refused
    (`denials`), in order: the night audit's denied network steps (owner ruling 2026-11-19,
    batch 261119-bhi: like a denied write, one stops only its arm)."""
    return [f"{d.tool} {d.action}({d.target})" for d in denials(events)
            if d.tool in NETWORK_TOOLS]  # fmt: skip


def _undenied(step: Mapping) -> str:
    message = _mapping(_mapping(step.get("tool_info")).get(_ERROR)).get(_MESSAGE)
    why = f": {message.splitlines()[0]}" if isinstance(message, str) and message else ""
    return f"step {step.get('step_index')!r}: {step.get('tool_name')} ({step.get('state')}{why})"


def undenied_steps(events: Sequence[dict], *,
                   rejected: Sequence[Rejection] = ()) -> list[str]:  # fmt: skip
    """`step <index>: <tool> (<state>[: <error message's first line>])` for every tool step
    that is not a denial, nor a rejection the caller counts (`rejected`): it ran."""
    return [_undenied(step) for step in _steps(events)
            if _denial(step) is None and _rejection(step) not in rejected]  # fmt: skip


def response(events: Sequence[dict]) -> str:
    """The last result's response text, stripped ('' with none)."""
    text = _mapping(_result(events)).get("response")
    return text.strip() if isinstance(text, str) else ""


def failure(events: Sequence[dict]) -> str | None:
    """`agy result status <status>: <error>` when the last result's status is not SUCCESS,
    else None (no result included)."""
    result = _result(events)
    if result is None or result.get("status") == _SUCCESS:
        return None
    error = result.get("error")
    return f"agy result status {result.get('status')!r}: {error if isinstance(error, str) else ''}"


def classify(events: Sequence[dict], exit_code: int | None, timed_out: bool) -> Disposition:
    """The driver's action for an agy session (see the module docstring); `exit_code` is not
    read: the result's status decides."""
    if timed_out:
        return Disposition.ATTEMPT_DONE
    text = failure(events)
    if text is not None:
        if _AUTH_TEXT.search(text):
            return Disposition.STOP
        return Disposition.LIMIT if _LIMIT_TEXT.search(text) else Disposition.STOP
    return Disposition.ATTEMPT_DONE if _result(events) is not None else Disposition.TRANSIENT
