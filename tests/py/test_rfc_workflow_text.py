"""Checks on the text of the RFC workflow: the rfc-process reference, and the
skills and agents that link to it (RFC 2026-11-18-design-only-rfcs)."""

import re
from pathlib import Path

import yaml

from bytewyrd import frontmatter

REPO = Path(__file__).resolve().parents[2]
RFC_PROCESS = REPO / "skills" / "rfc-process" / "references" / "rfc-process.md"
AGENTS = REPO / "agents"

# Commands, hooks and files that the design-only RFCs removed.
REMOVED_NAMES = (
    "rfc-consensus-review",
    "rfc-approve",
    "/rfc-reviews",
    "last-feature-engineer-stop",
    "compact-reminder",
)

RFC_PROCESS_HEADINGS = (
    "## What an RFC is",
    "## When to write an RFC",
    "## Lifecycle and status",
    "## File format",
    "## Writing an RFC",
    "## Open questions",
    "## Reviewing an RFC",
    "## Implementing an accepted RFC",
    "## Changing an accepted RFC",
    "## Dropping an RFC",
    "## Older RFCs",
    "## Agent rules",
    "## Skills",
)


def _sections(text: str) -> dict[str, str]:
    """TEXT split at its "## " lines: each heading line maps to the lines up to
    the next one, and "" maps to the lines before the first. Unlike
    rfcs.section(), it doesn't skip fenced code blocks: at the time of
    writing the reference has no "## " line inside a fence."""
    parts: dict[str, list[str]] = {"": []}
    current = ""
    for line in text.split("\n"):
        if line.startswith("## "):
            current = line
            parts[current] = []
        else:
            parts[current].append(line)
    return {heading: "\n".join(lines) for heading, lines in parts.items()}


def test_rfc_process_has_its_sections() -> None:
    lines = RFC_PROCESS.read_text(encoding="utf-8").split("\n")
    for heading in RFC_PROCESS_HEADINGS:
        assert heading in lines, heading


def test_rfc_process_names_the_new_statuses_only() -> None:
    text = RFC_PROCESS.read_text(encoding="utf-8")
    for status in ("Accepted", "Implemented", "Dropped"):
        assert status in text, status
    for heading, body in _sections(text).items():
        if heading == "## Older RFCs":
            continue
        for old in ("Approved", "Done"):
            assert not re.search(r"\b%s\b" % old, heading + "\n" + body), (heading, old)
    assert "## Older RFCs" in _sections(text)
    assert "/rfc-approve" not in text
    assert "/rfc-consensus-review" not in text


def test_rfc_template_frontmatter_parses() -> None:
    text = RFC_PROCESS.read_text(encoding="utf-8")
    match = re.search(r"^```yaml\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert match, "no yaml block"
    data = ("---\n" + match.group(1) + "---\n").encode()
    parsed = frontmatter.parse_rfc("rfc-process.md", data)
    assert parsed.fields["status"] == "Accepted"
    assert parsed.implemented_by == []


def _agent_frontmatter(name: str) -> dict[str, object]:
    text = (AGENTS / ("%s.md" % name)).read_text(encoding="utf-8")
    data = yaml.safe_load(text.split("---\n")[1])
    assert isinstance(data, dict)
    return data


def _mentions_of_removed_names(top: str) -> list[str]:
    """The lines under TOP that name a removed command or file, as
    "path:line: text". An agent's audit footer, a line that starts with
    "<!-- 20", records past audits and is left out."""
    found = []
    for path in sorted((REPO / top).rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(REPO)
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
            if top == "agents" and line.startswith("<!-- 20"):
                continue
            if any(name in line for name in REMOVED_NAMES):
                found.append("%s:%d: %s" % (rel, number, line.strip()[:120]))
    return found


def test_no_agent_or_skill_names_removed_commands() -> None:
    found = []
    for top in ("agents", "skills", "hooks", "templates"):
        found += _mentions_of_removed_names(top)
    assert found == []


def test_cold_reader_has_no_tools() -> None:
    data = _agent_frontmatter("rfc-cold-reader")
    assert data["tools"] == []
    assert data["model"] == "opus"


def test_checker_cannot_edit() -> None:
    data = _agent_frontmatter("rfc-checker")
    disallowed = {t.strip() for t in str(data["disallowedTools"]).split(",")}
    assert {"Write", "Edit", "NotebookEdit"} <= disallowed
    assert data["model"] == "opus"


SKILLS = REPO / "skills"


def test_rfc_new_template_has_the_six_headings() -> None:
    text = (SKILLS / "rfc-new" / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"^```markdown\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert match, "no markdown block"
    template = match.group(1)
    headings = [line for line in template.split("\n") if line.startswith("## ")]
    assert headings == [
        "## Summary",
        "## Why",
        "## Proposed solution",
        "## Open questions",
        "## Acceptance criteria",
        "## Decision log",
        "## References",
    ]
    parsed = frontmatter.parse_rfc("rfc-new template", template.encode())
    assert parsed.fields["status"] == "Accepted"
    assert parsed.implemented_by == []


def test_rfc_review_spawns_distinct_reviewers() -> None:
    text = (SKILLS / "rfc-review" / "SKILL.md").read_text(encoding="utf-8")
    for agent in ("bytewyrd:rfc-cold-reader", "bytewyrd:rfc-checker", "bytewyrd:security-engineer"):
        assert agent in text, agent
    assert "five" not in text


def test_removed_skills_are_gone() -> None:
    assert not (SKILLS / "rfc-approve").exists()
    assert not (SKILLS / "rfc-consensus-review").exists()


RUN_RULES = (
    "- Work in the current checkout. Don't create another worktree or switch branches.",
    "- The RFC decides the scope, the contracts and the logged decisions; this plan decides everything else."
    " If a task would contradict the RFC, stop and tell the developer what conflicts. Don't settle it yourself.",
    "- Before the first task, run the project's tests. If they already fail, stop and report it.",
    "- Stop for an irreversible or destructive operation, a security-sensitive action, a side effect outside this"
    " checkout that would normally need permission, or a plan too broken to follow. Pushing the feature branch"
    " and opening its pull request are not among them: /rfc-implement does both.",
    "- End after the final whole-branch code review and its fixes: report the rulings you made,"
    " and don't use finishing-a-development-branch.",
)


def test_rfc_implement_holds_the_run_rules() -> None:
    lines = (SKILLS / "rfc-implement" / "SKILL.md").read_text(encoding="utf-8").split("\n")
    for rule in RUN_RULES:
        assert rule in lines, rule


def test_rfc_implement_uses_superpowers_and_preflight() -> None:
    text = (SKILLS / "rfc-implement" / "SKILL.md").read_text(encoding="utf-8")
    for name in ("superpowers:writing-plans", "rfc-preflight", "rfc-add-implemented-by", "docs-review"):
        assert name in text, name
    for name in ("feature-engineer", "disable-model-invocation"):
        assert name not in text, name


def test_docs_review_has_no_gate_and_an_auto_mode() -> None:
    text = (SKILLS / "docs-review" / "SKILL.md").read_text(encoding="utf-8")
    assert "Phase 5 — Approval gate" not in text
    assert "state-touch" not in text
    assert "--auto" in text
    assert "No guide in docs/guide/; nothing to review." in text


def test_rfc_scopes_read_plans() -> None:
    for skill in ("docs-review", "refactor"):
        assert ".plan.md" in (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8"), skill


def test_rfc_summary_reads_the_default_branch_and_open_prs() -> None:
    text = (SKILLS / "rfc-summary" / "SKILL.md").read_text(encoding="utf-8")
    assert "--ref" in text
    assert "list_pull_requests" in text
    assert "pull_request_read" in text


def test_rfc_drop_refuses_implemented() -> None:
    text = (SKILLS / "rfc-drop" / "SKILL.md").read_text(encoding="utf-8")
    assert re.search(r"Implemented.*(cannot|can't|refus)", text)
    assert "create_pull_request" in text


def test_no_rfc_has_an_old_status() -> None:
    old = []
    for path in sorted((REPO / "docs" / "rfcs").glob("*.md")):
        if path.name.endswith(".plan.md"):
            continue
        status = frontmatter.parse_rfc(path.name, path.read_bytes()).fields["status"]
        if status not in ("Accepted", "Implemented", "Dropped"):
            old.append("%s: %s" % (path.name, status))
    assert old == []


GUIDE = REPO / "docs" / "guide"
INSTALLATION = GUIDE / "installation.md"
UPGRADE_NOTE = "### Upgrading to design-only RFCs"


def test_upgrade_note_exists() -> None:
    text = INSTALLATION.read_text(encoding="utf-8")
    assert UPGRADE_NOTE in text.split("\n")
    assert "superpowers@claude-plugins-official" in text


def _outside_the_upgrade_note(lines: list[str]) -> list[tuple[int, str]]:
    """(number, line) for each of LINES outside the upgrade note, the one
    place where the guide names what was removed."""
    kept, inside = [], False
    for number, line in enumerate(lines, 1):
        if line.startswith("#"):
            inside = line == UPGRADE_NOTE
        if not inside:
            kept.append((number, line))
    return kept


def test_guide_names_no_removed_command() -> None:
    found = []
    for path in sorted(GUIDE.rglob("*.md")) + [REPO / "README.md"]:
        lines = path.read_text(encoding="utf-8").split("\n")
        for number, line in _outside_the_upgrade_note(lines):
            for name in REMOVED_NAMES:
                if name in line:
                    found.append("%s:%d: %s" % (path.relative_to(REPO), number, name))
    assert found == []
