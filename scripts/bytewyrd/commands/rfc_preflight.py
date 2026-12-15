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
from typing import Any, NamedTuple

from bytewyrd import cli, frontmatter, git, jsonout, rfcs
from bytewyrd.commands import rfc_feedback_list

USAGE: str = "usage: bw rfc-preflight <path-to-rfc.md> --ref <ref>"

_NEW_SECURITY: re.Pattern[str] = re.compile(r"### Security")
_OLD_SECURITY: re.Pattern[str] = re.compile(r"#{2,3} Security Considerations.*")
_NEW_CRITERIA: re.Pattern[str] = re.compile(r"## Acceptance criteria")
_OLD_CRITERIA: re.Pattern[str] = re.compile(r"#{2,4} .*acceptance criteria.*", re.IGNORECASE)
_COMMENT: re.Pattern[str] = re.compile(r"<!--.*?-->", re.DOTALL)


def _open_questions(text: str) -> str | None:
    """The body of TEXT's Open questions section without HTML comments or
    surrounding whitespace, so a section that holds only a template comment
    reads as empty; None when there is no such section."""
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


def _relative(top: str, file: str) -> str:
    """FILE's path from the top of the work tree TOP, with forward slashes."""
    # Both sides are resolved, so FILE may be absolute or relative, and a
    # symlinked directory on either path (macOS's /tmp is /private/tmp) can't
    # make the path wrong.
    return os.path.relpath(os.path.realpath(file), os.path.realpath(top)).replace(os.sep, "/")


class _RefStatus(NamedTuple):
    """An RFC's status on the ref: as stored, its drop_reason, and as read."""

    stored: str
    drop_reason: str
    effective: str


def _ref_status(relative: str, committed: bytes | None) -> _RefStatus:
    """The status of the RFC whose bytes on the ref are COMMITTED; all three
    fields "" when it isn't on the ref."""
    if committed is None:
        return _RefStatus("", "", "")
    fields = frontmatter.parse_rfc(relative, committed).fields
    return _RefStatus(fields["status"], fields["drop_reason"], rfcs.effective_status(fields["status"]))


def _ref_problems(
    label: str, stem: str, ref: str, status: _RefStatus, data: bytes, committed: bytes | None
) -> list[str]:
    """What stops the implementation in the RFC's state on REF: it isn't
    there, its STATUS isn't Accepted, or the working file DATA differs from
    COMMITTED. LABEL names the file and STEM the RFC in the messages."""
    if committed is None:
        return ["%s is not on %s: an RFC is accepted when its pull request is merged" % (label, ref)]

    problems: list[str] = []
    effective = status.effective
    if effective == "Draft":
        problems.append(
            "%s is marked Draft on %s, so nobody accepted it: decide whether to accept it or drop it" % (stem, ref)
        )
    elif effective == "Implemented":
        problems.append("%s is already implemented" % stem)
    elif effective == "Dropped":
        problems.append("%s was dropped: %s" % (stem, status.drop_reason))
    elif effective != "Accepted":
        problems.append("%s has an unrecognized status on %s: %s" % (stem, ref, status.stored))

    if committed != data:
        problems.append("%s differs from %s: change an accepted RFC in a pull request of its own" % (label, ref))
    return problems


def _open_question_problems(stem: str, open_questions: str | None) -> list[str]:
    """What stops the implementation of a new-format RFC in its Open
    questions section: there is none, or it holds anything but "None."."""
    if open_questions is None:
        return ["%s has no Open questions section" % stem]
    if open_questions != "None.":
        return ["%s has open questions; answer them in an amendment before implementing" % stem]
    return []


def run(argv: list[str]) -> int:
    # Bad input is reported here, each case with its own message and exit 2.
    # Anything that fails later, such as git or a read, raises, and json_main
    # reports it the same way.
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
        jsonout.emit_error("rfc-preflight: cannot read %s" % cli.quote(ref))
        return 2

    # Read: format, sections and markers come from the working file; status
    # comes from the ref, since an RFC is accepted when its pull request merges.
    with open(file, "rb") as f:
        data = f.read()
    text = data.decode("utf-8", "replace")
    relative = _relative(top, file)
    committed = git.ref_blob(top, ref, relative)

    # Derive.
    stem = name[: -len(".md")] if name.endswith(".md") else name
    new = rfcs.is_new_format(text)
    status = _ref_status(relative, committed)
    open_questions = _open_questions(text) if new else None
    marks = rfc_feedback_list.markers(data)
    plans, next_plan = _plans(top, stem)

    # Judge, in the order the contract lists the problems.
    problems = _ref_problems(relative, stem, ref, status, data, committed)
    if new:
        problems += _open_question_problems(stem, open_questions)
    problems += ["unanswered FEEDBACK: comment at line %s" % mark["line"] for mark in marks]

    result: dict[str, Any] = {
        "rfc": stem,
        "format": "new" if new else "old",
        "status": status.stored,
        "effective_status": status.effective,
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
