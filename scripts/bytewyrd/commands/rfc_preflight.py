"""bw rfc-preflight FILE --ref REF: the checks before an RFC is implemented.

FILE is an RFC path, absolute or relative, such as rfc-resolve prints. The
RFC's format, sections and feedback markers are read from the working file;
its status is read from REF's blob of the same repo-relative path, since an
RFC is accepted when its pull request is merged. It prints {"rfc": STEM,
"format": "new" or "old", "status": stored status on REF or "",
"effective_status": ..., "security_section": bool, "acceptance_criteria":
bool, "open_questions": the Open questions body without HTML comments or
surrounding whitespace (new format only, else null), "feedback": [{"line":
N, "text": ...}], "plans": [...], "next_plan": ..., "problems": [...]}. The
problems are listed in the order of the code below. It exits 0 when there are
none and 1 otherwise; a usage error, a FILE that is a plan or not a regular
file, and a REF git can't resolve to a commit exit 2 with {"error": "..."}.

Contract: docs/rfcs/2026-11-18-design-only-rfcs.md.
"""

import os
import re
from typing import Any

from bytewyrd import cli, frontmatter, git, jsonout, rfcs
from bytewyrd.commands import rfc_feedback_list

USAGE: str = "usage: bw rfc-preflight <path-to-rfc.md> --ref <ref>"

_NEW_SECURITY: re.Pattern[str] = re.compile(r"### Security")
_OLD_SECURITY: re.Pattern[str] = re.compile(r"#{2,3} Security Considerations.*")
_NEW_CRITERIA: re.Pattern[str] = re.compile(r"## Acceptance criteria")
_OLD_CRITERIA: re.Pattern[str] = re.compile(r"#{2,4} .*acceptance criteria.*", re.IGNORECASE)
_COMMENT: re.Pattern[str] = re.compile(r"<!--.*?-->", re.DOTALL)


def _open_questions(text: str) -> str | None:
    body = rfcs.section(text, "## Open questions")
    return None if body is None else _COMMENT.sub("", body).strip()


def _plans(root: str, stem: str) -> tuple[list[str], str]:
    """The existing plan paths of STEM, base plan first and then by number,
    and the path of the next one: the base plan when there is none, else one
    past the largest number, where the base plan counts as 1."""
    pattern = re.compile(re.escape(stem) + r"(?:\.([0-9]+))?" + re.escape(rfcs.PLAN_SUFFIX))
    found: list[tuple[int, str]] = []
    try:
        names = os.listdir(os.path.join(root, rfcs.RFCS))
    except OSError:
        names = []
    for name in names:
        match = pattern.fullmatch(name)
        if match:
            found.append((int(match.group(1)) if match.group(1) else 0, name))
    found.sort()
    largest = max((n for n, _ in found), default=0)
    if not found:
        following = stem + rfcs.PLAN_SUFFIX
    else:
        following = "%s.%d%s" % (stem, max(largest, 1) + 1, rfcs.PLAN_SUFFIX)
    return [rfcs.RFCS + "/" + name for _, name in found], rfcs.RFCS + "/" + following


def run(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] != "--ref":
        jsonout.emit_error(USAGE)
        return 2
    file, ref = argv[0], argv[2]
    name = os.path.basename(file)
    if rfcs.is_plan(name):
        jsonout.emit_error("rfc-preflight: %s is a plan, not an RFC" % name)
        return 2
    if not os.path.isfile(file):
        jsonout.emit_error("rfc-preflight: not a regular file: %s" % file)
        return 2
    top = git.root()
    if not git.resolves(top, ref):
        raise cli.BwError("cannot read %s" % cli.quote(ref))
    with open(file, "rb") as f:
        data = f.read()
    text = data.decode("utf-8", "replace")
    stem = name[: -len(".md")] if name.endswith(".md") else name
    relative = os.path.relpath(os.path.realpath(file), os.path.realpath(top)).replace(os.sep, "/")
    committed = git.ref_blob(top, ref, relative)

    new = rfcs.is_new_format(text)
    stored = ""
    drop_reason = ""
    if committed is not None:
        fields = frontmatter.parse_rfc(relative, committed).fields
        stored, drop_reason = fields["status"], fields["drop_reason"]
    effective = rfcs.effective_status(stored) if committed is not None else ""
    open_questions = _open_questions(text) if new else None
    marks = rfc_feedback_list.markers(data)
    plans, next_plan = _plans(top, stem)

    problems: list[str] = []
    label = "docs/rfcs/" + name
    if committed is None:
        problems.append("%s is not on %s: an RFC is accepted when its pull request is merged" % (label, ref))
    else:
        if effective == "Draft":
            problems.append(
                "%s is marked Draft on %s, so nobody accepted it: decide whether to accept it or drop it" % (stem, ref)
            )
        elif effective == "Implemented":
            problems.append("%s is already implemented" % stem)
        elif effective == "Dropped":
            problems.append("%s was dropped: %s" % (stem, drop_reason))
        elif effective != "Accepted":
            problems.append("%s has an unrecognized status on %s: %s" % (stem, ref, stored))
        if committed != data:
            problems.append("%s differs from %s: change an accepted RFC in a pull request of its own" % (label, ref))
    if new:
        if open_questions is None:
            problems.append("%s has no Open questions section" % stem)
        elif open_questions != "None.":
            problems.append("%s has open questions; answer them in an amendment before implementing" % stem)
    for mark in marks:
        problems.append("unanswered FEEDBACK: comment at line %s" % mark["line"])

    result: dict[str, Any] = {
        "rfc": stem,
        "format": "new" if new else "old",
        "status": stored,
        "effective_status": effective,
        "security_section": rfcs.has_heading(text, _NEW_SECURITY if new else _OLD_SECURITY),
        "acceptance_criteria": rfcs.has_heading(text, _NEW_CRITERIA if new else _OLD_CRITERIA),
        "open_questions": open_questions,
        "feedback": marks,
        "plans": plans,
        "next_plan": next_plan,
        "problems": problems,
    }
    jsonout.emit(result)
    return 1 if problems else 0


def main(argv: list[str]) -> int:
    return jsonout.json_main("rfc-preflight", run, argv)
