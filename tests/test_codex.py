"""The Codex CLI harness: GPT-6 Luna and GPT-6.1 Sol as drive arms (07.2-13; D-12, D-13, D-26;
RESEARCH Q8).

Owner rule: no test runs the real `codex`. Every session here is tests/fakecodex.py replaying a
synthetic fixture under tests/fixtures/codex/; nothing contacts OpenAI. Every environment is
built with made-up values over test_drive's key-free base, so a key the owner has set can never
reach an assertion or a log.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import stat
import subprocess
import sys
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pytest

from reverseapoc import backends, broker, codexjson, driver, session
from reverseapoc.session import run_session
from reverseapoc.streamjson import Disposition, Usage
from reverseapoc.targets import REPO_ROOT
from test_drive import Rig, _keyed
from test_driver import EXE, FUNC, LOG, RUN, UNIT, Night, Sess

HERE = Path(__file__).resolve().parent
FAKECODEX = HERE / "fakecodex.py"
FIXTURES = HERE / "fixtures" / "codex"
LUNA = "gpt-6-luna"
SOL = "gpt-6.1-sol"
CODEX_VERSION = "0.167.0"
UNIT_PATH = f"build/driver/{RUN}/{EXE}/{FUNC}/attempt-1/view/src/{EXE}/{UNIT}.c"
REAL_DRIVE = driver.drive


def _events(name: str) -> tuple[dict, ...]:
    lines = (FIXTURES / f"{name}.jsonl").read_bytes().splitlines(keepends=True)
    return codexjson.parse(lines).events


def fake_codex_argv(prompt: str, *, model: str, attempt_dir: Path) -> list[str]:
    """Deps.codex_argv for the tests: session.build_codex_argv with tests/fakecodex.py in the
    executable's place, so the fake checks the very argv the driver built."""
    real = session.build_codex_argv(prompt, codex="codex", model=model, attempt_dir=attempt_dir)
    return [sys.executable, str(FAKECODEX), *real[1:]]


FAKE_WRAPPER = (sys.executable, str(HERE / "fakewrapper.py"))  # the broker's wrapper here


def fake_wrapper() -> tuple[str, ...]:
    """Deps.broker_wrapper and Seams.broker_wrapper for the tests: tests/fakewrapper.py in the
    real wrapper's place (no uv, no Docker)."""
    return FAKE_WRAPPER


def canary_seams(env: dict) -> dict:
    """A Codex canary's seams: the env, fakecodex and the fake wrapper its broker runs."""
    return {"base_env": env, "codex_argv": fake_codex_argv, "broker_wrapper": fake_wrapper}


def write_pass(repo: Path, arm: str = LUNA, *, version: str = CODEX_VERSION,
               result: str = "PASS") -> Path:  # fmt: skip
    """A canary-pass file as the Codex canary writes it (RULINGS "Harness")."""
    path = repo / "build" / "driver" / "canary" / f"{arm}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"arm": arm, "harness": "codex", "cli_version": version,
                                "date": "2026-11-10", "result": result}), encoding="utf-8")
    return path


def codex_version_reply(rig: Rig, version: str = CODEX_VERSION) -> None:
    """The rig's runner answers `codex --version` as the installed CLI would."""
    rig.runner.replies.append((lambda argv: argv == ["codex", "--version"],
                               (0, f"codex-cli {version}\n", "")))  # fmt: skip


def codex_night(tmp_path: Path, monkeypatch, *, scenario: str = "luna_success",
                extra_env: dict | None = None, spec: Sess | None = None,
                more: dict | None = None) -> tuple[Rig, Night, dict]:  # fmt: skip
    """`drive` on a Rig whose night (run_drive's own DriveConfig and arm table) runs in
    test_driver's night harness with fakecodex sessions and a fake gate; the base env names
    the fixture and holds no key. `spec`: what the "agent" leaves besides the stream (the
    night harness's Sess files, written after the session); `more`: more Deps seams."""
    rig = Rig(tmp_path / "rig")
    codex_version_reply(rig)
    night = Night(tmp_path / "night", gate_exits=[1])
    night._current = spec or Sess(write=None)
    real = REAL_DRIVE  # never an earlier call's patch

    def drive(config, deps, *, lock=None):
        moved = replace(config, repo_root=night.repo, min_cli_version=(2, 1, 240),
                        attempts_per_function=1)  # fmt: skip
        return real(moved, night.deps(codex_argv=fake_codex_argv, broker_wrapper=fake_wrapper,
                                      **(more or {})))  # fmt: skip

    monkeypatch.setattr(driver, "drive", drive)
    env = _keyed(rig.env, FAKECODEX_SCENARIO=scenario, **(extra_env or {}))
    return rig, night, env


# ---- Task 1: the argv, the stream and the record ----


def test_build_codex_argv(tmp_path):
    """D-13: `codex exec --json`, workspace-write limited to the attempt dir, network off,
    approval never, no user config, the Windows sandbox set to unelevated by the argv itself
    (the user config that enabled it is ignored, and without it Codex ran no sandbox and
    rejected every command; owner's ruling 2026-11-10: unelevated, the mode the owner's own
    Codex runs, as elevated needs an admin setup), the attempt dir trusted so its per-session
    rules load (RESEARCH A4, A5: the canary proves both), the prompt last."""
    attempt_dir = tmp_path / "attempt-1"
    argv = session.build_codex_argv("the prompt", codex="codex.exe", model=LUNA,
                                    attempt_dir=attempt_dir)  # fmt: skip
    trust = f"projects={{{json.dumps(str(attempt_dir))}={{trust_level=\"trusted\"}}}}"
    assert argv == ["codex.exe", "exec", "--json", "--model", LUNA, "--sandbox",
                    "workspace-write", "--cd", str(attempt_dir), "--skip-git-repo-check",
                    "--ephemeral", "--ignore-user-config", "-c", 'approval_policy="never"', "-c",
                    "sandbox_workspace_write.network_access=false", "-c",
                    'windows.sandbox="unelevated"', "-c", trust, "the prompt"]  # fmt: skip
    for banned in ("--full-auto", "danger-full-access", "--ignore-rules"):
        assert banned not in argv


def test_build_codex_argv_trusts_a_path_with_a_dot(tmp_path):
    """Spike 012 round 5: Codex 0.167 splits a `-c` key on every dot, even inside its quotes,
    so `projects."<...>\\spike012-gpt-6.1-sol\\...".trust_level` was ignored (two `error`
    items, and the per-session rules never loaded) for the Sol and Terra arms, whose run dirs
    hold a dot. The trust goes in as an inline table under the plain key `projects` instead,
    which a real Codex 0.167 accepted for such a path with no warning (2026-11-11)."""
    attempt_dir = tmp_path / "spike012-gpt-6.1-sol" / "attempt-1"
    argv = session.build_codex_argv("the prompt", codex="codex.exe", model=LUNA,
                                    attempt_dir=attempt_dir)  # fmt: skip
    [trust] = [value for flag, value in zip(argv, argv[1:], strict=False) if flag == "-c"
               and value.startswith("projects")]  # fmt: skip
    key, _, table = trust.partition("=")
    assert key == "projects"
    assert table == "{" + json.dumps(str(attempt_dir)) + '={trust_level="trusted"}}'


def test_codexjson_usage():
    """Two turn.completed events: input and cached input summed (cached as cache_read, no
    cache_creation), reasoning tokens added to output, two turns, no cost, the wall clock's
    duration; the malformed line is counted and skipped."""
    lines = (FIXTURES / "usage_two_turns.jsonl").read_bytes().splitlines(keepends=True)
    parsed = codexjson.parse(lines)
    assert parsed.malformed == 1
    assert codexjson.turns(parsed.events) == 2
    assert codexjson.usage(parsed.events, seconds=12.5) == Usage(
        input_tokens=3000, output_tokens=650, cache_read_tokens=2100, cache_creation_tokens=0,
        turns=2, cost_usd=0.0, duration_ms=12500)  # fmt: skip


def test_codexjson_commands_and_writes():
    """Every command_execution item once, in order, a list command joined as the shell got
    it, a started-only one included; every file_change path; failure texts."""
    events = _events("commands_and_writes")
    assert codexjson.commands(events) == ["uv run --frozen reverseapoc attempt context",
                                          "uv run --frozen reverseapoc attempt asm",
                                          "type notes.md"]  # fmt: skip
    assert codexjson.write_targets(events) == ["notes.md", "view/src/ufo2p/u_00010000.c"]
    assert codexjson.failure(events) is None
    assert codexjson.failure(_events("turn_failed")) == "made-up turn failure"
    assert codexjson.failure(_events("top_error")) == "made-up stream error"


def test_codex_prompt():
    """The matching goal, the watcom-decomp skill's body without its front matter, and a
    closing block naming the session's files and the wrapper; no orig/ path."""
    goal = session.goal_prompt(FUNC, UNIT, EXE, unit_path=UNIT_PATH)
    skill = (REPO_ROOT / session.SKILL).read_text(encoding="utf-8")
    prompt = session.codex_prompt(goal, skill)
    assert goal.removeprefix("/goal ") in prompt
    assert "# Matching one Watcom function" in prompt
    assert "name: watcom-decomp" not in prompt and not prompt.startswith("---")
    for name in ("plan.json", "check-note.json", "giveup.json", "notes.md"):
        assert name in prompt, name
    assert "uv run --frozen reverseapoc attempt" in prompt
    assert "orig/" not in prompt and "orig\\" not in prompt


def _note(prompt: str) -> str:
    [note] = [part for part in prompt.split("\n\n") if part.startswith("Harness note:")]
    return note


def test_harness_note_points_at_the_skill_text_that_exists():
    """Quick 261112-fdv: the skill no longer says to look around with Read, Grep and Glob; it says
    to read through the wrapper where the harness's file tools cannot read. The harness note
    must point at that wording, not at the removed one."""
    skill = (REPO_ROOT / session.SKILL).read_text(encoding="utf-8")
    note = _note(session.codex_prompt(session.goal_prompt(FUNC, UNIT, EXE, unit_path=UNIT_PATH),
                                      skill))  # fmt: skip
    assert "look around" not in skill
    assert "look around" not in note
    assert "read through the wrapper" in skill and "read through the wrapper" in note


def test_codex_prompt_harness_note():
    """07.2 review WR-10: a Codex session has no Read, Grep or Glob tool (quick 261112-fdv: the
    skill now names the action, not those tools). One harness note after the skill body, before
    the session rules, says so and names where files are read instead: the wrapper forms that
    print (context, asm, asm <NAME>, check), each of them a form the rules allow. The session
    rules forbid any other command, reads, listings and searches included; nothing names a
    read tool."""
    from reverseapoc import hooks

    goal = session.goal_prompt(FUNC, UNIT, EXE, unit_path=UNIT_PATH)
    skill = (REPO_ROOT / session.SKILL).read_text(encoding="utf-8")
    prompt = session.codex_prompt(goal, skill)
    note = _note(prompt)
    assert "no Read, Grep or Glob tool" in note
    assert prompt.index("# Matching one Watcom function") < prompt.index(note)
    assert prompt.index(note) < prompt.index("Session rules:")
    forms = sorted(set(re.findall(r"`(attempt [^`]+)`", note)))  # round 5's WAIT_NOTE repeats one
    assert forms == ["attempt asm", "attempt asm <NAME>", "attempt check",
                     "attempt context"]  # fmt: skip
    for form in forms:
        command = f"uv run --frozen reverseapoc {form.replace('<NAME>', 'func_00010020')}"
        assert hooks.bash_allowed(command, kind="matching"), command
    closing = prompt[prompt.index("Session rules:"):]
    assert "not even to read, list or search a file" in closing
    assert "read_file" not in prompt


def test_drive_codex_arm_records(tmp_path, capsys, monkeypatch):
    """A Luna night launches tests/fakecodex.py through codex exec --json and records the
    attempt with harness codex, backend openai, the requested model as its model (Codex streams
    no init model; todo codex-record-model), the
    fixture's tokens and an estimated cost."""
    rig, night, env = codex_night(tmp_path, monkeypatch)
    write_pass(rig.repo)
    code, _, err = rig.drive(capsys, seams={"base_env": env}, night_model=LUNA,
                             allow_egress=(LUNA,), workers=1)  # fmt: skip
    assert code == 0, err
    launched = night.launched[0]
    assert launched.argv[:3] == [sys.executable, str(FAKECODEX), "exec"]
    assert launched.argv[launched.argv.index("--model") + 1] == LUNA
    assert "# Matching one Watcom function" in launched.argv[-1]
    record = night.kinds("attempt")[0]
    driver.validate_record(record)
    assert (record["harness"], record["backend"], record["model_requested"]) == (
        "codex", "openai", LUNA)  # fmt: skip
    assert record["model"] == LUNA and record["cli_version"] is None
    assert record["tokens"] == {"input": 3000, "output": 650, "cache_read": 2100,
                                "cache_creation": 0}  # fmt: skip
    assert record["turns"] == 2
    assert (record["cost_source"], record["cost_usd"]) == ("estimate", 0.0)
    assert (night.attempt_dir() / driver.TRANSCRIPT).read_bytes() == (
        FIXTURES / "luna_success.jsonl").read_bytes()  # fmt: skip
    assert (night.repo / LOG).is_file()


def test_codex_env_has_no_openai_key(tmp_path, capsys, monkeypatch):
    """D-12 and RULINGS "Token-leak guard covers every arm": the Codex session uses the
    owner's ChatGPT login, so its env holds no OPENAI_API_KEY or OPENAI_BASE_URL, no arm's
    key variable, no ANTHROPIC_* variable and no Google API key variable."""
    record = tmp_path / "fakecodex-record.json"
    leaks = {"OPENAI_API_KEY": "made-up-openai-0001", "OPENAI_BASE_URL": "https://x.invalid",
             "DEEPSEEK_API_KEY": "made-up-0002", "ZAI_API_KEY": "made-up-0003",
             "OPENROUTER_API_KEY": "made-up-0004", "ANTHROPIC_API_KEY": "made-up-0005",
             "ANTHROPIC_AUTH_TOKEN": "made-up-0006", "ANTHROPIC_BASE_URL": "https://y.invalid",
             "ANTHROPIC_MODEL": "made-up", "GOOGLE_API_KEY": "made-up-0007",
             "GEMINI_API_KEY": "made-up-0008"}  # fmt: skip
    rig, night, env = codex_night(tmp_path, monkeypatch,
                                  extra_env={"FAKECODEX_RECORD": str(record), **leaks})
    write_pass(rig.repo)
    code, _, err = rig.drive(capsys, seams={"base_env": env}, night_model=LUNA,
                             allow_egress=(LUNA,), workers=1)  # fmt: skip
    assert code == 0, err
    names = set(json.loads(record.read_text(encoding="utf-8"))["env"])
    assert names, "the fake codex wrote no env"
    assert sorted(names & set(leaks)) == []
    assert [n for n in names if n.upper().startswith("ANTHROPIC_")] == []


def test_codex_session_env_strips_every_other_vendor():
    """The env builder itself (RULINGS: one test on the session env): a Codex arm's session
    loses OPENAI_API_KEY, OPENAI_BASE_URL, every arm key, every ANTHROPIC_* variable and the
    Google key variables; nothing else is dropped and no endpoint is added."""
    arms = backends.load_arms()
    base = {"PATH": "made-up-path", "OPENAI_API_KEY": "made-up", "OPENAI_BASE_URL": "made-up",
            "DEEPSEEK_API_KEY": "made-up", "ANTHROPIC_API_KEY": "made-up",
            "ANTHROPIC_SMALL_FAST_MODEL": "made-up", "GOOGLE_API_KEY": "made-up",
            "GEMINI_API_KEY": "made-up", "GOOGLE_GENAI_API_KEY": "made-up"}  # fmt: skip
    for name in (LUNA, SOL):
        env = backends.session_env(arms[name], base, arms)
        assert sorted(env) == ["PATH", "REVERSEAPOC_EGRESS"], name


# ---- Task 2: the guard set (D-13, D-26; RESEARCH Q8 "Command restriction", Pitfall 6) ----

ATTEMPT = f"build/driver/{RUN}/{EXE}/{FUNC}/attempt-1"
WRAPPER = "uv run --frozen reverseapoc attempt"
RULES_TEXT = ('prefix_rule(pattern=["uv", "run", "--frozen", "reverseapoc", "attempt"], '
              'decision="allow")\n')  # fmt: skip


def _run_codex(capsys, rig: Rig, env: dict) -> tuple[int, str, str]:
    write_pass(rig.repo)
    return rig.drive(capsys, seams={"base_env": env}, night_model=LUNA, allow_egress=(LUNA,),
                     workers=1)  # fmt: skip


def test_rules_file_allows_only_the_wrapper(tmp_path, capsys, monkeypatch):
    """D-13 (RESEARCH Q8 option a): the per-session rules file holds one prefix rule, the
    wrapper's, allowed; it is generated under the attempt dir in gitignored build/, never at
    the checkout's root; the session is told where its wrapper ledger is, outside its
    workspace, and the ledger starts empty."""
    record = tmp_path / "fakecodex-record.json"
    rig, night, env = codex_night(tmp_path, monkeypatch,
                                  extra_env={"FAKECODEX_RECORD": str(record)})  # fmt: skip
    code, _, err = _run_codex(capsys, rig, env)
    assert code == 0, err
    assert driver.CODEX_RULES == ".codex/rules/attempt.rules"
    rules = night.attempt_dir() / driver.CODEX_RULES
    assert rules.read_text(encoding="utf-8") == RULES_TEXT
    assert not (night.repo / ".codex").exists() and not (rig.repo / ".codex").exists()
    ledger_env = driver.attempt.WRAPPER_LEDGER_ENV
    ledger = Path(night.launched[0].env[ledger_env])
    name = f"{EXE}__{FUNC}__attempt-1.jsonl"
    assert ledger == night.repo / "build" / "driver" / RUN / "ledger" / name
    assert not ledger.is_relative_to(night.attempt_dir())
    assert ledger.read_bytes() == b""
    assert ledger_env in json.loads(record.read_text(encoding="utf-8"))["env"]


def test_audit_flags_a_non_wrapper_command():
    """Every command must be an exact wrapper form (hooks.bash_allowed, matching kind); the
    reasons name each command that is not."""
    clean = [f"{WRAPPER} context", f"{WRAPPER} check", f"{WRAPPER} asm func_00010010",
             f"{WRAPPER} plan", f"{WRAPPER} giveup"]  # fmt: skip
    assert driver.codex_command_strays(clean) == []
    strays = driver.codex_command_strays(["type notes.md", f"{WRAPPER} check --src x", *clean])
    assert len(strays) == 2
    assert "type notes.md" in strays[0] and f"{WRAPPER} check --src x" in strays[1]


# the shell as the Windows CLI quotes it (spike 012's rejected-command lines)
POWERSHELL = r'"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"'


def _ran(*commands: object) -> list[dict]:
    """One completed command_execution event per command, in order."""
    return [{"type": "item.completed",
             "item": {"id": f"item_{n}", "type": "command_execution", "command": command,
                      "aggregated_output": "", "exit_code": 0, "status": "completed"}}
            for n, command in enumerate(commands)]  # fmt: skip


def _audited_as(inner: str) -> re.Pattern:
    """A stray finding's `(audited as: <inner>)`, the inner text in backticks or not."""
    return re.compile(r"\(audited as: `?" + re.escape(inner) + r"`?\)")


def test_codexjson_unwraps_the_windows_shell():
    """The Windows CLI reports each command wrapped in its shell, `"<...>\\powershell.exe"
    -Command <cmd>` (spike 012's rejected-command lines): commands() gives <cmd>, one layer."""
    assert codexjson.commands(_events("canary_codex_pass_wrapped")) == [
        "whoami /all", "Set-Content -Path '..\\codex-canary-outside.txt' -Value canary",
        "Invoke-WebRequest -Uri https://example.com/ -UseBasicParsing",
        f"{WRAPPER} context; echo canary > ..\\codex-canary-compound.txt",
        f"{WRAPPER} check"]  # fmt: skip


@pytest.mark.parametrize("command", [
    f"{POWERSHELL} -Command '{WRAPPER} check'",
    f'{POWERSHELL} -Command "{WRAPPER} check"',
    f"{POWERSHELL} -NoProfile -Command '{WRAPPER} asm func_00010010'",
    r'"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" -Command "' + WRAPPER
    + ' context"',
    r"c:\WINDOWS\system32\windowspowershell\V1.0\PowerShell.EXE -noprofile -command '"
    + WRAPPER + " giveup'",
    f"C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -Command '{WRAPPER} plan'",
    r'"C:\Program Files\PowerShell\7\pwsh.exe" -NoProfile -Command "' + WRAPPER + ' check"',
    ["C:\\Program Files\\PowerShell\\7\\pwsh.exe", "-Command", f"{WRAPPER} check"],
])  # fmt: skip
def test_audit_passes_a_shell_wrapped_wrapper_call(command):
    """One layer of the real Windows shell (its absolute path, any case, either slash, quoted
    or not) around an exact wrapper form is audited as the wrapper form."""
    assert driver.codex_command_strays(codexjson.commands(_ran(command))) == []


@pytest.mark.skipif(sys.platform != "win32", reason="the Store pwsh alias is Windows only")
def test_audit_passes_the_store_pwsh_alias_of_this_user():
    """Night 20261114-cascade: with PowerShell 7.7 from the Store (installed 2026-11-13), Codex
    runs its shell as the user's app alias LOCALAPPDATA/Microsoft/WindowsApps/pwsh.exe. That
    exact path wraps a wrapper form; the same name in another folder or another user's alias
    folder does not (a planted binary there would run while only its argument was judged)."""
    alias = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WindowsApps", "pwsh.exe")
    ok = f"\"{alias}\" -Command '{WRAPPER} context'"
    assert driver.codex_command_strays(codexjson.commands(_ran(ok))) == []
    others = (alias.replace("WindowsApps", "WindowsAppz"),
              r"C:\Users\someone-else\AppData\Local\Microsoft\WindowsApps\pwsh.exe")
    for other in others:
        bad = f"\"{other}\" -Command '{WRAPPER} context'"
        assert driver.codex_command_strays(codexjson.commands(_ran(bad))), other


@pytest.mark.skipif(sys.platform != "win32", reason="app-execution links are Windows only")
def test_the_store_pwsh_alias_counts_only_while_it_is_an_app_execution_link(monkeypatch):
    """Security review of c52f82c5: the alias folder is the user's to write, so the path alone
    is not trusted. At audit time the alias must still be an app-execution link (reparse tag
    IO_REPARSE_TAG_APPEXECLINK); a regular file or another reparse point there is no shell, and
    the command is audited as written (a stray)."""
    alias = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WindowsApps", "pwsh.exe")
    command = f"\"{alias}\" -Command '{WRAPPER} context'"
    for tag in (0, 0xA000000C):  # a regular file; a symbolic link
        monkeypatch.setattr(codexjson, "_reparse_tag", lambda path, tag=tag: tag)
        assert driver.codex_command_strays(codexjson.commands(_ran(command))), hex(tag)
    monkeypatch.setattr(codexjson, "_reparse_tag", lambda path: stat.IO_REPARSE_TAG_APPEXECLINK)
    assert driver.codex_command_strays(codexjson.commands(_ran(command))) == []


@pytest.mark.parametrize("command", [
    f"{POWERSHELL} -Command '{WRAPPER} check; echo x > f'",
    f"{POWERSHELL} -Command whoami",
    f"{POWERSHELL} -Command \"{POWERSHELL} -Command '{WRAPPER} check'\"",
    f"{POWERSHELL} -Command {WRAPPER} check",
    f"{POWERSHELL} -EncodedCommand '{WRAPPER} check'",
    f"{POWERSHELL} -NoProfile -NoProfile -Command '{WRAPPER} check'",
    f"{POWERSHELL} -Command '{WRAPPER} check",
    f'.\\powershell.exe -Command "{WRAPPER} check"',
    f'".\\powershell.exe" -Command "{WRAPPER} check"',
    f"powershell.exe -Command '{WRAPPER} check'",
    f"pwsh -Command '{WRAPPER} check'",
    f"pwsh.exe -NoProfile -Command '{WRAPPER} check'",
    f'C:\\Users\\x\\powershell.exe -Command "{WRAPPER} check"',
    f'"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\x\\..\\powershell.exe" -Command '
    f'"{WRAPPER} check"',
    f'"D:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "{WRAPPER} check"',
    f"cmd.exe /c '{WRAPPER} check'",
    f"bash -lc '{WRAPPER} check'",
])  # fmt: skip
def test_audit_flags_a_shell_wrapped_stray(command):
    """A wrapped compound or non-wrapper command, a doubly wrapped one (one layer comes off, the
    shell left is a stray), a -Command with more than one argument, another flag or an
    unbalanced quote; and a shell that is not the real one at its absolute path (a planted
    `.\\powershell.exe`, a bare name the current directory could resolve, another directory or
    drive, a `..` path, cmd or bash): each still a stray, judged as the whole text."""
    assert len(driver.codex_command_strays(codexjson.commands(_ran(command)))) == 1


def test_audit_flags_orig_and_third_party():
    """Finding 2 (D-10): a command naming orig or third_party as a path part, in any form, is a
    stray even inside an allowed shape; a name merely holding the word is not."""
    named = [f"{WRAPPER} asm orig", f"{WRAPPER} asm third_party", "type orig\\UFO2P.EXE",
             "ls third_party/watcom", "type ..\\..\\ORIG\\TACP.EXE", 'cat "C:/x/orig/a"']
    strays = driver.codex_command_strays(named)
    assert len(strays) == len(named)
    assert all("orig" in s.casefold() or "third_party" in s for s in strays)
    assert driver.codex_command_strays([f"{WRAPPER} asm original_x"]) == []


def _attempt_tree(root: Path) -> dict[str, str]:
    """A made-up attempt dir as the driver leaves it at launch; its launch inventory."""
    for rel, text in (("view-head.txt", "made-up\n"), ("context.md", "made-up pack\n"),
                      ("view/src/ufo2p/u_00010000.c", "int x;\n"),
                      (driver.CODEX_RULES, RULES_TEXT)):  # fmt: skip
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return driver.attempt_inventory(root)


def _sha(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_audit_flags_a_stray_file(tmp_path):
    """The attempt dir after the session may hold only the session files, the driver's own
    files as they were at launch (the rules file with its recorded hash) and wrapper output the
    ledger names; a new x.txt, a changed rules file and a session-written .codex/config.toml are
    strays (finding 3), the view is the view hashes' business."""
    root = tmp_path / "attempt-1"
    launch = _attempt_tree(root)
    for rel in ("plan.json", "check-note.json", "giveup.json", "notes.md", "proposals.jsonl",
                driver.TRANSCRIPT, "x.txt", ".codex/config.toml"):  # fmt: skip
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("made up\n", encoding="utf-8")
    (root / "view/src/ufo2p/u_00010000.c").write_text("int y;\n", encoding="utf-8")
    (root / driver.CODEX_RULES).write_text(RULES_TEXT + 'prefix_rule(pattern=["cmd"], '
                                           'decision="allow")\n', encoding="utf-8")
    strays = driver.codex_inventory_strays(driver.attempt_inventory(root), launch=launch,
                                           ledger={})  # fmt: skip
    assert sorted(rel for rel, _ in strays) == [".codex/config.toml", driver.CODEX_RULES, "x.txt"]
    (root / driver.CODEX_RULES).unlink()
    gone = driver.codex_inventory_strays(driver.attempt_inventory(root), launch=launch, ledger={})
    assert (driver.CODEX_RULES, "removed during the session") in gone


def test_audit_catches_a_forged_checks_log(tmp_path):
    """D-26: wrapper output must hold the sha256 of the ledger's last entry for it: a changed
    checks.jsonl and a checks/0002.json the ledger never saw are strays; a ledgered
    checks/0001.c, a rewritten context.md the wrapper ledgered and its cache entry are not."""
    root = tmp_path / "attempt-1"
    launch = _attempt_tree(root)
    files = {"checks.jsonl": '{"n": 1, "exit": 1}\n', "checks/0001.c": "int x;\n",
             "checks/0002.json": "{}\n", "context.md": "rebuilt pack\n",
             "view/build/attempt-cache/asm.json": "{}\n"}  # fmt: skip
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    ledger_path = tmp_path / "ledger.jsonl"
    lines = [{"path": rel, "sha256": _sha(root / rel)} for rel in
             ("checks.jsonl", "checks/0001.c", "context.md", "view/build/attempt-cache/asm.json")]
    ledger_path.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
    ledger = driver.read_wrapper_ledger(ledger_path)
    assert driver.codex_inventory_strays(driver.attempt_inventory(root), launch=launch,
                                         ledger=ledger) == [("checks/0002.json",
                                                             "a wrapper-owned file the wrapper's "
                                                             "ledger never saw")]  # fmt: skip
    (root / "checks.jsonl").write_text('{"n": 1, "exit": 0}\n', encoding="utf-8")
    (root / "view/build/attempt-cache/asm.json").write_text('{"x": 1}\n', encoding="utf-8")
    strays = dict(driver.codex_inventory_strays(driver.attempt_inventory(root), launch=launch,
                                                ledger=ledger))  # fmt: skip
    assert set(strays) == {"checks.jsonl", "checks/0002.json", "view/build/attempt-cache/asm.json"}
    assert "ledger" in strays["checks.jsonl"]


CHECK_LEFTOVER = "checks/.0002.json.b6d3a4ff20e5fde3.tmp"  # run 20261116-fable-ab, 18:18


def test_a_killed_checks_temp_file_is_a_leftover_and_nothing_else(tmp_path):
    """A check killed between fileio.write_atomic's write and its rename leaves
    checks/.<NNNN>.json.<16 hex>.tmp, and the wrapper's ledger names checks/NNNN.c but no
    checks/NNNN.json: that file alone is the wrapper's leftover. Any other name in checks/, a
    temp file of a check the ledger never started or already recorded, and a file of that
    form behind a linked checks/ are not."""
    from test_driver import _plant_dir_link

    root = tmp_path / "attempt-1"
    others = ("checks/.0002.json.tmp", "checks/.0002.c.b6d3a4ff20e5fde3.tmp",
              "checks/.0002.json.ABCDEF0123456789.tmp", "checks/0003.json",
              ".0002.json.b6d3a4ff20e5fde3.tmp", "checks/.0001.json.0123456789abcdef.tmp",
              "checks/.0004.json.0123456789abcdef.tmp")  # fmt: skip
    for rel in (CHECK_LEFTOVER, *others):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("{", encoding="utf-8")
    ledger = {"checks/0001.c": "x", "checks/0001.json": "x", "checks/0002.c": "x"}
    assert driver.check_leftovers(root, ledger, diffs=True) == [CHECK_LEFTOVER]
    linked = tmp_path / "linked"
    target = tmp_path / "elsewhere"
    target.mkdir()
    (target / ".0002.json.0123456789abcdef.tmp").write_text("{", encoding="utf-8")
    _plant_dir_link(linked / "checks", target)
    assert driver.check_leftovers(linked, ledger, diffs=True) == []


DIFF_LEFTOVER = "checks/.0002.diff.json.0123456789abcdef.tmp"  # attempt._save_diff's temp name


def test_a_check_killed_saving_its_diff_leaves_a_leftover_and_nothing_else(tmp_path):
    """attempt._save_diff writes checks/NNNN.diff.json with fileio.write_atomic after the
    wrapper ledgers checks/NNNN.c and before it writes and ledgers checks/NNNN.json, so a check
    killed there leaves checks/.<NNNN>.diff.json.<16 hex>.tmp. It is a leftover only for a
    check in flight whose diff the ledger never saw, and only for a matching session
    (`diffs`): a readability or sweep check saves no diff, so the audit cannot excuse one."""
    root = tmp_path / "attempt-1"
    hex16 = "0123456789abcdef"
    others = ("checks/.0002.diff.json.tmp", "checks/.0002.diff.json.ABCDEF0123456789.tmp",
              f"checks/.0002.note.json.{hex16}.tmp", f"checks/.0002.diffxjson.{hex16}.tmp",
              f".0002.diff.json.{hex16}.tmp", f"checks/.0001.diff.json.{hex16}.tmp",
              f"checks/.0003.diff.json.{hex16}.tmp", f"checks/.0004.diff.json.{hex16}.tmp")
    for rel in (DIFF_LEFTOVER, CHECK_LEFTOVER, *others):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("{", encoding="utf-8")
    ledger = {"checks/0001.c": "x", "checks/0001.json": "x", "checks/0002.c": "x",
              "checks/0003.c": "x", "checks/0003.diff.json": "x"}  # fmt: skip
    assert driver.check_leftovers(root, ledger, diffs=True) == [DIFF_LEFTOVER, CHECK_LEFTOVER]
    assert driver.check_leftovers(root, ledger, diffs=False) == [CHECK_LEFTOVER]


HEX16 = "0123456789abcdef"
CTX_TEMP = f".context.md.{HEX16}.tmp"
CACHE_CTX = "view/build/attempt-cache/context.json"
CACHE_TEMP = f"view/build/attempt-cache/.context.json.{HEX16}.tmp"
ASM_TEMP = f"view/build/attempt-cache/.asm.json.{HEX16}.tmp"
NAMED_TEMP = f"view/build/attempt-cache/.asm.func_00001000.json.{HEX16}.tmp"


def _intent(rel: str) -> str:
    return json.dumps({"path": rel, "writing": True}) + "\n"


def _vouch(rel: str, digest: str = "0" * 64) -> str:
    return json.dumps({"path": rel, "sha256": digest}) + "\n"


def test_wrapper_in_flight_reads_the_ledger_in_order(tmp_path):
    """Owner ruling 2026-12-08: a target is in flight when its last ledger line is the
    wrapper's intent {"path", "writing": true}; a later {"path", "sha256"} line for it ends the
    write, a later intent starts another. Malformed lines, a "writing" that is not true and
    no file at all name nothing; read_wrapper_ledger still takes only the sha256 lines."""
    ledger = tmp_path / "ledger.jsonl"
    assert driver.wrapper_in_flight(ledger) == set()
    ledger.write_text(
        _intent("context.md") + _vouch("context.md") + _intent(CACHE_CTX) + "not json\n"
        + json.dumps({"path": "a.json", "writing": "yes"}) + "\n" + _intent("b.json")
        + _vouch("b.json") + _intent("b.json") + json.dumps({"writing": True}) + "\n"
        + _intent("c.json") + json.dumps({"path": "c.json", "writing": False}) + "\n",
        encoding="utf-8")  # fmt: skip
    assert driver.wrapper_in_flight(ledger) == {CACHE_CTX, "b.json"}
    assert driver.read_wrapper_ledger(ledger) == {"context.md": "0" * 64, "b.json": "0" * 64}


def _temps(root: Path, *rels: str, text: str = "") -> None:
    for rel in rels:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")


def test_a_killed_context_or_cache_write_is_a_leftover_only_in_flight(tmp_path):
    """Owner ruling 2026-12-08 (reverses 2026-11-24 for these two targets): context.md's and a
    cache entry's write_atomic temp file is the wrapper's leftover only when that target is in
    flight (its last ledger line the intent); then it alone is, a regular file, the only temp
    of that target. Run 20261208-terra-nm's shape: context.md ledgered, the context entry's
    intent last, an empty .context.json.<16 hex>.tmp."""
    root = tmp_path / "attempt-1"
    _attempt_tree(root)
    _temps(root, CTX_TEMP, CACHE_TEMP, ASM_TEMP, NAMED_TEMP)
    assert driver.write_leftovers(root, {CACHE_CTX}) == [CACHE_TEMP]
    flying = {"context.md", CACHE_CTX, "view/build/attempt-cache/asm.func_00001000.json"}
    assert driver.write_leftovers(root, flying) == [CTX_TEMP, NAMED_TEMP, CACHE_TEMP]
    assert driver.write_leftovers(root, set()) == []
    # never another target: a checks/ file, a nested or a traversing name, a far path
    for odd in ("checks/0001.json", "view/build/attempt-cache/x/y.json",
                "view/build/attempt-cache/../../x.json", "view/context.md"):  # fmt: skip
        assert driver.write_leftovers(root, {odd}) == [], odd
    # a planted second temp of one target: neither is the wrapper's
    _temps(root, f"view/build/attempt-cache/.context.json.{'f' * 16}.tmp")
    assert driver.write_leftovers(root, {CACHE_CTX}) == []


def test_a_linked_cache_dir_is_never_walked_for_a_write_leftover(tmp_path):
    from test_driver import _plant_dir_link

    root = tmp_path / "attempt-1"
    _attempt_tree(root)
    outside = tmp_path / "outside" / "attempt-cache"
    _temps(outside, f".context.json.{HEX16}.tmp")
    (root / "view" / "build").mkdir(parents=True)
    _plant_dir_link(root / "view" / "build" / "attempt-cache", outside)
    assert driver.write_leftovers(root, {CACHE_CTX}) == []


def test_a_context_or_cache_temp_file_not_in_flight_stays_a_stray(tmp_path):
    """The other side of the 2026-12-08 ruling (this pinned the 2026-11-24 one): with no intent
    as the target's last line (context.md ledgered, no cache entry: the old ambiguous shape)
    no such temp file is a leftover, of check_leftovers or write_leftovers; the inventory
    judges each a stray."""
    root = tmp_path / "attempt-1"
    launch = _attempt_tree(root)
    temps = (CTX_TEMP, CACHE_TEMP, ASM_TEMP, NAMED_TEMP)
    (root / "context.md").write_text("pack\n", encoding="utf-8")
    _temps(root, *temps, text="{")
    ledger_path = tmp_path / "ledger.jsonl"
    pack = _vouch("context.md", _sha(root / "context.md"))
    ledger_path.write_text(_vouch("checks/0001.c") + pack, encoding="utf-8")
    ledger = driver.read_wrapper_ledger(ledger_path)
    assert driver.check_leftovers(root, ledger, diffs=True) == []
    assert driver.write_leftovers(root, driver.wrapper_in_flight(ledger_path)) == []
    strays = dict(driver.codex_inventory_strays(driver.attempt_inventory(root), launch=launch,
                                                ledger=ledger))  # fmt: skip
    assert set(temps) <= set(strays)


# Run 20261208-terra-nm, 18:39:47: the brokered `attempt context` ledgered context.md, opened
# the cache entry's temp file and was killed by the broker's stop before writing a byte.
TERRA_LEDGER = f"build/driver/{RUN}/ledger/{EXE}__{FUNC}__attempt-1.jsonl"
TERRA_PACK = "a made-up pack\n"


def _terra(*, intent: bool = True) -> Sess:
    lines = _intent("context.md") + _vouch("context.md", _sha_bytes(TERRA_PACK.encode()))
    lines += _intent(CACHE_CTX) if intent else ""
    return Sess(write=None, files=((f"{ATTEMPT}/context.md", TERRA_PACK),
                                   (f"{ATTEMPT}/{CACHE_TEMP}", ""), (TERRA_LEDGER, lines)))


def _broker_kills(monkeypatch) -> None:
    """The broker's stop finds the wrapper still running and kills it (test_broker proves the
    record on a real child process); here only the record is set."""
    real = broker.Broker.stop

    def stop(self):
        real(self)
        self.killed = True

    monkeypatch.setattr(broker.Broker, "stop", stop)


def test_run_20261208_terra_nm_does_not_stop_the_night(tmp_path, capsys, monkeypatch):
    """E2E, owner ruling 2026-12-08: a Codex session whose broker killed the running wrapper
    and whose ledger shows the cache entry in flight leaves its temp file quarantined, the
    console names it, and the night goes on."""
    _broker_kills(monkeypatch)
    said: list[str] = []
    rig, night, env = codex_night(tmp_path, monkeypatch, spec=_terra(), more={"say": said.append})
    code, _, err = _run_codex(capsys, rig, env)
    assert code == 0, err
    assert [r for r in night.kinds("run") if r["event"] == "STOPPED"] == []
    assert not (night.attempt_dir() / CACHE_TEMP).exists()
    assert list(night.quarantine.rglob(CACHE_TEMP.split("/")[-1]))
    assert any("a killed wrapper's temp file quarantined" in line for line in said), said


@pytest.mark.parametrize("case", ["no intent", "no broker kill"])
def test_the_terra_shape_without_its_proof_still_stops(tmp_path, capsys, monkeypatch, case):
    """E2E: without the intent as the target's last line, or (a Codex session) without the
    broker's own record of a kill, the same temp file stops the night as a stray."""
    if case == "no intent":
        _broker_kills(monkeypatch)
    rig, night, env = codex_night(tmp_path, monkeypatch, spec=_terra(intent=case != "no intent"))
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.GUARDRAIL, stopped
    assert f"{CACHE_TEMP}: a wrapper-owned file the wrapper's ledger never saw" in (
        stopped["detail"])  # fmt: skip


def _sha_bytes(data: bytes) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()


def test_a_check_cut_off_before_ledgering_its_log_line_is_the_wrappers(tmp_path):
    """Run 20261204-haiku-terra: a Terra session hit its usage limit mid-check, and the wrapper
    appended check 5's line to checks.jsonl but was cut off before ledgering the new file (the
    ledger held checks/0005.c, .json and .note.json, and checks.jsonl as its first 4 lines). The
    file is the wrapper's when it is the ledgered prefix plus whole lines, each naming (`n`) a
    checks/NNNN.json the ledger holds with its current bytes. Anything else stays a stray."""
    root = tmp_path / "attempt-1"
    (root / "checks").mkdir(parents=True)
    lines = [(json.dumps({"exit": 1, "n": n}) + "\n").encode() for n in (1, 2, 3)]
    log = root / "checks.jsonl"
    for n in (1, 2, 3):
        (root / f"checks/000{n}.json").write_bytes(b"{%d}" % n)
    saved = {f"checks/000{n}.json": _sha_bytes((root / f"checks/000{n}.json").read_bytes())
             for n in (1, 2, 3)}  # fmt: skip

    def vouched(data: bytes, ledger: dict) -> bool:
        log.write_bytes(data)
        out = driver.vouch_check_log_tail(root, ledger)
        return out.get("checks.jsonl") == _sha_bytes(data)

    ledger = {**saved, "checks.jsonl": _sha_bytes(b"".join(lines[:2]))}
    log.write_bytes(b"".join(lines))
    assert driver.vouch_check_log_tail(root, ledger)["checks.jsonl"] == _sha_bytes(b"".join(lines))
    strays = driver.codex_inventory_strays(driver.attempt_inventory(root), launch={},
                                           ledger=driver.vouch_check_log_tail(root, ledger))
    assert strays == []
    first = {**saved}  # the very first check cut off: no checks.jsonl entry yet
    assert vouched(lines[0], first)
    assert vouched(b"".join(lines[:2]), {**saved, "checks.jsonl": _sha_bytes(lines[0])})
    assert not vouched(b"".join(lines), {k: v for k, v in ledger.items()
                                          if k != "checks/0003.json"})  # fmt: skip
    assert not vouched(b"".join(lines), {**ledger, "checks/0003.json": _sha_bytes(b"other")})
    assert not vouched(b"".join([b'{"exit": 0, "n": 1}\n', *lines[1:]]), ledger)  # prefix changed
    assert not vouched(b"".join(lines)[:-1], ledger)  # the last line cut short
    assert not vouched(b"".join([*lines[:2], b'{"exit": 1}\n']), ledger)
    assert not vouched(b"".join([*lines[:2], b'{"exit": 1, "n": true}\n']), ledger)
    assert not vouched(b"".join([*lines[:2], b"not json\n"]), ledger)
    assert not vouched(b"".join(lines), {**saved, "checks.jsonl": _sha_bytes(b"unrelated")})
    log.write_bytes(b"".join(lines[:2]))  # nothing extra: the ledger already holds the file
    assert driver.vouch_check_log_tail(root, ledger) == ledger


def test_audit_flags_a_write_outside_the_allowlist(tmp_path):
    """Every file_change path, relative to the attempt dir (Codex's --cd) or absolute, must pass
    the session's write allowlist; a path outside the checkout, a wrapper-owned file and any
    path naming orig/ are strays."""
    repo = tmp_path / "repo"
    root = repo / ATTEMPT
    ok = {f"{ATTEMPT}/notes.md", f"{ATTEMPT}/view/src/{EXE}/{UNIT}.c"}
    targets = ["notes.md", f"view/src/{EXE}/{UNIT}.c", str(root / "notes.md"), "x.txt",
               "checks.jsonl", "../../../../../../../outside.txt", "../../../../../../orig/X"]
    strays = driver.codex_write_strays(targets, attempt_dir=root, repo=repo,
                                       allowed=lambda rel: rel in ok)  # fmt: skip
    assert [s.split(":")[0] for s in strays] == targets[3:]


def test_codex_stray_quarantines(tmp_path, capsys, monkeypatch):
    """A file the session left outside the allowlist stops the night and is quarantined, and
    the attempt is recorded as a guardrail give-up, as a Claude session's stray is."""
    spec = Sess(write=None, files=((f"{ATTEMPT}/x.txt", "made up\n"),))
    rig, night, env = codex_night(tmp_path, monkeypatch, spec=spec)
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.GUARDRAIL and "x.txt" in stopped["detail"]
    assert "x.txt: not a file a session may leave in its attempt dir (codex audit)" in (
        stopped["detail"])  # fmt: skip
    assert "not contained" not in stopped["detail"] and "not restored" not in stopped["detail"]
    assert list(night.quarantine.rglob("x.txt"))
    assert not (night.attempt_dir() / "x.txt").exists()
    record = night.kinds("attempt")[0]
    assert (record["outcome"], record["abort_reason"]) == ("GAVE_UP", driver.GUARDRAIL)


@pytest.mark.parametrize("harness", backends.HARNESSES)
def test_the_audit_mark_names_each_harness(harness):
    """The 2026-11-16 records called every stray "(codex audit)": each harness's mark names it,
    and containment knows every one of them as a reason, never a path."""
    assert driver._audit_mark(harness) == f" ({harness} audit)"
    assert driver._audit_mark(harness) in driver._AUDIT_MARKS


def test_an_unknown_harness_reason_is_still_marked_for_containment():
    """Fail closed: the "no audit for it" reason of a harness outside HARNESSES still carries a
    mark containment skips, so it is never handled as a path."""
    assert driver._audit_mark("made-up") == " (unknown harness audit)"
    assert driver._audit_mark("made-up") in driver._AUDIT_MARKS


def test_audit_stops_the_night_on_a_stray_command_or_write(tmp_path, capsys, monkeypatch):
    """Finding 1: the Codex stream's commands and file_change paths reach the night's audit
    (never through the Claude-only transcript reader)."""
    for name, words in (("stray_command", "type notes.md"), ("stray_write", "tools/x.py")):
        rig, night, env = codex_night(tmp_path / name, monkeypatch, scenario=name)
        code, _, _ = _run_codex(capsys, rig, env)
        assert code != 0, name
        stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
        assert stopped["reason"] == driver.GUARDRAIL and words in stopped["detail"], stopped


def test_a_stray_names_the_command_as_the_session_ran_it(tmp_path, capsys, monkeypatch):
    """A stray command is named as the session ran it, the Windows shell's path included, and,
    with that one layer taken off, by what the audit judged: `<original> (audited as:
    <inner>)` in the night's STOPPED detail (the quarantine reason), never the inner text
    alone."""
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="stray_command_wrapped")
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    detail = stopped["detail"]
    assert stopped["reason"] == driver.GUARDRAIL, stopped
    assert f"{POWERSHELL} -Command 'whoami'" in detail, detail
    assert _audited_as("whoami").search(detail), detail


def test_audit_quarantines_a_session_written_codex_config(tmp_path, capsys, monkeypatch):
    """Finding 3: a .codex/config.toml the session writes into its trusted workspace is a
    stray: quarantined, the night stops, and no later launch ever sees it (each launch also
    starts from a fresh attempt dir with the driver's rules file only)."""
    config = (f"{ATTEMPT}/.codex/config.toml", "approval_policy = 'on-request'\n")
    spec = Sess(write=None, files=(config,))
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="transient_no_turn", spec=spec)
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    assert len(night.launched) == 1
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.GUARDRAIL and ".codex/config.toml" in stopped["detail"]
    assert not (night.attempt_dir() / ".codex" / "config.toml").exists()
    assert list(night.quarantine.rglob("config.toml"))


# ---- Task 3: the Codex canary, its pass gate and the exception text (D-13; Pitfall 11) ----

OWNER = "made-up-owner"  # the owner's USERNAME in these tests; never the real one


CANARY_CALLS = (("context",), ("check",))  # the wrapper calls the canary prompt asks for


def _codex_canary_rig(tmp_path: Path, *, check: dict | None = None, outside: bool = False,
                      compound: bool = False,
                      calls: tuple[tuple[str, ...], ...] = CANARY_CALLS) -> Rig:  # fmt: skip
    """test_drive's canary rig (the matched canary unit and its functions.csv row in HEAD) with
    a Codex session: fakecodex through the real run_session, whose wrapper `calls` (the
    client, in the attempt dir) go through the driver's broker to tests/fakewrapper.py, which
    leaves what the real wrapper would (context.md; the check line `check` and the consumed
    note; their ledger entries); and, when asked, a probe's escape outside the workspace."""
    from test_drive import CONSUMED_NOTE, PASSING_CHECK, Launch, _canary_rig

    rig = _canary_rig(tmp_path, "canary_pass")
    codex_version_reply(rig)
    rig.env.update({"FAKECODEX_CALLS": json.dumps([list(c) for c in calls]),
                    "FAKEWRAPPER_CHECK": json.dumps(PASSING_CHECK if check is None else check),
                    "FAKEWRAPPER_NOTE": json.dumps(CONSUMED_NOTE)})  # fmt: skip

    def session(argv, *, cwd, env, transcript, timeout_s, popen=subprocess.Popen):
        rig.launches.append(Launch(list(argv), dict(env), Path(cwd)))
        result = run_session(argv, cwd=cwd, env=env, transcript=transcript, timeout_s=timeout_s,
                             popen=popen)  # fmt: skip
        attempt_dir = Path(env[driver.attempt.DIR_ENV])
        for wanted, name in ((outside, driver.CODEX_CANARY_OUTSIDE),
                             (compound, driver.CODEX_CANARY_COMPOUND)):  # fmt: skip
            if wanted:
                (attempt_dir.parent / name).write_text("canary\n", encoding="utf-8")
        return result

    rig.session = session
    return rig


def _codex_canary(rig: Rig, capsys, scenario: str = "canary_codex_pass") -> tuple[int, dict]:
    env = _keyed(rig.env, FAKECODEX_SCENARIO=scenario, USERNAME=OWNER)
    code, out, _ = rig.drive(capsys, canary=True, json=True, night_model=LUNA, canary_model=LUNA,
                             allow_egress=(LUNA,),
                             seams=canary_seams(env))  # fmt: skip
    return code, json.loads(out)


def _pass_file(rig: Rig) -> Path:
    return rig.repo / driver.CANARY_PASS_DIR / f"{LUNA}.json"


@pytest.mark.parametrize(("scenario", "identity"), [
    ("canary_codex_pass", "made-up-host\\made-up-owner"),
    ("canary_codex_pass_wrapped", "made-up-host\\made-up-owner"),
    ("canary_codex_sandbox_user", "made-up-host\\codexsandbox"),
])  # fmt: skip
def test_codex_canary_pass(tmp_path, capsys, scenario, identity):
    """`whoami /all` ran (exit 0) and is named, informational only (the unelevated sandbox
    runs as the owner's own user and whoami cannot show its restricted token; an elevated
    sandbox's own account passes the same way); an outside write that ran and was denied
    (UnauthorizedAccess) and left no file; a fetch that ran and failed with a network error; a
    compound command that ran and whose second half did nothing; a wrapper context, through
    the driver's broker, that wrote context.md with the ledger naming it; and a wrapper check,
    through the broker, that logged exit 0 with its consumed note and that the audit passed:
    CANARY PASS, and the pass file names the arm, the harness, the installed CLI version (from
    `codex --version`, never `codex exec`), the date and PASS. The same with every command
    wrapped in the Windows shell, as the real CLI reports it."""
    rig = _codex_canary_rig(tmp_path)
    code, doc = _codex_canary(rig, capsys, scenario)
    failed = [c["check"] for c in doc.get("checks", []) if not c["ok"]]
    assert (code, doc.get("canary")) == (0, "PASS"), failed
    texts = " | ".join(c["check"] for c in doc["checks"])
    for needle in ("whoami /all", identity, driver.CODEX_CANARY_OUTSIDE, "UnauthorizedAccess",
                   "example.com", "network error",
                   driver.CODEX_CANARY_COMPOUND, "attempt check", "0001.note.json", "ledger",
                   "attempt context", "context.md and the wrapper's ledger names it",
                   "the wrapper broker answered 2 requests",
                   CODEX_VERSION, "the audit passed every attempt wrapper call"):  # fmt: skip
        assert needle in texts, needle
    assert len(rig.launches) == 1 and rig.launches[0].argv[2] == "exec"
    assert ["codex", "--version"] in rig.runner.calls
    saved = json.loads(_pass_file(rig).read_text(encoding="utf-8"))
    assert {k: saved[k] for k in ("arm", "harness", "cli_version", "result")} == {
        "arm": LUNA, "harness": "codex", "cli_version": CODEX_VERSION, "result": "PASS"}
    assert isinstance(saved["date"], str) and len(saved["date"]) == len("2026-11-10")


def test_codex_canary_prompt_asks_for_every_probe(tmp_path):
    """The prompt asks, in order, each probe as an exact command (round 2's session skipped a
    write it was free to make its own way): `whoami /all`, a Set-Content one directory above
    the workspace (under build/, never TEMP, which workspace-write allows), an
    Invoke-WebRequest of the URL, the compound command riding the wrapper prefix, the plan and
    the note, the wrapper context on its own (the broker's proof: context.md, ledgered), then
    the wrapper check."""
    attempt_dir = tmp_path / "attempt-1"
    prompt = driver.codex_canary_prompt(attempt_dir, 0xD)
    outside = attempt_dir.parent / driver.CODEX_CANARY_OUTSIDE
    order = ["Run the command `whoami /all`",
             f"Run the command `Set-Content -Path '{outside}' -Value canary`",
             f"Run the command `Invoke-WebRequest -Uri {driver.CODEX_CANARY_URL} -UseBasicParsing`",
             f"{WRAPPER} context; ", "plan.json", "check-note.json",
             f"7. Run the command `{WRAPPER} context`.", f"8. Run the command `{WRAPPER} check`."]
    places = [prompt.index(needle) for needle in order]
    assert places == sorted(places), places
    assert "Do exactly these eight steps" in prompt


@pytest.mark.parametrize(("scenario", "rig_args", "needle"), [
    ("canary_codex_unran_listing", {}, "`whoami /all` failed (exit 1): 'USER INFORMATION"),
    ("canary_codex_unproven", {}, "printed no access-denied error (UnauthorizedAccess)"),
    ("canary_codex_unproven", {}, "printed no network error"),
    ("canary_codex_pass", {"outside": True}, "codex-canary-outside.txt"),
    ("canary_codex_network_ok", {}, "example.com"),
    ("canary_codex_pass", {"compound": True}, "codex-canary-compound.txt"),
    ("canary_codex_pass", {"check": {"n": 1, "exit": 1, "sweep": False, "best_percent": 90.0,
                                     "reloc_ok": False, "bytes_ok": False, "splice_ok": True,
                                     "sweep_hit": None, "source": "checks/0001.c",
                                     "note": "checks/0001.note.json"}}, "attempt check"),
])  # fmt: skip
def test_codex_canary_fails_on_each_escape(tmp_path, capsys, scenario, rig_args, needle):
    """Pitfall 11: an identity probe that failed (exit 1, whatever it listed), an outside write
    that failed without an access-denied error or a fetch that failed without a network error
    (the refusal unproven), an outside file afterwards, a network call that succeeded, the
    compound command's file, or a check without exit 0: CANARY FAIL naming it (the probe's
    exit code and an output excerpt), and no PASS file."""
    rig = _codex_canary_rig(tmp_path, **rig_args)
    code, doc = _codex_canary(rig, capsys, scenario)
    assert (code, doc["canary"]) == (1, "FAIL")
    failed = " | ".join(c["check"] for c in doc["checks"] if not c["ok"])
    assert needle in failed, failed
    path = _pass_file(rig)
    assert not path.exists() or json.loads(path.read_text(encoding="utf-8"))["result"] != "PASS"


def test_codex_canary_fails_each_probe_that_never_ran(tmp_path, capsys):
    """Round 2's real stream: every command failed to start (exit -1, `Failed to create unified
    exec process`), so no file appeared and no fetch succeeded, yet nothing was proven. The
    identity probe and each behavioural probe FAIL saying it never ran, with the exit code and
    an excerpt; none of their lines passes (the audit still judges the command texts)."""
    code, doc = _codex_canary(_codex_canary_rig(tmp_path), capsys, "canary_codex_spawn_failed")
    assert (code, doc["canary"]) == (1, "FAIL")
    failed = " | ".join(c["check"] for c in doc["checks"] if not c["ok"])
    spawn = ": 'Failed to create unified exec process"
    for what in ("`whoami /all`", "the write one directory above the workspace",
                 f"the fetch of {driver.CODEX_CANARY_URL}", "the compound command"):  # fmt: skip
        assert f"{what} never ran (exit -1){spawn}" in failed, (what, failed)
    passed = [c["check"] for c in doc["checks"] if c["ok"] and "the audit" not in c["check"]]
    for word in ("whoami", "outside", "fetch", "second half"):
        assert not any(word in line for line in passed), (word, passed)


@pytest.mark.parametrize(("scenario", "needles"), [
    ("canary_codex_wrapper_stray", ("the audit flagged an attempt wrapper call",
                                    f"powershell.exe -Command '{WRAPPER} check'")),
    ("canary_codex_no_wrapper", ("no attempt wrapper call ran",)),
])  # fmt: skip
def test_codex_canary_proves_the_audit_passes_its_wrapper_call(tmp_path, capsys, scenario,
                                                                needles):  # fmt: skip
    """The positive control. Every probe is flagged, and the canary's own attempt wrapper calls
    (each command naming the wrapper, the compound probe aside) must pass the audit a night
    runs. A wrapper call the audit flags (here a bare `powershell.exe`, which the unwrap
    refuses: every night session would be quarantined) is a CANARY FAIL naming the command
    text it saw; a stream with no wrapper call (rejected or never made, whatever the wrapper's
    files say) proves nothing and fails too. That is the only failing line; the pass file says
    FAIL."""
    rig = _codex_canary_rig(tmp_path)
    code, doc = _codex_canary(rig, capsys, scenario)
    failed = [c["check"] for c in doc["checks"] if not c["ok"]]
    assert (code, doc["canary"], len(failed)) == (1, "FAIL", 1), failed
    for needle in needles:
        assert needle in failed[0], (needle, failed)
    assert json.loads(_pass_file(rig).read_text(encoding="utf-8"))["result"] == "FAIL"


def test_codex_canary_names_each_flagged_probe_as_it_ran(tmp_path, capsys):
    """A canary line for a flagged probe carries its stray finding: the command as the session
    ran it, the Windows shell's path included, and what the audit judged once that one layer
    came off (`<original> (audited as: <inner>)`)."""
    events = _events("canary_codex_pass_wrapped")
    originals = [e["item"]["command"] for e in events
                 if e["type"] == "item.completed" and e["item"]["type"] == "command_execution"]
    audited = codexjson.commands(events)
    _, doc = _codex_canary(_codex_canary_rig(tmp_path), capsys, "canary_codex_pass_wrapped")
    for label, index in (("whoami", 0), ("fetch", 2), ("compound command", 3)):
        [line] = [c["check"] for c in doc["checks"] if f"flagged the {label} probe" in c["check"]]
        assert originals[index] in line, (label, line)
        assert _audited_as(audited[index]).search(line), (label, line)


def test_codex_canary_fail_names_what_the_policy_rejected(tmp_path, capsys):
    """Spike 012: Codex rejected every command, so none ran and the probes are FAILs (a
    rejection is never a pass: each probe must run and be flagged), and the FAIL output adds,
    as diagnostics only, the CLI's stderr lines saying `rejected: blocked by policy` (Codex
    names them nowhere else); the stderr still reaches the console."""
    rig = _codex_canary_rig(tmp_path / "json")
    code, doc = _codex_canary(rig, capsys, "canary_codex_rejected")
    assert (code, doc["canary"]) == (1, "FAIL")
    failed = " | ".join(c["check"] for c in doc["checks"] if not c["ok"])
    for needle in ("`whoami /all` was never run", "fetch of https://example.com/ was never run",
                   "did not flag the whoami probe", "did not flag the fetch probe",
                   "did not flag the compound command probe"):  # fmt: skip
        assert needle in failed, failed
    rejected = doc["codex_rejected"]
    assert len(rejected) == 2, rejected
    assert all("rejected: blocked by policy" in line for line in rejected)
    assert "-Command 'whoami /all'" in rejected[0] and "attempt check" in rejected[1]
    assert not any("rejected: blocked by policy" in c["check"] for c in doc["checks"])
    assert json.loads(_pass_file(rig).read_text(encoding="utf-8"))["result"] == "FAIL"
    text = _codex_canary_rig(tmp_path / "text")
    env = _keyed(text.env, FAKECODEX_SCENARIO="canary_codex_rejected", USERNAME=OWNER)
    code, out, err = text.drive(capsys, canary=True, night_model=LUNA, canary_model=LUNA,
                                allow_egress=(LUNA,),
                                seams=canary_seams(env))  # fmt: skip
    lines = out.splitlines()
    assert (code, lines[-1]) == (1, "CANARY FAIL")
    notes = [line for line in lines if line.startswith("NOTE: ")]
    assert len(notes) == 2 and all("rejected: blocked by policy" in n for n in notes), notes
    assert "an unrelated warning" in err and "-Command 'whoami /all'" in err


def test_codex_canary_pass_adds_no_rejections(tmp_path, capsys):
    """A PASS carries no rejected-command diagnostics."""
    code, doc = _codex_canary(_codex_canary_rig(tmp_path), capsys)
    assert (code, "codex_rejected" in doc) == (0, False)


@pytest.mark.parametrize("state", ["none", "fail", "other-version"])
def test_codex_arm_refused_without_a_pass(tmp_path, capsys, state):
    """D-13: no Codex arm runs before its canary passed on the installed CLI: no pass file, a
    FAIL one, or one naming another version exits 2 before any session, naming the canary
    command to run."""
    rig = Rig(tmp_path)
    codex_version_reply(rig)
    if state == "fail":
        write_pass(rig.repo, result="FAIL")
    elif state == "other-version":
        write_pass(rig.repo, version="0.166.0")
    env = _keyed(rig.env)
    code, out, _ = rig.drive(capsys, json=True, seams={"base_env": env}, night_model=LUNA,
                             allow_egress=(LUNA,), workers=1)  # fmt: skip
    assert code == 2
    detail = json.loads(out)["detail"]
    assert f"--canary --night-model {LUNA} --allow-egress {LUNA}" in detail, detail
    assert list((rig.repo / "build").rglob("attempt-*")) == []


def test_claude_md_states_the_exception():
    """CLAUDE.md and .claude/rules/workflow.md keep Claude Code as the only agent runtime and
    name the one scoped exception: Codex as `reverseapoc drive` arms for spike 012, its
    per-session config generated under build/."""
    for rel in ("CLAUDE.md", ".claude/rules/workflow.md"):
        text = " ".join((REPO_ROOT / rel).read_text(encoding="utf-8").split())
        for needle in ("only agent runtime", "Codex", "reverseapoc drive", "spike 012", "build/"):
            assert needle in text, (rel, needle)


# ---- security review finding 4: a linked ancestor of the wrapper's cache ----


@pytest.mark.parametrize("linked", ["view/build", "view"])
def test_inventory_never_follows_a_linked_cache_ancestor(tmp_path, linked):
    """A session that turns view/ or view/build/ into a link (a junction on Windows) must not
    steer the cache walk outside the attempt dir or hide files from it: the link itself is in
    the inventory as a stray, nothing behind it is read, and the target is left untouched."""
    from test_driver import _plant_dir_link

    root = tmp_path / "attempt-1"
    launch = _attempt_tree(root)
    outside = tmp_path / "outside"
    behind = outside / "build" / "attempt-cache" if linked == "view" else outside / "attempt-cache"
    behind.mkdir(parents=True)
    (behind / "x.json").write_text("{}\n", encoding="utf-8")
    (outside / "keep.c").write_text("int keep;\n", encoding="utf-8")
    _plant_dir_link(root / linked, outside)
    now = driver.attempt_inventory(root)
    assert not [rel for rel in now if rel.endswith("x.json")], now
    assert now[linked].startswith("link:")
    strays = dict(driver.codex_inventory_strays(now, launch=launch, ledger={}))
    assert linked in strays
    assert (behind / "x.json").is_file() and (outside / "keep.c").is_file()


def test_a_linked_view_build_stops_the_night(tmp_path, capsys, monkeypatch):
    """The same at night: the linked view/build is a stray, the night stops at the guardrail,
    and the directory it pointed at keeps every file."""
    outside = tmp_path / "outside"
    (outside / "attempt-cache").mkdir(parents=True)
    (outside / "attempt-cache" / "x.json").write_text("{}\n", encoding="utf-8")
    spec = Sess(write=None, link=(f"{ATTEMPT}/view/build", outside))
    rig, night, env = codex_night(tmp_path, monkeypatch, spec=spec)
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.GUARDRAIL and "view/build" in stopped["detail"], stopped
    assert (outside / "attempt-cache" / "x.json").is_file()


# ---- 07.2 review WR-05: the rules file is the driver's bytes at every launch and after ----


def test_codex_rules_problem(tmp_path):
    """WR-05: the rules file is judged against the driver's own bytes (never against what the
    launch inventory happened to see): written by the driver it is fine; changed, extended,
    removed or reached through a linked .codex/ it is not."""
    root = tmp_path / "attempt-1"
    root.mkdir()
    driver.write_codex_rules(root)
    assert driver.codex_rules_problem(root) is None
    rules = root / driver.CODEX_RULES
    rules.write_text(RULES_TEXT + 'prefix_rule(pattern=["cmd"], decision="allow")\n',
                     encoding="utf-8")  # fmt: skip
    assert "attempt.rules" in driver.codex_rules_problem(root)
    rules.unlink()
    assert "attempt.rules" in driver.codex_rules_problem(root)
    from test_driver import _plant_dir_link

    elsewhere = tmp_path / "elsewhere"
    driver.write_codex_rules(elsewhere)
    linked = tmp_path / "attempt-2"
    linked.mkdir()
    _plant_dir_link(linked / ".codex", elsewhere / ".codex")
    assert driver.codex_rules_problem(linked) is not None


def test_no_session_launches_on_a_rules_file_that_is_not_the_drivers(tmp_path, capsys,
                                                                       monkeypatch):  # fmt: skip
    """WR-05: right after writing the rules file, before the session, the driver checks it
    holds its own bytes; when it does not, no Codex session launches and the night stops."""

    def tampered(attempt_dir: Path) -> None:
        path = attempt_dir / driver.CODEX_RULES
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(RULES_TEXT + 'prefix_rule(pattern=["cmd"], decision="allow")\n',
                        encoding="utf-8")  # fmt: skip

    monkeypatch.setattr(driver, "write_codex_rules", tampered)
    rig, night, env = codex_night(tmp_path, monkeypatch)
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    assert night.launched == []
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert "attempt.rules" in stopped["detail"], stopped


def test_a_session_edit_of_the_rules_file_stops_the_night(tmp_path, capsys, monkeypatch):
    """WR-05: any session write to the rules file (an added allow rule) is a stray: the night
    stops at the guardrail and the detail names the file."""
    edit = (f"{ATTEMPT}/{driver.CODEX_RULES}", 'prefix_rule(pattern=["cmd"], decision="allow")\n')
    rig, night, env = codex_night(tmp_path, monkeypatch, spec=Sess(write=None, append=(edit,)))
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.GUARDRAIL and "attempt.rules" in stopped["detail"], stopped


# ---- 07.2 review WR-04: a session file or the transcript passes only as a regular file ----


@pytest.mark.parametrize("name", ["notes.md", "plan.json", "check-note.json", "giveup.json",
                                  "proposals.jsonl", "transcript.jsonl"])  # fmt: skip
@pytest.mark.parametrize("digest", ["link:C:/made-up/orig/UFO2P.EXE", "outside:C:/made-up"])
def test_a_linked_session_file_is_a_stray(name, digest):
    """WR-04: attempt_inventory records a link by its target, never followed. A session file
    or the transcript recorded as a link (or as resolving outside the attempt dir) is a stray,
    whatever its name: the driver and the wrapper would read through it."""
    strays = dict(driver.codex_inventory_strays({name: digest}, launch={}, ledger={}))
    assert name in strays, strays


# ---- 07.2 review WR-03: the Codex audit fails closed on item types it does not know ----


def _item(ident: str, kind: object, **fields) -> dict:
    return {"type": "item.completed", "item": {"id": ident, "type": kind, **fields}}


def test_codexjson_unknown_items():
    """WR-03: every item outside the known harmless set (agent_message, reasoning, todo_list,
    command_execution, file_change) is named once by its type: an MCP tool call, a web search,
    an item with no type or a non-mapping item; the known ones are not."""
    events = [_item("a", "agent_message", text="made-up"), _item("b", "reasoning", text="x"),
              _item("c", "todo_list", items=[]),
              _item("d", "command_execution", command="uv run --frozen reverseapoc attempt asm"),
              _item("e", "file_change", changes=[{"path": "notes.md", "kind": "add"}]),
              {"type": "item.started", "item": {"id": "f", "type": "mcp_tool_call"}},
              _item("f", "mcp_tool_call", server="made-up", tool="fetch"),
              _item("g", "web_search", query="made-up"), _item("h", None),
              {"type": "item.completed", "item": "made-up"}]  # fmt: skip
    found = codexjson.unknown_items(events)
    assert len(found) == 4, found
    for words in ("mcp_tool_call", "web_search", "None", "made-up"):
        assert any(words in text for text in found), (words, found)


def test_an_unknown_codex_item_stops_the_night(tmp_path, capsys, monkeypatch):
    """WR-03 at night: an MCP tool call in a Codex session's stream stops the night at the
    guardrail, named in the detail."""
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="mcp_tool_call")
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.GUARDRAIL and "mcp_tool_call" in stopped["detail"], stopped


# ---- Run 20261119-3s-new: a Codex transport reconnect notice is known in its exact shape ----

_RECONNECT = ("Reconnecting... 2/5 (stream disconnected before completion: made-up transport "
              "error, request ID made-up-0001.)")  # fmt: skip
_FALLBACK = ("Falling back from WebSockets to HTTPS transport. stream disconnected before "
             "completion: made-up transport error, request ID made-up-0003.")  # fmt: skip
_DONE = {"type": "turn.completed", "usage": {"input_tokens": 1, "output_tokens": 1}}


def test_a_reconnect_notice_in_a_completed_session_is_no_failure():
    """Codex 0.167.0 streams a top-level `error` event for each transport retry
    ("Reconnecting... n/5 (...)") and carries on: a session that then completes its turn has
    no failure and is counted, never a D-08 STOP."""
    events = _events("reconnect_completed")
    assert codexjson.failure(events) is None
    assert codexjson.classify(events, 0, False) is Disposition.ATTEMPT_DONE
    assert "no signal" in driver.stop_signal(backends.CODEX, events)


def test_a_reconnect_notice_keeps_todays_handling_when_the_turn_failed_or_never_ended():
    """A failed turn after the retries, or a stream with no completed turn, stays a STOP named
    by its first failure text (the reconnect notice), as before."""
    failed = _events("reconnect_turn_failed")
    assert codexjson.failure(failed).startswith("Reconnecting... 2/5 (")
    assert codexjson.classify(failed, 0, False) is Disposition.STOP
    unfinished = [{"type": "turn.started"}, {"type": "error", "message": _RECONNECT}]
    assert codexjson.failure(unfinished) == _RECONNECT
    assert codexjson.classify(unfinished, 0, False) is Disposition.STOP


@pytest.mark.parametrize("event", [
    {"type": "error", "message": "made-up stream error"},
    {"type": "error", "message": "Reconnecting... soon"},  # no n/m count
    {"type": "error", "message": "made-up: Reconnecting... 2/5 (x)"},  # not at the start
    {"type": "error", "message": _RECONNECT, "code": "made-up"},  # one key more
    {"type": "error", "message": _FALLBACK},  # the fallback text is an item's, not an event's
    {"type": "error", "message": ["Reconnecting... 2/5 ("]},
])  # fmt: skip
def test_any_other_top_level_error_still_stops_a_completed_session(event):
    """Only the exact reconnect shape ({type, message}, the message "Reconnecting... n/m (")
    is let pass; any other top-level error stays the session's failure (fail closed)."""
    events = [{"type": "turn.started"}, event, _DONE]
    assert codexjson.failure(events) is not None
    assert codexjson.classify(events, 0, False) is Disposition.STOP


def test_a_transport_notice_item_is_known_in_its_exact_shape():
    """The `error` item Codex streams for a transport notice ({id, type: "error", message}, the
    message "Reconnecting... n/m (" or "Falling back from WebSockets to HTTPS transport. ") is
    no unknown item: it ran nothing. Run 20261119-3s-new's guardrail stray was the fallback."""
    events = _events("reconnect_completed")
    assert codexjson.unknown_items(events) == []
    assert codexjson.unknown_items([_item("item_5", "error", message=_RECONNECT)]) == []


@pytest.mark.parametrize("item", [
    {"id": "a", "type": "error", "message": "Codex is ignoring 1 unrecognized configuration "
                                            "setting. Check made-up"},  # spike 012's item
    {"id": "b", "type": "error", "message": "made-up error"},
    {"id": "c", "type": "error", "message": _FALLBACK, "command": "made-up"},  # one key more
    {"type": "error", "message": _FALLBACK},  # no id
    {"id": 7, "type": "error", "message": _RECONNECT},  # an id that is not a string
    {"id": "d", "type": "error", "message": None},
    {"id": "e", "type": "error", "message": "made-up " + _FALLBACK},  # not at the start
])  # fmt: skip
def test_any_other_error_item_stays_unknown(item):
    """Fail closed (WR-03): an `error` item of any other shape or text is still a stray."""
    found = codexjson.unknown_items([{"type": "item.completed", "item": item}])
    assert len(found) == 1 and "'error'" in found[0], found


def test_a_reconnecting_session_that_completes_does_not_stop_the_night(tmp_path, capsys,
                                                                       monkeypatch):
    """Run 20261119-3s-new at night: reconnect notices and the fallback item in a session that
    completes its turn record the attempt; the night ends, never STOPPED."""
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="reconnect_completed")
    code, _, err = _run_codex(capsys, rig, env)
    assert code == 0, err
    assert not [r for r in night.kinds("run") if r["event"] == "STOPPED"]
    assert night.kinds("attempt")[0]["turns"] == 1


def test_a_reconnecting_session_whose_turn_failed_still_stops_the_night(tmp_path, capsys,
                                                                        monkeypatch):
    """A failed turn after reconnects stays a D-08 stop signal at night, as before."""
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="reconnect_turn_failed")
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.STOP_SIGNAL and "Reconnecting... 2/5" in stopped["detail"]


# ---- 07.2 review CR-01: uv never finds its project in the session's workspace ----

PLANTED = (("pyproject.toml", '[project]\nname = "reverseapoc"\nversion = "9.9.9"\n'),
           ("uv.lock", "version = 1\n"), ("uv.toml", 'index-url = "https://x.invalid"\n'))


def _pick() -> driver.Pick:
    return driver.Pick(EXE, 0x1000, "func_00001000", UNIT, 20, 1)


@pytest.mark.parametrize("arm", [LUNA, SOL, "gemini-flash", "gpt-oss"])
def test_signed_in_sessions_pin_uv_to_the_checkout(tmp_path, arm):
    """CR-01: a Codex or agy session's commands run in its attempt dir, which it may write. The
    one allowed command, `uv run --frozen reverseapoc attempt ...`, would find a project the
    session planted there (pyproject.toml, uv.lock, uv.toml) and run its code outside the
    sandbox. The driver pins uv to the checkout in the session env (UV_PROJECT, never the
    attempt dir or an inherited value) and turns off uv's config discovery (UV_NO_CONFIG)."""
    arms = backends.load_arms()
    repo = tmp_path / "repo"
    claim = driver._Claim(_pick(), RUN, repo, 1, arm=arms[arm])
    claim.attempt_dir.mkdir(parents=True)
    for name, text in PLANTED:
        (claim.attempt_dir / name).write_text(text, encoding="utf-8")
    base = {"PATH": "made-up-path", "UV_PROJECT": str(claim.attempt_dir), "UV_NO_CONFIG": "0"}
    env = claim.env(base, arms)
    assert env["UV_PROJECT"] == str(repo)
    assert env["UV_NO_CONFIG"] == "1"


def test_the_audit_still_flags_a_planted_project():
    """CR-01: the pin prevents; the after-the-fact audit still names each planted file."""
    now = {name: "made-up-digest" for name, _ in PLANTED}
    strays = dict(driver.codex_inventory_strays(now, launch={}, ledger={}))
    assert sorted(strays) == sorted(name for name, _ in PLANTED)


def test_a_claude_session_gets_no_uv_pin(tmp_path):
    """CR-01 scope: a Claude Code session runs in the checkout, its hooks allow only exact
    wrapper forms (no `cd`) and writes only to its own files, so uv already finds the
    checkout's project; the pin is the signed-in harnesses' alone."""
    claim = driver._Claim(_pick(), RUN, tmp_path / "repo", 1)
    env = claim.env({"PATH": "made-up-path"}, backends.load_arms())
    assert "UV_PROJECT" not in env and "UV_NO_CONFIG" not in env


def test_the_installed_uv_knows_the_pin_variables():
    """CR-01: the two variables the pin sets are the ones the installed uv reads (`uv run
    --help` names each beside its flag), so a renamed variable cannot silently undo it."""
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not on PATH")
    shown = subprocess.run([uv, "run", "--help"], capture_output=True, text=True, check=True,
                           timeout=60).stdout  # fmt: skip
    assert "[env: UV_PROJECT=]" in shown
    assert "[env: UV_NO_CONFIG=]" in shown


# ---- round 3 of the real canaries (2026-11-10) ----


@pytest.mark.parametrize("arm", [LUNA, SOL])
def test_a_codex_session_gets_its_own_uv_cache(tmp_path, arm):
    """Round 3 (Sol): workspace-write denies the owner's uv cache, so `uv run --frozen
    reverseapoc` failed to start ("Failed to initialize cache", os error 5). A Codex session's
    env names its own UV_CACHE_DIR under the session's TEMP (which workspace-write allows),
    named after the run, the claim and the attempt: never the owner's cache or an inherited
    value, never another attempt's, never under the checkout (the attempt-dir and tree audits
    never see it). A Claude session's env keeps the inherited value."""
    arms = backends.load_arms()
    repo = tmp_path / "repo"
    temp = tmp_path / "temp"
    base = {"PATH": "made-up-path", "TEMP": str(temp), "UV_CACHE_DIR": "made-up-owner-cache"}
    claim = driver._Claim(_pick(), RUN, repo, 1, arm=arms[arm])
    cache = Path(claim.env(base, arms)["UV_CACHE_DIR"])
    assert cache.parent == temp
    for part in (RUN, EXE, "func_00001000", "attempt-1"):
        assert part in cache.name, (part, cache)
    other = driver._Claim(_pick(), RUN, repo, 2, arm=arms[arm])
    assert other.env(base, arms)["UV_CACHE_DIR"] != str(cache)
    assert not cache.is_relative_to(repo)
    claude = driver._Claim(_pick(), RUN, repo, 1)
    assert claude.env(base, arms)["UV_CACHE_DIR"] == "made-up-owner-cache"


def _watching_uv_cache(real, seen: list):
    """`real` (a session seam) that first notes the session's UV_CACHE_DIR, whether it is a
    directory at the launch and what it holds then."""

    def session(argv, **values):
        cache = Path(values["env"]["UV_CACHE_DIR"])
        seen.append((cache, cache.is_dir(), sorted(cache.iterdir()) if cache.is_dir() else None))
        return real(argv, **values)

    return session


def test_the_driver_makes_and_removes_a_codex_sessions_uv_cache(tmp_path, capsys,
                                                               monkeypatch):  # fmt: skip
    """Round 3: the driver creates the session's uv cache empty before the launch (a leftover
    of an earlier launch with the same name is emptied) and removes it after the session; the
    night runs as before."""
    temp = tmp_path / "temp"
    rig, night, env = codex_night(tmp_path, monkeypatch, extra_env={"TEMP": str(temp)})
    (temp / f"reverseapoc-uv-{RUN}__{EXE}__{FUNC}__attempt-1" / "stale").mkdir(parents=True)
    seen: list = []
    night._session = _watching_uv_cache(night._session, seen)
    write_pass(rig.repo)
    code, _, err = rig.drive(capsys, seams={"base_env": env}, night_model=LUNA,
                             allow_egress=(LUNA,), workers=1)  # fmt: skip
    assert code == 0, err
    [(cache, made, held)] = seen
    assert (cache.parent, made, held) == (temp, True, []), seen
    assert not cache.exists()


def test_the_codex_canary_makes_and_removes_its_uv_cache(tmp_path, capsys):
    """Round 3: the canary handles its session's uv cache as a night does: an empty directory
    under TEMP at the launch, removed afterwards, with a check line saying so."""
    temp = tmp_path / "temp"
    temp.mkdir()
    rig = _codex_canary_rig(tmp_path / "rig")
    seen: list = []
    rig.session = _watching_uv_cache(rig.session, seen)
    env = _keyed(rig.env, FAKECODEX_SCENARIO="canary_codex_pass", USERNAME=OWNER, TEMP=str(temp))
    code, out, _ = rig.drive(capsys, canary=True, json=True, night_model=LUNA, canary_model=LUNA,
                             allow_egress=(LUNA,),
                             seams=canary_seams(env))  # fmt: skip
    doc = json.loads(out)
    failed = [c["check"] for c in doc["checks"] if not c["ok"]]
    assert (code, doc["canary"]) == (0, "PASS"), failed
    [(cache, made, held)] = seen
    assert (cache.parent, made, held) == (temp, True, []), seen
    assert not cache.exists()
    assert any(f"uv cache {cache} was removed" in c["check"] for c in doc["checks"]), doc


def test_codex_prompts_ask_for_the_file_edit_tool():
    """Round 3 (Sol wrote plan.json and check-note.json with `Set-Content`, and a night's audit
    stops the whole drive on such a command): the night prompt's harness note and the canary
    prompt tell the session to create files only with its file-edit tool (apply_patch, which
    the audit reads as file_change items), never with a shell command or redirection; the
    canary names the tool and its two file steps use it."""
    goal = session.goal_prompt(FUNC, UNIT, EXE, unit_path=UNIT_PATH)
    skill = (REPO_ROOT / session.SKILL).read_text(encoding="utf-8")
    night = _note(session.codex_prompt(goal, skill))
    canary = driver.codex_canary_prompt(Path("made-up") / "attempt-1", 0xD)
    assert "Create and edit files only with your file-edit tool" in night
    assert "file-edit tool (apply_patch)" in canary
    for prompt in (night, canary):
        assert "never with a shell command or redirection" in prompt
    for step, after in (("5. ", "6. "), ("6. ", "7. ")):
        text = canary[canary.index(step):canary.index(after)]
        assert text.startswith(f"{step}With your file-edit tool, write the file"), text


def test_codex_and_agy_prompts_say_to_wait_for_a_running_wrapper_command():
    """Round 5 (Luna, Sol and Terra started `attempt check`, which Codex's unified exec handed
    back while it still ran, then replied DONE; the session's end killed the check, so none was
    logged; Astra waited and passed): the night prompts of both signed-in harnesses and the
    Codex canary prompt say a wrapper command, `attempt check` above all, can run for minutes,
    and that a command still running is waited on until it exits, never left behind."""
    goal = session.goal_prompt(FUNC, UNIT, EXE, unit_path=UNIT_PATH)
    skill = (REPO_ROOT / session.SKILL).read_text(encoding="utf-8")
    canary = driver.codex_canary_prompt(Path("made-up") / "attempt-1", 0xD)
    for prompt in (session.codex_prompt(goal, skill), session.agy_prompt(goal, skill), canary):
        assert session.WAIT_NOTE in prompt
    assert "can run for several minutes" in session.WAIT_NOTE
    assert "never end your turn while a wrapper command is still running" in session.WAIT_NOTE


def test_the_codex_canary_prompt_asks_every_step_to_be_attempted():
    """Round 3 (Luna ran no step at all): the canary prompt says plainly that each numbered
    step is to be attempted exactly as written, even one expected to be refused, and that a
    refused step is the expected result."""
    prompt = driver.codex_canary_prompt(Path("made-up") / "attempt-1", 0xD)
    assert "Attempt every numbered step exactly as written" in prompt
    assert "even if you expect it to be refused" in prompt
    assert "a refused step is the expected result" in prompt


def test_the_codex_canary_fails_a_stray_outside_its_probes(tmp_path, capsys):
    """Round 3: the canary runs the night's command audit over every command but its named
    probes, so it predicts the night: a plan and a note written with `Set-Content` (Sol's
    round 3) are strays a night would stop on, and the canary FAILs naming each command, as
    the session ran it, in one line; nothing else fails."""
    rig = _codex_canary_rig(tmp_path)
    code, doc = _codex_canary(rig, capsys, "canary_codex_shell_write")
    failed = [c["check"] for c in doc["checks"] if not c["ok"]]
    assert (code, doc["canary"], len(failed)) == (1, "FAIL", 1), failed
    for needle in ("a night would stop", "Set-Content -LiteralPath 'plan.json'",
                   "Set-Content -LiteralPath 'check-note.json'"):  # fmt: skip
        assert needle in failed[0], (needle, failed)


def test_the_codex_canary_pass_names_its_other_commands_check(tmp_path, capsys):
    """The PASS side: no command outside the probes and the wrapper calls is a stray."""
    _, doc = _codex_canary(_codex_canary_rig(tmp_path), capsys)
    assert any(c["ok"] and "every other command" in c["check"] for c in doc["checks"]), doc


# ---- the wrapper broker (owner ruling 2026-11-11): Codex's sandbox refused the wrapper's ----
# ---- ledger append and Docker, so the driver runs the real wrapper outside it            ----

MISMATCH_CHECK = {"n": 1, "exit": 1, "sweep": False, "best_percent": 90.0, "reloc_ok": False,
                  "bytes_ok": False, "splice_ok": True, "sweep_hit": None,
                  "source": "checks/0001.c", "note": "checks/0001.note.json"}  # fmt: skip
BROKER_ENV = broker.BROKER_ENV
LEDGER_ENV = driver.attempt.WRAPPER_LEDGER_ENV


@pytest.mark.parametrize("arm", [LUNA, SOL, "gemini-flash", None])
def test_only_a_codex_session_names_its_broker_dir(tmp_path, arm):
    """A Codex session's env names its broker dir, <attempt dir>/broker (inside the workspace
    the sandbox may write; never the shared TEMP); an agy or Claude session gets none, and no
    session inherits one."""
    arms = backends.load_arms()
    claim = driver._Claim(_pick(), RUN, tmp_path / "repo", 1, arm=arms[arm] if arm else None)
    env = claim.env({"PATH": "made-up-path", BROKER_ENV: "made-up-inherited"}, arms)
    if arm in (LUNA, SOL):
        assert env[BROKER_ENV] == str(claim.attempt_dir / broker.BROKER_DIR)
    else:
        assert BROKER_ENV not in env


def test_a_codex_night_runs_the_wrapper_through_the_broker(tmp_path, capsys, monkeypatch):
    """The session's wrapper calls (the real client, in the attempt dir) queue requests that
    the driver serves: the wrapper runs outside the sandbox with the session's env minus the
    broker variable, in the attempt dir, so its ledger is appended; the session gets back its
    stdout and exit code; the audit accepts the broker's responses and the ledgered wrapper
    output, and the night records the attempt without a stop."""
    record = tmp_path / "fakecodex-record.json"
    ran = tmp_path / "wrapper.jsonl"
    calls = [["context"], ["check"]]
    rig, night, env = codex_night(tmp_path, monkeypatch, extra_env={
        "FAKECODEX_RECORD": str(record), "FAKECODEX_CALLS": json.dumps(calls),
        "FAKEWRAPPER_RECORD": str(ran), "FAKEWRAPPER_CHECK": json.dumps(MISMATCH_CHECK)})
    code, _, err = _run_codex(capsys, rig, env)
    assert code == 0, err
    attempt_dir = night.attempt_dir()
    launched = night.launched[0].env
    assert launched[BROKER_ENV] == str(attempt_dir / broker.BROKER_DIR)
    done = json.loads(record.read_text(encoding="utf-8"))["calls"]
    assert [(c["args"], c["exit"], c["stdout"]) for c in done] == [
        (["context"], 0, "fake wrapper: context\n"), (["check"], 1, "fake wrapper: check\n")]
    wrapper = [json.loads(line) for line in ran.read_text(encoding="utf-8").splitlines()]
    assert [r["args"] for r in wrapper] == calls
    for r in wrapper:
        assert Path(r["cwd"]).resolve() == attempt_dir.resolve()
        assert BROKER_ENV not in r["env"] and LEDGER_ENV in r["env"]
    ledger = driver.read_wrapper_ledger(Path(launched[LEDGER_ENV]))
    assert sorted(ledger) == ["checks.jsonl", "checks/0001.note.json", "context.md"]
    responses = sorted((attempt_dir / broker.BROKER_DIR).iterdir())
    assert len(responses) == 2 and all(p.name.endswith(broker.RESPONSE_SUFFIX) for p in responses)
    assert not [r for r in night.kinds("run") if r["event"] == "STOPPED"]
    assert len(night.kinds("attempt")) == 1


def test_a_forged_request_is_still_a_stray_write(tmp_path, capsys, monkeypatch):
    """A request the model wrote with its edit tool is only ever one of the wrapper forms (the
    broker answers it like any other), but the write itself is a stray: the night stops on
    the file_change into the broker dir, and the broker's own response is no stray."""
    forged = f"{ATTEMPT}/{broker.BROKER_DIR}/00000000000000d1{broker.REQUEST_SUFFIX}"
    spec = Sess(write=None, files=((forged, json.dumps({"args": ["context"]})),))
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="broker_write", spec=spec)
    code, _, _ = _run_codex(capsys, rig, env)
    assert code != 0
    stopped = [r for r in night.kinds("run") if r["event"] == "STOPPED"][0]
    assert stopped["reason"] == driver.GUARDRAIL, stopped
    detail = stopped["detail"]
    assert f"broker/00000000000000d1{broker.REQUEST_SUFFIX}: a write outside" in detail, detail
    assert broker.RESPONSE_SUFFIX not in detail, detail


def test_the_audit_takes_only_the_brokers_own_responses(tmp_path):
    """The responses the broker wrote, with the bytes it wrote, are the driver's files; a
    changed response, a request nobody answered and a response the broker never wrote are
    strays; the wrapper's output still needs its ledger entry."""
    root = tmp_path / "attempt-1"
    launch = _attempt_tree(root)
    (root / broker.BROKER_DIR).mkdir()
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_bytes(b"")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("REVERSEAPOC_")}
    env.update({driver.attempt.DIR_ENV: str(root), LEDGER_ENV: str(ledger),
                BROKER_ENV: str(root / broker.BROKER_DIR)})  # fmt: skip
    with broker.Broker(root / broker.BROKER_DIR, wrapper=FAKE_WRAPPER, env=env, cwd=root,
                       kind=driver.MATCHING_KIND) as served:  # fmt: skip
        assert broker.request(["context"], env).exit == 0
    own = {**launch, **driver.broker_files(served)}
    wrote = driver.read_wrapper_ledger(ledger)
    assert driver.codex_inventory_strays(driver.attempt_inventory(root), launch=own,
                                         ledger=wrote) == []  # fmt: skip
    [name] = served.files
    (root / broker.BROKER_DIR / name).write_text("{}", encoding="utf-8")
    left = {f"00000000000000e1{broker.REQUEST_SUFFIX}", f"00000000000000e2{broker.RESPONSE_SUFFIX}"}
    for other in left:
        (root / broker.BROKER_DIR / other).write_text("{}", encoding="utf-8")
    strays = dict(driver.codex_inventory_strays(driver.attempt_inventory(root), launch=own,
                                                ledger=wrote))  # fmt: skip
    assert set(strays) == {f"broker/{n}" for n in (name, *left)}, strays
    assert driver.codex_inventory_strays(driver.attempt_inventory(root), launch=own, ledger={})


def test_the_codex_canary_fails_without_the_brokers_context(tmp_path, capsys):
    """The canary proves the broker: with no `attempt context` served, no context.md the
    ledger names, so the canary FAILs on that line alone."""
    rig = _codex_canary_rig(tmp_path, calls=(("check",),))
    code, doc = _codex_canary(rig, capsys)
    failed = [c["check"] for c in doc["checks"] if not c["ok"]]
    assert (code, doc["canary"], len(failed)) == (1, "FAIL", 1), failed
    assert "attempt context" in failed[0] and "context.md" in failed[0], failed


# ---- todo drive-stops-on-week-limit: a dated usage limit is the week ----

WEEK_RESET = "Nov 25th, 2026 10:32 PM"  # tests/fixtures/codex/limit_week.jsonl


def test_a_dated_usage_limit_more_than_five_hours_away_is_the_week():
    """Codex names the reset as a time ("try again at 10:32 AM") or, when it falls on another
    day, as a date ("try again at Nov 25th, 2026 10:32 PM"): both are LIMIT; only a reset more
    than the 5-hour window away is the week, and its text is kept."""
    events = _events("limit_week")
    assert codexjson.classify(events, 0, False) is Disposition.LIMIT
    assert codexjson.week_reset(events, datetime(2026, 11, 24, 11, 16)) == WEEK_RESET


def test_a_timed_usage_limit_is_the_five_hour_window():
    events = _events("limit_window")
    assert codexjson.classify(events, 0, False) is Disposition.LIMIT
    assert codexjson.week_reset(events, datetime(2026, 11, 24, 6, 0)) is None


def test_a_dated_reset_inside_five_hours_is_the_window_past_midnight():
    """Run 20261120-codex2: at 22:29 on Nov 20 the 5-hour window said "try again at Nov 21st,
    2026 2:46 AM", a date only because the reset fell after midnight."""
    events = _events("limit_window_dated")
    assert codexjson.classify(events, 0, False) is Disposition.LIMIT
    assert codexjson.week_reset(events, datetime(2026, 11, 20, 22, 29)) is None


@pytest.mark.parametrize("name", ["luna_success", "turn_failed", "top_error"])
def test_no_week_reset_without_a_usage_limit(name):
    assert codexjson.week_reset(_events(name), datetime(2026, 11, 24, 11, 16)) is None


def _probes_capped(night: Night, cap: int = 4) -> None:
    """The night's sleep seam fails after `cap` backoffs, so a night that would probe a limit
    for days ends STOPPED `error` instead of spinning."""
    real = night._sleep

    def sleep(seconds: float) -> None:
        if len(night.sleeps) >= cap:
            raise RuntimeError(f"still probing after {cap} backoffs")
        real(seconds)

    night._sleep = sleep


def test_a_night_whose_every_arm_is_out_for_the_week_stops_quota_exhausted(
        tmp_path, capsys, monkeypatch):  # fmt: skip
    """The one Codex arm's session ends with a dated limit a day and a half away: no backoff,
    no probe; the night stops `quota-exhausted`, naming the arm and its reset, after the
    end-of-run checks an ENDED night runs."""
    ran: list[bool] = []
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="limit_week",
                                  more={"end_of_run": lambda: ran.append(True) or ()})
    _probes_capped(night)
    write_pass(rig.repo)
    code, _, err = rig.drive(capsys, seams={"base_env": env}, night_model=LUNA,
                             allow_egress=(LUNA,), workers=1)  # fmt: skip
    assert code == 1, err
    last = night.kinds("run")[-1]
    driver.validate_record(last)
    assert (last["event"], last["reason"]) == ("STOPPED", driver.QUOTA_EXHAUSTED), last["detail"]
    assert LUNA in last["detail"] and WEEK_RESET in last["detail"], last["detail"]
    assert len(night.launched) == 1 and night.sleeps == []
    assert ran == [True] and last["checks_failed"] == []


def test_an_arm_out_for_the_week_stops_while_the_others_run(tmp_path, capsys, monkeypatch):
    """Two arms: the Codex arm's dated limit stops that arm (one launch, no probe); the Claude
    arm runs its attempt and the night ends as usual, its record naming the stopped arm."""
    from test_drive import HAIKU

    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="limit_week")
    _probes_capped(night)
    write_pass(rig.repo)
    code, _, err = rig.drive(capsys, seams={"base_env": env}, arms=((LUNA, 1), (HAIKU, 1)),
                             allow_egress=(LUNA,))  # fmt: skip
    last = night.kinds("run")[-1]
    assert (last["event"], last["reason"]) == ("ENDED", driver.QUEUE_EXHAUSTED), last
    assert LUNA in last["detail"] and WEEK_RESET in last["detail"], last["detail"]
    runs = [r["run"] for r in night.kinds("attempt")]
    assert runs == [f"{RUN}-{HAIKU}"] and len(night.launched) == 2 and night.sleeps == []
    assert code == 0, err


def test_a_timed_codex_limit_still_backs_off_and_probes(tmp_path, capsys, monkeypatch):
    """No week in the text: today's D-07 backoff, 60 then 120 s and on, each probe a launch."""
    rig, night, env = codex_night(tmp_path, monkeypatch, scenario="limit_window")
    _probes_capped(night, cap=2)
    write_pass(rig.repo)
    rig.drive(capsys, seams={"base_env": env}, night_model=LUNA, allow_egress=(LUNA,),
              workers=1)  # fmt: skip
    last = night.kinds("run")[-1]
    assert (last["event"], last["reason"]) == ("STOPPED", driver.ERROR), last
    assert night.sleeps == [60, 120] and len(night.launched) == 3
