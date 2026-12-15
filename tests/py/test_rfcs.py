"""Tests for bytewyrd.rfcs (the RFC rules) and the git helpers it reads
branches through, ref_blob() and ref_names()."""

import re
import subprocess

import pytest

from bytewyrd import cli, git, rfcs


def run_git(*args):
    subprocess.run(["git", *args], check=True, capture_output=True)


def test_is_plan_and_is_rfc_name():
    assert rfcs.is_plan("x.plan.md")
    assert rfcs.is_plan("docs/rfcs/x.2.plan.md")
    assert not rfcs.is_plan("x.md")
    assert rfcs.is_rfc_name("2026-01-01-a.md")
    assert not rfcs.is_rfc_name("2026-01-01-a.plan.md")
    assert not rfcs.is_rfc_name(".x.md")
    assert not rfcs.is_rfc_name("x.MD")


@pytest.mark.parametrize(
    ("stored", "want"),
    [
        ("Approved", "Accepted"),
        ("Done", "Implemented"),
        ("Draft", "Draft"),
        ("Accepted", "Accepted"),
        ("Implemented", "Implemented"),
        ("Dropped", "Dropped"),
        ("Pending", "Pending"),
    ],
)
def test_effective_status(stored, want):
    assert rfcs.effective_status(stored) == want


def test_recognized_is_the_written_and_the_legacy_statuses():
    assert rfcs.RECOGNIZED == ("Accepted", "Implemented", "Dropped", "Approved", "Done", "Draft")


def test_is_new_format_ignores_a_heading_in_a_fence():
    assert not rfcs.is_new_format("## Summary\n```\n## Decision log\n```\n")
    assert not rfcs.is_new_format("~~~\n## Decision log\n~~~\n")
    assert rfcs.is_new_format("## Decision log\n")
    assert rfcs.is_new_format("## Decision log  \nx\n")


def test_section_stops_at_the_next_h2_outside_fences():
    t = "## Open questions\n\nNone.\n```\n## x\n```\n## Acceptance criteria\n1."
    assert rfcs.section(t, "## Open questions") == "\nNone.\n```\n## x\n```"
    assert rfcs.section(t, "## Missing") is None


def test_has_heading_skips_fences():
    pattern = re.compile(r"## Foo")
    assert rfcs.has_heading("x\n## Foo\n", pattern)
    assert not rfcs.has_heading("```\n## Foo\n```\n", pattern)


def test_rfc_names_skips_plans(tmp_path):
    for name in ("a.md", "a.plan.md", "a.2.plan.md", ".b.md", "c.txt"):
        (tmp_path / name).write_text("x")
    assert rfcs.rfc_names(str(tmp_path)) == ["a.md"]
    assert rfcs.rfc_names(str(tmp_path / "missing")) == []


def test_ref_blob_and_ref_names(tmp_path, hermetic_git):
    run_git("init", "-q")
    (tmp_path / "docs" / "rfcs").mkdir(parents=True)
    (tmp_path / "docs" / "rfcs" / "a.md").write_bytes(b"alpha\n")
    (tmp_path / "docs" / "rfcs" / "a.plan.md").write_bytes(b"plan\n")
    run_git("add", "-A")
    run_git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "x")
    root = str(tmp_path)
    assert git.ref_names(root, "HEAD", "docs/rfcs") == ["a.md", "a.plan.md"]
    assert git.ref_blob(root, "HEAD", "docs/rfcs/a.md") == b"alpha\n"
    assert git.ref_blob(root, "HEAD", "docs/rfcs/none.md") is None
    assert git.ref_blob(root, "HEAD", "docs/rfcs") is None
    assert git.ref_names(root, "nope", "docs/rfcs") is None
    assert git.ref_names(root, "HEAD", "docs/none") == []


def test_ref_names_raises_when_ls_tree_fails(tmp_path, hermetic_git, monkeypatch):
    run_git("init", "-q")
    (tmp_path / "a").write_text("a")
    run_git("add", "-A")
    run_git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "x")
    real = git._git

    def failing_ls_tree(cwd, *args, **kwargs):
        if args[0] == "ls-tree":
            return subprocess.CompletedProcess(args, 128, b"", b"fatal")
        return real(cwd, *args, **kwargs)

    monkeypatch.setattr(git, "_git", failing_ls_tree)
    with pytest.raises(cli.BwError, match="git ls-tree failed"):
        git.ref_names(str(tmp_path), "HEAD", "docs/rfcs")
