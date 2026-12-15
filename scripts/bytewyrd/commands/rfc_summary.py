"""bw rfc-summary [--ref REF]: list every RFC's frontmatter, sorted by created,
then rfc.

Without --ref it works in the current directory, which must hold docs/rfcs/;
each regular file there that rfcs.is_rfc_name() accepts, in code point order,
is read. With --ref it reads the same directory at REF (a commit, such as the
default branch) through git, rooted at the work tree's top level; a REF
without docs/rfcs/ lists nothing. Plans (*.plan.md) are skipped in both modes.
Each file is parsed with frontmatter.parse_rfc(). A string field is taken as
the bash script's $(jq -r ...) gave it, with NUL bytes and trailing newlines
dropped. An RFC that can't be read (such as a blob over 1 MiB at REF) or
parsed, has no rfc or status, or has a status that is not in
rfcs.RECOGNIZED is left out with a warning; a warning that holds a newline
becomes one per line, as jq -R split it.

It prints {"ref": REF or null, "rfcs": [{"status": ..., "stored_status":
..., "created": ..., "rfc": ..., "title": ..., "author": ...,
"implemented_by": [...]}, ...], "warnings": [...]} and exits 0, warnings or
not. "status" is the stored status read as its current name (Approved as
Accepted, Done as Implemented); "stored_status" is the stored one.
Without --ref and without docs/rfcs/ it prints {"error": "..."} and exits 2;
so it does for a REF git can't resolve to a commit and for any other
argument, with the usage line.

Contract: docs/rfcs/2026-11-18-design-only-rfcs.md; the ports' contract is
docs/rfcs/2026-11-09-scaffold-and-drift.md, Appendix B2.
"""

import os
from collections.abc import Iterable
from typing import Any

from bytewyrd import cli, frontmatter, fs, git, jsonout, rfcs

ROW: tuple[str, ...] = ("created", "rfc", "title", "author")
USAGE: str = "usage: bw rfc-summary [--ref <ref>]"


def _tree_source() -> Iterable[tuple[str, bytes | None]]:
    """(path, bytes) of each regular RFC file in docs/rfcs/ of the work tree;
    bytes is None when the file can't be read."""
    for name in rfcs.rfc_names():
        path = rfcs.RFCS + "/" + name
        if not os.path.isfile(path):
            continue
        try:
            with open(path, "rb") as f:
                yield path, f.read()
        except OSError:
            yield path, None


def _ref_source(ref: str) -> Iterable[tuple[str, bytes | None]]:
    """(path, bytes) of each RFC file in docs/rfcs/ at REF; bytes is None when
    the blob can't be read, such as when it is too big."""
    top = git.root()
    names = git.ref_names(top, ref, rfcs.RFCS)
    if names is None:
        raise cli.BwError("cannot read %s" % cli.quote(ref))
    for name in names:
        if rfcs.is_rfc_name(name):
            path = rfcs.RFCS + "/" + name
            yield path, git.ref_blob(top, ref, path)


def _text(value: str) -> str:
    return jsonout.jq_string(value).replace("\0", "").rstrip("\n")


def summary(source: Iterable[tuple[str, bytes | None]]) -> tuple[list[dict[str, Any]], list[str]]:
    """The rows and warnings for the (path, bytes) pairs of SOURCE."""
    rows: list[dict[str, Any]]
    warnings: list[str]
    rows, warnings = [], []
    for path, data in source:
        if data is None:
            warnings.append("Warning: %s — can't be read; skipping." % path)
            continue
        try:
            parsed = frontmatter.parse_rfc(path, data)
        except Exception:  # as any failure of the rfc-frontmatter call did
            warnings.append("Warning: %s — frontmatter unparseable; skipping." % path)
            continue
        fields = {key: _text(parsed.fields[key]) for key in ROW}
        stored = _text(parsed.fields["status"])
        if not fields["rfc"] or not stored:
            warnings.append("Warning: %s — frontmatter incomplete; skipping." % path)
        elif stored not in rfcs.RECOGNIZED:
            warnings.append('Warning: %s — unrecognized status "%s"; skipping.' % (path, stored))
        else:
            rows.append(
                {
                    "status": rfcs.effective_status(stored),
                    "stored_status": stored,
                    **fields,
                    "implemented_by": parsed.implemented_by,
                }
            )
    rows.sort(key=lambda row: (row["created"], row["rfc"]))
    return rows, [line for warning in warnings for line in warning.split("\n")]


def run(argv: list[str]) -> int:
    ref: str | None = None
    if argv:
        if len(argv) != 2 or argv[0] != "--ref":
            jsonout.emit_error(USAGE)
            return 2
        ref = argv[1]
    if ref is None and not os.path.isdir(rfcs.RFCS):
        jsonout.emit_error("no docs/rfcs/ directory in " + fs.pwd())
        return 2
    rows, warnings = summary(_tree_source() if ref is None else _ref_source(ref))
    jsonout.emit({"ref": ref, "rfcs": rows, "warnings": warnings})
    return 0


def main(argv: list[str]) -> int:
    return jsonout.json_main("rfc-summary", run, argv)
