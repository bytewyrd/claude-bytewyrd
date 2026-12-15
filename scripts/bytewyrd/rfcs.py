"""The RFC rules the commands share: where RFCs live, which names are RFCs
and which are plans, the statuses, and the few text patterns (the decision
log heading, a section's lines) that the commands read an RFC's body by.

Contract: docs/rfcs/2026-11-18-design-only-rfcs.md.
"""

import os
import re
from typing import cast

from bytewyrd import fs

RFCS: str = "docs/rfcs"
PLAN_SUFFIX: str = ".plan.md"

# The statuses the tools write, the older names they still read, and the
# status of an RFC that nobody has decided yet.
STATUSES: tuple[str, ...] = ("Accepted", "Implemented", "Dropped")
LEGACY: dict[str, str] = {"Approved": "Accepted", "Done": "Implemented"}
UNDECIDED: str = "Draft"
RECOGNIZED: tuple[str, ...] = STATUSES + ("Approved", "Done", "Draft")

_DECISION_LOG: str = "## Decision log"
FIRST_FIELD: re.Pattern[bytes] = re.compile(rb"[ \t]*([^ \t]*)")  # awk's $1, split at blanks


def is_plan(name: str) -> bool:
    """True when the basename of NAME ends with .plan.md."""
    return os.path.basename(name).endswith(PLAN_SUFFIX)


def is_rfc_name(name: str) -> bool:
    """True when NAME ends with .md, doesn't start with a dot and isn't a plan."""
    return name.endswith(".md") and not name.startswith(".") and not is_plan(name)


def rfc_names(directory: str = RFCS) -> list[str]:
    """The sorted names in DIRECTORY that is_rfc_name() accepts, or [] when it
    can't be listed. Whether each is a regular file is the caller's check."""
    try:
        names = os.listdir(directory)
    except OSError:
        return []
    return sorted(n for n in names if is_rfc_name(n))


def effective_status(stored: str) -> str:
    """STORED, with an older status name read as the current one."""
    return LEGACY.get(stored, stored)


def _outside_fences(text: str) -> list[tuple[str, bool]]:
    """Each line of TEXT with whether it lies outside fenced code blocks. A
    fence is a line that starts, after its indentation, with three backticks
    or three tildes, and it toggles; the fence lines count as inside."""
    lines: list[tuple[str, bool]] = []
    fenced = False
    for line in text.split("\n"):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            fenced = not fenced
            lines.append((line, False))
        else:
            lines.append((line, not fenced))
    return lines


def is_new_format(text: str) -> bool:
    """True when TEXT has a line "## Decision log", outside fenced code blocks."""
    return any(outside and line.rstrip() == _DECISION_LOG for line, outside in _outside_fences(text))


def section(text: str, heading: str) -> str | None:
    """The lines after the first line equal to HEADING, up to the next line
    that starts "## ", both outside fenced code blocks, joined with newlines;
    None when there is no such heading."""
    found = False
    body: list[str] = []
    for line, outside in _outside_fences(text):
        if not found:
            found = outside and line == heading
        elif outside and line.startswith("## "):
            break
        else:
            body.append(line)
    return "\n".join(body) if found else None


def has_heading(text: str, pattern: re.Pattern[str]) -> bool:
    """True when a line of TEXT outside fenced code blocks matches PATTERN in full."""
    return any(outside and pattern.fullmatch(line) for line, outside in _outside_fences(text))


def rewrite_frontmatter_line(data: bytes, key: bytes, line: bytes) -> tuple[bytes, bool]:
    """DATA, a file's bytes, with the first line between its first two "---"
    lines whose first blank-separated field is KEY (such as b"status:")
    replaced by LINE; with no such line, LINE goes just before the closing
    "---". Every line of the result ends with a newline. The bool is True
    when a line was replaced, False when LINE was inserted or the file has no
    closing "---" to insert before."""
    out: list[bytes] = []
    delimiters, replaced = 0, False
    for current in fs.split_lines(data):
        if current == b"---":
            delimiters += 1
            if delimiters == 2 and not replaced:
                out.append(line)
            out.append(current)
            continue
        # FIRST_FIELD matches every line, if only as b"".
        field = cast("re.Match[bytes]", FIRST_FIELD.match(current)).group(1) if delimiters == 1 else None
        if field == key and not replaced:
            out.append(line)
            replaced = True
        else:
            out.append(current)
    return b"".join(x + b"\n" for x in out), replaced
