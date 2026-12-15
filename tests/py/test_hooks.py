"""Tests for hooks/hooks.json (RFC 2026-11-09-scaffold-and-drift, B4, AC-17 and AC-20, and RFC
2026-11-18-design-only-rfcs). Each test runs a hook's real command string from hooks.json the way
Claude Code runs a shell-form hook, with sh -c and CLAUDE_PLUGIN_ROOT set to this repository: the
only hook prints hooks/always-on-rules.json within the 2,000-character cap, and without Python
3.11 or newer it still exits 0.

The commands run as child processes in an empty project directory, with BYTEWYRD_PYTHON the
interpreter that runs pytest, except where a case takes Python away (the Stubs kit in
conftest.py). Output is compared as the bytes the child wrote, trailing newlines included.
"""

import json
import re
import shutil
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
HOOKS = REPO / "hooks" / "hooks.json"
RULES = REPO / "hooks" / "always-on-rules.json"
SH = shutil.which("sh")

RULES_MATCHER = "startup|clear|compact"
RULE_3 = (
    "3. Design: repositories with a docs/rfcs/ directory use RFCs, not superpowers' brainstorming, for changes "
    "that need design (rfc-new skill), and, when the user asks, implement an accepted RFC with the "
    "rfc-implement skill, which plans with writing-plans (process in the rfc-process skill)."
)
RULE_6 = (
    "6. Docs: in repositories whose docs/guide/ holds Markdown pages, run the docs-review skill on the "
    "branch's changes once a change is implemented, before its pull request is ready to merge."
)


def load_hooks():
    """The "hooks" table of hooks.json."""
    return json.loads(HOOKS.read_text())["hooks"]


def hook(event, matcher, index=0):
    """The command of hook INDEX in the EVENT entry whose matcher is MATCHER; fail when no entry, or
    more than one, has that matcher."""
    (entry,) = [e for e in load_hooks()[event] if e["matcher"] == matcher]
    return entry["hooks"][index]["command"]


def rules_lines():
    """The lines of the rules hook's additionalContext."""
    return json.loads(RULES.read_text())["hookSpecificOutput"]["additionalContext"].split("\n")


@pytest.fixture
def run_hook(run_child, bw_env):
    """run_hook(COMMAND, env=BW_ENV): a hook's command string, run with sh -c and CLAUDE_PLUGIN_ROOT set
    to this repository."""

    def run_hook(command, env=None):
        env = {**(bw_env if env is None else env), "CLAUDE_PLUGIN_ROOT": str(REPO)}
        return run_child([SH, "-c", command], env=env)

    return run_hook


def test_hooks_json_holds_only_the_rules_entry():
    hooks = load_hooks()
    assert [(event, [entry["matcher"] for entry in entries]) for event, entries in hooks.items()] == [
        ("SessionStart", [RULES_MATCHER])
    ]
    assert {h["type"] for entries in hooks.values() for entry in entries for h in entry["hooks"]} == {"command"}
    # No hook calls check-requirements or stat (AC-17, B4).
    assert re.search(r"stat -[cf]|check-requirements", HOOKS.read_text()) is None


def test_hooks_startup_clear_compact_entry_prints_the_rules_file_whose_context_fits_in_2000_characters(run_hook):
    got = run_hook(hook("SessionStart", RULES_MATCHER))
    assert got == (0, RULES.read_bytes(), b"")
    # B4's size check, on what the hook printed.
    output = json.loads(got.stdout)["hookSpecificOutput"]
    assert output["hookEventName"] == "SessionStart"
    assert len(output["additionalContext"]) <= 2000


def test_rules_hold_rules_3_and_6_verbatim():
    lines = rules_lines()
    assert RULE_3 in lines
    assert RULE_6 in lines
    assert [line.split(". ", 1)[0] for line in lines[1:-1]] == ["1", "2", "3", "4", "5", "6"]
    assert lines[-1].startswith("Curated practices per stack")


@pytest.mark.parametrize("setup", ["none", "old"])
def test_hooks_without_python_3_11_every_command_exits_0_and_the_rules_hook_prints_the_file(setup, run_hook, stubs):
    env = stubs.without_python(setup)
    commands = [h["command"] for entries in load_hooks().values() for entry in entries for h in entry["hooks"]]
    assert commands, "hooks.json has no commands"
    for command in commands:
        got = run_hook(command, env=env)
        assert got.returncode == 0, "exit %d under the %r setup: %s" % (got.returncode, setup, command)
    # The rules hook is a plain cat and needs no Python.
    assert run_hook(hook("SessionStart", RULES_MATCHER), env=env) == (0, RULES.read_bytes(), b"")
