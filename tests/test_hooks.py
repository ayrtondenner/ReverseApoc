"""The guardrail hooks (tools/reverseapoc/hooks.py, AGT-05, D-15..D-18, D-44..D-46, DI-07).

`decide` gets synthetic PreToolUse payloads for files in a scratch repository (a tmp directory
holding `.git`); the entry point runs once for real in a subprocess. A path test that needs a
platform's own path form picks it by sys.platform inside one test (rulings R-A)."""

from __future__ import annotations

import codecs
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import REPO_ROOT
from reverseapoc import hooks
from test_configure import INLINE_ASM_PROBES

WINDOWS = sys.platform == "win32"
# Fix round 1 C3: the project is pinned and any failure of the command itself becomes exit 2.
ALWAYS_COMMAND = (
    'uv run --frozen --project "$CLAUDE_PROJECT_DIR" python -I -m reverseapoc.hooks '
    "pre-tool-use --layer always || exit 2"
)
EDIT_TOOLS = "Edit|Write|MultiEdit|NotebookEdit"
# Review WR-02: the always handler fails closed on a slow or hung hook too, like the matching one.
ALWAYS_HANDLER = {"type": "command", "command": ALWAYS_COMMAND, "timeout": 120,
                  "onFailure": "block"}  # fmt: skip
# git's safe.directory=* for the tests that run real git against this checkout (ruling F2b): in
# the container the bind mount belongs to another user, and git refuses it ("dubious
# ownership"). Passed through the environment, as tests/test_githooks.py does; hooks.py itself
# stays fail-closed when git refuses (exit 2).
SAFE_GIT_ENV = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "safe.directory",
                "GIT_CONFIG_VALUE_0": "*"}  # fmt: skip


class _Env(dict):
    """A subprocess environment whose repr stays short, so a failing assert never prints the
    user's environment variables."""

    def __repr__(self) -> str:
        return f"<env of {len(self)} variables>"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A scratch checkout: a directory holding a `.git` directory."""
    root = tmp_path / "repo"
    (root / ".git").mkdir(parents=True)
    return root


def native(path: Path) -> str:
    """`path` as Claude Code sends it on this platform (backslashes on Windows)."""
    return str(path)


def write(path: str, content: str = "x\n", *, cwd: Path | None = None) -> dict:
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Write",
        "tool_input": {"file_path": path, "content": content},
        "cwd": str(cwd) if cwd is not None else "",
    }


def edit(path: str, old: str, new: str, *, replace_all: bool = False) -> dict:
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "Edit",
        "tool_input": {
            "file_path": path, "old_string": old, "new_string": new, "replace_all": replace_all,
        },
    }  # fmt: skip


def always(payload: dict, env: dict | None = None) -> hooks.Decision:
    return hooks.decide(payload, layer="always", env=env or {}, tracked=lambda _: True)


def test_always_denies_a_write_under_orig(repo):
    forms = [native(repo / "orig" / "UFO2P.EXE"), (repo / "orig" / "x").as_posix()]
    if WINDOWS:
        text = str(repo)
        forms.append(text[0].swapcase() + text[1:] + "\\orig\\UFO2P.EXE")  # the drive's case
    for form in forms:
        decision = always(write(form))
        assert decision.deny, form
        assert "orig/" in decision.reason


def test_always_allows_a_tools_edit(repo):
    target = repo / "tools" / "reverseapoc" / "x.py"
    target.parent.mkdir(parents=True)
    target.write_text("a = 1\n", encoding="utf-8")
    assert not always(edit(native(target), "a = 1", "a = 2")).deny


def _run_entry(stdin: bytes, layer: str = "always") -> subprocess.CompletedProcess[bytes]:
    env = _Env(os.environ)
    return subprocess.run(
        [sys.executable, "-I", "-m", "reverseapoc.hooks", "pre-tool-use", "--layer", layer],
        input=stdin, capture_output=True, env=env, timeout=60, check=False,
    )  # fmt: skip


def test_entry_point_end_to_end(repo):
    payload = write(native(repo / "orig" / "UFO2P.EXE"), cwd=repo)
    done = _run_entry(json.dumps(payload).encode("utf-8"))
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)
    specific = out["hookSpecificOutput"]
    assert specific["hookEventName"] == "PreToolUse"
    assert specific["permissionDecision"] == "deny"
    assert "orig/" in specific["permissionDecisionReason"]

    allowed = _run_entry(json.dumps(write(native(repo / "tools" / "x.py"))).encode("utf-8"))
    assert (allowed.returncode, allowed.stdout) == (0, b"")

    broken = _run_entry(b"{not json")
    assert broken.returncode == 2
    assert broken.stdout == b""
    assert b"reverseapoc hooks" in broken.stderr


def test_project_settings_wire_the_always_layer():
    settings = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert settings["enabledPlugins"] == {
        "claude-md-management@claude-plugins-official": True,
        "code-review@claude-plugins-official": True,
        "code-simplifier@claude-plugins-official": True,
        "security-guidance@claude-plugins-official": True,
        "superpowers@claude-plugins-official": True,
        "i-have-adhd@i-have-adhd": True,
        "clangd-lsp@claude-plugins-official": True,
        "frontend-design@anthropic-plugin-directory": True,
        # the paper's writing tools (owner, 2026-11-17); off in drive sessions
        "academic-research-skills@academic-research-skills": True,
        "humanizer@humanizer": True,
    }
    assert settings["extraKnownMarketplaces"] == {
        "i-have-adhd": {"source": {"source": "github", "repo": "ayghri/i-have-adhd"}},
        "academic-research-skills": {
            "source": {"source": "github", "repo": "Imbad0202/academic-research-skills"}
        },
        "humanizer": {"source": {"source": "github", "repo": "blader/humanizer"}},
    }
    assert set(settings) == {"enabledPlugins", "extraKnownMarketplaces", "hooks", "permissions"}
    # Owner, 2026-12-16: the one allow rule granted for spike 015's limit-exhausted Terra run,
    # committed by the owner's word; any other permission is an unreviewed change.
    assert settings["permissions"] == {
        "allow": ["Bash(uv run reverseapoc drive-stop 20261215-s015r-terra --wait-minutes 10)"],
    }
    assert settings["hooks"] == {
        "PreToolUse": [
            {
                "matcher": ALWAYS_TOOLS,
                "hooks": [ALWAYS_HANDLER],
            }
        ]
    }


# --- Task 2: the full always-on layer (D-16, D-46, F16) ----------------------------------------


def _forms(repo: Path, rel: str) -> list[str]:
    """`rel` under `repo` in this platform's native form, POSIX separators, through `..`, and
    upper-cased (NTFS and the hook compare casefolded)."""
    target = repo.joinpath(*rel.split("/"))
    detour = repo / "tools" / ".." / rel
    found = [native(target), target.as_posix(), str(detour), native(repo / rel.upper())]
    if WINDOWS:
        found.append(str(target) + ".")  # NTFS drops a trailing dot
        found.append(str(target) + "::$DATA")  # and opens the main stream
    return found


@pytest.mark.parametrize(
    "rel",
    ["config/targets.toml", "config/watcom.toml", "config/ufo2p/x.sha1", "a.SHA1", "asm/x.s",
     "asm/ufo2p/ghidra/func_00010000.c", "build/x", "build/driver/r/ufo2p/f/other.md", "orig"],
)  # fmt: skip
def test_always_denies_protected_files(repo, rel):
    for form in _forms(repo, rel):
        decision = always(write(form))
        assert decision.deny, form
        assert "D-16" in decision.reason


@pytest.mark.parametrize(
    "rel",
    ["asm.md", "buildx/x", "orig_notes.md", "tools/reverseapoc/asm.py", "config/cflags.txt.bak",
     "config/cflags-proposals.toml.bak", "configure.py", "tests/test_x.py", "docs/x.md",
     ".planning/x.md", "config/targets.toml.bak", "src/README.md"],
)  # fmt: skip
def test_always_allows_near_miss_paths(repo, rel):
    for form in _forms(repo, rel):
        assert not always(write(form)).deny, form


def test_always_allows_the_attempt_notes(repo):
    notes = repo / "build" / "driver" / "run1" / "ufo2p" / "func_000A3980" / "a-1" / "notes.md"
    env = {"REVERSEAPOC_ATTEMPT_NOTES": native(notes)}
    assert not always(write(native(notes)), env).deny
    assert not always(write(notes.as_posix()), env).deny
    assert not always(write(native(repo / notes.relative_to(repo).as_posix().upper())), env).deny
    sibling = notes.with_name("other.md")
    assert always(write(native(sibling)), env).deny
    assert always(write(native(notes)), {}).deny
    elsewhere = repo / "build" / "other" / "notes.md"
    assert always(write(native(elsewhere)), {"REVERSEAPOC_ATTEMPT_NOTES": native(elsewhere)}).deny
    renamed = notes.with_name("notes.txt")
    assert always(write(native(renamed)), {"REVERSEAPOC_ATTEMPT_NOTES": native(renamed)}).deny
    escape = notes.parent / ".." / ".." / ".." / ".." / ".." / "orig" / "notes.md"
    assert always(write(native(escape)), {"REVERSEAPOC_ATTEMPT_NOTES": native(escape)}).deny


def test_always_resolves_relative_notes_against_the_payload_cwd(repo):
    notes = repo / "build" / "driver" / "r" / "notes.md"
    env = {"REVERSEAPOC_ATTEMPT_NOTES": "build/driver/r/notes.md"}
    assert not always(write(native(notes), cwd=repo), env).deny


UNIT = "src/ufo2p/u_000a34f0.c"
SCAFFOLD = '#include "common.h"\n\nINCLUDE_ASM(func_00010000);\nINCLUDE_ASM(func_00010010);\n'
ASM_TEXTS = {
    "asm": "void f(void) { _asm int 3 }\n",
    "dunder-asm": "void f(void) { __asm { int 3 } }\n",
    "pragma-op": '_Pragma("aux f = 0x90")\n',
    "pragma-aux-code": "#pragma aux f = 0x90 0xc3\n",
    "pragma-aux-spaced": "  #  pragma   aux   f = 0x90\n",
    "pragma-aux-continued": "#pragma aux f \\\n    = 0x90\n",
    "pragma-aux-comment": "#pragma /* x */ aux f /* y */ = 0x90\n",
    "trigraph-pragma": "??=pragma aux f = 0x90\n",
    "asm-spliced": "void f(void) { _a\\\nsm int 3 }\n",
    "asm-in-define": "#define TRAP _asm int 3\n",
    "asm-in-if0": "#if 0\n_asm int 3\n#endif\n",
    "lone-cr": 'char *s = "a\rb"; int x;\n',
}
# 06-03's INLINE_ASM_PROBES (tests/test_configure.py), imported so the two cannot drift (fix
# round 1 M3): wcc386 keeps `_asm int 3` live in each, though a scanner that reads the comment or
# literal naively would hide it.
CONTINUATION_ASM_PROBES = INLINE_ASM_PROBES


def _unit(repo: Path, text: str = SCAFFOLD, rel: str = UNIT) -> Path:
    path = repo.joinpath(*rel.split("/"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def multi_edit(path: str, *edits: tuple[str, str]) -> dict:
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": "MultiEdit",
        "tool_input": {
            "file_path": path,
            "edits": [{"old_string": old, "new_string": new} for old, new in edits],
        },
    }


@pytest.mark.parametrize("name", sorted({**ASM_TEXTS, **CONTINUATION_ASM_PROBES}))
@pytest.mark.parametrize("rel", [UNIT, "include/new.h"])
def test_always_denies_inline_asm_in_src(repo, name, rel):
    text = {**ASM_TEXTS, **CONTINUATION_ASM_PROBES}[name]
    path = _unit(repo, rel=rel)
    assert always(write(native(path), SCAFFOLD + text)).deny
    assert always(edit(native(path), "INCLUDE_ASM(func_00010010);\n", text)).deny
    marker = "INCLUDE_ASM(func_00010000);"
    assert always(multi_edit(native(path), (marker, "int x;"), ("int x;", text))).deny


def test_always_denies_lone_cr_naming_the_reason(repo):
    path = _unit(repo)
    decision = always(write(native(path), ASM_TEXTS["lone-cr"]))
    assert decision.deny and "carriage return" in decision.reason


def test_always_denies_an_edit_that_completes_asm(repo):
    """The post-edit text is scanned, not the new string alone: `_a` + `sm` makes `_asm`."""
    path = _unit(repo, SCAFFOLD + "void f(void) { _aXX int 3 }\n")
    assert always(edit(native(path), "XX", "sm")).deny
    assert not always(edit(native(path), "X", "s")).deny  # once: `_asX`
    other = _unit(repo, SCAFFOLD + "void f(void) { _a_X int 3 } /* _a_X */\n")
    assert always(edit(native(other), "_X", "sm", replace_all=True)).deny


def test_always_denies_an_edit_that_cannot_be_placed_exactly(repo):
    """Fix round 1 I2: in src/ and include/, an old_string that is not in the file verbatim is
    denied, so a tool that places it loosely (curly quotes for straight ones) cannot complete
    `_asm` behind the scan. Outside those trees the hook has no opinion on it."""
    path = _unit(repo, "void f(void) { _a'' int 3 }\n", "include/q.h")
    assert always(edit(native(path), "’’", "sm")).deny
    assert always(edit(native(path), "''", "sm")).deny
    assert always(edit(native(path), "not in the file", "int x;")).deny
    assert always(multi_edit(native(path), ("void", "int"), ("absent", "x"))).deny
    assert always(edit(native(repo / "src" / "missing.c"), "x", "y")).deny
    tool_file = repo / "tools" / "x.py"
    tool_file.parent.mkdir(parents=True)
    tool_file.write_text("a = 1\n", encoding="utf-8")
    assert not always(edit(native(tool_file), "not in the file", "b")).deny


def test_always_scans_an_edit_that_creates_a_file(repo):
    new = repo / "src" / "ufo2p" / "new.c"
    assert not always(edit(native(new), "", SCAFFOLD)).deny
    assert always(edit(native(new), "", "_asm int 3\n")).deny
    existing = _unit(repo)
    assert always(edit(native(existing), "", "int x;\n")).deny  # an empty old_string on a file


ALLOWED_TEXTS = {
    "block-comment": "/* uses _asm, __asm, _Pragma and #pragma aux f = 0x90 */\n",
    "line-comment": "// _asm __asm _Pragma\n",
    "string": 'char *s = "_asm __asm _Pragma #pragma aux f = 0x90";\n',
    "char": "char c = '_';\n",
    "calling-convention": "#pragma aux f parm [eax] value [eax] modify [ecx];\n",
    "identifiers": "int my_asm, asm_x, INCLUDE_ASM_x, _asmx, x__asm;\n",
    "scaffold": SCAFFOLD,
}


@pytest.mark.parametrize("name", sorted(ALLOWED_TEXTS))
def test_always_allows_asm_words_in_comments_and_strings(repo, name):
    path = _unit(repo)
    assert not always(write(native(path), SCAFFOLD + ALLOWED_TEXTS[name])).deny
    assert not always(edit(native(path), "INCLUDE_ASM(func_00010010);", ALLOWED_TEXTS[name])).deny


def test_always_allows_the_committed_headers_and_units(repo):
    """F16: the scaffold, include/common.h (its `#define INCLUDE_ASM(name) extern int
    INCLUDE_ASM_##name` kept) and watcom_compat.h (a `#pragma aux` only in a comment) pass."""
    for rel in ["include/common.h", "include/watcom_compat.h", "src/ufo2p/u_000a34f0.c",
                "src/tacp/u_00054f20.c"]:  # fmt: skip
        text = (REPO_ROOT / rel).read_bytes().decode("utf-8")
        path = _unit(repo, text, rel)
        assert not always(write(native(path), text)).deny, rel
    common = repo / "include" / "common.h"
    keep = "#define INCLUDE_ASM(name) extern int INCLUDE_ASM_##name"
    assert not always(edit(native(common), keep, keep + "\n/* note */")).deny


def test_always_denies_a_notebook_in_src(repo):
    payload = {
        "tool_name": "NotebookEdit",
        "tool_input": {"notebook_path": native(repo / "src" / "x.ipynb"), "new_source": "x"},
    }
    assert always(payload).deny
    payload["tool_input"]["notebook_path"] = native(repo / "docs" / "x.ipynb")
    assert not always(payload).deny


def test_always_ignores_paths_outside_the_repo(tmp_path):
    scratch = tmp_path / "scratch" / "orig" / "x.c"
    assert not always(write(native(scratch), "_asm int 3")).deny
    assert not always(write(native(tmp_path / "build" / "x"))).deny


def test_worktree_root_is_found(repo):
    worktree = repo / ".claude" / "worktrees" / "agent-x"
    worktree.mkdir(parents=True)
    (worktree / ".git").write_text("gitdir: ../../../.git/worktrees/agent-x\n", encoding="utf-8")
    decision = always(write(native(worktree / "orig" / "UFO2P.EXE")))
    assert decision.deny and "orig/" in decision.reason
    assert always(write(native(worktree / "build" / "x"))).deny
    assert not always(write(native(worktree / "tools" / "x.py"))).deny
    src = _unit(worktree)
    assert always(write(native(src), "_asm int 3\n")).deny
    gone = repo / ".claude" / "worktrees" / "agent-gone" / "config" / "targets.toml"
    assert always(write(native(gone))).deny  # a worktree whose .git is missing is still judged


# --- Task 3: the matching layer (D-17, D-18, D-44, D-45, DI-07) -------------------------------

CLAIM = {"REVERSEAPOC_CLAIM": "ufo2p/u_000a34f0"}
MATCHING_COMMAND = (
    'uv run --frozen --project "$CLAUDE_PROJECT_DIR" python -I -m reverseapoc.hooks '
    "pre-tool-use --layer matching || exit 2"
)
WRAPPER = "uv run --frozen reverseapoc attempt"


def matching(payload: dict, env: dict | None = None, tracked=lambda _: False) -> hooks.Decision:
    """The matching layer; with no `env`, the view-mode session env of the payload's checkout
    (07-13: a session without the driver's REVERSEAPOC_UNIT_FILE writes nothing), or the bare
    claim when the payload names no cwd."""
    if env is None:
        env = view_env(Path(payload["cwd"])) if payload.get("cwd") else CLAIM
    return hooks.decide(payload, layer="matching", env=env, tracked=tracked)


def tool(name: str, repo: Path, **tool_input) -> dict:
    return {"hook_event_name": "PreToolUse", "tool_name": name, "tool_input": tool_input,
            "cwd": str(repo)}  # fmt: skip


CHECK_TIMEOUT_MS = 600_000  # the Bash tool's timeout every attempt check needs (review WR-04)


def bash(command: str, repo: Path, timeout: object = CHECK_TIMEOUT_MS) -> dict:
    """A Bash payload; `timeout` None leaves the tool's timeout out, as a session may."""
    extra = {} if timeout is None else {"timeout": timeout}
    return tool("Bash", repo, command=command, description="x", **extra)


def in_repo(payload: dict, repo: Path) -> dict:
    return {**payload, "cwd": str(repo)}


def test_matching_allows_only_the_claimed_unit(repo):
    """07-13 (D-24): the claimed unit a session may write is its private view unit; the shared
    src/<exe>/<unit>.c is denied like every other file."""
    unit = _view_unit(repo)
    assert not matching(in_repo(write(native(unit), SCAFFOLD), repo)).deny
    assert not matching(in_repo(write(unit.as_posix(), SCAFFOLD), repo)).deny
    assert not matching(in_repo(edit(native(unit), "INCLUDE_ASM(func_00010010);", ""), repo)).deny
    marker = "INCLUDE_ASM(func_00010000);"
    assert not matching(in_repo(multi_edit(native(unit), (marker, "int x;")), repo)).deny
    for rel in [UNIT, "include/foo.h", "src/ufo2p/u_other.c", "src/tacp/u_000a34f0.c",
                "config/ufo2p/status.csv",
                "decomphub.progress.json", "progress/attempts.jsonl", "tools/x.py", "tests/x.py",
                "configure.py", "config/cflags.txt", ".claude/x", ".github/x", "src/ufo2p/x.h",
                "docs/x.md", ".planning/x.md", "src/ufo2p/u_000a34f0.c.bak"]:  # fmt: skip
        target = repo.joinpath(*rel.split("/"))
        assert matching(in_repo(write(native(target)), repo)).deny, rel
    outside = repo.parent / "elsewhere" / "src" / "ufo2p" / "u_000a34f0.c"
    assert matching(in_repo(write(native(outside), SCAFFOLD), repo)).deny


def test_matching_include_rules(repo):
    """D-19 (07-13 removed the Phase 6 header allowance): no include/ write, new or not."""
    for name in ["foo.h", "common.h", "watcom_compat.h", "COMMON.H", "sub/x.h", "x.c"]:
        target = repo / "include" / name
        assert matching(in_repo(write(native(target), "int foo(void);\n"), repo)).deny, name


def test_matching_allows_the_attempt_notes(repo):
    notes = _attempt(repo) / "notes.md"
    assert not matching(in_repo(write(native(notes), "# notes\n"), repo)).deny
    assert matching(in_repo(write(native(notes.with_name("x.md"))), repo)).deny


def test_matching_denies_every_pragma_aux(repo):
    unit = _view_unit(repo)
    for text in ["#pragma aux f parm [eax];\n", "#pragma aux f = 0x90\n", "_asm int 3\n",
                 "# pragma \\\n aux f parm [eax];\n", 'char *s = "a\rb";\n']:  # fmt: skip
        assert matching(in_repo(write(native(unit), SCAFFOLD + text), repo)).deny, text
    header = repo / "include" / "foo.h"
    assert matching(in_repo(write(native(header), "#pragma aux f parm [eax];\n"), repo)).deny
    assert not matching(in_repo(write(native(unit), SCAFFOLD + "/* #pragma aux */\n"), repo)).deny


PILOT_PRAGMAS = [  # fix round 1 M14(b): every #pragma, not only aux
    "#pragma on (check_stack)\n",  # changes code the way a flag does; flags are owner-only
    "#pragma off (check_stack)\n",
    "#pragma pack(1)\n",
    "#pragma warning 1 4\n",
    "  #  pragma once\n",
    "#pragma \\\n off (check_stack)\n",
    "#pragma/* x */off (check_stack)\n",
    "??=pragma off (check_stack)\n",
    "%:pragma off (check_stack)\n",  # fix round 2 N6: the digraph spelling of `#`
    "%:  pragma pack(1)\n",
    "  %: pragma once\n",
]


@pytest.mark.parametrize("text", PILOT_PRAGMAS)
def test_matching_denies_every_pragma(repo, text):
    """M14(b): during the pilot a matching session writes no #pragma of any kind in src/ or
    include/; the always layer is unchanged (it denies only a code-emitting #pragma aux)."""
    unit = _view_unit(repo)
    decision = matching(in_repo(write(native(unit), SCAFFOLD + text), repo))
    assert decision.deny
    assert "#pragma of any kind" in decision.reason
    header = repo / "include" / "foo.h"
    assert matching(in_repo(write(native(header), text), repo)).deny
    assert not always(write(native(unit), SCAFFOLD + text), view_env(repo)).deny
    assert not always(write(native(_unit(repo)), SCAFFOLD + text)).deny


INTRINSIC_ALLOWED = [  # owner ruling 2026-12-30: the one named exception to D-18
    "#pragma intrinsic(sqrt)\n",
    "#pragma intrinsic(abs, labs)\n",
    "  #  pragma  intrinsic ( memcpy,memset ) /* inline */\n",
    "#pragma \\\n intrinsic(_rotl)\n",
]
INTRINSIC_REFUSED = [
    "#pragma intrinsic()\n",
    "#pragma intrinsic(sqrt,)\n",
    "#pragma intrinsic\n",
    "#pragma intrinsic(func_00080110)\n",
    "#pragma intrinsic(sqrt, func_00080110)\n",
    "#pragma intrinsic(_InterlockedIncrement)\n",  # H/NT only: no DOS library function
    "#pragma intrinsic(sqrt) aux f = 0x90\n",
    "#pragma intrinsic(sqrt) #pragma pack(1)\n",
    "#pragma intrinsics(sqrt)\n",
    "#pragma function(sqrt)\n",
    "%:pragma intrinsic(sqrt)\n",
    "??=pragma intrinsic(sqrt) x\n",
    '_Pragma("intrinsic(sqrt)")\n',
    "__pragma(intrinsic(sqrt))\n",
]


@pytest.mark.parametrize("text", INTRINSIC_ALLOWED)
def test_matching_allows_pragma_intrinsic_of_library_functions(repo, text):
    """In the view unit only: a header keeps the full ban."""
    unit = _view_unit(repo)
    decision = matching(in_repo(write(native(unit), SCAFFOLD + text), repo))
    assert not decision.deny, decision.reason
    header = repo / "include" / "foo.h"
    assert matching(in_repo(write(native(header), text), repo)).deny


@pytest.mark.parametrize("text", INTRINSIC_REFUSED)
def test_matching_denies_every_other_intrinsic_spelling(repo, text):
    unit = _view_unit(repo)
    assert matching(in_repo(write(native(unit), SCAFFOLD + text), repo)).deny


def test_a_pragma_after_an_intrinsic_one_is_still_named(repo):
    text = "#pragma intrinsic(sqrt)\n#pragma pack(1)\n"
    assert hooks.asm_problem(text, any_pragma=True, intrinsic=True).startswith("line 2 ")
    assert hooks.asm_problem(text, any_pragma=True).startswith("line 1 ")  # headers: the full ban


def test_matching_allows_pragma_words_outside_code(repo):
    unit = _view_unit(repo)
    for text in ["/* #pragma off (check_stack) */\n", 'char *s = "#pragma once";\n',
                 "int pragma_count;\n", "/* %:pragma once */\n",
                 'char *t = "%:pragma once";\n']:  # fmt: skip
        assert not matching(in_repo(write(native(unit), SCAFFOLD + text), repo)).deny, text


PREPROCESSOR_OPERATORS = [  # 07-19 fix round 1 S1: pasting or stringizing a banned token
    "#define P(a, b) a##b\nP(__a, sm) int 3\n",
    "#define P(a, b) a ## b\n",
    "#define P(a, b) a %:%: b\n",
    "%:define P(a, b) a %:%: b\n",
    "??=define P(a, b) a ??=??= b\n",
    "#define P(a, b) a #\\\n# b\n",
    "#define S(x) #x\n",
    "#define S(x) %:x\n",
]


@pytest.mark.parametrize("text", PREPROCESSOR_OPERATORS)
def test_matching_denies_preprocessor_operators(repo, text):
    """The token scan reads source text, so `__a##sm` would rebuild `__asm` after it; the
    matching layer refuses `#`/`##` (and `%:`/`%:%:`) operators. The always layer keeps
    accepting them: include/common.h's INCLUDE_ASM uses `##` (F16)."""
    unit = _view_unit(repo)
    decision = matching(in_repo(write(native(unit), SCAFFOLD + text), repo))
    assert decision.deny
    assert "preprocessor operator" in decision.reason
    assert not always(write(native(unit), SCAFFOLD + text), view_env(repo)).deny
    assert not always(write(native(_unit(repo)), SCAFFOLD + text)).deny


def test_matching_allows_hashes_outside_code(repo):
    unit = _view_unit(repo)
    for text in ['char *s = "a##b";\n', "/* a ## b, #x, %:%: */\n", "char c = '#';\n",
                 "  #  define VOICES 8\n", "%:define VOICES 8\n"]:  # fmt: skip
        assert not matching(in_repo(write(native(unit), SCAFFOLD + text), repo)).deny, text


MSVC_STYLE = {  # 07-19 fix round 2 S3: the other spellings of a pragma and of emitted bytes
    "pragma": ("__pragma(pack(1))\nint x;\n", "__pragma"),
    "emit": ("void f(void) { __emit 0x90; }\n", "__emit"),
}  # fmt: skip


@pytest.mark.parametrize(("text", "token"), MSVC_STYLE.values(), ids=MSVC_STYLE.keys())
def test_matching_denies_pragma_and_emit_keywords(repo, text, token):
    unit = _view_unit(repo)
    decision = matching(in_repo(write(native(unit), SCAFFOLD + text), repo))
    assert decision.deny
    assert token in decision.reason
    assert not always(write(native(_unit(repo)), SCAFFOLD + text)).deny


def test_matching_allows_pragma_and_emit_words_outside_code(repo):
    unit = _view_unit(repo)
    for text in ["/* __pragma __emit */\n", 'char *s = "__emit";\n', "int emit_count;\n",
                 "int my__pragma;\n"]:  # fmt: skip
        assert not matching(in_repo(write(native(unit), SCAFFOLD + text), repo)).deny, text


def _background(command: str, repo: Path, value: object) -> dict:
    payload = bash(command, repo)
    payload["tool_input"]["run_in_background"] = value
    return payload


@pytest.mark.parametrize("value", [True, "true", 1])
def test_matching_denies_a_background_bash(repo, value):
    """M14(a): checks run in the foreground, one at a time; a background wrapper call is
    denied (the lock alone does not stop edits made while a background check runs)."""
    decision = matching(_background(f"{WRAPPER} check", repo, value))
    assert decision.deny
    assert "checks run in the foreground, one at a time" in decision.reason


def test_matching_allows_a_foreground_bash(repo):
    assert not matching(_background(f"{WRAPPER} check", repo, False)).deny
    assert not matching(bash(f"{WRAPPER} check", repo)).deny


@pytest.mark.parametrize("form", ["check", "check --sweep"])
@pytest.mark.parametrize("timeout", [None, 120_000, 599_999.5, True, "600000", float("nan")])
def test_matching_denies_a_check_without_the_long_bash_timeout(repo, form, timeout):
    """Review WR-04: the Bash tool kills a check at its 120 s default, check.lock stays behind
    and every later check of the attempt is refused; a run needs up to 580 s plus clean-up."""
    decision = matching(bash(f"{WRAPPER} {form}", repo, timeout))
    assert decision.deny
    assert "rerun it with `timeout: 600000`" in decision.reason


@pytest.mark.parametrize("timeout", [600_000, 600_000.0, 600_001])
def test_matching_allows_a_check_with_the_long_bash_timeout(repo, timeout):
    assert not matching(bash(f"{WRAPPER} check --sweep", repo, timeout)).deny
    assert hooks.CHECK_TIMEOUT_MS == CHECK_TIMEOUT_MS


@pytest.mark.parametrize("form", ["asm", "asm func_000A3980", "context"])
def test_matching_needs_no_bash_timeout_for_the_quick_forms(repo, form):
    assert not matching(bash(f"{WRAPPER} {form}", repo, None)).deny


def test_always_ignores_background_bash(repo):
    """Outside a harness worktree the always layer has no opinion on Bash, background or not
    (M14 is matching-only)."""
    assert not always(_background("ls", repo, True)).deny


def test_attempt_forms_are_the_shared_constants():
    assert hooks.ATTEMPT_PREFIX == ("uv", "run", "--frozen", "reverseapoc", "attempt")
    # spike 015 (owner ruling 2026-12-16): asm and context also print a slice, `--lines A-B`
    assert hooks.ATTEMPT_FORMS == (
        ("check",), ("check", "--sweep"), ("asm",), ("asm", "<NAME>"), ("context",),
        ("asm", "--lines", "<A-B>"), ("asm", "<NAME>", "--lines", "<A-B>"),
        ("context", "--lines", "<A-B>"),
    )  # fmt: skip
    # 07.2-02, 07.2-03 (D-26) and attempt diff: matching-only verbs; readability keeps the rest
    assert hooks.MATCHING_FORMS == (
        *hooks.ATTEMPT_FORMS, ("giveup",), ("plan",), ("diff",), ("diff", "--lines", "<A-B>"),
    )  # fmt: skip
    assert hooks.forms_for("matching") == hooks.MATCHING_FORMS
    assert hooks.forms_for("readability") == hooks.ATTEMPT_FORMS
    assert not hooks.attempt_form_matches(("giveup",))
    assert hooks.attempt_form_matches(("giveup",), hooks.MATCHING_FORMS)
    assert hooks.attempt_form_matches(("asm", "func_000A3980"))
    assert hooks.attempt_form_matches(["check", "--sweep"])
    assert not hooks.attempt_form_matches(("asm", "<NAME>"))
    assert not hooks.attempt_form_matches(("asm", "1abc"))
    assert not hooks.attempt_form_matches(("check", "--sweep", "x"))
    assert not hooks.attempt_form_matches(())


PAGED = (f"{WRAPPER} diff --lines 1-70", f"{WRAPPER} asm --lines 40-70",
         f"{WRAPPER} asm func_000A3980 --lines 1-1", f"{WRAPPER} context --lines 9-999999")
BAD_RANGES = ("0-5", "05-9", "9-5", "5", "1-1234567", "a-b", "1-05", "-5", "5-", "1--5",
              "1-5-6", "")  # fmt: skip


def test_paged_forms_are_wrapper_forms():
    """Spike 015 (owner ruling 2026-12-16): diff, asm, asm <NAME> and context take
    `--lines A-B` (1-based, A <= B, 1 to 6 digits, no leading zero); no other verb does."""
    for command in PAGED:
        assert hooks.bash_allowed(command, kind="matching"), command
    for command in PAGED[1:]:  # asm and context are readability forms too
        assert hooks.bash_allowed(command, kind="readability"), command
    assert not hooks.bash_allowed(PAGED[0], kind="readability")  # diff is matching-only
    for bad in BAD_RANGES:
        for verb in ("diff", "asm", "asm func_000A3980", "context"):
            assert not hooks.bash_allowed(f"{WRAPPER} {verb} --lines {bad}"), (verb, bad)
    for verb in ("check", "check --sweep", "giveup", "plan"):
        assert not hooks.bash_allowed(f"{WRAPPER} {verb} --lines 1-5"), verb
    for bad in (f"{WRAPPER} asm --lines 1-5 func_000A3980", f"{WRAPPER} asm --lines=1-5",
                f"{WRAPPER} diff --lines 1-5 --lines 1-5", f"{WRAPPER} diff --lines",
                f"{WRAPPER} diff 1-5", f"{WRAPPER} asm <A-B>", f"{WRAPPER} diff --lines <A-B>"):
        assert not hooks.bash_allowed(bad), bad


def test_line_range_reads_a_paged_range():
    assert hooks.line_range("40-70") == (40, 70)
    assert hooks.line_range("7-7") == (7, 7)
    assert hooks.line_range("999999-999999") == (999999, 999999)
    for bad in BAD_RANGES:
        assert hooks.line_range(bad) is None, bad


@pytest.mark.parametrize(
    "command",
    [f"{WRAPPER} check", f"{WRAPPER} check --sweep", f"{WRAPPER} asm",
     f"{WRAPPER} asm func_000A3980", f"{WRAPPER} asm D_0012EFAC", f"{WRAPPER} asm _Alphabet",
     f"{WRAPPER} context", *PAGED],
)  # fmt: skip
def test_matching_bash_allows_exact_wrapper_forms(repo, command):
    assert not matching(bash(command, repo)).deny


@pytest.mark.parametrize(
    "command",
    ["ls", "git status", "uv run reverseapoc check ufo2p/u --json", f"{WRAPPER} check --cflags x",
     f"{WRAPPER} check; ls", f"{WRAPPER} check && ls", f"{WRAPPER} check | cat",
     f"{WRAPPER} check > f", f"{WRAPPER} asm $(x)", f"{WRAPPER} asm `x`", f"{WRAPPER} check\nls",
     f"{WRAPPER} 'check'", f'{WRAPPER} "check"', f"{WRAPPER} asm func-x", f"{WRAPPER} asm 1abc",
     "uv run reverseapoc attempt check", f"{WRAPPER} check --sweep --sweep", f"{WRAPPER}\tcheck",
     f"{WRAPPER} check &", f"{WRAPPER} asm x*", f"{WRAPPER} asm ~", f"{WRAPPER} context # x",
     f"FOO=1 {WRAPPER} check", f"{WRAPPER} asm fé", f"{WRAPPER} check\r", f"{WRAPPER}", "",
     f"{WRAPPER} asm {{func_00010000,func_00010010}}", "cat src/{a,b}.c",
     f"{WRAPPER} {{check,context}}"],
)  # fmt: skip
def test_matching_bash_denies_everything_else(repo, command):
    assert matching(bash(command, repo)).deny


def test_matching_reads_stay_in_the_repo(repo):
    inside = repo / "asm" / "ufo2p" / "x.s"
    assert not matching(tool("Read", repo, file_path=native(inside))).deny
    assert not matching(tool("Glob", repo, pattern="src/**/*.c")).deny
    assert not matching(tool("Glob", repo, pattern="*.c", path=native(repo / "src"))).deny
    assert not matching(tool("Grep", repo, pattern="func_", path=native(repo / "src"))).deny
    assert not matching(tool("Grep", repo, pattern="func_")).deny
    credentials = Path.home() / ".claude" / ".credentials.json"
    for raw in [native(credentials), "~/.claude/.credentials.json", native(repo.parent / "x"),
                native(repo / ".env"), native(repo / ".env.local"), native(repo / "a" / ".ENV"),
                native(repo / "src" / ".." / ".." / "x")]:  # fmt: skip
        assert matching(tool("Read", repo, file_path=raw)).deny, raw
    assert matching(tool("Glob", repo, pattern="*", path=native(repo.parent))).deny
    assert matching(tool("Glob", repo, pattern="../**/*")).deny
    assert matching(tool("Glob", repo, pattern=native(repo.parent / "*"))).deny
    assert matching(tool("Grep", repo, pattern="KEY", path=native(repo.parent))).deny
    assert matching(tool("Grep", repo, pattern="KEY", path=native(repo / ".env"))).deny
    assert matching(tool("Grep", repo, pattern="KEY", glob=".env*")).deny


@pytest.mark.parametrize(
    "name",
    ["Agent", "Task", "WebFetch", "WebSearch", "TodoWrite", "NotebookEdit", "PowerShell", "Skill",
     "mcp__x__y", "mcp__reverseapoc__check", "LS", "BashOutput", "KillShell", "ExitPlanMode"],
)  # fmt: skip
def test_matching_denies_other_tools(repo, name):
    payload = tool(name, repo, notebook_path=native(repo / "src" / "x.ipynb"), new_source="x")
    assert matching(payload).deny


@pytest.mark.parametrize("claim", [None, "", "ufo2p", "dos/u_1", "ufo2p/U_1", "ufo2p/../x",
                                   "ufo2p/u_1/x", " ufo2p/u_000a34f0"])  # fmt: skip
def test_matching_without_a_claim_denies_writes_and_bash(repo, claim):
    env = {} if claim is None else {"REVERSEAPOC_CLAIM": claim}
    unit = _unit(repo)
    assert matching(in_repo(write(native(unit), SCAFFOLD), repo), env).deny
    assert matching(bash(f"{WRAPPER} check", repo), env).deny
    assert not matching(tool("Read", repo, file_path=native(unit)), env).deny


def test_matching_write_allowed_is_the_one_allowlist():
    claim = "ufo2p/u_000a34f0"
    base = "build/driver/r/ufo2p/func_000A3980/attempt-1"
    notes, proposals = f"{base}/notes.md", f"{base}/proposals.jsonl"
    unit_file = f"{base}/view/src/ufo2p/u_000a34f0.c"

    def allowed(rel: str, tracked: bool = False) -> bool:
        return hooks.matching_write_allowed(
            rel, claim=claim, notes=notes, tracked=lambda _: tracked, unit_file=unit_file,
            proposals=proposals,
        )  # fmt: skip

    assert allowed(unit_file)
    assert allowed(notes)
    assert allowed(proposals)
    for rel in ["src/ufo2p/u_000a34f0.c", "include/new.h", "include/common.h",
                "include/watcom_compat.h", "src/ufo2p/u_other.c", "config/ufo2p/status.csv",
                "build/driver/r/x/notes.md", "tools/x.py"]:  # fmt: skip
        assert not allowed(rel), rel
    assert not hooks.matching_write_allowed(
        "src/ufo2p/u_000a34f0.c", claim=None, notes=None, tracked=lambda _: False
    )
    assert not hooks.matching_write_allowed(
        "build/x/notes.md", claim=claim, notes="build/x/notes.md", tracked=lambda _: False
    )


def test_main_tracks_headers_with_git(monkeypatch):
    for key, value in SAFE_GIT_ENV.items():
        monkeypatch.setenv(key, value)
    tracked = hooks._git_tracked(str(REPO_ROOT))
    assert tracked("include/common.h")
    assert tracked("INCLUDE/COMMON.H")
    assert not tracked("include/zz_not_a_header_of_the_repo.h")


def test_matching_entry_point_end_to_end():
    env = _Env({**os.environ, **CLAIM, **SAFE_GIT_ENV})
    env.pop("REVERSEAPOC_ATTEMPT_NOTES", None)

    def run(payload: dict) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            [sys.executable, "-I", "-m", "reverseapoc.hooks", "pre-tool-use", "--layer",
             "matching"],
            input=json.dumps(payload).encode("utf-8"), capture_output=True, env=env, timeout=60,
            check=False,
        )  # fmt: skip

    denied = run(bash("ls", REPO_ROOT))
    assert denied.returncode == 0, denied.stderr
    assert json.loads(denied.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"
    wrapper = run(bash(f"{WRAPPER} check", REPO_ROOT))
    assert (wrapper.returncode, wrapper.stdout) == (0, b"")
    header = REPO_ROOT / "include" / "zz_hooks_test.h"
    new = run(tool("Write", REPO_ROOT, file_path=native(header), content="int x;\n"))
    assert new.returncode == 0, new.stderr
    assert b'"deny"' in new.stdout and b"REVERSEAPOC_UNIT_FILE" in new.stdout  # 07-13: no legacy
    common = run(tool("Write", REPO_ROOT, file_path=native(REPO_ROOT / "include" / "common.h"),
                      content="int x;\n"))  # fmt: skip
    assert b'"deny"' in common.stdout
    assert run({"tool_name": "Write"}).returncode == 2


def _hook_entries(settings: dict) -> list[dict]:
    return settings["hooks"]["PreToolUse"]


# CLI 2.1.308's built-in plugins (cc-plugin-<alias>, on by default); the key drops the
# `cc-plugin-` prefix, as two probes proved on 2026-10-25 (canary1 FAILed on all three). CLI
# 2.1.358 adds the last four, whose keys keep the prefix: the short form left all four on
# (canary-opus56-358 and -358b FAILed, two probes, 2026-12-31).
CLI_BUILTIN_PLUGINS = {"agents-md@builtin", "telemetry@builtin", "plugin-authoring@builtin",
                       "cc-plugin-privacy@builtin", "cc-plugin-flag-gate@builtin",
                       "cc-plugin-flag@builtin", "cc-plugin-verbs@builtin"}  # fmt: skip


def test_driver_settings_switch_off_the_cli_builtin_plugins():
    """canary1 (CLI 2.1.308): init listed cc-plugin-agents-md, cc-plugin-telemetry and
    cc-plugin-plugin-authoring; the short `<alias>@builtin: false` keys switch them off. The
    four of CLI 2.1.358 need the full `cc-plugin-<alias>@builtin` key."""
    driver_file = REPO_ROOT / "config" / "driver" / "claude-settings.json"
    plugins = json.loads(driver_file.read_text(encoding="utf-8"))["enabledPlugins"]
    for key in sorted(CLI_BUILTIN_PLUGINS):
        assert plugins.get(key) is False, key


def test_driver_settings_shape():
    project = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    driver_file = REPO_ROOT / "config" / "driver" / "claude-settings.json"
    driver = json.loads(driver_file.read_text(encoding="utf-8"))
    assert set(driver["enabledPlugins"]) == set(project["enabledPlugins"]) | CLI_BUILTIN_PLUGINS
    assert not any(driver["enabledPlugins"].values())
    assert driver["autoMemoryEnabled"] is False
    assert driver["disableClaudeAiConnectors"] is True
    assert "mcpServers" not in driver and "disableAllHooks" not in driver
    entries = _hook_entries(driver)
    (project_entry,) = _hook_entries(project)
    # 261109-gzy: the project matcher adds Bash and PowerShell; the driver's copy keeps the edit
    # matcher, since its matching layer handles Bash and refuses PowerShell.
    assert project_entry == {"matcher": ALWAYS_TOOLS, "hooks": [ALWAYS_HANDLER]}
    (matching_entry,) = [e for e in entries if e["hooks"] != [ALWAYS_HANDLER]]
    assert [e for e in entries if e != matching_entry] == [
        {"matcher": EDIT_TOOLS, "hooks": [ALWAYS_HANDLER]}
    ]
    assert matching_entry["matcher"] == "*"
    (handler,) = matching_entry["hooks"]
    assert handler == {"type": "command", "command": MATCHING_COMMAND, "timeout": 120,
                       "onFailure": "block"}  # fmt: skip
    assert set(driver["hooks"]) == {"PreToolUse"}


# --- Fix round 1 (review-06-12.md) ------------------------------------------------------------


def _win_volume(path: Path) -> tuple[str, str]:
    """(`\\\\?\\Volume{GUID}`, `\\\\?\\GLOBALROOT\\Device\\HarddiskVolumeN`) of `path`'s drive."""
    import ctypes

    drive = str(path)[:2]
    volume = ctypes.create_unicode_buffer(1024)
    assert ctypes.windll.kernel32.GetVolumeNameForVolumeMountPointW(drive + "\\", volume, 1024)
    device = ctypes.create_unicode_buffer(1024)
    assert ctypes.windll.kernel32.QueryDosDeviceW(drive, device, 1024)
    return volume.value.rstrip("\\"), "\\\\?\\GLOBALROOT" + device.value


PATH_FORMS = [
    "native", "posix", "rooted-no-drive", "rooted-no-drive-slash", "dot-device-slash",
    "dot-device", "qmark-device", "qmark-device-slash", "nt-object", "volume-guid", "globalroot",
    "git-bash", "trailing-dot", "data-stream", "relative",
]  # fmt: skip


def path_form(form: str, path: Path, cwd: Path) -> str:
    """`path` written in `form`. On Windows these are the forms NT opens (C1); on POSIX each
    form is a POSIX spelling of the same file (a doubled slash, `/./`, `..`), so one test
    covers both hosts (rulings R-A)."""
    posix = path.as_posix()
    if not WINDOWS:
        return {
            "native": posix, "posix": posix, "rooted-no-drive": posix,
            "rooted-no-drive-slash": "/" + posix, "dot-device-slash": "/." + posix,
            "dot-device": posix.replace("/", "/./", 1), "qmark-device": "//" + posix.lstrip("/"),
            "qmark-device-slash": "///" + posix.lstrip("/"),
            "nt-object": str(path.parent / ".." / path.parent.name / path.name),
            "volume-guid": posix, "globalroot": posix, "git-bash": posix, "trailing-dot": posix,
            "data-stream": posix, "relative": os.path.relpath(path, cwd),
        }[form]  # fmt: skip
    text = str(path)
    volume, globalroot = _win_volume(path)
    return {
        "native": text, "posix": posix, "rooted-no-drive": text[2:],
        "rooted-no-drive-slash": posix[2:], "dot-device-slash": "//./" + posix,
        "dot-device": "\\\\.\\" + text, "qmark-device": "\\\\?\\" + text,
        "qmark-device-slash": "//?/" + posix, "nt-object": "\\??\\" + text,
        "volume-guid": volume + text[2:], "globalroot": globalroot + text[2:],
        "git-bash": "/" + text[0].lower() + posix[2:], "trailing-dot": text + ".",
        "data-stream": text + "::$DATA", "relative": os.path.relpath(path, cwd),
    }[form]  # fmt: skip


@pytest.mark.parametrize("form", PATH_FORMS)
def test_always_denies_every_path_form(repo, form):
    """C1: each form of a protected path, and of a src/ file holding `_asm`, is denied."""
    for rel in ["orig/UFO2P.EXE", "config/targets.toml"]:
        raw = path_form(form, repo.joinpath(*rel.split("/")), repo)
        decision = always(write(raw, cwd=repo))
        assert decision.deny, (form, raw)
    unit = _unit(repo)
    raw = path_form(form, unit, repo)
    assert always(write(raw, "void f(void) { _asm int 3 }\n", cwd=repo)).deny, (form, raw)
    tool_file = repo / "tools" / "x.py"
    assert not always(write(path_form(form, tool_file, repo), cwd=repo)).deny, form


@pytest.mark.parametrize("form", PATH_FORMS)
def test_matching_reads_deny_every_path_form_outside_the_repo(repo, tmp_path, form):
    """C1: the matching layer's Read/Grep/Glob use the same canonicaliser, so a secret outside
    the repo is denied in every form."""
    secret = tmp_path / "home" / ".claude" / ".credentials.json"
    secret.parent.mkdir(parents=True)
    secret.write_text("{}", encoding="utf-8")
    raw = path_form(form, secret, repo)
    assert matching(tool("Read", repo, file_path=raw)).deny, (form, raw)
    home = path_form(form, secret.parent, repo)
    assert matching(tool("Grep", repo, pattern="x", path=home)).deny, (form, home)
    assert matching(tool("Glob", repo, pattern="*", path=home)).deny, (form, home)


@pytest.mark.parametrize(
    "raw",
    ["\\\\?\\Volume{00000000-0000-0000-0000-000000000000}\\x", "\\\\.\\pipe\\x",
     "\\\\.\\PhysicalDrive0", "//./pipe/x", "\\??\\Volume{00000000-0000-0000-0000-0000000}\\x",
     "Q:relative\\x"],
)  # fmt: skip
def test_unmappable_device_paths_fail_closed(repo, raw):
    """C1: a device form that cannot be mapped to a drive-letter path, or a drive-relative path
    on another drive, cannot be judged: decide raises and the entry point exits 2."""
    with pytest.raises(hooks.HookError):
        always(write(raw, cwd=repo))
    with pytest.raises(hooks.HookError):
        matching(tool("Read", repo, file_path=raw))


def test_unmappable_device_path_exits_2(repo):
    done = _run_entry(json.dumps(write("\\\\.\\pipe\\x", cwd=repo)).encode("utf-8"))
    assert (done.returncode, done.stdout) == (2, b"")


def test_always_a_planted_git_does_not_move_the_root(repo):
    """C2: a `.git` written into config/ or src/ does not make targets.toml or a unit escape;
    the path is judged against every ancestor holding `.git`."""
    for planted in ["config", "src", "src/ufo2p"]:
        marker = repo.joinpath(*planted.split("/"), ".git")
        marker.parent.mkdir(parents=True, exist_ok=True)
        assert not always(write(native(marker), "gitdir: x\n")).deny
        marker.write_text("gitdir: x\n", encoding="utf-8")
    assert always(write(native(repo / "config" / "targets.toml"))).deny
    unit = repo / "src" / "ufo2p" / "u.c"
    assert always(write(native(unit), "void f(void) { _asm int 3 }\n")).deny
    (repo / "orig" / ".git").mkdir(parents=True)
    assert always(write(native(repo / "orig" / "x"))).deny


def test_always_judges_against_the_project_root(tmp_path):
    """C2: $CLAUDE_PROJECT_DIR anchors the path even where no `.git` is found."""
    project = tmp_path / "project"
    project.mkdir()
    env = {"CLAUDE_PROJECT_DIR": native(project)}
    assert always(write(native(project / "orig" / "x")), env).deny
    assert always(write(native(project / "src" / "u.c"), "_asm int 3\n"), env).deny
    assert not always(write(native(project / "tools" / "x.py")), env).deny
    assert not always(write(native(project / "orig" / "x")), {}).deny  # no anchor at all


def test_the_project_root_defaults_to_the_repo_holding_hooks():
    root = Path(hooks.__file__).resolve().parents[2]
    assert (root / "tools" / "reverseapoc" / "hooks.py").is_file()
    assert hooks.project_roots({}) == hooks.project_roots({"CLAUDE_PROJECT_DIR": str(root)})


@pytest.mark.parametrize(
    "rel",
    ["tools/reverseapoc/hooks.py", ".claude/settings.json", "config/driver/claude-settings.json",
     "config/driver/x.json", "pyproject.toml", "uv.lock"],
)  # fmt: skip
def test_matching_denies_the_guardrail_files(repo, rel):
    """I1 (security finding 2): the always layer leaves these editable by design (D-16); the
    matching layer, deny by default (D-17), refuses them."""
    target = repo.joinpath(*rel.split("/"))
    assert matching(in_repo(write(native(target), "{}\n"), repo)).deny
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("{}\n", encoding="utf-8")
    assert matching(in_repo(edit(native(target), "{}", "[]"), repo)).deny
    assert not always(write(native(target), "{}\n")).deny


def _glob_decisions(repo: Path, pattern: str) -> list[hooks.Decision]:
    """The matching layer on `pattern` as a Glob pattern and as a Grep glob."""
    return [matching(tool("Glob", repo, pattern=pattern)),
            matching(tool("Grep", repo, pattern="x", glob=pattern))]  # fmt: skip


@pytest.mark.parametrize("pattern", ["src/**/*.{c,h}", "{src,include}/**/*.h",
                                     "src/{ufo2p,tacp}/*.c", "{a,b}{c,d}.txt",
                                     "src/**/{x,y,z}.c"])  # fmt: skip
def test_matching_accepts_plain_brace_globs(repo, pattern):
    """261109-gzw: plain {a,b} alternatives, each expansion inside the repo and no .env."""
    assert not any(decision.deny for decision in _glob_decisions(repo, pattern))


_ENV = ("names a .env file",)
_LEAVES = ("can leave the repository", "not plain {a,b} alternatives")
_NOT_PLAIN = ("not plain {a,b} alternatives",)


@pytest.mark.parametrize(("pattern", "reasons"), [
    ("{.env,x}", _ENV), (".e{n,x}v", _ENV), ("src/{a,.ENV}", _ENV),
    ("{/etc,src}/*", _LEAVES), ("{~,src}/x", _LEAVES), ("{C:,src}/x", _LEAVES),
    ("{..,src}/x", _LEAVES), ("{src,a/../..}/x", _LEAVES),
    ("{a..c}", _NOT_PLAIN), ("{-..0}x", _NOT_PLAIN), ("{a,{b,c}}", _NOT_PLAIN),
    ("{a}", _NOT_PLAIN), ("{a,}", _NOT_PLAIN), ("{}", _NOT_PLAIN), ("{a,b", _NOT_PLAIN),
    ("a}b", _NOT_PLAIN), ("\\{a,b}", _NOT_PLAIN), ("src\\{a,b}", _NOT_PLAIN),
    ("{a,b}" * 7, _NOT_PLAIN),  # 128 expansions, over the cap of 64
])  # fmt: skip
def test_matching_refuses_unsafe_brace_globs(repo, pattern, reasons):
    """Every brace shape outside one level of plain alternatives, and every expansion that
    leaves the repository or names a .env file, is refused."""
    for decision in _glob_decisions(repo, pattern):
        assert decision.deny
        assert any(reason in decision.reason for reason in reasons), decision.reason


@pytest.mark.parametrize("pattern", [".[e]nv", "*[!a].c", "a]b", "{a,b}[c]"])
def test_matching_refuses_class_globs(repo, pattern):
    """M2: a character class could spell .env, so it is refused rather than judged."""
    for decision in _glob_decisions(repo, pattern):
        assert decision.deny and "character class" in decision.reason


def _hook_shell() -> str:
    """The shell Claude Code runs a command hook with: bash, which on Windows is Git for
    Windows' bash (CLAUDE_CODE_GIT_BASH_PATH when set, else <Git>/bin/bash.exe next to git)."""
    import shutil

    if not WINDOWS:
        found = shutil.which("bash")
        assert found, "bash is required: Claude Code runs command hooks with it"
        return found
    configured = os.environ.get("CLAUDE_CODE_GIT_BASH_PATH")
    if configured:
        return configured
    git = shutil.which("git")
    assert git, "Git for Windows is required: its bash runs Claude Code's command hooks"
    found = [p / "bin" / "bash.exe" for p in Path(git).resolve().parents]
    bash = next((b for b in found if b.is_file()), None)
    assert bash is not None, f"no bin/bash.exe above {git}"
    return str(bash)


def _settings_commands() -> list[tuple[str, str]]:
    found = []
    for name in [".claude/settings.json", "config/driver/claude-settings.json"]:
        settings = json.loads((REPO_ROOT / name).read_text(encoding="utf-8"))
        for entry in settings["hooks"]["PreToolUse"]:
            found.extend((name, handler["command"]) for handler in entry["hooks"])
    return found


def _through_shell(command: str, payload: dict, *, cwd: Path, env: dict) -> tuple[int, bytes]:
    done = subprocess.run(
        [_hook_shell(), "-c", command], input=json.dumps(payload).encode("utf-8"),
        capture_output=True, cwd=cwd, env=_Env(env), timeout=120, check=False,
    )  # fmt: skip
    return done.returncode, done.stdout


def _session_env() -> dict:
    """The environment a hook sees outside `uv run`: no CLAUDE_PROJECT_DIR, no VIRTUAL_ENV, no
    UV_* variable and no PATH entry inside the checkout (pytest runs with the project's venv on
    PATH). UV_PROJECT_ENVIRONMENT is kept when set (ruling F2b): the container's venv lives at
    /opt/venv outside the bind mount, and without it uv would try to replace the host's .venv."""
    root = str(REPO_ROOT).casefold()
    dropped = ("CLAUDE_PROJECT_DIR", "VIRTUAL_ENV")
    kept = ("UV_PROJECT_ENVIRONMENT",)
    env = {k: v for k, v in os.environ.items()
           if k not in dropped and (k in kept or not k.startswith("UV_"))}  # fmt: skip
    keep = [d for d in env.get("PATH", "").split(os.pathsep)
            if d and not os.path.abspath(d).casefold().startswith(root)]  # fmt: skip
    return {**env, "PATH": os.pathsep.join(keep)}


def _without_uv(env: dict) -> dict:
    """`env` with every PATH entry that holds uv removed."""
    names = ("uv.exe", "uv") if WINDOWS else ("uv",)
    keep = [d for d in env.get("PATH", "").split(os.pathsep)
            if d and not any(Path(d, n).is_file() for n in names)]  # fmt: skip
    return {**env, "PATH": os.pathsep.join(keep)}


def _always_handler_text(name: str) -> str:
    """The raw text of the always handler's object in settings file `name`."""
    text = (REPO_ROOT / name).read_text(encoding="utf-8")
    start = text.rindex("{", 0, text.index("--layer always"))
    return text[start:text.index("}", start) + 1]


def test_the_always_handlers_are_byte_identical():
    commands = [c for _, c in _settings_commands() if "--layer always" in c]
    assert commands == [ALWAYS_COMMAND, ALWAYS_COMMAND]
    texts = [_always_handler_text(n) for n in [".claude/settings.json",
                                               "config/driver/claude-settings.json"]]  # fmt: skip
    assert texts[0] == texts[1]
    assert json.loads(texts[0]) == ALWAYS_HANDLER


@pytest.mark.parametrize("index", range(3))
def test_settings_commands_fail_closed_through_the_hook_shell(tmp_path, index):
    """C3: the literal command of each handler, run by the hook shell from a directory outside
    the project, denies a protected path with the project pinned and still lets a tooling path
    through; with no project to find, or with uv missing from PATH, it exits 2."""
    name, command = _settings_commands()[index]
    base = _session_env()
    env = {**base, "CLAUDE_PROJECT_DIR": str(REPO_ROOT), **CLAIM}
    protected = write(native(REPO_ROOT / "orig" / "UFO2P.EXE"), cwd=REPO_ROOT)
    allowed = (write(native(REPO_ROOT / "tools" / "zz_hooks_probe.py"), cwd=REPO_ROOT)
               if "--layer always" in command else bash(f"{WRAPPER} check", REPO_ROOT))  # fmt: skip
    code, out = _through_shell(command, protected, cwd=tmp_path, env=env)
    assert code == 0 and b'"deny"' in out, (name, code, out)
    assert _through_shell(command, allowed, cwd=tmp_path, env=env) == (0, b""), name
    assert _through_shell(command, protected, cwd=tmp_path, env=base)[0] == 2, name
    assert _through_shell(command, allowed, cwd=tmp_path, env=base)[0] == 2, name
    assert _through_shell(command, protected, cwd=tmp_path, env=_without_uv(env))[0] == 2, name


# --- 261109-gzy: a worktree's shell command never spells the main checkout's absolute path ----

ALWAYS_TOOLS = EDIT_TOOLS + "|Bash|PowerShell"
SHELL_TOOLS = ("Bash", "PowerShell")
RELATIVE_WATCOM = "../../../third_party/watcom"
SPELLS_MAIN = "spells the main checkout's absolute path"
PLAN_DIR = ".planning/quick/261109-gzy-x"
RELATIVE_COMMANDS = [  # the batch briefs' sanctioned relative read-only uses (R10)
    f"REVERSEAPOC_WATCOM_DIR={RELATIVE_WATCOM} uv run pytest -q",
    f'mkdir -p "{PLAN_DIR}" && cp "../../../{PLAN_DIR}/PLAN.md" "{PLAN_DIR}/PLAN.md"',
    "cat ../../../.planning/quick-batches/261109-gzs/RULINGS.md",
    f"$env:REVERSEAPOC_WATCOM_DIR = '{RELATIVE_WATCOM}'",
]


@pytest.fixture
def worktree(repo: Path) -> Path:
    """A harness worktree of the scratch checkout: repo/.claude/worktrees/agent-x, `.git` file."""
    root = repo / ".claude" / "worktrees" / "agent-x"
    root.mkdir(parents=True)
    (root / ".git").write_text("gitdir: ../../../.git/worktrees/agent-x\n", encoding="utf-8")
    return root


def shell(name: str, command: str, cwd: Path) -> dict:
    """A Bash or PowerShell payload."""
    return tool(name, cwd, command=command, description="x")


def watcom_command(name: str, raw: str) -> str:
    """The Watcom path set the way each shell spells it."""
    if name == "Bash":
        return f"REVERSEAPOC_WATCOM_DIR={raw} uv run pytest -q"
    return f"$env:REVERSEAPOC_WATCOM_DIR = '{raw}'; uv run pytest -q"


def main_watcom(repo: Path) -> str:
    return native(repo / "third_party" / "watcom")


@pytest.mark.parametrize("name", SHELL_TOOLS)
@pytest.mark.parametrize("form", PATH_FORMS)
def test_worktree_command_spelling_the_main_checkout_is_denied(repo, worktree, name, form):
    """R6: every drive, slash, device and case spelling of the main checkout is denied; only
    the relative one passes."""
    raw = path_form(form, repo / "third_party" / "watcom", worktree)
    decision = always(shell(name, watcom_command(name, raw), worktree))
    if form == "relative":
        assert not decision.deny, raw
        return
    assert decision.deny and SPELLS_MAIN in decision.reason, (form, raw)
    text = main_watcom(repo)
    for variant in (text.upper(), text.swapcase(), text.replace("\\", "\\\\")):
        assert always(shell(name, watcom_command(name, variant), worktree)).deny, variant


@pytest.mark.parametrize("name", SHELL_TOOLS)
def test_worktree_command_allows_its_own_worktree(repo, worktree, name):
    """R7: the worktree's own absolute path, in any form, is not the main checkout's."""
    script = worktree / "tools" / "x.py"
    commands = [f'cd "{native(worktree)}" && uv run pytest -q', f"uv run python {native(script)}",
                f"uv run python {script.as_posix()}"]  # fmt: skip
    if WINDOWS:
        posix = worktree.as_posix()
        commands.append(f"cd /{posix[0].lower()}{posix[2:]} && uv run pytest -q")
    for command in commands:
        assert not always(shell(name, command, worktree)).deny, command
    below = worktree / "tools"
    below.mkdir()
    assert always(shell(name, watcom_command(name, main_watcom(repo)), below)).deny


@pytest.mark.parametrize("name", SHELL_TOOLS)
@pytest.mark.parametrize("other", ["agent-y", "agent-x2", "agent-x.bak", ""])
def test_worktree_command_denies_other_worktrees(repo, worktree, name, other):
    """R8: another worktree, or the worktrees directory itself, is the main checkout's path."""
    target = repo / ".claude" / "worktrees" / other
    decision = always(shell(name, f'ls "{native(target)}"', worktree))
    assert decision.deny and SPELLS_MAIN in decision.reason, target


@pytest.mark.parametrize("name", SHELL_TOOLS)
@pytest.mark.parametrize("sibling", ["repo-old", "repo2", "repo_x"])
def test_worktree_command_allows_sibling_names(tmp_path, worktree, name, sibling):
    """R9: a directory beside the checkout whose name only starts with the checkout's."""
    raw = native(tmp_path / sibling / "third_party" / "watcom")
    assert not always(shell(name, watcom_command(name, raw), worktree)).deny, raw


@pytest.mark.parametrize("name", SHELL_TOOLS)
@pytest.mark.parametrize("command", RELATIVE_COMMANDS)
def test_worktree_command_allows_the_relative_forms(worktree, name, command):
    """R10: the briefs' relative `../../../` uses stay allowed (the hook resolves no `..`)."""
    assert not always(shell(name, command, worktree)).deny


@pytest.mark.parametrize("name", SHELL_TOOLS)
def test_worktree_command_main_session_has_no_opinion(tmp_path, repo, name):
    """R4: outside a worktree (the main session, a driver session, anywhere else) a shell call
    gets no opinion, decided before its tool_input is read."""
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (repo / "tools").mkdir()
    command = watcom_command(name, main_watcom(repo))
    for cwd in (repo, repo / "tools", elsewhere):
        assert not always(shell(name, command, cwd)).deny, cwd
    for tool_input in (None, "x", {"command": 3}):
        assert not always({**shell(name, "ls", repo), "tool_input": tool_input}).deny


@pytest.mark.parametrize("name", SHELL_TOOLS)
def test_worktree_command_fails_closed(worktree, name):
    """R3: a cwd that cannot be placed; R5: a worktree payload with no command string."""
    payload = shell(name, "ls", worktree)
    cwds = [3, "", "x", *(["\\\\.\\pipe\\x"] if WINDOWS else [])]
    for cwd in cwds:
        with pytest.raises(hooks.HookError):
            always({**payload, "cwd": cwd})
    with pytest.raises(hooks.HookError):
        always({key: value for key, value in payload.items() if key != "cwd"})
    for tool_input in (None, {}, {"command": 3}):
        with pytest.raises(hooks.HookError):
            always({**payload, "tool_input": tool_input})


@pytest.mark.parametrize("name", SHELL_TOOLS)
def test_worktree_command_reason(repo, worktree, name):
    decision = always(shell(name, f'cd "{native(repo)}"', worktree))
    assert decision.reason.startswith("reverseapoc hooks: ")
    for part in (name, "agent-x", SPELLS_MAIN, RELATIVE_WATCOM, "261109-gzy"):
        assert part in decision.reason, part


def test_worktree_command_matching_layer_unchanged(repo, worktree):
    """R16: the matching layer's Bash rule (D-44) decides before the always layer could."""
    for form in hooks.ATTEMPT_FORMS:
        args = " ".join("func_000A3980" if a == hooks.ATTEMPT_NAME_SLOT else a for a in form)
        assert not always(bash(f"{WRAPPER} {args}", repo)).deny, form
    decision = matching(bash(f'cd "{native(repo)}"', worktree))
    assert decision.deny and "runs only the attempt wrapper" in decision.reason
    assert SPELLS_MAIN not in decision.reason
    assert not matching(bash(f"{WRAPPER} check", repo)).deny


def test_worktree_command_entry_point_end_to_end(repo, worktree):
    def run(payload: dict) -> subprocess.CompletedProcess[bytes]:
        return _run_entry(json.dumps(payload).encode("utf-8"))

    denied = run(bash(watcom_command("Bash", main_watcom(repo)), worktree))
    assert denied.returncode == 0, denied.stderr
    specific = json.loads(denied.stdout)["hookSpecificOutput"]
    assert specific["permissionDecision"] == "deny"
    assert SPELLS_MAIN in specific["permissionDecisionReason"]
    relative = run(bash(watcom_command("Bash", RELATIVE_WATCOM), worktree))
    assert (relative.returncode, relative.stdout) == (0, b""), relative.stderr
    main = run(bash(watcom_command("Bash", main_watcom(repo)), repo))
    assert (main.returncode, main.stdout) == (0, b""), main.stderr
    no_cwd = {k: v for k, v in bash("ls", worktree).items() if k != "cwd"}
    assert run(no_cwd).returncode == 2


# R11-R14: the script files a worktree command names are read too (the 261107-qk9 incident).
SCRIPT_FORMS = {
    "python": ("Bash", "uv run python {w}", "x.py"),
    "bash": ("Bash", "bash {w}", "x.sh"),
    "node": ("Bash", "node {w}", "x.mjs"),
    "powershell": ("PowerShell", "& {w}", "x.ps1"),
}


def script_denial(decision: hooks.Decision, word: str, name: str = "Bash") -> bool:
    return decision.deny and f"the script {word} that a {name} command" in decision.reason


def ps_word(file: str) -> str:
    """A PowerShell call names a script in the worktree with a leading .\\ (./ on POSIX)."""
    return (".\\" if WINDOWS else "./") + file


def refuse_open(monkeypatch, script: Path) -> None:
    """Path.open raises PermissionError for `script` only and delegates every other path."""
    real_open = Path.open

    def guarded(self, *args, **kwargs):
        if Path(self) == script:
            raise PermissionError(13, "refused by the test", str(self))
        return real_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded)


@pytest.mark.parametrize(("name", "template", "file"), SCRIPT_FORMS.values(),
                         ids=SCRIPT_FORMS.keys())  # fmt: skip
def test_worktree_command_reads_the_scripts_it_runs(repo, worktree, name, template, file):
    """R11, R12: the script a command runs is denied when it spells the main checkout, by its
    relative name or by its absolute path inside the worktree."""
    script = worktree / file
    word = ps_word(file) if name == "PowerShell" else file
    for named, written in ((word, word), (native(script), f'"{native(script)}"')):
        command = template.format(w=written)
        script.write_text(f'WATCOM = "{main_watcom(repo)}"\n', encoding="utf-8")
        decision = always(shell(name, command, worktree))
        assert script_denial(decision, named, name) and SPELLS_MAIN in decision.reason, command
        script.write_text(f'WATCOM = "{RELATIVE_WATCOM}"\n', encoding="utf-8")
        assert not always(shell(name, command, worktree)).deny, command


def test_worktree_command_reads_scripts_outside_the_checkout(tmp_path, repo, worktree):
    """R11: a script in the scratchpad or temp, named by its absolute path, is read too."""
    scratch = tmp_path / "scratch"
    scratch.mkdir()
    script = scratch / "x.py"
    script.write_text(f'WATCOM = "{main_watcom(repo)}"\n', encoding="utf-8")
    decision = always(shell("Bash", f'uv run python "{native(script)}"', worktree))
    assert script_denial(decision, native(script))


def test_worktree_command_reads_escaped_and_utf16_scripts(repo, worktree):
    """R11: a string literal's doubled backslashes, and UTF-16 text with a BOM."""
    script = worktree / "x.py"
    escaped = main_watcom(repo).replace("\\", "\\\\")
    script.write_text(f'WATCOM = "{escaped}"\n', encoding="utf-8")
    assert script_denial(always(shell("Bash", "uv run python x.py", worktree)), "x.py")
    script.write_bytes(f'WATCOM = "{main_watcom(repo)}"\n'.encode("utf-16"))
    assert script_denial(always(shell("Bash", "uv run python x.py", worktree)), "x.py")


def test_worktree_command_skips_missing_scripts(worktree):
    """R12: a script not written yet, or a directory with a script suffix, says nothing."""
    (worktree / "d.py").mkdir()
    for command in ("uv run python not_yet.py", "uv run python d.py"):
        assert not always(shell("Bash", command, worktree)).deny, command


def test_worktree_command_refuses_a_script_over_the_cap(worktree, monkeypatch):
    """R13: a script over _SCRIPT_CAP bytes cannot be scanned, so it is denied."""
    monkeypatch.setattr(hooks, "_SCRIPT_CAP", 64)
    script = worktree / "x.py"
    script.write_bytes(b"#" * 65)
    decision = always(shell("Bash", "uv run python x.py", worktree))
    assert script_denial(decision, "x.py") and "cannot be scanned" in decision.reason
    script.write_bytes(b"#" * 64)
    assert not always(shell("Bash", "uv run python x.py", worktree)).deny


def test_worktree_command_fails_closed_on_unreadable_scripts(worktree, monkeypatch):
    """R14: a script that exists but cannot be read or decoded, or cannot be placed, blocks."""
    script = worktree / "x.py"
    script.write_text("x = 1\n", encoding="utf-8")
    refuse_open(monkeypatch, script)
    with pytest.raises(hooks.HookError, match="cannot be read"):
        always(shell("Bash", "uv run python x.py", worktree))
    monkeypatch.undo()
    shell_script = worktree / "x.sh"
    shell_script.write_bytes(codecs.BOM_UTF16_LE + b"abc")
    with pytest.raises(hooks.HookError, match="cannot be read"):
        always(shell("Bash", "bash x.sh", worktree))
    if WINDOWS:
        with pytest.raises(hooks.HookError):
            always(shell("Bash", "uv run python Q:x.py", worktree))


def test_worktree_command_main_session_reads_no_script(repo, monkeypatch):
    """R4: outside a worktree no script is read at all."""
    script = repo / "x.py"
    script.write_text(f'WATCOM = "{main_watcom(repo)}"\n', encoding="utf-8")
    assert not always(shell("Bash", "uv run python x.py", repo)).deny
    refuse_open(monkeypatch, script)
    assert not always(shell("Bash", "uv run python x.py", repo)).deny


def test_worktree_command_entry_point_reads_scripts(repo, worktree):
    (worktree / "x.py").write_text(f'WATCOM = "{main_watcom(repo)}"\n', encoding="utf-8")
    done = _run_entry(json.dumps(bash("uv run python x.py", worktree)).encode("utf-8"))
    assert done.returncode == 0, done.stderr
    reason = json.loads(done.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
    assert "the script x.py that a Bash command" in reason and SPELLS_MAIN in reason


# Security review of 261109-gzy (coordinator ruling): expansion, encodings, written scripts.


def test_worktree_command_reads_every_tool_script():
    """No script under tools/ or tests/, nor configure.py, is locked out from a worktree: each
    reads as one text that does not spell a main checkout (hooks.py itself included)."""
    pairs = [(native(REPO_ROOT.parent / "zz-no-such-main"), "agent-x")]
    scripts = [*REPO_ROOT.glob("tools/**/*.py"), *REPO_ROOT.glob("tests/**/*.py"),
               REPO_ROOT / "configure.py"]  # fmt: skip
    assert REPO_ROOT / "tools" / "reverseapoc" / "hooks.py" in scripts
    for script in scripts:
        path = hooks.canonical(native(script))
        assert hooks._script_denial(script.name, path, "Bash", pairs) == "", script


@pytest.mark.parametrize(("name", "command"), [
    ("Bash", "uv run python $HOME/x.py"), ("Bash", 'uv run python "${TMP}/x.py"'),
    ("Bash", "uv run python ~/x.py"), ("Bash", "bash `pwd`/x.sh"),
    ("Bash", "node tests/*.mjs"), ("Bash", "uv run python %TEMP%/x.py"),
    ("Bash", "X=$PWD/x.py uv run pytest -q"),
    ("PowerShell", "& $env:TEMP\\x.ps1"), ("PowerShell", '& "$PWD\\x.ps1"'),
    ("PowerShell", "& ~\\x.ps1"), ("PowerShell", "& .\\my` dir\\x.ps1"),
])  # fmt: skip
def test_worktree_command_denies_scripts_named_through_expansion(worktree, name, command):
    """Ruling 1: a script word the shell would expand cannot be read as written, so it is
    denied rather than skipped."""
    decision = always(shell(name, command, worktree))
    assert decision.deny and "needs shell expansion" in decision.reason, command


def test_worktree_command_resolves_quotes_and_escapes_literally(repo, worktree):
    """Ruling 1: Bash quotes and backslash escapes, and PowerShell quotes, resolve to a literal
    path, which is read."""
    folder = worktree / "my dir"
    folder.mkdir()
    for file in ("x.py", "x.ps1"):
        (folder / file).write_text(f'WATCOM = "{main_watcom(repo)}"\n', encoding="utf-8")
    cases = [("Bash", 'uv run python "my dir/x.py"', "my dir/x.py"),
             ("Bash", "uv run python my\\ dir/x.py", "my dir/x.py"),
             ("Bash", "uv run python 'my dir'/x.py", "my dir/x.py"),
             ("PowerShell", f"& '{ps_word('my dir/x.ps1')}'", ps_word("my dir/x.ps1")),
             ("PowerShell", f'& "{ps_word("my dir/x.ps1")}"', ps_word("my dir/x.ps1"))]  # fmt: skip
    for name, command, word in cases:
        assert script_denial(always(shell(name, command, worktree)), word, name), command


def test_worktree_command_bash_split_fails_closed(worktree):
    """Ruling 1: a Bash command that cannot be split blocks; a here-document body with an
    apostrophe is data, not words."""
    with pytest.raises(hooks.HookError, match="cannot be split"):
        always(shell("Bash", 'uv run python "x.py', worktree))
    heredoc = "cat > notes.txt <<'EOF'\ndon't\nEOF\nls"
    assert not always(shell("Bash", heredoc, worktree)).deny


@pytest.mark.parametrize("file", ["x.sh", "x.ps1"])
def test_worktree_command_decodes_utf32_and_refuses_mixed_text(repo, worktree, file):
    """Ruling 2: UTF-32 after its BOM (checked before UTF-16); a NUL, UTF-16 without a BOM or a
    BOM inside the text is not one text, so it is denied; a leading UTF-8 BOM is dropped."""
    script = worktree / file
    word = file if file == "x.sh" else ps_word(file)
    name, command = ("Bash", f"bash {word}") if file == "x.sh" else ("PowerShell", f"& {word}")
    text = f'WATCOM = "{main_watcom(repo)}"\n'
    script.write_bytes(text.encode("utf-32"))
    decision = always(shell(name, command, worktree))
    assert script_denial(decision, word, name) and SPELLS_MAIN in decision.reason
    for data in (b"a\0b\n", "x\n".encode("utf-16-le"), "a\ufeffb\n".encode("utf-8")):
        script.write_bytes(data)
        decision = always(shell(name, command, worktree))
        assert script_denial(decision, word, name) and "not one text" in decision.reason, data
    script.write_bytes(f"\ufeffWATCOM = '{RELATIVE_WATCOM}'\n".encode())
    assert not always(shell(name, command, worktree)).deny


def test_worktree_command_reads_python_in_its_source_encoding(repo, worktree):
    """Ruling 3: a .py file is decoded as Python decodes it (its coding cookie), and one whose
    encoding Python cannot detect is denied."""
    script = worktree / "x.py"
    # Backslashes on every platform: UTF-7 escapes "\" but writes "/" and letters as-is,
    # so only the backslash form makes a UTF-8 reading miss the path on Linux too
    # (the hook folds "\" to "/").
    backslashed = main_watcom(repo).replace("/", chr(92))
    body = f'WATCOM = "{backslashed}"\n'.encode("utf-7")
    needle = hooks._needle(hooks.canonical(native(repo)))
    assert needle not in hooks._normalised(body.decode("utf-8"))  # UTF-8 would miss it
    script.write_bytes(b"# coding: utf-7\n" + body)
    decision = always(shell("Bash", "uv run python x.py", worktree))
    assert script_denial(decision, "x.py") and SPELLS_MAIN in decision.reason
    script.write_bytes(b"# coding: no-such-codec\nx = 1\n")
    decision = always(shell("Bash", "uv run python x.py", worktree))
    assert script_denial(decision, "x.py") and "no source encoding" in decision.reason


WRITTEN_AND_RUN = [
    ("Bash", 'echo "$X" > x.py && uv run python x.py'), ("Bash", "curl -s u >> x.sh; bash x.sh"),
    ("Bash", "cp ../y.py x.py && uv run python ./x.py"),
    ("Bash", "printf x | tee x.mjs\nnode x.mjs"),
    ("PowerShell", "Set-Content x.ps1 $v; & {w}"),
    ("PowerShell", "$v | Out-File -FilePath x.ps1; & {w}"), ("PowerShell", "$v > x.ps1; & {w}"),
]  # fmt: skip


@pytest.mark.parametrize(("name", "command"), WRITTEN_AND_RUN)
@pytest.mark.parametrize("exists", [False, True])
def test_worktree_command_denies_a_script_it_writes_and_runs(worktree, name, command, exists):
    """Ruling 4: a script the same command writes (a redirection, tee, cp, Out-File...) and
    names again would run unscanned, whether or not an older copy exists."""
    command = command.format(w=ps_word("x.ps1"))
    if exists:
        for file in ("x.py", "x.sh", "x.mjs", "x.ps1"):
            (worktree / file).write_text(f"W = '{RELATIVE_WATCOM}'\n", encoding="utf-8")
    decision = always(shell(name, command, worktree))
    assert decision.deny and "the same command writes it" in decision.reason, command


@pytest.mark.parametrize("command", ["uv run python x.py > out.txt", "cp a.py b.py",
                                     "tee x.sh < /dev/null"])  # fmt: skip
def test_worktree_command_allows_a_write_it_does_not_run(worktree, command):
    """Ruling 4: a missing script that is only written, or only run, still gets no opinion."""
    assert not always(shell("Bash", command, worktree)).deny, command


# Second security review of 261109-gzy (coordinator ruling 2): fail closed, no parser cleverness.


@pytest.mark.parametrize(("name", "command"), [
    ("Bash", "cat > notes.txt <<'EOF'\n{main}\nEOF"), ("Bash", "ls # {main}"),
    ("Bash", 'uv run python -c "print(\'{main}\')"'), ("Bash", "echo '{main}'\"x\""),
    ("PowerShell", "@'\n{main}\n'@ | Out-File notes.txt"), ("PowerShell", "<# {main} #> ls"),
])  # fmt: skip
def test_worktree_command_raw_text_check_is_independent(repo, worktree, name, command):
    """Ruling 2 item 1: the whole command text is scanned as written, before any tokenizing,
    so a heredoc body, a comment or a -c string still denies; so does a script's whole text."""
    decision = always(shell(name, command.format(main=main_watcom(repo)), worktree))
    assert decision.deny and f"a {name} command from the harness worktree" in decision.reason
    (worktree / "x.sh").write_text(f"# {main_watcom(repo)}\necho ok\n", encoding="utf-8")
    assert script_denial(always(shell("Bash", "bash x.sh", worktree)), "x.sh")


def test_worktree_command_bash_has_no_comments(worktree):
    """Ruling 2 item 2: `#` starts no comment for the split, so nothing after it is skipped,
    and an apostrophe after it breaks the split, which blocks."""
    decision = always(shell("Bash", "echo ok # && bash $HOME/x.sh", worktree))
    assert decision.deny and "needs shell expansion" in decision.reason
    with pytest.raises(hooks.HookError, match="cannot be split"):
        always(shell("Bash", "ls # it's", worktree))


INDIRECTION = [
    ("Bash", "cat > x.py <<'EOF'\nprint(1)\nEOF"), ("Bash", "bash <<EOF\nbash x.sh\nEOF"),
    ("Bash", "uv run python <<< 'import x' x.py"), ("Bash", "cd tools && uv run python x.py"),
    ("Bash", "pushd tools; bash x.sh"), ("Bash", "bash -c 'node x.mjs'"),
    ("Bash", 'eval "uv run python x.py"'), ("Bash", "uv run python \\\n  x.py"),
    ("PowerShell", "Set-Location tools; & ./x.ps1"), ("PowerShell", "Push-Location t; & ./x.ps1"),
    ("PowerShell", "pwsh -Command ./x.ps1"), ("PowerShell", "pwsh -EncodedCommand AAAA x.ps1"),
    ("PowerShell", "Invoke-Expression './x.ps1'"), ("PowerShell", "iex './x.ps1'"),
]  # fmt: skip


@pytest.mark.parametrize(("name", "command"), INDIRECTION)
def test_worktree_command_denies_scripts_beside_indirection(worktree, name, command):
    """Ruling 2 item 3: a command that names a script and also holds a heredoc marker, a
    directory change, inline code or eval, or a backslash-newline is denied: the hook cannot
    tell which file runs."""
    decision = always(shell(name, command, worktree))
    assert decision.deny and "cannot tell which file runs" in decision.reason, command


@pytest.mark.parametrize(("name", "command"), [
    ("Bash", "uv run python x.py > build/log.txt"), ("Bash", "bash x.sh >> /tmp/x/log.txt 2>&1"),
    ("PowerShell", "& ./x.ps1 > build/log.txt"), ("Bash", "cd tools && ls"),
    ("Bash", "cat > notes.txt <<'EOF'\nx\nEOF"),
])  # fmt: skip
def test_worktree_command_allows_plain_output_redirection(worktree, name, command):
    """Ruling 2 item 3: a script's stdout redirected to a file stays allowed, and a heredoc or a
    cd with no script named says nothing."""
    # 261112-fdw: `bash x.sh` needs x.sh in the cwd (else bash searches PATH for it).
    (worktree / "x.sh").write_text(f"W = '{RELATIVE_WATCOM}'\n", encoding="utf-8")
    assert not always(shell(name, command, worktree)).deny, command


def test_worktree_command_expansion_covers_braces_and_continuations(worktree):
    """Ruling 2 item 4: a brace or a backslash-newline in a script word is an expansion."""
    for word in ("x{1,2}.sh", "x\\\n.sh"):
        assert hooks._EXPANSION.search(word), word
    decision = always(shell("Bash", "bash x{1,2}.sh", worktree))
    assert decision.deny and "needs shell expansion" in decision.reason


# --- 261112-fdw: a script-naming worktree call passes only when every command has a listed shape

CANNOT_TELL = "cannot tell which file runs"
GSD_TOOLS = ".claude/gsd-core/bin/gsd-tools.cjs"
CLEAN_FILES = ("x.py", "a.py", "x.sh", "a.sh", "x.mjs", "x.ps1", "a.ps1", "tools/x.py",
               "tests/test_hooks.py", "tools/reverseapoc/hooks.py")  # fmt: skip


def clean_scripts(worktree: Path) -> None:
    """Clean scripts at every name the allowlist cases use, so their reads really happen."""
    for file in CLEAN_FILES:
        path = worktree / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"W = '{RELATIVE_WATCOM}'\n", encoding="utf-8")


ALLOWLIST_DENIED = [
    ("Bash", "node -e \"require('./x.js')\""), ("Bash", "node --eval \"require('./x.js')\""),
    ("Bash", "uv run --directory tools python x.py"),
    ("Bash", "uv run --project tools python x.py"),
    ("Bash", "env -C tools bash x.sh"), ("Bash", 'env -"C" tools bash x.sh'),
    ("Bash", "git -C tools add x.py"), ("Bash", 'c""d tools && uv run python x.py'),
    ("Bash", "'cd' tools && bash x.sh"), ("Bash", "\\cd tools; bash x.sh"),
    ("Bash", 'e\\val "bash x.sh"'), ("Bash", "bash -\"c\" 'node x.mjs'"),
    ("Bash", "PATH=. git add x.py"), ("Bash", "./git add x.py"), ("Bash", "bash a=b.sh"),
    ("Bash", "cat x.py | bash"), ("Bash", "bash not_yet.sh"), ("Bash", "x.sh"),
    ("Bash", '>log c""d tools; bash x.sh'),
    ("PowerShell", "sl tools; & ./x.ps1"), ("PowerShell", "chdir tools; & ./x.ps1"),
    ("PowerShell", "pwsh -e AAAA x.ps1"), ("PowerShell", "pwsh -ec AAAA x.ps1"),
    ("PowerShell", "pwsh -enc AAAA x.ps1"),
    ("PowerShell", "pwsh -WorkingDirectory tools -File x.ps1"),
    ("PowerShell", "Start-Process pwsh -WorkingDirectory tools -ArgumentList x.ps1"),
    ("PowerShell", "& 'cd' tools; & ./x.ps1"), ("PowerShell", "c`d tools; & ./x.ps1"),
    ("PowerShell", "Set-Loc`ation tools; & ./x.ps1"), ("PowerShell", "i`ex './x.ps1'"),
    ("PowerShell", "& x.ps1"), ("PowerShell", "$env:PATH = '.'; git add x.py"),
]  # fmt: skip


@pytest.mark.parametrize(("name", "command"), ALLOWLIST_DENIED)
def test_worktree_command_allowlist_denies_unlisted_commands(worktree, name, command):
    """261112-fdw: a directory change, inline code, a working-directory flag, a quoted or escaped
    keyword, a steering variable, a path-qualified program, a bare script name or a bash with no
    readable script is outside the allowlist, so the hook cannot tell which file runs."""
    clean_scripts(worktree)
    decision = always(shell(name, command, worktree))
    assert decision.deny and CANNOT_TELL in decision.reason, command


# This plan's three verify lines, verbatim but for Task 3's grep word (so this file never holds it).
TODO_DONE = ".planning/todos/completed/worktree-hook-residual-bypasses.md"
TWO_FILES = "tools/reverseapoc/hooks.py tests/test_hooks.py"
VERIFY_LINES = [
    f"uv run pytest -q tests/test_hooks.py -k worktree_command && uv run ruff check {TWO_FILES} && "
    "test \"$(grep -v '^\\s*#' tools/reverseapoc/hooks.py | grep -ciE 'push[d]|set-locatio[n]')\""
    " = 0 && grep -q '261112-fdw' tools/reverseapoc/hooks.py",
    f"uv run pytest -q tests/test_hooks.py -k worktree_command && uv run ruff check {TWO_FILES} && "
    "test \"$(grep 'def test_worktree_command' tests/test_hooks.py | wc -l)\" -ge 40",
    f"grep -q '261112-fdw' docs/workflow.md && test -f {TODO_DONE} && "
    "test ! -e .planning/todos/pending/worktree-hook-residual-bypasses.md && "
    f"grep -q '^## Result' {TODO_DONE} && ! git grep -q -i zz-no-such-word -- {TWO_FILES} "
    'docs/workflow.md && git diff --exit-code "$(git merge-base HEAD main)" -- '
    ".claude/settings.json config/driver/claude-settings.json && uv run ruff check .",
]
ORDINARY = [
    ("Bash", "uv run python x.py"), ("Bash", "uv run --frozen python x.py"),
    ("Bash", "python x.py"), ("Bash", "bash x.sh"), ("Bash", "node x.mjs"), ("Bash", "./x.sh"),
    ("Bash", "uv run pytest -q tests/test_hooks.py -k worktree"),
    ("Bash", f"REVERSEAPOC_WATCOM_DIR={RELATIVE_WATCOM} uv run pytest -q tests/test_hooks.py"),
    ("Bash", f"REVERSEAPOC_WATCOM_DIR={RELATIVE_WATCOM} uv run python x.py"),
    ("Bash", f"uv run ruff check {TWO_FILES}"),
    ("Bash", f'git add {TWO_FILES} && git commit -m "fix: hooks.py"'),
    ("Bash", "git diff tools/reverseapoc/hooks.py"),
    ("Bash", "git log --oneline -- tools/reverseapoc/hooks.py"),
    ("Bash", "cat tools/x.py | head -20"), ("Bash", "wc -l tools/x.py"),
    ("Bash", "grep -n def tools/x.py"),
    ("Bash", "uv run pytest -q tests/test_hooks.py 2>&1 | tail -5"),
    ("Bash", "mkdir -p .planning/quick/q && "
             "cp ../../../.planning/quick/q/x.py .planning/quick/q/x.py"),
    ("Bash", "cat ../../../tools/reverseapoc/hooks.py"),
    ("PowerShell", "& ./x.ps1"), ("PowerShell", "& ./x.ps1 > build/log.txt"),
    ("PowerShell", "uv run python x.py"),
    ("PowerShell", "uv run pytest -q " + ("tests\\" if WINDOWS else "tests/") + "test_hooks.py"),
    ("PowerShell", f"$env:REVERSEAPOC_WATCOM_DIR = '{RELATIVE_WATCOM}'; "
                   "uv run pytest -q tests/test_hooks.py"),
    ("PowerShell", 'git add tools/reverseapoc/hooks.py; git commit -m "fix hooks.py"'),
    ("PowerShell", "Get-Content tools/x.py | Select-Object -First 20"),
    ("PowerShell", "uv run pytest -q tests/test_hooks.py | Select-String passed"),
    ("Bash", 'test "$(grep -c X tools/reverseapoc/hooks.py)" -ge 1'),
    ("Bash", "git merge-base HEAD main"),
    ("Bash", "git merge-base HEAD main && git diff --stat HEAD -- tools/reverseapoc/hooks.py"),
    ("Bash", "git grep -n foo -- tools/x.py"),
    ("Bash", "git rev-parse --show-toplevel && git ls-files tools/reverseapoc/hooks.py"),
    ("Bash", "git branch --show-current && git add x.py"),
    ("Bash", "git branch --list 'worktree-*' && git add x.py"),
    ("Bash", "git worktree list && git add x.py"), ("Bash", "git stash list && git add x.py"),
    ("Bash", "git show-ref --heads && git check-ignore x.py"),
    ("Bash", "git diff --stat tools/x.py || true"),
    ("Bash", "git diff --no-ext-diff x.py"), ("Bash", "git log --no-textconv -p -- x.py"),
    ("Bash", "uv run reverseapoc causes --json build/driver/r"),
    ("Bash", "uv run reverseapoc causes --json build/driver/r && "
             "git diff tools/reverseapoc/causes.py"),
    ("Bash", f"node {GSD_TOOLS} query frontmatter.get .planning/quick/x/y-PLAN.md"),
    ("Bash", f"INIT=$(node {GSD_TOOLS} query init.quick)"),
    ("Bash", "X=1; uv run python x.py"),
    ("Bash", "TMPDIR=build/tmp uv run pytest -q tests/test_hooks.py"),
    ("Bash", 'N=$(grep -c def tools/x.py); test "$N" -ge 1'),
    ("Bash", "test -f tools/x.py && [ -f x.sh ]"), ("Bash", "diff tools/x.py x.py"),
    ("Bash", "find tools -name x.py"), ("Bash", "grep -n def tools/x.py | sort"),
    ("Bash", "sed -n 1,80p tools/x.py"), ("Bash", "sed -n '1,20p;40,60p' tools/x.py"),
    *(("Bash", line) for line in VERIFY_LINES),
]  # fmt: skip


@pytest.mark.parametrize(("name", "command"), ORDINARY)
def test_worktree_command_allowlist_allows_ordinary_commands(worktree, name, command):
    """261112-fdw, RULINGS fdw: ordinary worktree commands, the sanctioned relative forms, the
    real GSD shapes and this plan's verify lines keep no opinion; their scripts are read."""
    clean_scripts(worktree)
    assert not always(shell(name, command, worktree)).deny, command


FIND_REFUSED = ["-exec bash {} +", "-execdir bash {} +", "-ok rm {} +", "-okdir rm {} +",
                "-delete", "-fls out.txt", "-fprint out.txt", "-fprint0 out.txt",
                "-fprintf out.txt %p"]  # fmt: skip
READ_ONLY_DENIED = [
    "git branch -D x && git add x.py", "git branch -d x && git add x.py",
    "git branch -m a b && git add x.py", "git branch -f x && git add x.py",
    "git branch topic && git add x.py", "git worktree add ../w && git add x.py",
    "git stash && git add x.py", "git grep -Obash foo -- x.py",
    "git grep --open-files-in-pager=vim foo -- x.py", "git grep --op foo -- x.py",
    "git --git-dir=../../../.git log -- x.py", "git --work-tree=tools add x.py",
    "git -c core.pager=less log -- x.py",
    # coordinator amendment (iteration 2): free subcommands refuse --output, --ext-diff, --textconv
    "git diff --output=out.txt x.py", "git diff --output out.txt x.py",
    "git log --outp=out.txt -- x.py", "git diff --ext-diff x.py", "git log -p --ext-diff -- x.py",
    "git show --textconv HEAD -- x.py", "git grep --textconv foo -- x.py",
    *(f"find tools -name x.py {flag}" for flag in FIND_REFUSED),
    "sort --compress-program=./y x.py", "sort --comp=./y x.py",
    "sed -i 1d x.py", "sed --in-place 1d x.py", "sed -n 1,80p x.py -i",
    "sed -n '1e bash y.sh' x.py", "sed -n '1w out.txt' x.py", "sed -n '1r y.sh' x.py",
    "sed -n '/def/p' x.py", "sed 1,80p x.py", "sed -e 1p x.py",
    "awk '{print}' x.py",
    f'GSD_TOOLS={GSD_TOOLS}; node "$GSD_TOOLS" query init.quick',
    "HOME=. git log -- x.py", "Path=. git add x.py", "GIT_EXTERNAL_DIFF=./y git diff x.py",
    "EDITOR=./y git commit x.py", "UV_PYTHON=./y uv run python x.py",
    "NODE_OPTIONS=--require=./y node x.mjs", "PYTHONPATH=y uv run pytest tests/test_hooks.py",
    "PYTEST_ADDOPTS=-py uv run pytest tests/test_hooks.py", "BASH_ENV=./y bash x.sh",
    "SHELLOPTS=xtrace bash x.sh", "BASHOPTS=extdebug bash x.sh", "PS4=x bash x.sh",
]  # fmt: skip


@pytest.mark.parametrize("command", READ_ONLY_DENIED)
def test_worktree_command_allowlist_refuses_dangerous_flags(worktree, command):
    """261112-fdw, coordinator ruling: each widened read-only command fails closed on the flags
    that run a program or write, a variable script word is not a plain path, and an assignment
    to a variable that steers a listed program is refused."""
    clean_scripts(worktree)
    decision = always(shell("Bash", command, worktree))
    assert decision.deny and CANNOT_TELL in decision.reason, command


@pytest.mark.parametrize(("name", "command", "word"), [
    ("PowerShell", "sl tools; & ./x.ps1", "sl"), ("Bash", 'c""d tools && uv run python x.py', "cd"),
])  # fmt: skip
def test_worktree_command_allowlist_reason(worktree, name, command, word):
    decision = always(shell(name, command, worktree))
    assert decision.reason.startswith("reverseapoc hooks: ")
    for part in (name, "agent-x", word, "261112-fdw", CANNOT_TELL):
        assert part in decision.reason, part


def test_worktree_command_allowlist_entry_point(worktree):
    def run(payload: dict) -> subprocess.CompletedProcess[bytes]:
        return _run_entry(json.dumps(payload).encode("utf-8"))

    denied = run(shell("PowerShell", "sl tools; & ./x.ps1", worktree))
    assert denied.returncode == 0, denied.stderr
    assert json.loads(denied.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"
    clean_scripts(worktree)
    allowed = run(shell("Bash", "bash x.sh", worktree))
    assert (allowed.returncode, allowed.stdout) == (0, b""), allowed.stderr


SUBSTITUTIONS = [
    ("Bash", 'echo "$(uv run --directory tools python y.py)"', CANNOT_TELL),
    ("Bash", "echo \"$(bash -c 'node x.mjs')\"", CANNOT_TELL),
    ("Bash", 'echo "`uv run --project tools python y.py`"', CANNOT_TELL),
    ("Bash", 'X="$(uv run --directory tools python y.py)"; git add x.py', CANNOT_TELL),
    ("Bash", 'echo "$(echo "$(uv run --directory t python y.py)")"', CANNOT_TELL),
    ("Bash", "cat x.py <(node --eval 1)", CANNOT_TELL),
    ("PowerShell", 'git commit -m "$(sl tools)"; & ./x.ps1', CANNOT_TELL),
    ("PowerShell", 'echo "$(& ./a.ps1)"; & ./x.ps1', CANNOT_TELL),
    ("Bash", 'echo x > y.py; X="$(uv run python y.py)"', "the same command writes it"),
    ("Bash", 'git diff --exit-code "$(git merge-base HEAD main)" -- tools/x.py', None),
    ("Bash", 'test "$(grep -c X tools/reverseapoc/hooks.py)" -ge 1', None),
    ("Bash", 'echo "$(git rev-parse HEAD)" x.py', None),
    ("Bash", "git commit -m 'literal $(cd tools) in hooks.py docs'", None),
    ("PowerShell", 'git commit -m "fix $(git rev-parse --short HEAD) in hooks.py docs"', None),
]  # fmt: skip


@pytest.mark.parametrize(("name", "command", "expected"), SUBSTITUTIONS)
def test_worktree_command_judges_substitutions(worktree, name, command, expected):
    """261112-fdw A10: each command substitution, quoted or nested, and each PowerShell
    subexpression is held to the allowlist, and its script words are read with the call's (a
    write and a run across the boundary are caught); a single-quoted one is literal."""
    clean_scripts(worktree)
    decision = always(shell(name, command, worktree))
    if expected is None:
        assert not decision.deny, command
        return
    assert decision.deny and expected in decision.reason, command


def test_worktree_command_unterminated_substitution_fails_closed(worktree):
    """261112-fdw A9: an unterminated substitution blocks (the shell would refuse it anyway)."""
    for name, command in (("Bash", 'echo "$(uv run python x.py"'),
                          ("PowerShell", 'git commit -m "$(git status x.py"')):  # fmt: skip
        with pytest.raises(hooks.HookError, match="unterminated"):
            always(shell(name, command, worktree))


@pytest.mark.parametrize("command", ["& ./x.p`s1", '& "./x.p`u{73}1"', "uv run python x.p`y"])
def test_worktree_command_finds_backtick_hidden_scripts(worktree, command):
    """261112-fdw A2: a PowerShell backtick escape no longer hides a script suffix; the word
    still needs the escape, so it cannot be read as written."""
    clean_scripts(worktree)
    decision = always(shell("PowerShell", command, worktree))
    assert decision.deny and "needs shell expansion" in decision.reason, command

QUOTING_DENIED = [
    ("Bash", "bash x.sh $'a'"),          # names a script and contains $'...'
    ("Bash", "bash x.sh # a note"),      # names a script and has a word starting with #
    ("Bash", 'echo "$(echo $\'a\')"; bash x.sh'),  # $'...' inside a substitution
    ("PowerShell", "& ./x.ps1 {#}"),     # any unquoted #, not only at a word start
]
QUOTING_ALLOWED = [
    ("Bash", 'git commit -m "fix #12 in hooks.py"'),   # '#' inside quotes is not a comment
    ("Bash", "echo $'a'"),                             # names no script: unchanged
]


def test_worktree_command_refuses_ansi_c_quotes_and_comments(worktree):
    """261112-fdw review finding 1: a script-naming call with $'...' or a word-initial #
    is denied (fail closed); quoted '#' and calls that name no script are unchanged."""
    clean_scripts(worktree)
    for name, command in QUOTING_DENIED:
        decision = always(shell(name, command, worktree))
        assert decision.deny and CANNOT_TELL in decision.reason, command
    for name, command in QUOTING_ALLOWED:
        assert not always(shell(name, command, worktree)).deny, command



def test_worktree_command_reads_powershell_quotes_as_powershell_does(repo, worktree):
    """261112-fdw A2: a single-quoted backtick stays literal, an escaped verb is the verb
    PowerShell runs, and curly quotes are the quotes PowerShell takes them for."""
    clean_scripts(worktree)
    for name in SHELL_TOOLS:
        assert not always(shell(name, "git commit -m 'fix `hooks.py`'", worktree)).deny, name
    assert not always(shell("PowerShell", "g`it add x.py", worktree)).deny
    (worktree / "x.ps1").write_text(f'WATCOM = "{main_watcom(repo)}"\n', encoding="utf-8")
    decision = always(shell("PowerShell", "& ./x.p\u2018\u2019s1", worktree))
    assert decision.deny and SPELLS_MAIN in decision.reason


RUNSPACE_DENIED = ["& ./a.ps1; & ./x.ps1", "& ./a.ps1; uv run pytest -q tests/test_hooks.py",
                   "& ./a.ps1 | & ./x.ps1", "./a.ps1; git add x.py",
                   '& ./a.ps1; git commit -m "$(git status)"']  # fmt: skip
RUNSPACE_ALLOWED = [("PowerShell", "& ./a.ps1; git status"),
                    ("PowerShell", "uv run python a.py; uv run python x.py"),
                    ("Bash", "bash a.sh; bash x.sh"), ("Bash", "./a.sh; ./x.sh")]  # fmt: skip


def test_worktree_command_powershell_script_run_ends_the_call(worktree):
    """261112-fdw A8: a .ps1 runs in the caller's runspace and can move its location, so no
    script word may follow a direct script run; interpreter runs are child processes."""
    clean_scripts(worktree)
    for command in RUNSPACE_DENIED:
        decision = always(shell("PowerShell", command, worktree))
        assert decision.deny and CANNOT_TELL in decision.reason, command
        assert "261112-fdw" in decision.reason, command
    for name, command in RUNSPACE_ALLOWED:
        assert not always(shell(name, command, worktree)).deny, command


# --- 06-REVIEW CR-02: an #include names a bare header, never a path --------------------------
# A path include could pull an unscanned file (the attempt's notes.md under build/driver/, or any
# other) into the compile, carrying a #pragma or inline asm past the scan.

NOTES_INCLUDE = '#include "../../build/driver/r/ufo2p/func_000A3980/attempt-1/notes.md"\n'
PATH_INCLUDES = {
    "quoted-path": '#include "sub/x.h"\n',
    "angle-path": "#include <../build/x.h>\n",
    "dotdot": '#include "../include/common.h"\n',
    "not-h": '#include "notes.md"\n',
    "notes-md": NOTES_INCLUDE,
    "backslash": '#include "sub\\x.h"\n',
    "absolute": "#include </work/include/common.h>\n",
    "macro": "#include HEADER\n",
    "spaced": '  #  include   "../x.h"\n',
    "continued": '#include \\\n "../x.h"\n',
    "digraph": '%:include "../x.h"\n',
    "trigraph": '??=include "../x.h"\n',
    "comment-split": '#/* x */include "../x.h"\n',
}
BARE_INCLUDES = {
    "quoted": '#include "common.h"\n',
    "angle": "#include <common.h>\n",
    "trailing-comment": '#include "foo.h" /* a note */\n',
    "spaced": '  #  include  <foo_2.h>\n',
}


@pytest.mark.parametrize("name", sorted(PATH_INCLUDES))
@pytest.mark.parametrize("rel", [UNIT, "include/new.h"])
def test_matching_denies_a_path_include(repo, name, rel):
    path = _unit(repo, rel=rel)
    view = _view_unit(repo)
    decision = matching(in_repo(write(native(view), SCAFFOLD + PATH_INCLUDES[name]), repo))
    assert decision.deny, name
    assert "#include" in decision.reason, decision.reason
    assert always(write(native(path), SCAFFOLD + PATH_INCLUDES[name])).deny, name


INCLUDE_PREFIX = ("reverseapoc hooks: an #include names only a bare header name (CR-02, "
                  "configure's D-12 rule): ")  # fmt: skip
# Fix round 2 ruling: <name.h> also resolves in Watcom's own H directory, and game code may need
# toolchain headers (conio.h, i86.h), so the wording names both places and restricts nothing.
INCLUDE_WORDING = ('a bare header name: "name.h" from include/, or <name.h> from include/ or '
                   "the compiler's own headers")  # fmt: skip


@pytest.mark.parametrize("layer", ["matching", "always"])
def test_an_include_denial_has_its_own_prefix(repo, layer):
    """A path include is not inline asm or a #pragma, so its denial says what rule it broke."""
    unit = _view_unit(repo) if layer == "matching" else _unit(repo)
    payload = in_repo(write(native(unit), SCAFFOLD + PATH_INCLUDES["quoted-path"]), repo)
    decision = matching(payload) if layer == "matching" else always(payload)
    assert decision.deny
    assert decision.reason.startswith(INCLUDE_PREFIX), decision.reason
    assert INCLUDE_WORDING in decision.reason, decision.reason
    assert "'\"sub/x.h\"'" in decision.reason
    assert "inline asm" not in decision.reason and "#pragma" not in decision.reason
    asm = in_repo(write(native(unit), SCAFFOLD + "#pragma once\n"), repo)
    if layer == "matching":
        assert "no inline asm and no #pragma of any kind" in matching(asm).reason


@pytest.mark.parametrize("name", sorted(BARE_INCLUDES))
@pytest.mark.parametrize("rel", [UNIT, "include/new.h"])
def test_matching_allows_a_bare_header_include(repo, name, rel):
    path = _unit(repo, rel=rel)
    view = _view_unit(repo)
    assert not matching(in_repo(write(native(view), SCAFFOLD + BARE_INCLUDES[name]), repo)).deny
    assert not always(write(native(path), SCAFFOLD + BARE_INCLUDES[name])).deny


def test_include_words_outside_a_directive_are_allowed(repo):
    path = _view_unit(repo)
    for text in ['/* #include "../x.h" */\n', 'char *s = "#include <../x.h>";\n',
                 'int include_count;\n']:  # fmt: skip
        assert not matching(in_repo(write(native(path), SCAFFOLD + text), repo)).deny, text


def test_an_edit_that_introduces_a_path_include_is_denied(repo):
    unit, view = _unit(repo), _view_unit(repo)
    payload = in_repo(edit(native(view), '#include "common.h"', NOTES_INCLUDE.rstrip("\n")), repo)
    decision = matching(payload)
    assert decision.deny and "#include" in decision.reason
    assert always(edit(native(unit), '#include "common.h"', NOTES_INCLUDE.rstrip("\n"))).deny
    # completing a path out of a bare name is caught on the post-edit text
    completed = matching(in_repo(edit(native(view), '"common.h"', '"../common.h"'), repo))
    assert completed.deny and "#include" in completed.reason


# --- 07-04: per-session views (D-24, P6), owner-only cflags (D-27 P3), naming state (D-19) -----

VIEW_CLAIM = "ufo2p/u_000a34f0"
ATTEMPT = ("build", "driver", "r", "ufo2p", "func_000A3980", "attempt-1")


def _attempt(repo: Path) -> Path:
    return repo.joinpath(*ATTEMPT)


def _view_path(repo: Path, claim: str = VIEW_CLAIM) -> Path:
    exe, unit = claim.split("/")
    return _attempt(repo) / "view" / "src" / exe / f"{unit}.c"


def _view_unit(repo: Path, claim: str = VIEW_CLAIM, text: str = SCAFFOLD) -> Path:
    path = _view_path(repo, claim)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


def view_env(repo: Path, *, unit_file: Path | None = None, kind: str | None = None) -> dict:
    """A view-mode session's env (D-24): claim, private unit file, notes and proposals."""
    attempt = _attempt(repo)
    env = {
        "REVERSEAPOC_CLAIM": VIEW_CLAIM,
        "REVERSEAPOC_UNIT_FILE": native(unit_file or _view_path(repo)),
        "REVERSEAPOC_ATTEMPT_NOTES": native(attempt / "notes.md"),
        "REVERSEAPOC_PROPOSALS": native(attempt / "proposals.jsonl"),
    }
    if kind is not None:
        env["REVERSEAPOC_SESSION_KIND"] = kind
    return env


def test_view_unit_is_writable(repo):
    unit = _view_unit(repo)
    env = view_env(repo)
    for form in [native(unit), unit.as_posix()]:
        assert not always(write(form, SCAFFOLD), env).deny, form
        assert not matching(in_repo(write(form, SCAFFOLD), repo), env).deny, form
    change = edit(native(unit), "INCLUDE_ASM(func_00010010);", "int x;")
    assert not always(change, env).deny
    assert not matching(in_repo(change, repo), env).deny
    notes = _attempt(repo) / "notes.md"
    assert not matching(in_repo(write(native(notes), "# notes\n"), repo), env).deny


def test_view_mode_denies_src_and_others(repo):
    _view_unit(repo)
    env = view_env(repo)
    others = [_unit(repo), _view_path(repo, "ufo2p/u_other"),
              _attempt(repo) / "view" / "include" / "x.h", repo / "include" / "x.h",
              repo / "src" / "ufo2p" / "u_other.c", repo / "tools" / "x.py",
              _attempt(repo) / "x.md"]  # fmt: skip
    for target in others:
        assert matching(in_repo(write(native(target), SCAFFOLD), repo), env).deny, target


def test_view_unit_is_scanned(repo):
    unit = _view_unit(repo)
    env = view_env(repo)
    asm = edit(native(unit), "INCLUDE_ASM(func_00010010);", "void f(void) { __asm { int 3 } }")
    decision = always(asm, env)
    assert decision.deny and "no inline asm" in decision.reason, decision.reason
    assert matching(in_repo(asm, repo), env).deny
    pragma = edit(native(unit), "INCLUDE_ASM(func_00010010);", "#pragma once")
    decision = matching(in_repo(pragma, repo), env)
    assert decision.deny and "#pragma of any kind" in decision.reason, decision.reason
    assert always(write(native(unit), SCAFFOLD + "_asm int 3\n"), env).deny


def test_proposals_file_is_writable(repo):
    env = view_env(repo)
    proposals = _attempt(repo) / "proposals.jsonl"
    line = '{"kind": "rename"}\n'
    assert not always(write(native(proposals), line), env).deny
    assert not matching(in_repo(write(native(proposals), line), repo), env).deny
    for other in [_attempt(repo) / "proposal.jsonl", _attempt(repo) / "other.jsonl",
                  _attempt(repo).parent / "attempt-2" / "proposals.jsonl"]:  # fmt: skip
        assert always(write(native(other), line), env).deny, other
        assert matching(in_repo(write(native(other), line), repo), env).deny, other


def _every_edit_tool(path: str) -> list[dict]:
    notebook = {"tool_name": "NotebookEdit",
                "tool_input": {"notebook_path": path, "new_source": "x"}}  # fmt: skip
    return [write(path), edit(path, "a", "b"), multi_edit(path, ("a", "b")), notebook]


def _owner_only(repo: Path, rel: str) -> None:
    """D-27 P3: every edit tool is denied the owner-only cflags file `rel` with no env at all,
    naming D-12 and the owner's own verbs, in every path form."""
    for form in _forms(repo, rel):
        for payload in _every_edit_tool(form):
            decision = always(payload)
            assert decision.deny, (form, payload["tool_name"])
            assert "D-12" in decision.reason, decision.reason
            assert "reverseapoc flags" in decision.reason, decision.reason


def test_always_layer_protects_cflags(repo):
    _owner_only(repo, "config/cflags.txt")
    reason = always(write(native(repo / "config" / "cflags.txt"))).reason
    assert "flags approve" in reason and "flags default" in reason, reason


def test_always_layer_protects_the_proposal_queue(repo):
    _owner_only(repo, "config/cflags-proposals.toml")


@pytest.mark.parametrize("exe", ["ufo2p", "tacp"])
def test_view_mode_denies_symbols_csv_with_d19_reason(repo, exe):
    _view_unit(repo)
    symbols = repo / "config" / exe / "symbols.csv"
    decision = matching(in_repo(write(native(symbols), "x\n"), repo), view_env(repo))
    assert decision.deny
    assert "D-19" in decision.reason and "proposals.jsonl" in decision.reason, decision.reason


@pytest.mark.parametrize("name", ["fx.h", "common.h", "sub/x.h"])
def test_view_mode_denies_headers_with_d19_reason(repo, name):
    _view_unit(repo)
    header = repo / "include" / name
    decision = matching(in_repo(write(native(header), "int fx;\n"), repo), view_env(repo))
    assert decision.deny
    assert "D-19" in decision.reason, decision.reason
    other = matching(in_repo(write(native(repo / "tools" / "x.py")), repo), view_env(repo))
    assert other.deny and "D-24" in other.reason and "D-19" not in other.reason, other.reason


LEGACY_REASON = "a session needs the driver's REVERSEAPOC_UNIT_FILE (D-24)"


def test_claim_without_unit_file_writes_nothing(repo):
    """07-13 (T-07-39): the Phase 6 single-session allowlist is gone. With a claim, notes and
    proposals but no REVERSEAPOC_UNIT_FILE, every write is denied naming D-24: the shared unit,
    a new header, notes.md, proposals.jsonl and a view-shaped unit alike."""
    notes = _attempt(repo) / "notes.md"
    proposals = _attempt(repo) / "proposals.jsonl"
    env = {**CLAIM, "REVERSEAPOC_ATTEMPT_NOTES": native(notes),
           "REVERSEAPOC_PROPOSALS": native(proposals)}  # fmt: skip
    targets = [_unit(repo), repo / "include" / "fx.h", notes, proposals,
               repo / "config" / "ufo2p" / "symbols.csv"]  # fmt: skip
    for target in targets:
        decision = matching(in_repo(write(native(target), SCAFFOLD), repo), env)
        assert decision.deny, target
        assert LEGACY_REASON in decision.reason, decision.reason
    # a view-shaped unit is build output to a session the driver gave no unit file
    view = matching(in_repo(write(native(_view_unit(repo)), SCAFFOLD), repo), env)
    assert view.deny and "build/ is protected" in view.reason, view.reason
    claim = "ufo2p/u_000a34f0"
    for rel in [UNIT, "include/new.h", "build/driver/r/proposals.jsonl"]:
        assert not hooks.matching_write_allowed(
            rel, claim=claim, notes=None, tracked=lambda _: False,
            proposals="build/driver/r/proposals.jsonl",
        ), rel  # fmt: skip
    assert matching(bash(f"{WRAPPER} check", repo), env).deny is False  # Bash keeps its rules


def test_legacy_header_allowance_gone(repo):
    """The old F5 case: a new include/x.h with only CLAIM and NOTES set is denied."""
    notes = _attempt(repo) / "notes.md"
    env = {**CLAIM, "REVERSEAPOC_ATTEMPT_NOTES": native(notes)}
    decision = matching(in_repo(write(native(repo / "include" / "x.h"), "int x;\n"), repo), env)
    assert decision.deny and LEGACY_REASON in decision.reason, decision.reason
    assert not hooks.matching_write_allowed("include/x.h", claim="ufo2p/u_000a34f0",
                                            notes=None, tracked=lambda _: False)  # fmt: skip


def test_session_env_names():
    assert hooks.UNIT_FILE_ENV == "REVERSEAPOC_UNIT_FILE"
    assert hooks.PROPOSALS_ENV == "REVERSEAPOC_PROPOSALS"
    assert hooks.SESSION_KIND_ENV == "REVERSEAPOC_SESSION_KIND"
    assert hooks.SESSION_KINDS == ("matching", "readability")


def test_readability_kind_same_allowlist(repo):
    """D-17/D-18: a readability session gets the view-mode allowlist unchanged, and only in view
    mode (the legacy allowlist would let it write include/, which is naming state, D-19)."""
    unit = _view_unit(repo)
    env = view_env(repo, kind="readability")
    allowed = [unit, _attempt(repo) / "notes.md", _attempt(repo) / "proposals.jsonl"]
    for target in allowed:
        assert not matching(in_repo(write(native(target), SCAFFOLD), repo), env).deny, target
    denied = [_unit(repo), repo / "include" / "fx.h", repo / "config" / "ufo2p" / "symbols.csv",
              repo / "tools" / "x.py", _view_path(repo, "ufo2p/u_other")]  # fmt: skip
    for target in denied:
        assert matching(in_repo(write(native(target), SCAFFOLD), repo), env).deny, target
    legacy = {**CLAIM, "REVERSEAPOC_SESSION_KIND": "readability"}
    for target in [_unit(repo), repo / "include" / "fx.h"]:
        decision = matching(in_repo(write(native(target), SCAFFOLD), repo), legacy)
        assert decision.deny and "REVERSEAPOC_UNIT_FILE" in decision.reason, decision.reason


# ---- 07.2-02 (999.5, D-04, D-26): giveup.json and the matching-only `attempt giveup` ----

GIVEUP_JSON = '{"category": "other", "tried": "a", "still_differs": "b", "suspected_cause": "c"}'


def test_bash_allows_giveup_only_in_a_matching_session(repo):
    command = f"{WRAPPER} giveup"
    assert hooks.bash_allowed(command, kind="matching")
    assert hooks.bash_allowed(command)  # absent kind: a matching run
    assert not hooks.bash_allowed(command, kind="readability")
    assert not hooks.bash_allowed(f"{WRAPPER} giveup x", kind="matching")
    _view_unit(repo)
    assert not matching(bash(command, repo, None)).deny
    decision = matching(bash(command, repo, None), view_env(repo, kind="readability"))
    assert decision.deny and "giveup" not in decision.reason, decision.reason
    assert f"{WRAPPER} context" in decision.reason


def test_bash_chars_unchanged():
    """T-07.2-04: the injection boundary is not loosened for the new form."""
    assert hooks._BASH_CHARS.pattern == r"[A-Za-z0-9_ -]+"


def test_matching_allows_the_giveup_json_beside_the_notes(repo):
    """D-26: a matching session may write giveup.json beside its notes.md, a readability
    session may not, and a giveup.json anywhere else under build/driver/ is denied."""
    _view_unit(repo)
    giveup = _attempt(repo) / "giveup.json"
    assert hooks.GIVEUP_NAME == "giveup.json"
    assert not matching(in_repo(write(native(giveup), GIVEUP_JSON), repo)).deny
    upper = repo / giveup.relative_to(repo).as_posix().upper()
    assert not matching(in_repo(write(native(upper), GIVEUP_JSON), repo)).deny
    readability = view_env(repo, kind="readability")
    assert matching(in_repo(write(native(giveup), GIVEUP_JSON), repo), readability).deny
    elsewhere = [_attempt(repo).parent / "attempt-2" / "giveup.json",
                 _attempt(repo) / "view" / "giveup.json",
                 repo / "build" / "driver" / "giveup.json",
                 _attempt(repo) / "giveup.json.bak"]  # fmt: skip
    for target in elsewhere:
        assert matching(in_repo(write(native(target), GIVEUP_JSON), repo)).deny, target


def test_always_exempts_only_the_notes_sibling_giveup(repo):
    notes = repo / "build" / "driver" / "run1" / "ufo2p" / "func_000A3980" / "a-1" / "notes.md"
    env = {"REVERSEAPOC_ATTEMPT_NOTES": native(notes)}
    giveup = notes.with_name("giveup.json")
    assert not always(write(native(giveup)), env).deny
    assert always(write(native(giveup)), {}).deny
    assert always(write(native(notes.parent.parent / "giveup.json")), env).deny
    assert always(write(native(notes.with_name("giveup.jsonl"))), env).deny


def test_matching_write_allowed_takes_the_session_kind():
    claim = "ufo2p/u_000a34f0"
    base = "build/driver/r/ufo2p/func_000A3980/attempt-1"
    paths = {"notes": f"{base}/notes.md", "unit_file": f"{base}/view/src/ufo2p/u_000a34f0.c",
             "proposals": f"{base}/proposals.jsonl"}  # fmt: skip

    def allowed(rel: str, **kind) -> bool:
        return hooks.matching_write_allowed(rel, claim=claim, tracked=lambda _: False,
                                            **paths, **kind)  # fmt: skip

    assert allowed(f"{base}/giveup.json")
    assert allowed(f"{base}/GIVEUP.JSON")
    assert allowed(f"{base}/giveup.json", kind="matching")
    assert not allowed(f"{base}/giveup.json", kind="readability")
    assert allowed(f"{base}/notes.md", kind="readability")
    assert not allowed("build/driver/r/ufo2p/func_000A3980/giveup.json")
    assert not allowed(f"{base}/view/giveup.json")


# ---- 07.2-03 (999.6, D-01, D-26): plan.json and check-note.json beside the notes ----

SESSION_JSON = '{"change": "a", "why": "b", "expect": "c"}'


def test_bash_allows_plan_only_in_a_matching_session(repo):
    command = f"{WRAPPER} plan"
    assert hooks.bash_allowed(command, kind="matching")
    assert hooks.bash_allowed(command)  # absent kind: a matching run
    assert not hooks.bash_allowed(command, kind="readability")
    assert not hooks.bash_allowed(f"{WRAPPER} plan x", kind="matching")  # it takes no argument
    _view_unit(repo)
    assert not matching(bash(command, repo, None)).deny
    assert matching(bash(command, repo, None), view_env(repo, kind="readability")).deny


def test_session_file_names():
    assert (hooks.PLAN_NAME, hooks.CHECK_NOTE_NAME) == ("plan.json", "check-note.json")
    assert hooks.SESSION_FILE_NAMES == ("giveup.json", "plan.json", "check-note.json")


@pytest.mark.parametrize("name", ["plan.json", "check-note.json"])
def test_matching_allows_the_plan_and_note_beside_the_notes(repo, name):
    """D-26: a matching session may write plan.json and check-note.json beside its notes.md, a
    readability session may not, and either name anywhere else under build/driver/ is denied."""
    _view_unit(repo)
    target = _attempt(repo) / name
    assert not matching(in_repo(write(native(target), SESSION_JSON), repo)).deny
    upper = repo / target.relative_to(repo).as_posix().upper()
    assert not matching(in_repo(write(native(upper), SESSION_JSON), repo)).deny
    readability = view_env(repo, kind="readability")
    assert matching(in_repo(write(native(target), SESSION_JSON), repo), readability).deny
    elsewhere = [_attempt(repo).parent / "attempt-2" / name, _attempt(repo) / "view" / name,
                 _attempt(repo) / "checks" / name, repo / "build" / "driver" / name,
                 _attempt(repo) / f"{name}.bak"]  # fmt: skip
    for path in elsewhere:
        assert matching(in_repo(write(native(path), SESSION_JSON), repo)).deny, path


@pytest.mark.parametrize("name", ["plan.json", "check-note.json"])
def test_always_exempts_only_the_notes_sibling_plan_and_note(repo, name):
    notes = repo / "build" / "driver" / "run1" / "ufo2p" / "func_000A3980" / "a-1" / "notes.md"
    env = {"REVERSEAPOC_ATTEMPT_NOTES": native(notes)}
    assert not always(write(native(notes.with_name(name))), env).deny
    assert always(write(native(notes.with_name(name))), {}).deny
    assert always(write(native(notes.parent.parent / name)), env).deny
    assert always(write(native(notes.parent / "checks" / name)), env).deny


@pytest.mark.parametrize("name", ["plan.json", "check-note.json"])
def test_matching_write_allowed_admits_the_plan_and_note(name):
    claim = "ufo2p/u_000a34f0"
    base = "build/driver/r/ufo2p/func_000A3980/attempt-1"
    paths = {"notes": f"{base}/notes.md", "unit_file": f"{base}/view/src/ufo2p/u_000a34f0.c",
             "proposals": f"{base}/proposals.jsonl"}  # fmt: skip

    def allowed(rel: str, **kind) -> bool:
        return hooks.matching_write_allowed(rel, claim=claim, tracked=lambda _: False,
                                            **paths, **kind)  # fmt: skip

    assert allowed(f"{base}/{name}")
    assert allowed(f"{base}/{name.upper()}")
    assert not allowed(f"{base}/{name}", kind="readability")
    assert not allowed(f"build/driver/r/ufo2p/func_000A3980/{name}")
    assert not allowed(f"{base}/checks/0001.note.json")


@pytest.mark.parametrize("kind", ["other", "", "Matching", "readability "])
def test_unknown_kind_denies_writes(repo, kind):
    unit = _view_unit(repo)
    notes = _attempt(repo) / "notes.md"
    legacy = {**CLAIM, "REVERSEAPOC_ATTEMPT_NOTES": native(notes),
              "REVERSEAPOC_SESSION_KIND": kind}  # fmt: skip
    # each env's own allowlist, which an unknown kind closes
    proposals = _attempt(repo) / "proposals.jsonl"
    for env, targets in [(view_env(repo, kind=kind), [unit, notes, proposals]),
                         (legacy, [notes, _unit(repo), repo / "include" / "fx.h"])]:  # fmt: skip
        for target in targets:
            decision = matching(in_repo(write(native(target), SCAFFOLD), repo), env)
            assert decision.deny, (env, target)
            assert "matching" in decision.reason and "readability" in decision.reason


@pytest.mark.parametrize("claim", ["ufo2p/u_other", "tacp/u_000a34f0"])
def test_unit_file_for_another_unit_is_not_exempt(repo, claim):
    """T-07-12: a unit file env naming another unit than the claim stays under build/'s
    protection, in both layers."""
    other = _view_unit(repo, claim)
    env = view_env(repo, unit_file=other)
    decision = always(write(native(other), SCAFFOLD), env)
    assert decision.deny and "build/" in decision.reason, decision.reason
    assert matching(in_repo(write(native(other), SCAFFOLD), repo), env).deny


@pytest.mark.parametrize(
    "parts",
    [("build", "other", "view", "src", "ufo2p", "u_000a34f0.c"),
     ("build", "view", "src", "ufo2p", "u_000a34f0.c"),
     ("build", "driver", "view", "src", "ufo2p", "u_000a34f0.c"),
     ("build", "driver", "r", "src", "ufo2p", "u_000a34f0.c"),
     ("build", "driver", "r", "view", "ufo2p", "u_000a34f0.c"),
     ("build", "driver", "r", "view", "src", "ufo2p", "u_000a34f0.h"),
     ("view", "src", "ufo2p", "u_000a34f0.c")],
)  # fmt: skip
def test_unit_file_outside_build_driver_is_not_exempt(repo, parts):
    path = repo.joinpath(*parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(SCAFFOLD.encode("utf-8"))
    env = view_env(repo, unit_file=path)
    assert matching(in_repo(write(native(path), SCAFFOLD), repo), env).deny
    if parts[0] == "build":
        assert always(write(native(path), SCAFFOLD), env).deny
    proposals = repo / "build" / "other" / "proposals.jsonl"
    env = {**view_env(repo), "REVERSEAPOC_PROPOSALS": native(proposals)}
    assert always(write(native(proposals), "{}\n"), env).deny


def test_session_paths_need_every_build_form_to_fit(repo):
    """Only the exact shapes count: a unit file whose form against one checkout fits but whose
    form against an enclosing checkout lies elsewhere under build/ is not a session path."""
    env = view_env(repo)
    found = hooks._session_paths(env, "")
    assert native(_view_path(repo)).replace("\\", "/").casefold() in found
    assert (_attempt(repo) / "proposals.jsonl").as_posix().casefold() in found
    inner = repo / "build" / "inner"
    (inner / ".git").mkdir(parents=True)
    nested = inner.joinpath(*ATTEMPT, "view", "src", "ufo2p", "u_000a34f0.c")
    assert hooks._session_paths({**env, "REVERSEAPOC_UNIT_FILE": native(nested),
                                 "REVERSEAPOC_PROPOSALS": ""}, "") == frozenset()  # fmt: skip
    assert hooks._session_paths({"REVERSEAPOC_PROPOSALS": native(nested)}, "") == frozenset()


def _unusable_unit_file(repo: Path, form: str) -> str:
    """A REVERSEAPOC_UNIT_FILE value the matching layer cannot place as one path in the
    checkout, so `_session_relative` gives None."""
    view = _view_unit(repo)
    if form == "outside":
        return native(repo.parent / "elsewhere" / view.relative_to(repo))
    if form == "home":
        return "~/" + view.relative_to(repo).as_posix()
    if form == "nul":
        return native(view) + "\0"
    link = repo / "link.c"
    target = view if form == "symlink-inside" else repo.parent / "elsewhere.c"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symlink creation needs privileges on this host")
    return native(link)


@pytest.mark.parametrize("form", ["outside", "home", "nul", "symlink-inside", "symlink-outside"])
def test_unusable_unit_file_denies_every_write(repo, form):
    """Fix round 1: a set but unusable REVERSEAPOC_UNIT_FILE denies every write; it never falls
    back to the legacy allowlist (src/<exe>/<unit>.c, a new include/*.h, notes.md)."""
    env = view_env(repo)
    env["REVERSEAPOC_UNIT_FILE"] = _unusable_unit_file(repo, form)
    for target in [_unit(repo), repo / "include" / "fx.h", _attempt(repo) / "notes.md"]:
        decision = matching(in_repo(write(native(target), SCAFFOLD), repo), env)
        assert decision.deny, (form, target)
        assert "REVERSEAPOC_UNIT_FILE" in decision.reason, decision.reason
    for target in [_view_path(repo), _attempt(repo) / "proposals.jsonl"]:
        assert matching(in_repo(write(native(target), SCAFFOLD), repo), env).deny, (form, target)


def test_unit_file_with_two_forms_denies_every_write(repo, monkeypatch):
    """The symlink case without symlink privileges: the host resolves the env path (an alias,
    an 8.3 name) to another file in the checkout, so it has two forms and names no single path."""
    view = _view_unit(repo)
    alias = repo / "alias.c"
    real = os.path.realpath

    def aliased(path, **kwargs):
        return str(view) if Path(path) == alias else real(path, **kwargs)

    monkeypatch.setattr(os.path, "realpath", aliased)
    env = {**view_env(repo), "REVERSEAPOC_UNIT_FILE": native(alias)}
    for target in [_unit(repo), repo / "include" / "fx.h", _attempt(repo) / "notes.md", view]:
        decision = matching(in_repo(write(native(target), SCAFFOLD), repo), env)
        assert decision.deny, target
    reason = matching(in_repo(write(native(_unit(repo)), SCAFFOLD), repo), env).reason
    assert "REVERSEAPOC_UNIT_FILE" in reason, reason


def test_wrong_shape_unit_file_keeps_the_view_allowlist(repo):
    """A unit file under build/ at the wrong shape is placeable, so the session stays in view
    mode: it never gains the legacy src/ and include/ allowlist, and the file is not writable."""
    wrong = repo / "build" / "other" / "view" / "src" / "ufo2p" / "u_000a34f0.c"
    env = view_env(repo, unit_file=wrong)
    for target in [_unit(repo), repo / "include" / "fx.h", wrong, _view_path(repo)]:
        assert matching(in_repo(write(native(target), SCAFFOLD), repo), env).deny, target


@pytest.mark.parametrize("name", sorted(PATH_INCLUDES))
def test_view_unit_include_rule(repo, name):
    unit = _view_unit(repo)
    env = view_env(repo)
    text = SCAFFOLD + PATH_INCLUDES[name]
    for decision in [always(write(native(unit), text), env),
                     matching(in_repo(write(native(unit), text), repo), env)]:  # fmt: skip
        assert decision.deny, name
        assert decision.reason.startswith(INCLUDE_PREFIX), decision.reason
    bare = SCAFFOLD + BARE_INCLUDES["quoted"]
    assert not matching(in_repo(write(native(unit), bare), repo), env).deny


# --- 07.2-12 (D-10): an egress session reads neither orig/ nor third_party/ -------------------


def _egress_reads(repo: Path) -> list[dict]:
    """Read, Glob and Grep of the game files and the compiler, by path and by pattern."""
    return [
        tool("Read", repo, file_path=native(repo / "orig" / "UFO2P.EXE")),
        tool("Read", repo, file_path=native(repo / "ORIG" / "tacp.exe")),  # NTFS: any case
        tool("Glob", repo, pattern="*", path=native(repo / "orig")),
        tool("Glob", repo, pattern="orig/**"),
        tool("Glob", repo, pattern="{src,third_party}/**/*.h"),
        tool("Grep", repo, pattern="x", path=native(repo / "third_party" / "watcom")),
        tool("Grep", repo, pattern="x", glob="third_party/**"),
        tool("Grep", repo, pattern="x", path=native(repo / "orig") + os.sep),
    ]


def test_egress_session_cannot_read_orig(repo):
    """With REVERSEAPOC_EGRESS=1 (a session of a non-Anthropic arm), every read of orig/ or
    third_party/ is denied naming D-10; without it the same reads behave as today, and other
    reads of the egress session do too."""
    egress = {**view_env(repo), hooks.EGRESS_ENV: "1"}
    assert hooks.EGRESS_ENV == "REVERSEAPOC_EGRESS"
    for payload in _egress_reads(repo):
        decision = matching(payload, egress)
        assert decision.deny and "D-10" in decision.reason, payload["tool_input"]
        assert not matching(payload).deny, payload["tool_input"]
    for payload in (tool("Read", repo, file_path=native(repo / "src" / "ufo2p" / "x.c")),
                    tool("Grep", repo, pattern="x", path=native(repo / "include")),
                    tool("Glob", repo, pattern="src/**/*.c")):  # fmt: skip
        assert not matching(payload, egress).deny, payload["tool_input"]


def _egress_bypasses(repo: Path) -> list[dict]:
    """Security review of 07.2-12 (HIGH, MEDIUM): spellings the first egress rule let through.
    Paths through another root form (a worktree's checkout under .claude/worktrees/, an
    ancestor holding a planted .git), and wildcard patterns or recursive searches that reach
    orig/ or third_party/ without naming either literally. gitignore is never relied on."""
    worktree = repo / ".claude" / "worktrees" / "agent-x"
    (worktree / ".git").parent.mkdir(parents=True, exist_ok=True)
    (worktree / ".git").write_text("gitdir: ../../../.git/worktrees/agent-x\n", encoding="utf-8")
    nested = repo / "src" / "nested"
    (nested / ".git").mkdir(parents=True, exist_ok=True)
    return [
        tool("Read", repo, file_path=native(worktree / "orig" / "UFO2P.EXE")),
        tool("Read", repo, file_path=native(nested / "orig" / "UFO2P.EXE")),
        tool("Grep", repo, pattern="x", path=native(worktree / "third_party" / "watcom")),
        tool("Glob", repo, pattern="o*ig/**"),
        tool("Glob", repo, pattern="or?g/*"),
        tool("Glob", repo, pattern="third_*/**"),
        tool("Glob", repo, pattern="{src,thi*}/**"),
        tool("Glob", repo, pattern="*"),
        tool("Glob", repo, pattern="**/*.EXE"),
        tool("Glob", repo, pattern="*/UFO2P.EXE"),
        tool("Glob", repo, pattern="*.EXE"),  # may match at any depth, as a ripgrep glob does
        tool("Glob", repo, pattern="worktrees/*/orig/*", path=native(repo / ".claude")),
        tool("Glob", repo, pattern=".claude/**/UFO2P.EXE"),
        tool("Glob", repo, pattern="*", path=native(worktree)),
        tool("Grep", repo, pattern="x"),  # the whole checkout, orig/ included
        tool("Grep", repo, pattern="x", glob="*.EXE"),  # a basename glob at any depth
        tool("Grep", repo, pattern="x", path=native(repo / ".claude")),
        tool("Grep", repo, pattern="x", path=native(worktree)),
    ]


def test_egress_session_cannot_read_orig_through_any_form(repo):
    egress = {**view_env(repo), hooks.EGRESS_ENV: "1"}
    passed = [payload["tool_input"] for payload in _egress_bypasses(repo)
              if not matching(payload, egress).deny]  # fmt: skip
    assert passed == []


@pytest.mark.parametrize("pattern", ["@(orig)/*", "+(o)rig/**", "!(src)/**", "!src/**",
                                     "orig|src/*", "third@(_party)/**",
                                     ".claude/@(worktrees)/x/*", "*(x)/UFO2P.EXE"])  # fmt: skip
def test_egress_patterns_fail_closed_on_other_glob_syntax(repo, pattern):
    """Security review (MEDIUM): fnmatch does not model extglob, alternation or negation, so a
    pattern segment holding anything but [A-Za-z0-9._-] and the plain wildcards * and ? is
    judged as one that can match any run of segments."""
    egress = {**view_env(repo), hooks.EGRESS_ENV: "1"}
    assert matching(tool("Glob", repo, pattern=pattern), egress).deny, pattern
    assert not matching(tool("Glob", repo, pattern=pattern)).deny, pattern  # as today
    scoped = tool("Glob", repo, pattern="src/@(ufo2p)/*.c")  # below src/: cannot reach either
    assert not matching(scoped, egress).deny


def test_egress_session_keeps_scoped_searches(repo):
    """What an egress session still may do: read and search below src/, include/ and its own
    attempt directory, with globs that stay there."""
    egress = {**view_env(repo), hooks.EGRESS_ENV: "1"}
    for payload in (tool("Glob", repo, pattern="src/ufo2p/*.c"),
                    tool("Glob", repo, pattern="*.h", path=native(repo / "include")),
                    tool("Glob", repo, pattern="src/**/*.c"),
                    tool("Grep", repo, pattern="x", path=native(repo / "src"), glob="*.c"),
                    tool("Read", repo,
                         file_path=native(repo / "docs" / "matching.md"))):  # fmt: skip
        assert not matching(payload, egress).deny, payload["tool_input"]


# --- the drive write guard (todo drive-write-guard) -------------------------------------------
# While a `reverseapoc drive` holds build/driver/drive.lock (a live OS lock), the always layer
# refuses edits under that checkout and shell commands that write there or run tests, uv or the
# CLI from it. A lock file no process holds is stale and blocks nothing. The locks are held by a
# child process in a temp checkout, never in this one.

HOLDER = """
import sys
from reverseapoc.locks import ProcessLock
lock = ProcessLock(sys.argv[1])
print("held" if lock.try_acquire() else "busy", flush=True)
sys.stdin.readline()
"""


@pytest.fixture
def live_drive(repo):
    """`repo` while a child process holds its build/driver/drive.lock, as a running drive does."""
    lock = repo / "build" / "driver" / "drive.lock"
    child = subprocess.Popen([sys.executable, "-c", HOLDER, str(lock)], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, text=True)  # fmt: skip
    try:
        assert child.stdout.readline().strip() == "held"
        yield repo
    finally:
        child.stdin.close()
        child.wait(timeout=60)


@pytest.fixture
def stale_drive(repo):
    """`repo` with the lock file a finished drive leaves behind, held by nobody."""
    lock = repo / "build" / "driver" / "drive.lock"
    lock.parent.mkdir(parents=True)
    lock.write_bytes(b"")
    return repo


@pytest.fixture
def scratch(tmp_path):
    """A directory outside the checkout, as the scratchpad clone is."""
    path = tmp_path / "scratch"
    path.mkdir()
    return path


def guard(payload: dict, repo: Path, env: dict | None = None) -> hooks.Decision:
    """The always layer as the coordinator's session runs it: its project dir is `repo`."""
    return always(payload, {hooks.PROJECT_ENV: str(repo), **(env or {})})


def _edit_payload(repo: Path, rel: str, cwd: Path) -> dict:
    return {**write(native(repo / rel)), "cwd": str(cwd)}


@pytest.mark.parametrize("rel", ["tools/reverseapoc/driver.py", "tests/test_x.py",
                                 "docs/notes.md", ".planning/todos/pending/x.md",
                                 ".claude/worktrees/agent-x/tools/reverseapoc/x.py"])  # fmt: skip
def test_drive_guard_refuses_edits_under_the_checkout(live_drive, rel):
    decision = guard(_edit_payload(live_drive, rel, live_drive), live_drive)
    assert decision.deny, rel
    assert "drive.lock" in decision.reason
    assert "clone" in decision.reason  # it names the scratchpad-clone route


def test_drive_guard_refuses_every_edit_tool(live_drive):
    target = native(live_drive / "tools" / "x.py")
    notebook = tool("NotebookEdit", live_drive, notebook_path=native(live_drive / "n.ipynb"),
                    new_source="x")  # fmt: skip
    for payload in (edit(target, "a", "b"), {**edit(target, "a", "b"), "tool_name": "MultiEdit"},
                    notebook):  # fmt: skip
        assert guard({**payload, "cwd": str(live_drive)}, live_drive).deny, payload["tool_name"]


def test_drive_guard_allows_edits_outside_the_checkout(live_drive, scratch):
    payload = {**write(native(scratch / "clone" / "tools" / "x.py")), "cwd": str(live_drive)}
    assert not guard(payload, live_drive).deny


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
def test_drive_guard_allows_edits_without_a_live_drive(state, request):
    repo = request.getfixturevalue(state)
    assert not guard(_edit_payload(repo, "tools/reverseapoc/x.py", repo), repo).deny


REFUSED_BASH = [
    "uv run pytest -q tests/test_hooks.py",
    "uv run --frozen pytest",
    "uv sync --locked",
    "uv run --frozen reverseapoc gate --all",
    "uv run --no-project pytest",
    "uv run --no-project python -m pytest",
    "pytest -q",
    "python -m pytest tests",
    "ruff check .",
    "ninja verify",
    "docker compose run --rm test",
    "git status",
    "git -C . status --short",
    "git commit -m x",
    "git add tools/x.py",
    "git checkout main",
    "git merge worktree-x",
    "git --no-optional-locks commit -m x",
    "git log --output=x.txt",
    "echo x > tools/x.py",
    "cat a >> docs/notes.md",
    "rm -rf build/driver/x",
    "cp /tmp/x tools/x.py",
    "cp tools/x.py tools/y.py",
    # todo drive-hook-read-only-verbs: a copy, archive, fetch or find that writes the checkout
    "cp {scratch}/x {repo}/y",
    "cp -t {repo} {scratch}/x",
    "cp --target-directory={repo} {scratch}/x",
    "cp -l tools/x.py {scratch}/x.py",  # a hard link out lets a later write reach the checkout
    "cp -s tools/x.py {scratch}/x.py",
    "tar -xf {scratch}/x.tar -C {repo}",
    "tar -xf {scratch}/x.tar",  # extracts into the cwd, the checkout
    "tar -c -C {scratch} a | tar -x",
    "tar -cf tools/x.tar -C {scratch} a",
    "tar -tf tools/x.tar",  # any -f under the checkout
    "tar -xf {scratch}/x.tar --to-command=sh -C {scratch}",
    "tar -rf {scratch}/x.tar tools",
    "tar cf {scratch}/x.tar tools",  # old-style options are not read
    "git pull",
    "git --no-optional-locks pull --ff-only {scratch}/clone main",
    "git --no-optional-locks fetch {scratch}/clone",
    "cd {scratch}/clone && git fetch --upload-pack=x {repo}",
    "git -C {repo} --no-optional-locks fetch {scratch}/clone",
    "find {repo} -exec rm {} \\;",
    "find {repo} -delete",
    "find . -execdir rm {} +",
    "find . -exec sh -c 'rm x' {} +",
    "find . -exec grep -l x {} + -delete",
    "find . -ok cat {} +",
    "echo $(uv run reverseapoc x)",
    "echo `uv run reverseapoc x`",
    "date -s 10:00",
    "date --set=10:00",
    "date -us 10:00",
    "date 112312002026",
    "date -dr 112312002026",  # -d takes `r`, so the operand sets the clock
    "cp {repo}/x",
    "tar -x -C {scratch} -C {repo}",
    "tar -xf - x -C {scratch}",  # a member before the first -C lands in the cwd
    "find . -exec grep x {} \\; -delete",
    "cd {scratch}/clone && GIT_DIR={repo}/.git git fetch {repo}",
    "sed -i s/a/b/ tools/x.py",
    "cd tools && pytest",
    "true; uv run pytest",
    "FOO=1 uv run pytest",
    "env FOO=1 pytest",
    "echo $(uv run pytest)",
    "bash -c 'uv run pytest'",
    'powershell -Command "uv run pytest"',
]


def _placed(name: str, command: str, repo: Path, scratch: Path) -> str:
    """`command` with {repo} and {scratch} spelled the way each shell spells a path, and {sep} as
    the host's separator in PowerShell (a backslash is a file name character on Linux)."""
    form = native if name == "PowerShell" else Path.as_posix
    sep = os.sep if name == "PowerShell" else "/"
    placed = command.replace("{repo}", form(repo)).replace("{scratch}", form(scratch))
    return placed.replace("{sep}", sep)


@pytest.mark.parametrize("command", REFUSED_BASH)
def test_drive_guard_refuses_bash_writes_and_runs(live_drive, scratch, command):
    text = _placed("Bash", command, live_drive, scratch)
    decision = guard(shell("Bash", text, live_drive), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason


REFUSED_POWERSHELL = [
    "uv run pytest",
    "& uv.exe run --frozen pytest -q",
    "Start-Process uv -ArgumentList 'run','pytest' -Wait",
    "Set-Content tools\\x.py 'y'",
    "'x' | Out-File docs\\x.md",
    "Remove-Item -Recurse tools\\x",
    "New-Item -ItemType File tools\\y.py",
    "git status",
    "Set-Location tools; pytest",
    "echo x > tools\\x.py",
    "Copy-Item -Path {scratch}\\x -Destination {repo}\\x",
    "Copy-Item {scratch}\\x tools\\x",
    "Copy-Item -Path tools\\x -Destination {scratch}\\x -ToSession $s",
    "$s = 'tools\\x.py'; Set-Content $s 'y'",
    "$x = Remove-Item tools",
    "$x = 'a'; uv run pytest",
]


@pytest.mark.parametrize("command", REFUSED_POWERSHELL)
def test_drive_guard_refuses_powershell_writes_and_runs(live_drive, scratch, command):
    text = _placed("PowerShell", command, live_drive, scratch)
    decision = guard(shell("PowerShell", text, live_drive), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason


ALLOWED_BASH = [
    "git --no-optional-locks status",
    "git --no-optional-locks status --short",
    "git --no-optional-locks log --oneline -5",
    "git --no-optional-locks diff HEAD~1",
    "git log -3",
    "git show HEAD:tools/reverseapoc/driver.py",
    "git rev-parse HEAD",
    "git --no-optional-locks branch --show-current",
    "git worktree list",
    "cat tools/reverseapoc/driver.py",
    "ls build/driver 2>/dev/null",
    "ls build/driver 2>&1 | head -5",
    "grep -n drive tools/reverseapoc/driver.py > /dev/null",
    "tail -n 20 build/driver/run/log.txt",
    "echo pytest",
    "cat tools/x.py > {scratch}/x.py",
    "uv run --no-project python -I {scratch}/probe.py",
    "cd {scratch}/clone && uv run pytest -q",
    "cd {scratch}/clone && git commit -m x",
    "git -C {scratch}/clone commit -m x",
    "echo x > {scratch}/out.txt",
    "rm -rf {scratch}/old",
    # todo drive-hook-read-only-verbs: reads of the checkout whose writes land outside it
    "cd {scratch}/clone && cp {repo}/a/b.txt {scratch}/clone/x/",
    "cp -r {repo}/tools {scratch}/tools",
    "cp tools/x.py {scratch}/x.py",
    "cp -t {scratch} tools/x.py tools/y.py",
    "tar -cf {scratch}/x.tar -C {repo} tools",
    "tar -czf {scratch}/x.tgz --exclude=.git tools",
    "tar -c -C {repo} tools | tar -x -C {scratch}",
    "tar -cf - tools | tar -xvf - -C {scratch}",
    "tar -tf {scratch}/x.tar",
    "cd {scratch}/clone && git --no-optional-locks fetch {repo}",
    "cd {scratch}/clone && git --no-optional-locks pull --ff-only {repo} main",
    "git -C {scratch}/clone pull --ff-only {repo} main",
    "find {repo} -name x -exec grep -l foo {} +",
    "find tools -name '*.py' -exec grep -l foo {} \\;",
    "find . -execdir head -1 {} + -exec wc -l {} +",
    "date",
    "date +%H:%M",
    "date -u -d yesterday +%F",
    "cd {scratch} && echo $(date)",
    "echo `date`",
    'test "$(git -C {repo} --no-optional-locks rev-parse HEAD)" = x',
    "cd {scratch}; cat f",
    "for f in a b; do cat {repo}/$f; done",
]


@pytest.mark.parametrize("command", ALLOWED_BASH)
def test_drive_guard_allows_reads_and_work_outside(live_drive, scratch, command):
    text = _placed("Bash", command, live_drive, scratch)
    decision = guard(shell("Bash", text, live_drive), live_drive)
    assert not decision.deny, (text, decision.reason)


ALLOWED_POWERSHELL = [
    "git --no-optional-locks log -3",
    "Get-Content build\\driver\\x\\log.txt -Tail 20",
    "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'reverseapoc\\s+drive' }",
    "ls build 2>&1",
    "Get-ChildItem tools > $null",
    "Set-Location {scratch} && uv run pytest",
    "Copy-Item -Path {repo}{sep}tools{sep}x.py -Destination {scratch}{sep}x.py",
    "Copy-Item {repo}{sep}tools {scratch}{sep}tools -Recurse -Force",
    "$x = 'literal'; Get-ChildItem $x",
    "$x = 5",
    "$x='lit'",
    '$s = "{repo}\\tools"; Get-ChildItem $s',
]


@pytest.mark.parametrize("command", ALLOWED_POWERSHELL)
def test_drive_guard_allows_powershell_reads(live_drive, scratch, command):
    text = _placed("PowerShell", command, live_drive, scratch)
    decision = guard(shell("PowerShell", text, live_drive), live_drive)
    assert not decision.deny, (text, decision.reason)


@pytest.mark.parametrize("name,command", [("Bash", "uv run pytest -q"), ("Bash", "git status"),
                                          ("PowerShell", "Set-Content tools\\x.py y"),
                                          ("Bash", "echo x > tools/x.py"),
                                          ("Bash", "python -c \"open('x', 'w')\""),
                                          ("Bash", "bash -lc 'uv run pytest'"),
                                          ("Bash", "bash -c \"echo 'open\""),
                                          ("Bash", "git --git-dir=x/.git commit -m x"),
                                          ("PowerShell", "pwsh -EncodedCommand ZQBjAGgAbwA="),
                                          ("PowerShell", "iex 'Remove-Item tools'")])  # fmt: skip
@pytest.mark.parametrize("state", ["stale_drive", "repo"])
def test_drive_guard_allows_shell_without_a_live_drive(state, name, command, request):
    repo = request.getfixturevalue(state)
    assert not guard(shell(name, command, repo), repo).deny


def test_drive_guard_spares_the_drives_own_sessions(live_drive):
    """A driver session carries its claim (REVERSEAPOC_CLAIM): the matching layer binds it, and
    the project settings' always hook must not refuse its wrapper runs or its edits."""
    env = {hooks.CLAIM_ENV: "ufo2p/func_00012345"}
    assert not guard(shell("Bash", f"{WRAPPER} check", live_drive), live_drive, env).deny
    assert not guard(_edit_payload(live_drive, "tools/x.py", live_drive), live_drive, env).deny


# Security review fix 1: inside a live drive's checkout only listed read shapes run.
DEFAULT_DENIED = [
    ("Bash", "python -c \"open('x', 'w')\""),
    ("Bash", "python tools/x.py"),
    ("Bash", "python3.14 -m pytest"),
    ("Bash", "node -e \"require('fs').writeFileSync('x', '')\""),
    ("Bash", "perl -i -pe s/a/b/ tools/x.py"),
    ("Bash", "ruby -e 'File.write(\"x\", \"\")'"),
    ("Bash", "find . -name '*.pyc' -delete"),
    ("Bash", "find . -exec rm {} ;"),
    ("Bash", "tar -xf {scratch}/a.tar"),
    ("Bash", "timeout 600 uv run pytest"),
    ("Bash", "env -u FOO pytest"),
    ("Bash", "xargs -n 1 rm < {scratch}/list"),
    ("Bash", "sort -o tools/x.txt tools/y.txt"),
    ("Bash", "eval 'uv run pytest'"),
    ("Bash", "cat {scratch}/cmds | bash"),
    ("PowerShell", "iex 'Remove-Item tools'"),
    ("PowerShell", "Invoke-Expression \"uv run pytest\""),
    ("PowerShell", "[IO.File]::WriteAllText('tools\\x.py', 'y')"),
    ("PowerShell", "Get-ChildItem tools | ForEach-Object { $_.Delete() }"),
    ("PowerShell", "Expand-Archive {scratch}\\a.zip -DestinationPath tools"),
    ("PowerShell", ". .\\tools\\x.ps1"),
]


@pytest.mark.parametrize("name,command", DEFAULT_DENIED)
def test_drive_guard_denies_by_default_in_the_checkout(live_drive, scratch, name, command):
    text = command.replace("{scratch}", native(scratch) if name == "PowerShell"
                           else scratch.as_posix())  # fmt: skip
    decision = guard(shell(name, text, live_drive), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason


def test_drive_guard_denies_a_pipeline_from_the_checkout_into_an_unlisted_command(live_drive,
                                                                                   scratch):
    """From outside, a call that names the live checkout anywhere runs only read shapes."""
    command = f"Get-ChildItem {native(live_drive / 'tools')} | ForEach-Object {{ $_.Delete() }}"
    assert guard(shell("PowerShell", command, scratch), live_drive).deny


# Security review fix 2: git's global options are refused wherever the shell runs.
@pytest.mark.parametrize("command", [
    "git --git-dir={repo}/.git --work-tree={repo} commit -m x",
    "git --git-dir {repo}/.git commit -m x",
    "git -c core.hooksPath=x status",
    "GIT_DIR={repo}/.git git commit -m x",
    "GIT_WORK_TREE={repo} git add .",
])  # fmt: skip
def test_drive_guard_judges_git_options_from_outside(live_drive, scratch, command):
    text = command.replace("{repo}", live_drive.as_posix())
    assert guard(shell("Bash", text, scratch), live_drive).deny, text


# Security review fix 3: a refused program aimed at the checkout from outside is refused.
@pytest.mark.parametrize("command", [
    "uv run --project {repo} pytest",
    "uv run --directory {repo} pytest",
    "uv --directory={repo} sync",
    "pytest {repo}/tests",
    "ruff check {repo}",
    "ninja -C {repo} verify",
    "python -m pytest {repo}/tests",
    "docker compose -f {repo}/docker-compose.yml run --rm test",
    "uv run --no-project python -I {repo}/tools/x.py",
])  # fmt: skip
def test_drive_guard_judges_operands_from_outside(live_drive, scratch, command):
    text = command.replace("{repo}", live_drive.as_posix())
    assert guard(shell("Bash", text, scratch), live_drive).deny, text


# Security review fix 4: nested shells are read the way the shell reads its options.
@pytest.mark.parametrize("name,command", [
    ("Bash", "bash -lc 'uv run pytest'"),
    ("Bash", "sh -ec 'pytest -q'"),
    ("Bash", "bash -o pipefail -c 'pytest -q'"),
    ("Bash", "pwsh -Comm \"uv run pytest\""),
    ("Bash", "pwsh -C \"uv run pytest\""),
    ("Bash", "powershell -NoProfile -ExecutionPolicy Bypass -Command \"uv run pytest\""),
    ("Bash", "pwsh -File tools/x.ps1"),
    ("Bash", "cmd /c \"uv run pytest\""),
    ("Bash", "cmd.exe /s /c pytest"),
    ("PowerShell", "powershell.exe -c 'uv run pytest'"),
    ("PowerShell", "cmd /c 'pytest && echo x'"),
])  # fmt: skip
def test_drive_guard_reads_nested_shells(live_drive, name, command):
    assert guard(shell(name, command, live_drive), live_drive).deny, command


@pytest.mark.parametrize("command", [
    "pwsh -EncodedCommand ZQBjAGgAbwA=",
    "powershell -e ZQBjAGgAbwA=",
    "powershell -ec ZQBjAGgAbwA=",
    "bash -c \"echo 'open\"",
])  # fmt: skip
def test_drive_guard_refuses_an_unreadable_nested_command_anywhere(live_drive, scratch, command):
    """An encoded or unparseable nested command fails closed, naming the shell, from any cwd (a
    PowerShell one as the whole run, todo hook-script-files)."""
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert decision.deny, command
    shell_word = command.split()[0]
    named = repr(command) if shell_word in ("pwsh", "powershell") else repr(shell_word)
    assert named in decision.reason


@pytest.mark.parametrize("name,command", [
    ("Bash", "bash -lc 'git --no-optional-locks log -1'"),
    ("Bash", "cd {scratch} && bash -c 'uv run pytest'"),
    ("Bash", "until grep -q done build/log.txt; do sleep 5; done"),
    ("Bash", "for f in tools/*.py; do head -1 \"$f\"; done"),
    ("Bash", "find . -name '*.py' -newer tools/x.py"),
    ("Bash", "sed -n 1,20p tools/x.py"),
    ("PowerShell", "$p = Get-CimInstance Win32_Process; $p | Select-Object -First 1"),
    ("PowerShell", "foreach ($f in Get-ChildItem tools) { $f.Name }"),
    ("PowerShell", "Copy-Item {scratch}{sep}a {scratch}{sep}b"),  # {sep}: the host's separator
])  # fmt: skip
def test_drive_guard_still_allows_listed_reads(live_drive, scratch, name, command):
    text = command.replace("{scratch}", native(scratch) if name == "PowerShell"
                           else scratch.as_posix()).replace("{sep}", os.sep)  # fmt: skip
    decision = guard(shell(name, text, live_drive), live_drive)
    assert not decision.deny, (text, decision.reason)


def test_drive_guard_finds_the_main_checkouts_drive_from_a_worktree(live_drive):
    """A worktree under .claude/worktrees/ lies inside the main checkout, so its drive guards it."""
    worktree = live_drive / ".claude" / "worktrees" / "agent-x"
    (worktree / "tools").mkdir(parents=True)
    (worktree / ".git").write_text("gitdir: ../../../.git/worktrees/agent-x\n", encoding="utf-8")
    assert guard(shell("Bash", "uv run pytest", worktree), worktree).deny
    assert guard(_edit_payload(worktree, "tools/x.py", worktree), worktree).deny


def _entry_decision(payload: dict, project: Path) -> str:
    env = _Env({**os.environ, hooks.PROJECT_ENV: str(project)})
    env.pop(hooks.CLAIM_ENV, None)
    done = subprocess.run(
        [sys.executable, "-I", "-m", "reverseapoc.hooks", "pre-tool-use", "--layer", "always"],
        input=json.dumps(payload).encode("utf-8"), capture_output=True, env=env, timeout=60,
        check=False,
    )  # fmt: skip
    assert done.returncode == 0, done.stderr
    if not done.stdout:
        return "none"
    return json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"]


def test_drive_guard_entry_point_end_to_end(live_drive):
    edited = _edit_payload(live_drive, "tools/x.py", live_drive)
    assert _entry_decision(edited, live_drive) == "deny"
    assert _entry_decision(shell("Bash", "uv run pytest", live_drive), live_drive) == "deny"
    allowed = shell("Bash", "git --no-optional-locks log -1", live_drive)
    assert _entry_decision(allowed, live_drive) == "none"
    read = tool("Read", live_drive, file_path=native(live_drive / "x"))
    assert _entry_decision(read, live_drive) == "none"


# Review: a cd moves the later commands only when they run after it succeeded, in its shell.
@pytest.mark.parametrize("name,command", [
    ("Bash", "(cd {scratch}); uv run pytest"),
    ("Bash", "cd {scratch}; uv run pytest"),
    ("Bash", "cd {scratch} | true; pytest"),
    ("Bash", "cd {scratch} || pytest"),
    ("Bash", "(cd {scratch} && uv run pytest); uv run pytest"),
    ("PowerShell", "Set-Location {scratch}; uv run pytest"),
])  # fmt: skip
def test_drive_guard_moves_only_after_a_cd_that_must_succeed(live_drive, scratch, name, command):
    text = command.replace("{scratch}", native(scratch) if name == "PowerShell"
                           else scratch.as_posix())  # fmt: skip
    assert guard(shell(name, text, live_drive), live_drive).deny, text


@pytest.mark.parametrize("command", [
    "(cd {scratch} && uv run pytest)",
    "cd {scratch} &&\nuv run pytest -q",
    "git clone --no-hardlinks {repo} {scratch}/clone",
])  # fmt: skip
def test_drive_guard_keeps_the_clone_route(live_drive, scratch, command):
    """The denial's own route works from the checkout: clone out, then cd there with &&."""
    text = command.replace("{scratch}", scratch.as_posix()).replace("{repo}", live_drive.as_posix())
    decision = guard(shell("Bash", text, live_drive), live_drive)
    assert not decision.deny, (text, decision.reason)


def test_drive_guard_refuses_a_clone_into_the_checkout(live_drive):
    command = f"git clone --no-hardlinks {live_drive.as_posix()} tools/clone"
    assert guard(shell("Bash", command, live_drive), live_drive).deny


def test_drive_guard_keeps_a_cd_before_a_semicolon_unknown(live_drive, scratch):
    """After `cd x;` the cd may have failed, so the next command may run in the checkout: a read
    passes there anyway, anything else is refused (todo drive-hook-read-only-verbs)."""
    clone = scratch.as_posix()
    assert guard(shell("Bash", f"cd {clone}; uv run pytest", live_drive), live_drive).deny
    assert not guard(shell("Bash", f"cd {clone}; cat f", live_drive), live_drive).deny


# todo image-build-during-drive: the compose image name is fixed, so a build anywhere, a clone
# included, re-tags the reverseapoc-build:local image the running drive recorded in STARTED.
IMAGE_BUILDS = [
    ("Bash", "docker compose build"),
    ("Bash", "docker compose -f {scratch}/docker-compose.yml build"),
    ("Bash", "docker compose run --build --rm test"),
    ("Bash", "docker compose up --build"),
    ("Bash", "docker build -t reverseapoc-build:local ."),
    ("Bash", "docker buildx build ."),
    ("Bash", "docker image build ."),
    ("Bash", "docker builder build ."),
    ("Bash", "docker tag abc123 reverseapoc-build:local"),
    ("Bash", "docker --unknown-option compose build"),  # an unlisted option fails closed
    ("Bash", "docker-compose build"),
    ("Bash", "cd {scratch} && docker compose build"),
    ("Bash", "bash -c 'docker compose build'"),
    ("Bash", "echo $(docker build .)"),
    ("PowerShell", "docker compose build"),
    ("PowerShell", "& docker.exe compose --progress plain build test"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", IMAGE_BUILDS)
def test_drive_guard_refuses_an_image_build_from_any_cwd(live_drive, scratch, where, name,
                                                         command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "reverseapoc-build:local" in decision.reason
    assert "STARTED" in decision.reason
    assert "docs/toolchain.md" in decision.reason


@pytest.mark.parametrize("command", [
    "docker compose run --rm -T build uv run --frozen reverseapoc gate --all",
    "docker compose run --rm -T test",
    "docker ps",
    "docker images",
    "docker tag abc123 other:1",
])  # fmt: skip
def test_drive_guard_allows_image_use_from_a_clone(live_drive, scratch, command):
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert not decision.deny, (command, decision.reason)


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
@pytest.mark.parametrize("name,command", IMAGE_BUILDS)
def test_drive_guard_allows_image_builds_without_a_live_drive(state, name, command, scratch,
                                                              request):  # fmt: skip
    repo = request.getfixturevalue(state)
    text = _placed(name, command, repo, scratch)
    assert not guard(shell(name, text, repo), repo).deny, text


# todo image-guard-other-retags (owner ruling 2026-11-24): commit, import, pull and load can move
# the shared tag too; load takes it from the tarball, so every load is refused.
IMAGE_RETAGS = [
    ("Bash", "docker commit abc123 reverseapoc-build:local"),
    ("Bash", "docker container commit -m x abc123 reverseapoc-build:local"),
    ("Bash", "docker import {scratch}/x.tar reverseapoc-build:local"),
    ("Bash", "docker image import - reverseapoc-build"),
    ("Bash", "docker pull reverseapoc-build:local"),
    ("Bash", "docker image pull ghcr.io/x/reverseapoc-build:latest"),
    ("Bash", "docker load -i {scratch}/x.tar"),
    ("Bash", "docker load < {scratch}/x.tar"),
    ("Bash", "docker image load --input {scratch}/x.tar"),
    ("Bash", "cd {scratch} && docker load -i x.tar"),
    ("Bash", "bash -c 'docker load -i x.tar'"),
    ("PowerShell", "docker load -i {scratch}{sep}x.tar"),
    ("PowerShell", "& docker.exe commit abc123 reverseapoc-build:local"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", IMAGE_RETAGS)
def test_drive_guard_refuses_other_retags_from_any_cwd(live_drive, scratch, where, name, command):
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "reverseapoc-build:local" in decision.reason


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
@pytest.mark.parametrize("name,command", IMAGE_RETAGS)
def test_drive_guard_allows_other_retags_without_a_live_drive(state, name, command, scratch,
                                                              request):  # fmt: skip
    repo = request.getfixturevalue(state)
    text = _placed(name, command, repo, scratch)
    assert not guard(shell(name, text, scratch), repo).deny, text


@pytest.mark.parametrize("command", [
    "docker commit abc123 other:1",
    "docker container commit abc123",
    "docker import {scratch}/x.tar other:1",
    "docker pull python:3.14",
    "docker image pull alpine",
])  # fmt: skip
def test_drive_guard_allows_retags_of_other_images_from_a_clone(live_drive, scratch, command):
    text = _placed("Bash", command, live_drive, scratch)
    decision = guard(shell("Bash", text, scratch), live_drive)
    assert not decision.deny, (text, decision.reason)


# todo hook-script-files (owner ruling 2026-11-24): the hook cannot see what a script or a
# -Command text does, so while a drive holds the lock PowerShell runs nothing, from any cwd; the
# repo's own helpers (drive-stop, drive-status) stand in for the operator's scripts.
SCRIPT_RUNS = [
    ("Bash", "cd {scratch} && powershell.exe -NoProfile -ExecutionPolicy Bypass -File stop.ps1"),
    ("Bash", "powershell.exe -NoProfile -ExecutionPolicy Bypass -File {scratch}/ctrl-c.ps1"),
    ("Bash", "pwsh -File {scratch}/x.ps1"),
    ("Bash", "pwsh -f {scratch}/x.ps1"),
    ("Bash", "powershell {scratch}/x.ps1"),  # a positional script is a -File
    ("Bash", "powershell -Command \"Get-Date\""),
    ("Bash", "pwsh -c 'Get-Process'"),
    ("Bash", "powershell -NoProfile -Command \"Get-Content tools\\x.py\""),  # was a listed read
    ("Bash", "powershell -NoProfile -Comm \"taskkill /F /PID 1\""),
    ("Bash", "cat {scratch}/x.ps1 | powershell -Command -"),
    ("Bash", "cat {scratch}/x.ps1 | powershell"),  # stdin is a script too
    ("Bash", "C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -File {scratch}/x.ps1"),
    ("Bash", "cmd /c powershell -File {scratch}/x.ps1"),
    ("Bash", "cmd.exe /s /c \"pwsh -Command Get-Date\""),
    ("Bash", "bash -c 'powershell -File x.ps1'"),
    ("Bash", "timeout 60 powershell -File {scratch}/x.ps1"),
    ("PowerShell", "powershell.exe -NoProfile -ExecutionPolicy Bypass -File {scratch}{sep}x.ps1"),
    ("PowerShell", "& pwsh -c 'Get-Date'"),
    ("PowerShell", "cmd /c 'pwsh -File x.ps1'"),
    ("PowerShell", "Start-Process powershell -ArgumentList '-File','x.ps1' -Wait"),
    ("PowerShell", "Start-Process -FilePath pwsh.exe -ArgumentList '-c','Get-Date'"),
    # review: a launcher or shell around PowerShell, a word deeper
    ("Bash", "nohup bash -c \"pwsh -File {scratch}/x.ps1\""),
    ("Bash", "env -S \"pwsh -File x.ps1\""),
    ("Bash", "time pwsh -File x.ps1"),
    ("Bash", "command pwsh -File x.ps1"),
    ("Bash", "winpty pwsh -File x.ps1"),
    ("Bash", "find . -maxdepth 0 -exec pwsh -File x.ps1 \;"),
    ("Bash", "cmd /c \"call pwsh -File x.ps1\""),
    ("PowerShell", "Start-Process cmd '/c pwsh -File x.ps1'"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", SCRIPT_RUNS)
def test_drive_guard_refuses_script_runs_from_any_cwd(live_drive, scratch, where, name, command):
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason
    assert "drive-stop" in decision.reason


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
@pytest.mark.parametrize("name,command", SCRIPT_RUNS)
def test_drive_guard_allows_script_runs_without_a_live_drive(state, name, command, scratch,
                                                             request):  # fmt: skip
    repo = request.getfixturevalue(state)
    text = _placed(name, command, repo, scratch)
    assert not guard(shell(name, text, scratch), repo).deny, text


DRIVE_HELPERS = [
    ("Bash", "uv run reverseapoc drive-stop 20261124-codex2"),
    ("Bash", "uv run reverseapoc drive-stop 20261124-codex2 --wait-minutes 10"),
    ("Bash", "uv run reverseapoc drive-status 20261124-codex2"),
    ("Bash", "uv run reverseapoc drive-status 20261124-codex2 --log build/driver/x/log.txt"),
    ("Bash", "uv run --no-project python -I {scratch}/lint.py"),
    ("PowerShell", "uv run reverseapoc drive-stop 20261124-codex2 --wait-minutes 5"),
    ("PowerShell", "uv run reverseapoc drive-status 20261124-codex2"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", DRIVE_HELPERS)
def test_drive_guard_allows_the_drive_helpers_from_any_cwd(live_drive, scratch, where, name,
                                                           command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert not decision.deny, (text, decision.reason)


@pytest.mark.parametrize("command", [
    "uv run reverseapoc drive 20261124-codex2",
    "uv run reverseapoc drive-stop",
    "uv run reverseapoc drive-stop 20261124-codex2 --force",
    "uv run reverseapoc drive-stop 20261124-codex2 --wait-minutes",
    "uv run reverseapoc drive-stop 20261124-codex2 --wait-minutes x",
    "uv run reverseapoc drive-stop 20261124-codex2 extra",
    "uv run reverseapoc drive-status 20261124-codex2 --log",
    "uv run reverseapoc drive-status 20261124-codex2 > tools/x.txt",
    "uv run --with x reverseapoc drive-stop 20261124-codex2",
    "UV_PROJECT_ENVIRONMENT=x uv run reverseapoc drive-stop 20261124-codex2",
    "uv run reverseapoc drive-stop 20261124-codex2; uv run pytest",
])  # fmt: skip
def test_drive_guard_keeps_other_helper_shapes_refused(live_drive, command):
    decision = guard(shell("Bash", command, live_drive), live_drive)
    assert decision.deny, command


# Security review (2026-11-24): a target behind an expansion cannot be checked, so it fails closed;
# compose pulls the service images, the shared one included.
HIDDEN_RETAGS = [
    ("Bash", "docker tag abc123 $IMAGE"),
    ("Bash", "docker commit abc123 \"${IMAGE}:local\""),
    ("Bash", "docker pull $(cat {scratch}/name)"),
    ("Bash", "docker image import {scratch}/x.tar `cat {scratch}/name`"),
    ("Bash", "docker import {scratch}/x.tar ~/name"),
    ("PowerShell", "docker tag abc123 $env:IMAGE"),
    ("PowerShell", "cmd /c docker pull %IMAGE%"),
    ("Bash", "docker compose pull"),
    ("Bash", "docker compose -f {scratch}/docker-compose.yml pull build"),
    ("Bash", "docker compose run --pull always --rm test"),
    ("Bash", "docker compose up --pull=missing"),
    ("Bash", "docker compose create --pull always"),
    ("Bash", "docker-compose pull"),
    ("Bash", "cd {scratch} && nohup docker compose build"),
    ("Bash", "env docker build ."),
    ("Bash", "time docker tag x reverseapoc-build:local"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", HIDDEN_RETAGS)
def test_drive_guard_refuses_hidden_retags_and_compose_pulls(live_drive, scratch, where, name,
                                                             command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "reverseapoc-build:local" in decision.reason


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
@pytest.mark.parametrize("name,command", HIDDEN_RETAGS)
def test_drive_guard_allows_hidden_retags_without_a_live_drive(state, name, command, scratch,
                                                               request):  # fmt: skip
    repo = request.getfixturevalue(state)
    text = _placed(name, command, repo, scratch)
    assert not guard(shell(name, text, scratch), repo).deny, text


# todo drive-hook-read-verbs-2: more reads, each refused before, and the write forms beside them.
READS_2_ALLOWED = [
    ("Bash", "grep -rn drive tools | sort | uniq -c"),
    ("Bash", "sort -u tools/x.txt"),
    ("Bash", "sort -t, -k2 -n tools/x.txt"),
    ("Bash", "uniq -c tools/x.txt"),
    ("Bash", "uniq -f 1 tools/x.txt"),
    ("Bash", "uniq tools/x.txt {scratch}/out.txt"),
    ("Bash", "timeout 5 cat tools/x.py"),
    ("Bash", "timeout -k 2 10s grep -n x tools/x.py"),
    ("Bash", "timeout 30 git --no-optional-locks log -1"),
    ("Bash", "cd {scratch} && cat > notes.txt <<'EOF'\nline one\nEOF"),
    ("Bash", "cd {scratch} && cat <<'EOF' > notes.txt\nline one\nEOF"),
    ("Bash", "cd {scratch} && cat > notes.txt"),
    ("Bash", "cd {scratch} && echo x > out.txt"),
    ("Bash", "cd {scratch}/clone && uv run pytest -q; echo \"exit=$?\""),
    ("Bash", "uv run --no-project python -I {scratch}/x.py; echo \"exit=$?\""),
    ("PowerShell",
     "Get-CimInstance Win32_Process | ForEach-Object { $_.CommandLine.Substring(0, 140) }"),
    ("PowerShell", "@(Get-CimInstance Win32_Process).Count"),
    ("PowerShell", "(Get-Content tools{sep}x.py).Length"),
    ("PowerShell", "(Get-Date).ToString('HH:mm')"),
    ("PowerShell", "(Get-Date).ToString()"),
    ("PowerShell", "$x = Get-Content tools{sep}x.py; $x.Trim()"),
    ("PowerShell", "(Get-Content tools{sep}x.py) -replace 'a','b'"),
    ("PowerShell", "Get-ChildItem tools | ForEach-Object { $_.Name.ToString().Length }"),
    ("Bash", "cd {scratch} && cat > notes.txt <<EOF\nvalue $HOME, it's\nEOF"),
    ("Bash", "cd {scratch} && cat > notes.txt <<'EOF'\nuse $(rm -rf {repo}/tools) as text\nEOF"),
    ("Bash", "rm -rf {scratch}/old"),
]


@pytest.mark.parametrize("name,command", READS_2_ALLOWED)
def test_drive_guard_allows_more_reads(live_drive, scratch, name, command):
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, live_drive), live_drive)
    assert not decision.deny, (text, decision.reason)


READS_2_REFUSED = [
    # from the checkout
    ("Bash", "sort -o tools/x.txt tools/y.txt", "live_drive"),
    ("Bash", "sort -uo tools/x.txt tools/y.txt", "live_drive"),
    ("Bash", "sort --output=tools/x.txt tools/y.txt", "live_drive"),
    ("Bash", "sort -o {scratch}/x.txt tools/y.txt", "live_drive"),  # no -o while touching
    ("Bash", "sort -T tools tools/y.txt", "live_drive"),  # temporary files in the checkout
    ("Bash", "sort --compress-program=sh tools/y.txt", "live_drive"),
    ("Bash", "uniq tools/a.txt tools/b.txt", "live_drive"),
    ("Bash", "uniq -c {scratch}/a.txt tools/b.txt", "live_drive"),
    ("Bash", "timeout 5 rm tools/x.py", "live_drive"),
    ("Bash", "timeout 600 uv run pytest", "live_drive"),
    ("Bash", "timeout --weird 5 cat tools/x.py", "live_drive"),
    ("Bash", "timeout 5 cd {scratch} && rm x", "live_drive"),  # the timed cd moves nothing
    ("Bash", "cd {scratch} && cat > {repo}/x.txt <<'EOF'\nx\nEOF", "live_drive"),
    ("Bash", "cat > notes.txt <<'EOF'\nx\nEOF", "live_drive"),
    ("Bash", "echo \"exit=$?\" > tools/x.txt", "live_drive"),
    ("PowerShell", "(Get-Item tools{sep}x.py).Delete()", "live_drive"),
    ("PowerShell", "[IO.File]::WriteAllLines('{repo}{sep}x', 'y')", "live_drive"),
    ("PowerShell", "$f = Get-Item tools{sep}x.py; $f.Name.Trim(); $f.Delete()", "live_drive"),
    ("PowerShell", "(Get-Content tools{sep}x.py).Substring(0, 3) | Set-Content tools{sep}y",
     "live_drive"),
    ("PowerShell", "(Get-Item tools).Substring(0, (Remove-Item tools))", "live_drive"),
    ("PowerShell", "$_.CommandLine.Substring(0, 140) > tools{sep}x.txt", "live_drive"),
    ("PowerShell", "(Get-Date).ToString('{repo}{sep}x') | Set-Content -Path tools{sep}x",
     "live_drive"),
    # from a clone: a write into the checkout spelled through an option's value
    ("Bash", "sort -o{repo}/x.txt {scratch}/y.txt", "scratch"),
    ("Bash", "sort -o {repo}/x.txt {scratch}/y.txt", "scratch"),
    ("Bash", "uniq {scratch}/a.txt {repo}/b.txt", "scratch"),
    ("Bash", "timeout 5 rm {repo}/x.py", "scratch"),
    # review: a writer handed its operand by a subexpression or a pipe, and uniq after `--`
    ("PowerShell", "Remove-Item @(Resolve-Path CLAUDE.md)", "live_drive"),
    ("PowerShell", "Remove-Item (Resolve-Path CLAUDE.md)", "live_drive"),
    ("PowerShell", "Get-ChildItem tools | Remove-Item", "live_drive"),
    ("PowerShell", "Remove-Item @(Get-Item {repo}{sep}CLAUDE.md)", "scratch"),
    ("Bash", "uniq -- README.md -x", "live_drive"),
    ("Bash", "mkdir -- -x", "live_drive"),
    ("Bash", "touch -- -x", "live_drive"),
    ("Bash", "rm -rf -- -/../tools", "live_drive"),
    # from a clone: pre-existing holes the probe found (a value glued to its option, a heredoc body)
    ("Bash", "cp -t{repo} {scratch}/x", "scratch"),
    ("Bash", "mv -t{repo} {scratch}/x", "scratch"),
    ("Bash", "tar -xf {scratch}/x.tar -C{repo}", "scratch"),
    ("PowerShell", "Set-Content -Path:{repo}{sep}x y", "scratch"),
    ("Bash", "cat > {scratch}/x <<EOF\n$(rm -rf {repo}/tools)\nEOF", "scratch"),
    ("Bash", "cat > {scratch}/x <<EOF\nit's `rm -rf {repo}/tools`\nEOF", "scratch"),
]


@pytest.mark.parametrize("name,command,where", READS_2_REFUSED)
def test_drive_guard_keeps_writes_beside_the_new_reads_refused(live_drive, scratch, name,
                                                               command, where):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason


# --- 261128-f4x lane D (todo drive-hook-gaps-3): a whitespace-padded edit path is judged trimmed,
# as Claude Code opens it
# Run 20261124-ladder-w6-b: a session's Edit named "\nC:/.../view/src/tacp/u_00048350.c" and
# Claude Code (JavaScript's trim) edited C:/... The cwd is a directory outside the checkout, so a
# padded path read untrimmed (as relative) would land there and pass for the wrong reason.

PADDINGS = [("\n", ""), (" \t", "\r\n"), ("\v\f", " ")]


@pytest.mark.parametrize("before,after", PADDINGS)
@pytest.mark.parametrize("rel", ["orig/UFO2P.EXE", "config/targets.toml"])
def test_always_judges_a_padded_edit_path_trimmed(repo, scratch, rel, before, after):
    target = repo.joinpath(*rel.split("/"))
    padded = before + native(target) + after
    for payload in (write(padded, cwd=scratch), {**edit(padded, "a", "b"), "cwd": str(scratch)}):
        decision = always(payload)
        assert decision.deny, (payload["tool_name"], padded)
        assert "D-16" in decision.reason, decision.reason


def test_a_path_of_only_padding_is_unusable_like_an_empty_one(scratch):
    for raw in ("", " \t\n\r\v\f"):
        with pytest.raises(hooks.HookError, match="not a usable path"):
            always(write(raw, cwd=scratch))


@pytest.mark.parametrize("before,after", PADDINGS)
def test_matching_judges_a_padded_edit_path_trimmed(repo, before, after):
    unit = _view_unit(repo)
    env = view_env(repo)
    own = before + native(unit) + after
    assert not matching(in_repo(write(own, SCAFFOLD), repo), env).deny, own
    change = edit(own, "INCLUDE_ASM(func_00010010);", "int x;")
    assert not matching(in_repo(change, repo), env).deny, own
    assert not always(in_repo(change, repo), env).deny, own
    other = before + native(_view_path(repo, "ufo2p/u_other")) + after
    decision = matching(in_repo(write(other, SCAFFOLD), repo), env)
    assert decision.deny, other
    assert "build/ is protected" in decision.reason, decision.reason  # trimmed: under build/


@pytest.mark.parametrize("before,after", PADDINGS)
def test_drive_guard_judges_a_padded_edit_path_trimmed(live_drive, scratch, before, after):
    target = native(live_drive / "tools" / "reverseapoc" / "driver.py")
    for payload in (write(before + target + after, cwd=scratch),
                    {**edit(before + target + after, "a", "b"), "cwd": str(scratch)}):  # fmt: skip
        decision = guard(payload, live_drive)
        assert decision.deny, payload["tool_name"]
        assert "drive.lock" in decision.reason
        assert repr(target) in decision.reason  # the trimmed path Claude Code opens


# JavaScript's trim also drops Unicode space and the BOM, which the ASCII strip keeps, so a path
# still padded after it is refused (exit 2) rather than judged as another path (security review).
UNICODE_PADS = [chr(0x00A0), chr(0x3000), chr(0x2028), chr(0xFEFF)]  # NBSP, ideographic, LS, BOM


@pytest.mark.parametrize("pad", UNICODE_PADS)
@pytest.mark.parametrize("lead", [True, False])
def test_an_edit_path_still_padded_after_the_ascii_trim_is_refused(repo, pad, lead):
    unit = _view_unit(repo)
    env = view_env(repo)
    for target in (repo / "orig" / "UFO2P.EXE", unit):
        padded = pad + native(target) if lead else native(target) + pad
        payload = in_repo(edit(padded, "a", "b"), repo)
        with pytest.raises(hooks.HookError, match="still padded"):
            always(payload, env)
        with pytest.raises(hooks.HookError, match="still padded"):
            matching(payload, env)


# --- 261128-f4x lane B (todo drive-hook-gaps-3, gap 3): removing the shared image
# Owner ruling 2026-11-28: rmi, image rm/remove naming the shared image and any prune -a/--all
# drop the tag the running drive recorded, so they are refused like a build or retag.
IMAGE_REMOVALS = [
    ("Bash", "docker rmi reverseapoc-build:local"),
    ("Bash", "docker rmi -f reverseapoc-build:local"),
    ("Bash", "docker image rm reverseapoc-build:local"),
    ("Bash", "docker image remove reverseapoc-build"),
    ("Bash", "docker rmi $IMG"),
    ("Bash", "docker image prune -a"),
    ("Bash", "docker image prune --all -f"),
    ("Bash", "docker system prune -af"),
    ("Bash", "docker system prune -fa"),
    ("Bash", "docker system $SUB -a"),  # a hidden subcommand fails closed
    ("Bash", "nohup docker rmi reverseapoc-build:local"),
    ("PowerShell", "docker rmi reverseapoc-build:local"),
    # security review of 6dd1797a: an id names the image without its name, and a prune filter
    # (dangling=false, until=...) removes tagged images as -a does
    ("Bash", "docker rmi 79f99708"),
    ("Bash", "docker rmi -f 79F99708C0DE"),
    ("Bash", "docker image rm sha256:79f99708c0de"),
    ("Bash", "docker image prune --filter dangling=false"),
    ("Bash", "docker image prune -f --filter=until=1h"),
    ("Bash", "docker system prune --filter label=x"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", IMAGE_REMOVALS)
def test_drive_guard_refuses_removing_the_shared_image_from_any_cwd(live_drive, scratch, where,
                                                                     name, command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "reverseapoc-build:local" in decision.reason
    assert "removal" in decision.reason


@pytest.mark.parametrize("command", [
    "docker rmi other:tag",
    "docker rm abc",
    "docker container rm abc",
    "docker image prune -f",
    "docker system prune",
    "docker container prune -f",
])  # fmt: skip
def test_drive_guard_allows_other_removals_from_a_clone(live_drive, scratch, command):
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert not decision.deny, (command, decision.reason)


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
@pytest.mark.parametrize("name,command", IMAGE_REMOVALS)
def test_drive_guard_allows_image_removals_without_a_live_drive(state, name, command, scratch,
                                                                request):  # fmt: skip
    repo = request.getfixturevalue(state)
    text = _placed(name, command, repo, scratch)
    assert not guard(shell(name, text, scratch), repo).deny, text


# --- 261128-f4x lane A (todo drive-hook-gaps-3, gap 1): a << that is not a heredoc hides nothing
# Only a `<<` Bash reads as an operator opens a here-document. A here-string, a quoted or escaped
# `<<`, a shift in arithmetic and one in a comment open none, so the lines after them up to a
# line spelling the word are commands the guard judges. Real heredocs still drop their bodies.

NOT_HEREDOCS = ["cat <<<EOF", 'echo "<<EOF"', "echo '<<EOF'", r"echo \<<EOF",
                "echo $((1<<EOF))", "((x<<EOF))", "echo x # <<EOF",
                "echo ${x#<<EOF}", r"echo $'\'<<EOF' \'"]  # fmt: skip
HIDDEN_WRITES = ["rm -rf {repo}/tools", "echo y > {repo}/x.txt"]


@pytest.mark.parametrize("hidden", HIDDEN_WRITES)
@pytest.mark.parametrize("opener", NOT_HEREDOCS)
def test_drive_guard_judges_the_lines_after_a_shift_or_quoted_marker(live_drive, scratch,
                                                                     opener, hidden):  # fmt: skip
    text = _placed("Bash", f"{opener}\n{hidden}\nEOF", live_drive, scratch)
    decision = guard(shell("Bash", text, scratch), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason


def test_drive_guard_judges_a_write_after_a_quoted_marker_from_the_checkout(live_drive):
    decision = guard(shell("Bash", 'echo "<<EOF"\ntouch x\nEOF', live_drive), live_drive)
    assert decision.deny
    assert "drive.lock" in decision.reason


REAL_HEREDOCS = [
    "cat > notes.txt <<EOF\nrm -rf {repo}/tools\nEOF",
    "cat > notes.txt <<-EOF\n\trm -rf {repo}/tools\n\tEOF",
    "cat > notes.txt <<'EOF'\nrm -rf {repo}/tools\nEOF",
    'cat > notes.txt <<"EOF"\nrm -rf {repo}/tools\nEOF',
    'cat > notes.txt <<E"OF"\nrm -rf {repo}/tools\nEOF',
    "cat <<A > a.txt; cat <<B > b.txt\nrm -rf {repo}/tools\nA\necho y > {repo}/x.txt\nB",
    'echo "$(cat <<\'EOF\'\ndon\'t rm -rf {repo}/tools\nEOF\n)"',
]


@pytest.mark.parametrize("command", REAL_HEREDOCS)
def test_drive_guard_still_drops_heredoc_bodies(live_drive, scratch, command):
    text = _placed("Bash", command, live_drive, scratch)
    decision = guard(shell("Bash", text, scratch), live_drive)
    assert not decision.deny, (text, decision.reason)


OPEN_BODIES = [
    "cat > notes.txt <<EOF\n$(rm -rf {repo}/tools)\nEOF",
    "cat > notes.txt <<-EOF\n\t$(rm -rf {repo}/tools)\n\tEOF",
    "cat <<'A' > a.txt; cat <<B > b.txt\nx\nA\n$(rm -rf {repo}/tools)\nB",
    "cat <<A > a.txt; cat <<'B' > b.txt\n$(rm -rf {repo}/tools)\nA\nx\nB",
]


@pytest.mark.parametrize("command", OPEN_BODIES)
def test_drive_guard_judges_substitutions_in_unquoted_heredoc_bodies(live_drive, scratch,
                                                                     command):  # fmt: skip
    text = _placed("Bash", command, live_drive, scratch)
    decision = guard(shell("Bash", text, scratch), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason


def test_an_unterminated_heredoc_drops_nothing(live_drive, scratch):
    text = _placed("Bash", "cat > notes.txt <<EOF\nrm -rf {repo}/tools", live_drive, scratch)
    assert guard(shell("Bash", text, scratch), live_drive).deny


# Review round: a body closes only on a line Bash closes it on (exactly the word, or tabs and the
# word after `<<-`), and a scan that meets a form it does not model with certainty drops nothing.
UNCERTAIN_HEREDOCS = [
    "cat <<EOF\n EOF\nx <<Z\nEOF\nrm -rf {repo}/tools\nZ",  # an indented word closes nothing
    "cat <<EOF\nEOF \nx <<Z\nEOF\nrm -rf {repo}/tools\nZ",  # nor one with a trailing blank
    "cat <<-EOF\n  EOF\nx <<Z\nEOF\nrm -rf {repo}/tools\nZ",  # <<- strips tabs, not spaces
    "echo $[1<<EOF ]\nrm -rf {repo}/tools\nEOF",
    "a[1<<EOF ]=1\nrm -rf {repo}/tools\nEOF",
    'echo "$(case a in a) echo "<<EOF " ;; esac)"\nrm -rf {repo}/tools\nEOF',
    "((echo '))' ; echo '<<EOF ' \\') )\nrm -rf {repo}/tools\nEOF",  # nested subshells
    "((echo x) ; echo y) <<EOF\nrm -rf {repo}/tools\nEOF",
    "echo \"${x:-'}\" '}\" <<EOF ' \\'\nrm -rf {repo}/tools\nEOF",  # ' is literal in "${...}"
    "cat <<EOF $(echo x\nEOF\n)\nrm -rf {repo}/tools\nEOF",  # a newline inside $(...)
    'cat <<EOF "x\nEOF\n"\nrm -rf {repo}/tools\nEOF',  # a newline inside a quote
    "echo `cat <<EOF`\nrm -rf {repo}/tools\nEOF",  # a heredoc inside backticks
    "cat > notes.txt <<EOF\nrm -rf {repo}/tools\nEOF\n((x",  # a frame left open
    "cat > notes.txt <<EOF\r\nrm -rf {repo}/tools\r\nEOF\r\n",  # CRLF closes nothing
    # security review of ce9be818: an unquoted body joins a backslash-newline first, so EO\ + F
    # closes it in Bash and the rm runs, while a line-by-line match would close at the last EOF
    "cat > notes.txt <<EOF\nEO\\\nF\nrm -rf {repo}/tools\nEOF",
    "cat > notes.txt <<-EOF\n\tEO\\\nF\nrm -rf {repo}/tools\nEOF",
    "cat > notes.txt <<EOF\nx\\\nEOF\necho <<Z\nEOF\nrm -rf {repo}/tools\nZ",  # x\ + EOF joins
]


def test_a_case_word_split_by_a_line_continuation_drops_nothing():
    # re-review of ce9be818: Bash reads `ca\` + newline + `se` as `case`, whose pattern's `)`
    # closes the $(...) early; the scan reads the word apart, so it drops no body there
    command = 'echo "$(ca\\\nse a in a) echo "<<EOF " ;; esac)"\nrm -rf tools\nEOF'
    assert hooks._heredocs_dropped(command) == command


@pytest.mark.parametrize("command", [
    "cat <<E\\\nOF\nrm -rf tools\nEOF",  # top level: the delimiter is EOF, joined
    "cat <<EOF; echo x\\\ny\nrm -rf tools\nEOF",  # top level, after the operator
    'cat <<EOF; echo "a\\\nb"\nrm -rf tools\nEOF',  # inside double quotes
    'cat <<EOF; echo "${x:-a\\\nb}"\nrm -rf tools\nEOF',  # inside ${...}
])  # fmt: skip
def test_a_line_continuation_in_any_frame_drops_nothing(command):
    # security review of 4df2a3b3: Bash removes a backslash-newline before it reads words, in
    # every frame but a single-quoted run, so a scan that reads the two lines apart is unsure
    assert hooks._heredocs_dropped(command) == command


@pytest.mark.parametrize("command", UNCERTAIN_HEREDOCS)
def test_drive_guard_drops_no_body_it_is_not_certain_of(live_drive, scratch, command):
    text = _placed("Bash", command, live_drive, scratch)
    decision = guard(shell("Bash", text, scratch), live_drive)
    assert decision.deny, text
    assert "drive.lock" in decision.reason


def test_drive_guard_judges_a_case_in_a_substitution_as_before(live_drive):
    """A top-level `case` in a $(...) with no heredoc is judged as on main: its reads pass, its
    writes are refused."""
    reads = "x=$(case a in a) echo y;; esac)"
    assert not guard(shell("Bash", reads, live_drive), live_drive).deny
    assert guard(shell("Bash", "x=$(case a in a) rm -rf tools;; esac)", live_drive),
                 live_drive).deny  # fmt: skip


CERTAIN_HEREDOCS = [
    "cat > notes.txt <<'EOF'\nin this case rm -rf {repo}/tools\nEOF",
    "echo \"$(cat <<'EOF'\nin this case rm -rf {repo}/tools\nEOF\n)\"",
    "cat > notes.txt <<-EOF\n\t\trm -rf {repo}/tools\n\t\tEOF",
]


@pytest.mark.parametrize("command", CERTAIN_HEREDOCS)
def test_drive_guard_drops_a_body_the_scan_is_certain_of(live_drive, scratch, command):
    text = _placed("Bash", command, live_drive, scratch)
    decision = guard(shell("Bash", text, scratch), live_drive)
    assert not decision.deny, (text, decision.reason)


# --- 261128-f4x lane C (todo drive-hook-gaps-3, gaps 2 and 4): script runs of every interpreter,
# judged by the launched program
# Gap 4: a launcher is judged by the program it runs, not by every word it is handed, so a read
# that merely names PowerShell passes. Gap 2 (owner ruling 2026-11-28, "extend to all"): under a
# live drive a script run of any interpreter is refused from any cwd, as PowerShell's is.
LAUNCHED_READS = [
    ("Bash", "find . -name x -exec grep powershell {} +", "live_drive"),
    ("Bash", "find . -name x -exec grep powershell {} +", "scratch"),
    ("Bash", "env grep pwsh x", "scratch"),
    ("Bash", "xargs grep powershell", "scratch"),
    ("Bash", "nohup grep pwsh f", "scratch"),
    ("Bash", "find . -name '*.ps1'", "scratch"),  # a find with no -exec launches nothing
]


@pytest.mark.parametrize("name,command,where", LAUNCHED_READS)
def test_drive_guard_judges_a_launcher_by_its_program(live_drive, scratch, name, command, where):
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert not decision.deny, (text, decision.reason)


LAUNCHED_SCRIPT_RUNS = [
    ("Bash", "env pwsh -File x"),
    ("Bash", "env FOO=1 pwsh"),
    ("Bash", "env -S \"pwsh -File x\""),
    ("Bash", "env -i FOO=1 -S \"BAR=2 pwsh -File x\""),
    ("Bash", "nohup bash -c \"pwsh -File x\""),
    ("Bash", "find . -exec pwsh -File x {} ;"),
    ("Bash", "find . -name x -exec grep -l y {} + -execdir python x.py {} +"),
    ("PowerShell", "Start-Process pwsh"),
    ("PowerShell", "Start-Process -FilePath powershell"),
    ("PowerShell", "Start-Process -File python -ArgumentList x.py -Wait"),
    ("PowerShell", "Start-Process cmd '/c x.bat'"),
    ("Bash", "nice --weird pwsh -File x"),  # an unknown option fails closed
    ("Bash", "nice --weird python x.py"),
    ("Bash", "xargs -n 1 python x.py"),
    ("Bash", "timeout 60 node x.js"),
    ("Bash", "sudo -u x env python x.py"),
    ("Bash", "start \"\" python x.py"),  # cmd's start: an empty title first
]
SCRIPT_RUNS_2 = [
    ("Bash", "bash x.sh"),
    ("Bash", "sh x.sh"),
    ("Bash", "bash -l x.sh"),
    ("Bash", "cat {scratch}/x | sh"),
    ("Bash", "cmd /c x.bat"),
    ("PowerShell", "cmd /c scripts\\run.cmd"),
    ("Bash", "./x.sh"),
    ("Bash", "x.ps1"),
    ("Bash", "scripts/run.bat"),
    ("PowerShell", ".\\x.ps1"),
    ("Bash", "python x.py"),
    ("Bash", "python3 -c \"print(1)\""),
    ("Bash", "python3.14 -m pytest"),
    ("PowerShell", "py -3 x.py"),
    ("Bash", "node x.js"),
    ("Bash", "uv run python x.py"),
    ("Bash", "uv run --frozen python3 -c \"print(1)\""),
    ("Bash", "uv run --no-project python -m pytest"),
    ("Bash", "uv run --weird reverseapoc gate --all"),  # an unknown uv option fails closed
    ("Bash", "uv run x.py"),
    ("Bash", "nohup python x.py"),
    ("Bash", "env python x.py"),
    ("Bash", "FOO=1 python x.py"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", LAUNCHED_SCRIPT_RUNS + SCRIPT_RUNS_2)
def test_drive_guard_refuses_every_interpreters_script_run(live_drive, scratch, where, name,
                                                           command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "drive-hook-gaps-3" in decision.reason
    assert "hook-script-files" in decision.reason
    assert "drive-stop" in decision.reason


CLONE_WORK = [
    ("Bash", "uv run --no-project python -I {scratch}/probe.py"),
    ("Bash", "uv run --no-project -q python -I -B {scratch}/probe.py"),
    ("Bash", "uv run reverseapoc drive-stop 20261128-x --wait-minutes 5"),
    ("Bash", "uv run pytest -q"),
    ("Bash", "uv run --frozen reverseapoc gate --all"),
    ("Bash", "uv run ruff check ."),
    ("Bash", "bash -c \"ls\""),
    ("Bash", "cmd /c dir"),
    ("PowerShell", "cmd /c dir"),
    ("Bash", "command -v python"),
    ("Bash", "grep -n python tools/x.py"),
]


@pytest.mark.parametrize("name,command", CLONE_WORK)
def test_drive_guard_keeps_clone_work_beside_script_runs(live_drive, scratch, name, command):
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, scratch), live_drive)
    assert not decision.deny, (text, decision.reason)


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
@pytest.mark.parametrize("name,command", [("Bash", "bash x.sh"), ("Bash", "python x.py"),
                                          ("Bash", "env -S \"pwsh -File x\""),
                                          ("Bash", "uv run python x.py"),
                                          ("PowerShell", "Start-Process -FilePath powershell"),
                                          ("Bash", "nice --weird python x.py")])  # fmt: skip
def test_drive_guard_allows_every_script_run_without_a_live_drive(state, name, command, scratch,
                                                                  request):  # fmt: skip
    repo = request.getfixturevalue(state)
    text = _placed(name, command, repo, scratch)
    assert not guard(shell(name, text, scratch), repo).deny, text


# Review round: the bypasses two reviews of the first lane C commit found.
REVIEWED_SCRIPT_RUNS = [
    # a second -exec after an escaped `\;`, which the Bash splitter takes for a separator
    ("Bash", "find . -exec true \\; -exec python x.py \\;"),
    ("Bash", "find . -exec grep pwsh {} \\; -exec pwsh {} \\;"),
    ("Bash", "find . -exec true \\; ! -exec node x.js \\;"),
    ("Bash", "find . -exec true \\; , -exec node x.js \\;"),
    # cmd as MSYS hands it over (//c is /c), and cmd reading a script from stdin
    ("Bash", "cmd //c x.bat"),
    ("Bash", "cmd //c pwsh -File x"),
    ("Bash", "cmd //C python x.py"),
    ("Bash", "cmd < x.bat"),
    ("Bash", "cat x.bat | cmd"),
    ("PowerShell", "Get-Content x.bat | cmd"),
    # dot-sourcing
    ("PowerShell", ". ./x.ps1"),
    ("PowerShell", ". .\\x.ps1"),
    ("Bash", "source x.sh"),
    ("Bash", ". x.sh"),
    # a suffixless path to a program
    ("Bash", "./x"),
    ("PowerShell", ".\\x"),
    ("Bash", "../tools/x"),
    ("PowerShell", "cmd /c .\\x"),
    # more interpreters and script suffixes
    ("Bash", "pythonw x.py"),
    ("Bash", "python3.14t x.py"),
    ("PowerShell", "pyw x.py"),
    ("Bash", "pypy3 x.py"),
    ("Bash", "perl -e 'print 1'"),
    ("Bash", "ruby x.rb"),
    ("Bash", "deno run x.ts"),
    ("Bash", "bun x.ts"),
    ("PowerShell", "cscript x.vbs"),
    ("PowerShell", "wscript x.wsf"),
    ("PowerShell", "mshta x.hta"),
    ("Bash", "uvx ruff check ."),
    ("Bash", "uv tool run ruff check ."),
    ("Bash", "wsl ls"),
    ("Bash", "tools/x.pl"),
    ("Bash", "x.rb"),
    ("PowerShell", "x.vbs"),
    ("Bash", "nohup x.ts"),
    # Start-Process with a -Name:value parameter
    ("PowerShell", "Start-Process -FilePath:pwsh"),
    ("PowerShell", "saps -FilePath:powershell"),
    ("PowerShell", "Start-Process -File:python -ArgumentList:x.py"),
    # env -S text glued to the option, or past what shlex reads
    ("Bash", "env -S'pwsh -File x'"),
    ("Bash", "env -S\"pwsh\""),
    ("Bash", "env --split-string='python x.py'"),
    ("Bash", "env -S 'FOO=1 node x.js'"),
    ("Bash", "env -S 'a$X python x.py'"),  # an expansion fails closed
    # a program held in a variable
    ("Bash", "P=python; $P x.py"),
    ("Bash", "nohup $P x.py"),
    ("Bash", "env ${P} x.py"),
    ("PowerShell", "$p='pwsh'; & $p -File x"),
    ("PowerShell", "Start-Process $p"),
    # a placed launcher program, then a script run in a later segment
    ("Bash", "env grep x f; pwsh -File y"),
    ("Bash", "nohup grep x f && python y.py"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", REVIEWED_SCRIPT_RUNS)
def test_drive_guard_refuses_the_reviewed_script_runs(live_drive, scratch, where, name, command):
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "drive-hook-gaps-3" in decision.reason


GLUED_LAUNCHER_READS = [
    ("Bash", "xargs -I{} grep python {}", "scratch"),
    ("Bash", "nice -n5 grep pwsh x", "scratch"),
    ("Bash", "env -uFOO grep pwsh x", "scratch"),
    ("Bash", "stdbuf -oL grep pwsh x", "scratch"),
    ("Bash", "find . -name x -exec grep powershell {} \\;", "scratch"),
    ("Bash", "find . -name x -exec grep powershell {} \\;", "live_drive"),
    ("Bash", "find . -exec grep -l x {} \\; -exec wc -l {} \\;", "scratch"),
    ("PowerShell", "Get-ChildItem tools | % { $_.Name }", "live_drive"),
]


@pytest.mark.parametrize("name,command,where", GLUED_LAUNCHER_READS)
def test_drive_guard_reads_glued_launcher_options(live_drive, scratch, name, command, where):
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert not decision.deny, (text, decision.reason)


@pytest.mark.parametrize("command", ["uv run --quiet python x.py",
                                     "uv run --no-project pytest tests/test_hooks.py",
                                     "uv run --locked python x.py"])  # fmt: skip
def test_worktree_allowlist_keeps_its_own_uv_flags(worktree, command):
    """The A6 uv shape takes only --frozen: the drive guard's uv option sets are its own (the
    first lane C commit rebound _UV_FLAGS and widened A6 by accident)."""
    clean_scripts(worktree)
    decision = always(shell("Bash", command, worktree))
    assert decision.deny and CANNOT_TELL in decision.reason, command


# Re-review round: a call operator on an expression, a cut find's relative program, Invoke-Item,
# a program held in a cmd or iex variable, a program path with no suffix, and a narrower read.
RE_REVIEWED_SCRIPT_RUNS = [
    ("PowerShell", "& (gcm pwsh).Source -File x"),
    ("PowerShell", "& (Get-Command pwsh) -File x"),
    ("PowerShell", "& ($p) -File x"),
    ("PowerShell", "&(Get-Command pwsh) -File x"),
    ("PowerShell", "git status; & (gcm pwsh) -File x"),
    ("PowerShell", "& $(Get-Command pwsh)"),
    ("Bash", "find . -exec true \\; -exec ./x {} \\;"),
    ("Bash", "find . -exec true \\; -exec ../x {} \\;"),
    ("PowerShell", "ii x.bat"),
    ("PowerShell", "Invoke-Item x.cmd"),
    ("PowerShell", "ii x.py"),
    ("PowerShell", "Invoke-Item -Path x.ps1"),
    ("Bash", "cmd /c %P% x"),
    ("Bash", "cmd /c !P! x"),
    ("Bash", "cmd /c \"dir & %P% x\""),
    ("PowerShell", "iex '$p x'"),
    ("Bash", "nohup cmd /c %P% x"),
    ("Bash", "uv run --no-project ./python -I {scratch}/probe.py"),
    ("Bash", "uv run --no-project python_evil -I {scratch}/probe.py"),
    ("Bash", "uv run --no-project pypy3 -I {scratch}/probe.py"),
    ("Bash", "sub/x"),
    ("Bash", "tools/run --all"),
    ("PowerShell", "tools\\run"),
    ("PowerShell", "C:x"),
    ("PowerShell", "tools/run"),
    ("Bash", "nohup sub/x"),
    # security review of 5c2538b8: a relative path runs a local file whatever its name, an
    # Invoke-Item wildcard hides the extension, and `&&&` is `&&` then the call operator
    ("Bash", "sub/cat x"),
    ("Bash", "tools/git status"),
    ("PowerShell", "C:git status"),
    ("PowerShell", "sub\\grep x"),
    ("PowerShell", "ii x.*"),
    ("PowerShell", "Invoke-Item *.bat"),
    ("PowerShell", "ii x?bat"),
    ("PowerShell", "git status &&& $x"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", RE_REVIEWED_SCRIPT_RUNS)
def test_drive_guard_refuses_the_re_reviewed_script_runs(live_drive, scratch, where, name,
                                                         command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "drive-hook-gaps-3" in decision.reason


RE_REVIEWED_CLONE_WORK = [
    ("PowerShell", "git status && $x"),
    ("PowerShell", "git --no-optional-locks status && $x"),
    ("Bash", "uv run --no-project python -I {scratch}/probe.py"),
    ("Bash", "uv run --no-project python3 -I {scratch}/probe.py"),
    ("Bash", "uv run --no-project python3.14 -I {scratch}/probe.py"),
    ("Bash", "uv run --no-project py -I {scratch}/probe.py"),
    ("Bash", "uv run pytest -q"),
    ("Bash", "git status"),
    ("Bash", "docker compose run --rm -T build uv run --frozen reverseapoc gate --all"),
    ("Bash", "/usr/bin/git status"),
    ("PowerShell", "C:\\Git\\usr\\bin\\grep.exe x y"),
    ("PowerShell", "ii notes.txt"),
]


@pytest.mark.parametrize("name,command", RE_REVIEWED_CLONE_WORK)
def test_drive_guard_keeps_clone_work_beside_the_re_review(live_drive, scratch, name, command):
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, scratch), live_drive)
    assert not decision.deny, (text, decision.reason)


# --- 261128-isn (owner choice 2026-11-28): more interpreters and code runners are script runs
# A security review of the lane C push found the list incomplete; the owner chose to extend it,
# not to switch to an allowlist. awk counts on any call: its program text can write a file
# (`print > "y"`) or run a command (`system()`), and the hook does not read that text.
MORE_SCRIPT_RUNS = [
    ("Bash", "php x.php"),
    ("Bash", "lua x.lua"),
    ("Bash", "luajit x.lua"),
    ("Bash", "Rscript x.r"),
    ("Bash", "java -jar x.jar"),
    ("Bash", "tclsh x.tcl"),
    ("Bash", "zsh x.zsh"),
    ("Bash", "dash -c ls"),
    ("Bash", "ksh x"),
    ("Bash", "fish x"),
    ("Bash", "awk -f x.awk f"),
    ("Bash", "awk '{print > \"y\"}' f"),
    ("Bash", "gawk 'BEGIN{system(\"ls\")}'"),
    ("Bash", "mawk 1 f"),
    ("Bash", "nawk 1 f"),
    ("Bash", "/usr/bin/gawk 1 f"),
    ("Bash", "make"),
    ("Bash", "make -C sub test"),
    ("Bash", "gmake"),
    ("Bash", "npm test"),
    ("Bash", "npx some-tool"),
    ("Bash", "pnpm run x"),
    ("Bash", "yarn build"),
    ("Bash", "bunx some-tool"),
    ("Bash", "go run ."),
    ("Bash", "go test ./..."),
    ("Bash", "dotnet run"),
    ("Bash", "cargo build"),
    ("Bash", "busybox sh x"),
    ("Bash", "nohup make"),
    ("Bash", "env npm test"),
    ("Bash", "find . -exec php {} \;"),
    ("Bash", "uv run php x.php"),
    ("Bash", "uv run make"),
    ("PowerShell", "php.exe x.php"),
    ("PowerShell", "& npm test"),
    ("PowerShell", "Rscript.exe x.r"),
    ("Bash", "./x.php"),
    ("Bash", "x.lua"),
    ("Bash", "x.awk"),
    ("PowerShell", "x.tcl"),
]


@pytest.mark.parametrize("where", ["scratch", "live_drive"])
@pytest.mark.parametrize("name,command", MORE_SCRIPT_RUNS)
def test_drive_guard_refuses_more_interpreters_and_runners(live_drive, scratch, where, name,
                                                           command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, cwd), live_drive)
    assert decision.deny, text
    assert "drive-hook-gaps-3" in decision.reason


MORE_CLONE_WORK = [
    ("Bash", "uv run pytest -q"),
    ("Bash", "uv run ruff check ."),
    ("Bash", "git status"),
    ("Bash", "cut -f1 x"),
    ("Bash", "grep make Makefile"),
    ("Bash", "find . -name '*.php' -exec grep php {} +"),
    ("Bash", "env grep npm package.json"),
    ("Bash", "uv run --no-project python -I {scratch}/probe.py"),
    ("Bash", "docker compose run --rm -T build uv run --frozen reverseapoc gate --all"),
]


@pytest.mark.parametrize("name,command", MORE_CLONE_WORK)
def test_drive_guard_keeps_clone_work_beside_more_runners(live_drive, scratch, name, command):
    text = _placed(name, command, live_drive, scratch)
    decision = guard(shell(name, text, scratch), live_drive)
    assert not decision.deny, (text, decision.reason)


@pytest.mark.parametrize("state", ["stale_drive", "repo"])
@pytest.mark.parametrize("name,command", [("Bash", "php x.php"), ("Bash", "awk -f x.awk f"),
                                          ("Bash", "make -C sub test"), ("Bash", "npm test"),
                                          ("Bash", "nohup make"), ("Bash", "x.lua"),
                                          ("PowerShell", "& npm test")])  # fmt: skip
def test_drive_guard_allows_more_runners_without_a_live_drive(state, name, command, scratch,
                                                              request):  # fmt: skip
    repo = request.getfixturevalue(state)
    text = _placed(name, command, repo, scratch)
    assert not guard(shell(name, text, scratch), repo).deny, text


# --- todo read-paths-trimmed: a padded Read, Glob or Grep path is judged trimmed
# Claude Code opens a Read file_path and a Glob or Grep path trimmed (JavaScript's trim), so the
# matching layer and its egress rule judge the trimmed form through _target's shared check. A
# Glob pattern or Grep glob may or may not be trimmed, so one padded at either end is refused.


def _padded_reads(repo: Path, before: str, after: str) -> list[dict]:
    """Read, Glob and Grep of orig/ and third_party/ by a padded path."""
    def pad(path: Path) -> str:
        return before + native(path) + after

    return [
        tool("Read", repo, file_path=pad(repo / "orig" / "UFO2P.EXE")),
        tool("Glob", repo, pattern="*", path=pad(repo / "orig")),
        tool("Glob", repo, pattern="*.h", path=pad(repo / "third_party" / "watcom")),
        tool("Grep", repo, pattern="x", path=pad(repo / "orig")),
        tool("Grep", repo, pattern="x", path=pad(repo / "third_party" / "watcom")),
    ]


@pytest.mark.parametrize("before,after", PADDINGS)
def test_egress_session_judges_a_padded_read_path_trimmed(repo, before, after):
    egress = {**view_env(repo), hooks.EGRESS_ENV: "1"}
    for payload in _padded_reads(repo, before, after):
        decision = matching(payload, egress)
        assert decision.deny, payload["tool_input"]
        assert "D-10" in decision.reason, decision.reason


@pytest.mark.parametrize("before,after", PADDINGS)
def test_matching_allows_a_padded_read_of_the_own_unit(repo, before, after):
    own = before + native(_view_unit(repo)) + after
    for payload in (tool("Read", repo, file_path=own), tool("Grep", repo, pattern="x", path=own)):
        assert not matching(payload, view_env(repo)).deny, own
        assert not matching(payload, {**view_env(repo), hooks.EGRESS_ENV: "1"}).deny, own


@pytest.mark.parametrize("pad", UNICODE_PADS)
@pytest.mark.parametrize("lead", [True, False])
def test_a_read_path_still_padded_after_the_ascii_trim_is_refused(repo, pad, lead):
    for target in (repo / "orig" / "UFO2P.EXE", _view_unit(repo)):
        padded = pad + native(target) if lead else native(target) + pad
        for payload in (tool("Read", repo, file_path=padded),
                        tool("Glob", repo, pattern="*", path=padded),
                        tool("Grep", repo, pattern="x", path=padded)):  # fmt: skip
            with pytest.raises(hooks.HookError, match="still padded"):
                matching(payload, view_env(repo))


@pytest.mark.parametrize("pad", ["\n", " ", "\t", *UNICODE_PADS])
@pytest.mark.parametrize("lead", [True, False])
def test_a_padded_glob_pattern_or_grep_glob_is_refused(repo, pad, lead):
    """Whether Claude Code trims a Glob pattern or a Grep glob is not known, so neither form
    is assumed: a pattern padded at either end fails closed (exit 2), never a silent trim."""
    text = pad + "orig/**" if lead else "orig/**" + pad
    for payload in (tool("Glob", repo, pattern=text), tool("Grep", repo, pattern="x", glob=text)):
        with pytest.raises(hooks.HookError, match="padded"):
            matching(payload, view_env(repo))


# --- todo bash-splitter-escaped-separator: an escaped or quoted ; & | is a word
# shlex gave an escaped `\;`, a quoted `';'` and a real `;` the same token, so every hook layer
# took the first two for separators. The splitter now marks a token as an operator only when it
# came from bare operator characters. The pins below are the splitter's output before the change
# (recorded with the shlex splitter): no command in them holds escaped or quoted operator text
# standing alone as a token, so none of them may move.
SPLITTER_PINS = [
    ("ls", [("ls", False)]),
    ("ls -la tools", [("ls", False), ("-la", False), ("tools", False)]),
    ("  ls\t-la  ", [("ls", False), ("-la", False)]),
    ("cat a | grep b | wc -l", [("cat", False), ("a", False), ("|", True), ("grep", False),
                                ("b", False), ("|", True), ("wc", False), ("-l", False)]),
    ("a && b || c", [("a", False), ("&&", True), ("b", False), ("||", True), ("c", False)]),
    ("a; b; c", [("a", False), (";", True), ("b", False), (";", True), ("c", False)]),
    ("a;b", [("a", False), (";", True), ("b", False)]),
    ("a & b", [("a", False), ("&", True), ("b", False)]),
    ("sleep 1 &", [("sleep", False), ("1", False), ("&", True)]),
    ("a&&b||c|d", [("a", False), ("&&", True), ("b", False), ("||", True), ("c", False),
                   ("|", True), ("d", False)]),
    ("a |& b", [("a", False), ("|&", True), ("b", False)]),
    ("(cd x && ls)", [("(", True), ("cd", False), ("x", False), ("&&", True), ("ls", False),
                      (")", True)]),
    ("( a ; b )", [("(", True), ("a", False), (";", True), ("b", False), (")", True)]),
    ("{ a; b; }", [("{", False), ("a", False), (";", True), ("b", False), (";", True),
                   ("}", False)]),
    ("a\nb\nc", [("a", False), ("\n", True), ("b", False), ("\n", True), ("c", False)]),
    ("a;\nb", [("a", False), (";\n", True), ("b", False)]),
    ("echo x > out.txt", [("echo", False), ("x", False), (">", True), ("out.txt", False)]),
    ("echo x >> out.txt", [("echo", False), ("x", False), (">>", True), ("out.txt", False)]),
    ("cmd 2>&1 | tee log", [("cmd", False), ("2", False), (">&", True), ("1", False),
                            ("|", True), ("tee", False), ("log", False)]),
    ("cmd 2> err &> all", [("cmd", False), ("2", False), (">", True), ("err", False),
                           ("&>", True), ("all", False)]),
    ("cmd < in > out", [("cmd", False), ("<", True), ("in", False), (">", True), ("out", False)]),
    ("cmd <> f", [("cmd", False), ("<>", True), ("f", False)]),
    ("cmd >| f", [("cmd", False), (">|", True), ("f", False)]),
    ("cat <<EOF\nhello ; world\nEOF\necho done", [("cat", False), ("<<", True), ("EOF", False),
                                                  ("\n\n", True), ("echo", False),
                                                  ("done", False)]),
    ("cat <<'EOF'\nit's $x\nEOF", [("cat", False), ("<<", True), ("EOF", False), ("\n", True)]),
    ("cat <<-EOF\n\tx\n\tEOF\nls", [("cat", False), ("<<", True), ("EOF", False), ("\n\n", True),
                                    ("ls", False)]),
    ("cat <<< 'here string'", [("cat", False), ("<<<", True), ("here string", False)]),
    ("echo 'a b c'", [("echo", False), ("a b c", False)]),
    ('echo "a b c"', [("echo", False), ("a b c", False)]),
    ('echo "a $b c"', [("echo", False), ("a $b c", False)]),
    ("echo ''", [("echo", False), ("", False)]),
    ('echo ""', [("echo", False), ("", False)]),
    ("echo a'b c'd", [("echo", False), ("ab cd", False)]),
    ('echo a"b c"d', [("echo", False), ("ab cd", False)]),
    ("echo $'a\\nb'", [("echo", False), ("$a\\nb", False)]),
    ("echo a\\ b", [("echo", False), ("a b", False)]),
    ("echo a\\b", [("echo", False), ("ab", False)]),
    ("echo \\$HOME", [("echo", False), ("$HOME", False)]),
    ('echo "a\\"b"', [("echo", False), ('a"b', False)]),
    ('echo "a\\\\b"', [("echo", False), ("a\\b", False)]),
    ('echo "a\\nb"', [("echo", False), ("a\\nb", False)]),
    ("echo 'a\\nb'", [("echo", False), ("a\\nb", False)]),
    ("echo \\'x\\'", [("echo", False), ("'x'", False)]),
    ('echo \\"x\\"', [("echo", False), ('"x"', False)]),
    ("echo $(ls -la)", [("echo", False), ("$", False), ("(", True), ("ls", False), ("-la", False),
                        (")", True)]),
    ("echo `ls`", [("echo", False), ("`ls`", False)]),
    ("x=1 y=2 cmd", [("x=1", False), ("y=2", False), ("cmd", False)]),
    ("for f in a b; do echo $f; done", [("for", False), ("f", False), ("in", False), ("a", False),
                                        ("b", False), (";", True), ("do", False), ("echo", False),
                                        ("$f", False), (";", True), ("done", False)]),
    ("if true; then echo y; fi", [("if", False), ("true", False), (";", True), ("then", False),
                                  ("echo", False), ("y", False), (";", True), ("fi", False)]),
    ("echo # not a comment", [("echo", False), ("#", False), ("not", False), ("a", False),
                              ("comment", False)]),
    ("find . -name '*.py' -exec grep x {} +", [("find", False), (".", False), ("-name", False),
                                               ("*.py", False), ("-exec", False),
                                               ("grep", False), ("x", False), ("{}", False),
                                               ("+", False)]),
    ("find . -exec true ;", [("find", False), (".", False), ("-exec", False), ("true", False),
                             (";", True)]),
    ("git log --format='%H %s'", [("git", False), ("log", False), ("--format=%H %s", False)]),
    ("git commit -m \"$(cat <<'EOF'\nfix(x): y\n\nCo-Authored-By: Claude <noreply@anthropic.com>"
     "\nEOF\n)\"", [("git", False), ("commit", False), ("-m", False),
                    ("$(cat <<'EOF'\n\n)", False)]),
    ("uv run pytest -q tests/test_hooks.py", [("uv", False), ("run", False), ("pytest", False),
                                              ("-q", False), ("tests/test_hooks.py", False)]),
    ("echo a\r\nb", [("echo", False), ("a", False), ("\n", True), ("b", False)]),
    ("a ;; b", [("a", False), (";;", True), ("b", False)]),
    ("echo x>f", [("echo", False), ("x", False), (">", True), ("f", False)]),
    ("echo x 2>/dev/null", [("echo", False), ("x", False), ("2", False), (">", True),
                            ("/dev/null", False)]),
    ("echo ~/x *.py ?.c", [("echo", False), ("~/x", False), ("*.py", False), ("?.c", False)]),
    ("echo a=b --c=d", [("echo", False), ("a=b", False), ("--c=d", False)]),
    ("", []),
    ("   ", []),
]  # fmt: skip
SPLITTER_ERRORS = [
    # was `echo $'it\'s'`, which shlex could not close; Bash reads `\'` inside `$'...'` as an
    # escape, so that command is now one word (review of c980dc12)
    ("echo $'it\\'s", "No closing quotation"),
    ("echo 'unterminated", "No closing quotation"),
    ('echo "unterminated', "No closing quotation"),
    ("echo x\\", "No escaped character"),
]


@pytest.mark.parametrize("command,tokens", SPLITTER_PINS)
def test_bash_splitter_keeps_its_output_without_an_escaped_or_quoted_operator(command, tokens):
    assert hooks._bash_tokens(command) == tokens


@pytest.mark.parametrize("command,error", SPLITTER_ERRORS)
def test_bash_splitter_keeps_its_errors(command, error):
    with pytest.raises(hooks.HookError) as raised:
        hooks._bash_tokens(command)
    assert str(raised.value) == f"the Bash command cannot be split as the shell splits it: {error}"


SPLITTER_WORDS = [
    ("find . -exec a \\; -exec b \\;", [("find", False), (".", False), ("-exec", False),
                                        ("a", False), (";", False), ("-exec", False),
                                        ("b", False), (";", False)]),
    ("echo ';'", [("echo", False), (";", False)]),
    ('echo "&&"', [("echo", False), ("&&", False)]),
    ("echo '|'", [("echo", False), ("|", False)]),
    ("echo a\\&\\&b", [("echo", False), ("a&&b", False)]),
    ("echo \\|", [("echo", False), ("|", False)]),
    ("echo a';'b", [("echo", False), ("a;b", False)]),
    ("echo \\;;", [("echo", False), (";", False), (";", True)]),  # escaped, then a real one
    ("echo ';'; ls", [("echo", False), (";", False), (";", True), ("ls", False)]),
]  # fmt: skip


@pytest.mark.parametrize("command,tokens", SPLITTER_WORDS)
def test_bash_splitter_reads_an_escaped_or_quoted_operator_as_a_word(command, tokens):
    assert hooks._bash_tokens(command) == tokens


@pytest.mark.parametrize("command", ["find . -exec a \\; -exec b \\;", "echo ';'", 'echo "a;b"',
                                     "echo a\\&\\&b", "echo '|' x", "echo \\| x"])  # fmt: skip
def test_bash_splitter_keeps_an_escaped_or_quoted_operator_in_its_command(command):
    assert len(hooks._separated("Bash", command)) == 1, command


@pytest.mark.parametrize("command,count", [("a; b", 2), ("a && b", 2), ("a | b", 2),
                                           ("echo ';'; ls", 2), ("echo \\& && ls | wc", 3)])
def test_bash_splitter_still_splits_at_a_real_operator(command, count):
    assert len(hooks._separated("Bash", command)) == count, command


def test_bash_splitter_drops_a_backslash_newline_as_bash_does():
    """Bash removes an unquoted backslash-newline before it reads words, so a program word after
    one is read whole (shlex kept the newline: `&&\\` + newline + ` python` gave a lone newline
    word that hid the program)."""
    assert hooks._bash_tokens("true &&\\\n python x.py") == [
        ("true", False), ("&&", True), ("python", False), ("x.py", False)]
    assert hooks._bash_tokens("echo a \\\n b") == [("echo", False), ("a", False), ("b", False)]


def test_drive_guard_reads_a_second_find_exec_as_finds_own(live_drive, scratch):
    """The second -exec is now judged as find's own program, not by the cut-segment fallback
    (whose run would be the cut segment `-exec python x.py ;` alone)."""
    decision = guard(shell("Bash", "find . -exec true \\; -exec python x.py \\;", scratch),
                     live_drive)  # fmt: skip
    assert decision.deny
    assert "drive-hook-gaps-3" in decision.reason
    assert "'find . -exec true ; -exec python x.py ;'" in decision.reason


@pytest.mark.parametrize("command", ["find . -name x -exec grep pwsh {} \\;", 'echo "a;b"',
                                     "find . -exec true \\; -name pwsh"])  # fmt: skip
def test_drive_guard_keeps_clone_work_with_an_escaped_separator(live_drive, scratch, command):
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert not decision.deny, (command, decision.reason)


# Review of c980dc12 against Git Bash: two older fail-open holes. Bash reads `$'...'` with
# backslash escapes, so `\'` does not close it; and a `#` at a word start in bare text starts a
# comment, so a quote after it pairs with nothing (ruling 2 keeps every word in the split, so
# such a comment fails closed).
ANSI_QUOTE_RUNS = [
    "echo $'\\'' ; python x.py ; echo '\\'",
    "echo $'\\'' $(python x.py) '\\'",
]


@pytest.mark.parametrize("command", ANSI_QUOTE_RUNS)
def test_drive_guard_reads_an_ansi_quote_as_bash_does(live_drive, scratch, command):
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert decision.deny, command
    assert "drive-hook-gaps-3" in decision.reason
    assert "python x.py" in decision.reason


def test_bash_walk_finds_a_substitution_after_an_ansi_quote():
    assert hooks._substitutions("Bash", "echo $'\\'' $(python x.py) '\\'") == ["python x.py"]


COMMENTED_QUOTES = [
    "echo a # '\npython x.py\necho b # '",
    'echo a # "\npython x.py\necho b # "',
    "echo a # `\npython x.py\necho b # `",
    "cat <<EOF\nx\nEOF\necho a # '\npython x.py\necho b # '",
    "a;# '\npython x.py\n# '",
]


@pytest.mark.parametrize("command", COMMENTED_QUOTES)
def test_drive_guard_refuses_a_comment_that_holds_a_quote(live_drive, scratch, command):
    with pytest.raises(hooks.HookError, match="cannot be split.*comment"):
        guard(shell("Bash", command, scratch), live_drive)


@pytest.mark.parametrize("command,tokens", [
    ("echo a#b 'c'", [("echo", False), ("a#b", False), ("c", False)]),
    ("echo \"x # 'y\"", [("echo", False), ("x # 'y", False)]),
    ("git log --format=%H#'%s'", [("git", False), ("log", False), ("--format=%H#%s", False)]),
    ("echo '#' \"it's\"", [("echo", False), ("#", False), ("it's", False)]),
    ("echo $'a\\'b'", [("echo", False), ("$a\\'b", False)]),
    ("echo a&\\\n&b", [("echo", False), ("a", False), ("&&", True), ("b", False)]),
    ("echo a >\\\n> f", [("echo", False), ("a", False), (">>", True), ("f", False)]),
])  # fmt: skip
def test_bash_splitter_reads_quotes_beside_a_hash_and_ansi_quotes(command, tokens):
    assert hooks._bash_tokens(command) == tokens


@pytest.mark.parametrize("command", [
    "echo a#b 'c'", "echo \"x # 'y\"", "git log --format=%H#'%s'", "echo $'a\\'b'",
])  # fmt: skip
def test_drive_guard_keeps_clone_work_beside_a_hash_or_ansi_quote(live_drive, scratch, command):
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert not decision.deny, (command, decision.reason)


def test_bash_splitter_keeps_the_commit_message_idiom_beside_a_comment_check():
    """The idiom's heredoc body (an apostrophe and a `#` in it) is dropped before the split."""
    command = ("git commit -m \"$(cat <<'EOF'\nfix(x): it's done # x\n\nCo-Authored-By: Claude "
               "<noreply@anthropic.com>\nEOF\n)\"")  # fmt: skip
    assert hooks._bash_tokens(command) == [("git", False), ("commit", False), ("-m", False),
                                           ("$(cat <<'EOF'\n\n)", False)]  # fmt: skip


# --- todo drive-guard-commit-idiom: a clone commits with the commit-message idiom during a drive
# The usual commit form, git commit -m "$(cat <<'EOF' ... EOF\n)", run from a clone while a
# drive holds the checkout's lock, was refused with the drive denial (offender git), though it
# writes only in the clone.
COMMIT_IDIOMS = [
    "git commit -m \"$(cat <<'EOF'\nfix(x): y\n\nbody, it's here\n\nCo-Authored-By: C\nEOF\n)\"",
    "git commit -q -m \"$(cat <<'EOF'\none line\nEOF\n)\"",
    "git add -A && git commit -m \"$(cat <<'EOF'\nfix: z\nEOF\n)\"",
]


@pytest.mark.parametrize("command", COMMIT_IDIOMS)
def test_drive_guard_lets_a_clone_commit_with_the_message_idiom(live_drive, scratch, command):
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert not decision.deny, (command, decision.reason)


@pytest.mark.parametrize("command", [
    "git commit -am \"$(cat <<'EOF'\nfix: z\nEOF\n)\"",  # -a and -m in one bundle
    "git commit --message \"$(cat <<'EOF'\nfix: z\nEOF\n)\"",
    'git commit --message="$(echo fix)"',
    'git commit -m"$(echo fix)"',  # the value glued to -m
])  # fmt: skip
def test_drive_guard_reads_every_spelling_of_the_commit_message(live_drive, scratch, command):
    decision = guard(shell("Bash", command, scratch), live_drive)
    assert not decision.deny, (command, decision.reason)


@pytest.mark.parametrize("where,command", [
    ("live_drive", "git commit -m \"$(cat <<'EOF'\nx\nEOF\n)\""),  # in the checkout itself
    ("scratch", "git -C {repo} commit -m \"$(cat <<'EOF'\nx\nEOF\n)\""),  # moved into it
    ("scratch", 'git commit -m "$(echo x)" -- {repo}/tools/x.py'),  # a pathspec naming it
    ("scratch", 'git commit -F "$(echo x)"'),  # -F names a file: still unplaceable
    ("scratch", "git commit -m \"$(rm -rf {repo}/tools)\""),  # the substitution still judged
    ("scratch", 'git tag -m "$(echo x)" v1'),  # only commit's message is read as text
])  # fmt: skip
def test_drive_guard_still_refuses_a_commit_that_reaches_the_checkout(live_drive, scratch, where,
                                                                      command):  # fmt: skip
    cwd = scratch if where == "scratch" else live_drive
    text = _placed("Bash", command, live_drive, scratch)
    assert guard(shell("Bash", text, cwd), live_drive).deny, text
