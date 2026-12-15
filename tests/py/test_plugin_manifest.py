"""Tests for the plugin manifest and the CLAUDE.md files that depend on
superpowers (RFC 2026-11-18-design-only-rfcs, Task 8).

superpowers is a plugin dependency, and both the scaffold template and this
repository's CLAUDE.md carry the location rule for its specs and plans.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PLUGIN_JSON = REPO / ".claude-plugin" / "plugin.json"
TEMPLATE = REPO / "templates" / "scaffold" / "CLAUDE.md.tpl"
REPO_CLAUDE = REPO / "CLAUDE.md"

SUPERPOWERS_LINE = (
    "- superpowers keeps its own specs and plans in ~/.claude/superpowers/<project>/, "
    "<project> being the repository root's absolute path with each character other "
    "than a letter or digit turned into -; docs/ holds only RFCs and their plans. "
    "With docs/rfcs/, start design with /bytewyrd:rfc-new, not superpowers' brainstorming."
)
INSTALL_PREFIX = "claude plugin install github@claude-plugins-official"


def test_superpowers_is_a_dependency():
    manifest = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))
    assert "superpowers@claude-plugins-official" in manifest["dependencies"]


def test_claude_template_and_repo_claude_md_carry_the_superpowers_line():
    for path in (TEMPLATE, REPO_CLAUDE):
        lines = path.read_text(encoding="utf-8").splitlines()
        assert SUPERPOWERS_LINE in lines, path
        install_lines = [line for line in lines if INSTALL_PREFIX in line]
        assert len(install_lines) == 1, path
        assert "superpowers" in install_lines[0], path
