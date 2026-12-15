"""Checks on the text of the RFC workflow: the rfc-process reference, and the
skills and agents that link to it (RFC 2026-11-18-design-only-rfcs)."""

import re
from pathlib import Path

from bytewyrd import frontmatter

REPO = Path(__file__).resolve().parents[2]
RFC_PROCESS = REPO / "skills" / "rfc-process" / "references" / "rfc-process.md"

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
    the next one, and "" maps to the lines before the first."""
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
    lines = RFC_PROCESS.read_text().split("\n")
    for heading in RFC_PROCESS_HEADINGS:
        assert heading in lines, heading


def test_rfc_process_names_the_new_statuses_only() -> None:
    text = RFC_PROCESS.read_text()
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
    text = RFC_PROCESS.read_text()
    match = re.search(r"^```yaml\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert match, "no yaml block"
    data = ("---\n" + match.group(1) + "---\n").encode()
    parsed = frontmatter.parse_rfc("rfc-process.md", data)
    assert parsed.fields["status"] == "Accepted"
    assert parsed.implemented_by == []
