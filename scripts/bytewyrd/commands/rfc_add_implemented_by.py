"""bw rfc-add-implemented-by FILE URL: add a pull request URL to an RFC's
implemented_by list, in place.

FILE's frontmatter is read with frontmatter.parse_rfc(). A URL already in the
list leaves FILE untouched. Otherwise the list, with URL last, is written as
one line, `implemented_by: ` and the list as json.dumps() prints it (ASCII, and
valid YAML flow): in place of the first frontmatter line whose first field is
"implemented_by:", or, with none, just before the closing "---". The
rewritten bytes must read back, through parse_rfc(), as that list; a block
list, for one, doesn't, and then nothing is written.

It prints {"file": FILE, "implemented_by": [...]} and exits 0. It prints
{"error": "..."} and exits 2 for a usage error, an empty URL or one that holds
a newline, a FILE that is not a regular file, a frontmatter that parse_rfc()
refuses, an implemented_by that is not a one-line list, or a failed read or
write.

Contract: docs/rfcs/2026-11-18-design-only-rfcs.md.
"""

import json
import os

from bytewyrd import cli, frontmatter, frontmatter_edit, jsonout

USAGE: str = "usage: bw rfc-add-implemented-by <path-to-rfc.md> <pull-request-url>"

_KEY: bytes = b"implemented_by:"


def run(argv: list[str]) -> int:
    path, url = (list(argv[:2]) + ["", ""])[:2]
    if not path or not url:
        jsonout.emit_error(USAGE)
        return 2
    if "\n" in url:
        jsonout.emit_error("rfc-add-implemented-by: the pull request URL must not contain newlines")
        return 2
    if not os.path.isfile(path):
        jsonout.emit_error("rfc-add-implemented-by: file not found: %s" % path)
        return 2

    with open(path, "rb") as f:
        data = f.read()
    try:
        current = frontmatter.parse_rfc(path, data).implemented_by
    except cli.BwError as e:
        jsonout.emit_error("rfc-add-implemented-by: " + str(e))
        return 2

    # Recording the same pull request twice changes nothing, not even the bytes.
    if url in current:
        jsonout.emit({"file": path, "implemented_by": current})
        return 0

    wanted = current + [url]
    line = b"implemented_by: " + json.dumps(wanted).encode("ascii")
    text, _ = frontmatter_edit.rewrite(data, {_KEY: line}, add_missing=_KEY, only_first=True)

    # A list that spans lines, such as a block list, keeps its old items below
    # the rewritten line, so the result is checked before anything is written.
    try:
        reads_back = frontmatter.parse_rfc(path, text).implemented_by == wanted
    except cli.BwError:
        reads_back = False
    if not reads_back:
        jsonout.emit_error("rfc-add-implemented-by: %s: implemented_by must be a one-line list" % path)
        return 2

    with open(path, "wb") as f:
        f.write(text)
    jsonout.emit({"file": path, "implemented_by": wanted})
    return 0


def main(argv: list[str]) -> int:
    return jsonout.json_main("rfc-add-implemented-by", run, argv)
