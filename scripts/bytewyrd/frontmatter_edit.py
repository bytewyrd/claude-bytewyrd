"""Line edits of a file's frontmatter, the lines between its first two "---"
lines, made without parsing the YAML, so every line the edit doesn't touch
stays byte for byte as written. rfc-set-status and rfc-add-implemented-by
write RFCs through it; frontmatter.py reads them.

A line belongs to a key when its first blank-separated field, as awk's $1
splits it, is that key with its colon, such as b"status:". That is how the
bash scripts these commands replace found the lines, and it is why a line
such as `status : x`, with a blank before the colon, is not the status line.

Contract: docs/rfcs/2026-11-09-scaffold-and-drift.md, Appendix B2 ("Ports"),
and docs/rfcs/2026-11-18-design-only-rfcs.md.
"""

import re
from collections import Counter
from collections.abc import Mapping
from typing import cast

from bytewyrd import fs

_DELIMITER: bytes = b"---"
_FIRST_FIELD: re.Pattern[bytes] = re.compile(rb"[ \t]*([^ \t]*)")


def first_field(line: bytes) -> bytes:
    """LINE's first blank-separated field, as awk's $1 reads it; b"" for a
    blank line."""
    # The pattern can match the empty string, so it matches every line.
    return cast("re.Match[bytes]", _FIRST_FIELD.match(line)).group(1)


def rewrite(
    data: bytes,
    lines: Mapping[bytes, bytes],
    *,
    add_missing: bytes | None = None,
    only_first: bool = False,
) -> tuple[bytes, Counter[bytes]]:
    """DATA, a file's bytes, with each frontmatter line that belongs to a key
    of LINES replaced by that key's line, and how many lines of each key were
    replaced.

    ADD_MISSING, a key of LINES, names the one key whose line is added just
    before the closing "---" when no line of it was replaced. ONLY_FIRST
    replaces only the first line of each key and leaves any later one as it
    is. A file with no closing "---" gets nothing added. Every line of the
    result ends with a newline.
    """
    out: list[bytes] = []
    replaced: Counter[bytes] = Counter()
    delimiters = 0

    for line in fs.split_lines(data):
        if line == _DELIMITER:
            delimiters += 1
            if delimiters == 2 and add_missing is not None and not replaced[add_missing]:
                out.append(lines[add_missing])
            out.append(line)
            continue

        key = first_field(line) if delimiters == 1 else None
        if key is not None and key in lines and not (only_first and replaced[key]):
            out.append(lines[key])
            replaced[key] += 1
        else:
            out.append(line)

    return b"".join(line + b"\n" for line in out), replaced
