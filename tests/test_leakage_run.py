"""`reverseapoc leakage run`: the recall probe's runner (docs/benchmarks/leakage-probe.md). Every
session here is a fake: nothing is sent to any model."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from reverseapoc import backends, cli, leakage_run, session
from reverseapoc.session import SessionResult

HAIKU = backends.Arm("claude-haiku-5-5", "claude", "anthropic", "claude-haiku-5-5", True, 10)
OPUS = backends.Arm("claude-opus-5-5", "claude", "anthropic", "claude-opus-5-5", True, 10)
PROMPTS = ("W-matched-ufo2p-0x00010010.txt", "S-matched-tacp-0x00020000.txt", "P-1.txt")


def _probe(tmp_path: Path) -> Path:
    probe = tmp_path / "probe"
    (probe / "prompts").mkdir(parents=True)
    (probe / "marker.json").write_text(json.dumps({"commit": "c" * 40, "seed": 20261118,
                                                   "positive": []}), encoding="utf-8")  # fmt: skip
    for name in PROMPTS:
        (probe / "prompts" / name).write_text(f"prompt {name}\n", encoding="utf-8")
    return probe


def _init(model: str, **over) -> dict:
    return {"type": "system", "subtype": "init", "model": model, "tools": [], "mcp_servers": [],
            "plugins": [], "claude_code_version": "2.1.311", **over}  # fmt: skip


def _result(text: str, cost: float) -> dict:
    return {"type": "result", "subtype": "success", "is_error": False, "result": text,
            "total_cost_usd": cost, "num_turns": 1, "duration_ms": 900,
            "modelUsage": {"m": {"inputTokens": 300, "outputTokens": 40,
                                 "cacheReadInputTokens": 0,
                                 "cacheCreationInputTokens": 0}}}  # fmt: skip


class _Fake:
    """A session runner: answers `UNKNOWN` at `cost`, or the events `script` gives per call."""

    def __init__(self, cost: float = 0.01, script=None):
        self.cost, self.script, self.calls = cost, script, []

    def __call__(self, argv, *, cwd, env, transcript, timeout_s):
        assert timeout_s == leakage_run.TIMEOUT_S
        self.calls.append({"argv": list(argv), "cwd": Path(cwd), "env": dict(env),
                           "listing": sorted(Path(cwd).iterdir())})  # fmt: skip
        model = argv[argv.index("--model") + 1]
        events = (self.script(len(self.calls)) if self.script
                  else [_init(model), _result("UNKNOWN", self.cost)])  # fmt: skip
        transcript.parent.mkdir(parents=True, exist_ok=True)
        transcript.write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
        return SessionResult(tuple(events), 0, False, 0, transcript)


def _records(probe: Path, arm: str) -> dict[str, dict]:
    folder = probe / leakage_run.ANSWERS / arm
    return {p.name: json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")}


def test_argv_is_one_turn_with_no_tools_no_customizations_and_a_fixed_system_prompt():
    argv = leakage_run.build_argv("the prompt", claude="claude", model="claude-fable-5-1")
    assert argv[:3] == ["claude", "-p", "the prompt"]
    pairs = {argv[i]: argv[i + 1] for i in range(3, len(argv) - 1) if argv[i].startswith("--")}
    assert pairs["--tools"] == "" and pairs["--max-turns"] == "1"
    assert pairs["--model"] == "claude-fable-5-1"
    assert pairs["--system-prompt"] == leakage_run.SYSTEM_PROMPT
    assert pairs["--output-format"] == "stream-json"
    assert {"--safe-mode", "--strict-mcp-config", "--no-session-persistence"} <= set(argv)
    assert not {"--append-system-prompt-file", "--allowedTools"} & set(argv)
    # 2026-12-11, the first Haiku call: --safe-mode left the user's plugins and three built-in
    # ones in the init, which the runner refuses. No user settings, and the built-ins off as
    # config/driver/claude-settings.json turns them off; no hook, no other key.
    assert pairs["--setting-sources"] == "project"
    settings = json.loads(pairs["--settings"])
    assert settings["enabledPlugins"] == {"agents-md@builtin": False, "telemetry@builtin": False,
                                          "plugin-authoring@builtin": False}  # fmt: skip
    assert "hooks" not in settings and settings["disableClaudeAiConnectors"] is True


def test_meta_reads_the_template_set_exe_and_start_from_the_file_name():
    assert leakage_run.prompt_meta("W-control-tacp-0x0001A2B0.txt") == {
        "template": "W", "set": "control", "exe": "tacp", "start": "0x0001A2B0"}
    assert leakage_run.prompt_meta("P-2.txt") == {
        "template": "P", "set": "positive", "exe": "", "start": "", "positive": 2}


def test_init_problems_fail_closed_on_tools_servers_plugins_and_model():
    assert leakage_run.init_problems(_init("claude-opus-5-5"), "claude-opus-5-5") == []
    assert leakage_run.init_problems(None, "claude-opus-5-5") == ["no system/init event"]
    bad = _init("claude-sonnet-5-5", tools=["Read"], mcp_servers=[{"name": "x"}], plugins=["p"])
    assert len(leakage_run.init_problems(bad, "claude-opus-5-5")) == 4


def test_run_sends_each_prompt_once_per_arm_from_an_empty_directory_outside_the_probe(
        tmp_path, monkeypatch):  # fmt: skip
    probe = _probe(tmp_path)
    monkeypatch.setenv("OVERLEAF_SESSION", "secret")
    fake = _Fake()
    result = leakage_run.run_probe(probe, [HAIKU, OPUS], max_usd=1.0, claude="claude", run=fake)
    assert (result.sent, result.skipped, result.stopped) == (6, 0, None)
    assert [c["argv"][c["argv"].index("--model") + 1] for c in fake.calls] == (
        ["claude-haiku-5-5"] * 3 + ["claude-opus-5-5"] * 3)
    assert [c["argv"][2] for c in fake.calls[:3]] == [
        f"prompt {n}\n" for n in sorted(PROMPTS)]
    for call in fake.calls:
        assert call["listing"] == []
        assert probe.resolve() not in call["cwd"].resolve().parents
        assert call["env"][backends.MAX_OUTPUT_ENV] == str(leakage_run.MAX_OUTPUT_TOKENS)
        assert "OVERLEAF_SESSION" not in call["env"]
    records = _records(probe, "claude-haiku-5-5")
    assert sorted(records) == sorted(n.replace(".txt", ".json") for n in PROMPTS)
    one = records["W-matched-ufo2p-0x00010010.json"]
    assert (one["answer"], one["cost_usd"], one["disposition"]) == ("UNKNOWN", 0.01, "attempt_done")
    assert (one["template"], one["set"], one["exe"], one["start"]) == (
        "W", "matched", "ufo2p", "0x00010010")
    assert one["commit"] == "c" * 40 and one["cli_version"] == "2.1.311"
    assert one["max_output_tokens"] == leakage_run.MAX_OUTPUT_TOKENS
    assert one["output_tokens"] == 40


def test_a_rerun_skips_answered_prompts(tmp_path):
    probe = _probe(tmp_path)
    leakage_run.run_probe(probe, [HAIKU], max_usd=1.0, claude="claude", run=_Fake())
    again = _Fake()
    result = leakage_run.run_probe(probe, [HAIKU], max_usd=1.0, claude="claude", run=again)
    assert (result.sent, result.skipped, again.calls) == (0, 3, [])


def test_the_run_stops_once_the_recorded_cost_reaches_the_budget(tmp_path):
    probe = _probe(tmp_path)
    result = leakage_run.run_probe(probe, [HAIKU, OPUS], max_usd=0.25, claude="claude",
                                   run=_Fake(cost=0.1))  # fmt: skip
    assert (result.sent, result.stopped) == (3, "budget")
    assert leakage_run.spent(probe) == pytest.approx(0.3)
    later = leakage_run.run_probe(probe, [OPUS], max_usd=0.25, claude="claude", run=_Fake())
    assert (later.sent, later.stopped) == (0, "budget")


def test_an_init_problem_stops_the_run_and_logs_no_answer(tmp_path):
    probe = _probe(tmp_path)
    fake = _Fake(script=lambda n: [_init("claude-haiku-5-5", tools=["Bash"]), _result("x", 0.02)])
    result = leakage_run.run_probe(probe, [HAIKU], max_usd=1.0, claude="claude", run=fake)
    assert (result.sent, len(fake.calls)) == (0, 1)
    assert result.stopped.startswith("init")
    assert _records(probe, "claude-haiku-5-5") == {}
    failures = (probe / leakage_run.FAILURES).read_text(encoding="utf-8").splitlines()
    assert len(failures) == 1 and json.loads(failures[0])["cost_usd"] == 0.02
    assert leakage_run.spent(probe) == pytest.approx(0.02)


def test_a_limit_stops_the_run_and_a_transient_moves_on(tmp_path):
    probe = _probe(tmp_path)
    limit = {"type": "rate_limit_event", "rate_limit_info": {"status": "rejected",
                                                             "errorCode": "rate_limit"}}
    fake = _Fake(script=lambda n: [_init("claude-haiku-5-5"), limit])
    stopped = leakage_run.run_probe(probe, [HAIKU], max_usd=1.0, claude="claude", run=fake)
    assert stopped.stopped in {"limit", "stop"} and len(fake.calls) == 1
    transient = _Fake(script=lambda n: [_init("claude-haiku-5-5")] if n == 1
                      else [_init("claude-haiku-5-5"), _result("UNKNOWN", 0.01)])  # fmt: skip
    moved = leakage_run.run_probe(probe, [HAIKU], max_usd=1.0, claude="claude", run=transient)
    assert (moved.sent, moved.stopped, len(transient.calls)) == (2, None, 3)


def test_only_claude_login_arms_run(tmp_path):
    probe = _probe(tmp_path)
    codex = backends.Arm("gpt-6.1-terra", "codex", "openai", "gpt-6.1-terra", True, 4)
    with pytest.raises(leakage_run.RunError, match="drive session kind"):
        leakage_run.run_probe(probe, [codex], max_usd=1.0, claude="claude", run=_Fake())
    with pytest.raises(leakage_run.RunError, match="marker.json"):
        leakage_run.run_probe(tmp_path / "none", [HAIKU], max_usd=1.0, claude="claude",
                              run=_Fake())  # fmt: skip


def test_cli_runs_the_named_arms_with_the_session_runner(tmp_path, monkeypatch, capsys):
    probe = _probe(tmp_path)
    fake = _Fake()
    monkeypatch.setattr(session, "run_session", fake)
    code = cli.main(["leakage", "run", "--dir", str(probe), "--arm", "claude-haiku-5-5",
                     "--max-usd", "1"])  # fmt: skip
    assert code == 0 and len(fake.calls) == 3
    assert "sent 3, skipped 0" in capsys.readouterr().out
    assert cli.main(["leakage", "run", "--dir", str(probe), "--arm", "gpt-6.1-terra",
                     "--max-usd", "1"]) == 2  # fmt: skip
