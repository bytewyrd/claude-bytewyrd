"""Tests for bw rfc-preflight (RFC 2026-11-18-design-only-rfcs): the checks
before an RFC is implemented, run against a hermetic git repository."""

import json
import os
import subprocess
from pathlib import Path

import pytest

from bytewyrd.commands import rfc_preflight

STEM = "2026-01-01-a"
NAME = STEM + ".md"
PATH = "docs/rfcs/" + NAME
USAGE = "usage: bw rfc-preflight <path-to-rfc.md> --ref <ref>"

NEW_BODY = """\
# A

## Summary

Text.

## Why

Because.

## Proposed solution

Do it.

### Security

None.

## Open questions

None.

## Acceptance criteria

- It works.

## Decision log

- D1: yes.
"""

OLD_BODY = """\
# A

## Summary

Text.

## Security Considerations

None.

## Acceptance Criteria

- It works.
"""


def rfc(status="Accepted", body=NEW_BODY, extra=""):
    return "---\nrfc: %s\ntitle: A\nauthor: t\nstatus: %s\ncreated: 2026-01-01\n%s---\n\n%s" % (
        STEM,
        status,
        extra,
        body,
    )


def git(*args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        check=True,
        capture_output=True,
    )


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.chdir(tmp_path)
    git("init", "-q")
    Path("docs/rfcs").mkdir(parents=True)
    Path("README").write_text("x\n")
    git("add", "README")
    git("commit", "-q", "-m", "init")
    return tmp_path


def commit(text, name=NAME):
    Path("docs/rfcs", name).write_text(text)
    git("add", "docs/rfcs/" + name)
    git("commit", "-q", "-m", "add " + name)


@pytest.fixture
def run(repo, capsysbinary):
    def run(*argv):
        code = rfc_preflight.main(list(argv))
        out, err = capsysbinary.readouterr()
        assert err == b""
        return code, json.loads(out)

    return run


def test_preflight_passes_an_accepted_rfc_that_matches_the_ref(run):
    commit(rfc())
    code, data = run(PATH, "--ref", "HEAD")
    assert code == 0
    assert list(data) == [
        "rfc",
        "format",
        "status",
        "effective_status",
        "security_section",
        "acceptance_criteria",
        "open_questions",
        "feedback",
        "plans",
        "next_plan",
        "problems",
    ]
    assert data["rfc"] == STEM
    assert data["format"] == "new"
    assert data["status"] == "Accepted"
    assert data["effective_status"] == "Accepted"
    assert data["security_section"] is True
    assert data["acceptance_criteria"] is True
    assert data["open_questions"] == "None."
    assert data["feedback"] == []
    assert data["plans"] == []
    assert data["next_plan"] == "docs/rfcs/2026-01-01-a.plan.md"
    assert data["problems"] == []


def test_preflight_accepts_an_absolute_path(run, repo):
    commit(rfc())
    code, data = run(str(repo / PATH), "--ref", "HEAD")
    assert (code, data["problems"]) == (0, [])


def test_preflight_reads_approved_as_accepted(run):
    commit(rfc("Approved", OLD_BODY))
    code, data = run(PATH, "--ref", "HEAD")
    assert code == 0
    assert data["format"] == "old"
    assert data["status"] == "Approved"
    assert data["effective_status"] == "Accepted"
    assert data["security_section"] is True
    assert data["acceptance_criteria"] is True
    assert data["open_questions"] is None
    assert data["problems"] == []


def with_open_questions(text):
    return NEW_BODY.replace("## Open questions\n\nNone.\n", text)


def uncommitted():
    Path("docs/rfcs", NAME).write_text(rfc())


def draft():
    commit(rfc("Draft"))


def done():
    commit(rfc("Done"))


def dropped():
    commit(rfc("Dropped", extra="drop_reason: Superseded by b.\n"))


def unrecognized():
    commit(rfc("Pending"))


def differs():
    commit(rfc())
    Path("docs/rfcs", NAME).write_text(rfc() + "\n")


def only_comment():
    commit(rfc(body=with_open_questions("## Open questions\n\n<!-- todo -->\n")))


def open_question():
    commit(rfc(body=with_open_questions("## Open questions\n\nWhich one?\n")))


def no_open_questions():
    commit(rfc(body=with_open_questions("")))


def feedback():
    commit(rfc().replace("Text.\n", "Text.\n\nFEEDBACK: why?\n"))


NOT_ON = "docs/rfcs/%s is not on HEAD: an RFC is accepted when its pull request is merged" % NAME


@pytest.mark.parametrize(
    ("setup", "problems"),
    [
        (uncommitted, [NOT_ON]),
        (draft, ["%s is marked Draft on HEAD, so nobody accepted it: decide whether to accept it or drop it" % STEM]),
        (done, ["%s is already implemented" % STEM]),
        (dropped, ["%s was dropped: Superseded by b." % STEM]),
        (unrecognized, ["%s has an unrecognized status on HEAD: Pending" % STEM]),
        (
            differs,
            ["docs/rfcs/%s differs from HEAD: change an accepted RFC in a pull request of its own" % NAME],
        ),
        (only_comment, ["%s has open questions; answer them in an amendment before implementing" % STEM]),
        (open_question, ["%s has open questions; answer them in an amendment before implementing" % STEM]),
        (no_open_questions, ["%s has no Open questions section" % STEM]),
        (feedback, ["unanswered FEEDBACK: comment at line 15"]),
    ],
    ids=[
        "uncommitted",
        "draft",
        "done",
        "dropped",
        "unrecognized",
        "differs",
        "only-comment",
        "open-question",
        "no-open-questions",
        "feedback",
    ],
)
def test_preflight_problems(run, setup, problems):
    setup()
    code, data = run(PATH, "--ref", "HEAD")
    assert (code, data["problems"]) == (1, problems)


def test_preflight_reports_status_empty_when_not_on_the_ref(run):
    uncommitted()
    data = run(PATH, "--ref", "HEAD")[1]
    assert (data["status"], data["effective_status"]) == ("", "")


def test_preflight_reports_feedback_markers(run):
    feedback()
    data = run(PATH, "--ref", "HEAD")[1]
    assert data["feedback"] == [{"line": 15, "text": "FEEDBACK: why?"}]


def test_preflight_accepts_none_with_trailing_spaces(run):
    commit(rfc(body=with_open_questions("## Open questions\n\nNone.   \n")))
    code, data = run(PATH, "--ref", "HEAD")
    assert (code, data["open_questions"], data["problems"]) == (0, "None.", [])


def test_preflight_numbers_plans(run):
    commit(rfc())
    Path("docs/rfcs", STEM + ".plan.md").write_text("p\n")
    code, data = run(PATH, "--ref", "HEAD")
    assert (code, data["plans"], data["next_plan"]) == (
        0,
        ["docs/rfcs/2026-01-01-a.plan.md"],
        "docs/rfcs/2026-01-01-a.2.plan.md",
    )
    Path("docs/rfcs", STEM + ".3.plan.md").write_text("p\n")
    Path("docs/rfcs", STEM + ".10.plan.md").write_text("p\n")
    Path("docs/rfcs", STEM + ".x.plan.md").write_text("p\n")
    data = run(PATH, "--ref", "HEAD")[1]
    assert data["plans"] == [
        "docs/rfcs/2026-01-01-a.plan.md",
        "docs/rfcs/2026-01-01-a.3.plan.md",
        "docs/rfcs/2026-01-01-a.10.plan.md",
    ]
    assert data["next_plan"] == "docs/rfcs/2026-01-01-a.11.plan.md"


def test_preflight_numbers_plans_without_the_base_plan(run):
    commit(rfc())
    Path("docs/rfcs", STEM + ".3.plan.md").write_text("p\n")
    data = run(PATH, "--ref", "HEAD")[1]
    assert (data["plans"], data["next_plan"]) == (
        ["docs/rfcs/2026-01-01-a.3.plan.md"],
        "docs/rfcs/2026-01-01-a.4.plan.md",
    )


def test_preflight_errors(run):
    commit(rfc())
    Path("docs/rfcs", STEM + ".plan.md").write_text("p\n")
    assert run() == (2, {"error": USAGE})
    assert run(PATH) == (2, {"error": USAGE})
    assert run(PATH, "--ref") == (2, {"error": USAGE})
    assert run("--ref", "HEAD", PATH) == (2, {"error": USAGE})
    assert run("docs/rfcs/%s.plan.md" % STEM, "--ref", "HEAD") == (
        2,
        {"error": "rfc-preflight: %s.plan.md is a plan, not an RFC" % STEM},
    )
    assert run("docs/rfcs/missing.md", "--ref", "HEAD")[0] == 2
    assert run(PATH, "--ref", "nope") == (2, {"error": "rfc-preflight: cannot read nope"})


def test_preflight_lists_several_problems_in_the_contract_s_order(run):
    commit(rfc("Draft", body=with_open_questions("## Open questions\n\nWhich one?\n")))
    Path("docs/rfcs", NAME).write_text(
        rfc("Draft", body=with_open_questions("## Open questions\n\nWhich one?\n")).replace(
            "Text.\n", "Text.\n\nFEEDBACK: why?\n"
        )
    )
    code, data = run(PATH, "--ref", "HEAD")
    assert (code, data["problems"]) == (
        1,
        [
            "%s is marked Draft on HEAD, so nobody accepted it: decide whether to accept it or drop it" % STEM,
            "docs/rfcs/%s differs from HEAD: change an accepted RFC in a pull request of its own" % NAME,
            "%s has open questions; answer them in an amendment before implementing" % STEM,
            "unanswered FEEDBACK: comment at line 15",
        ],
    )


def test_preflight_names_a_file_outside_docs_rfcs_by_its_own_path(run):
    Path("notes").mkdir()
    Path("notes", NAME).write_text(rfc())
    code, data = run("notes/" + NAME, "--ref", "HEAD")
    assert (code, data["problems"]) == (
        1,
        ["notes/%s is not on HEAD: an RFC is accepted when its pull request is merged" % NAME],
    )
