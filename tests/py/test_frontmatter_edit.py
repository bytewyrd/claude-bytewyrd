"""Tests for bytewyrd.frontmatter_edit, the line edits that rfc-set-status
and rfc-add-implemented-by make to an RFC's frontmatter."""

import pytest

from bytewyrd import frontmatter_edit


@pytest.mark.parametrize(
    ("line", "field"),
    [
        (b"status: x", b"status:"),
        (b"  \tstatus: x", b"status:"),
        (b"status : x", b"status"),
        (b"", b""),
        (b"   ", b""),
    ],
)
def test_first_field_is_awk_s_first_field(line, field):
    assert frontmatter_edit.first_field(line) == field


def test_rewrite_replaces_every_line_of_a_key_inside_the_block_only():
    data = b"---\nstatus: a\nstatus: b\nother: c\n---\nstatus: body\n"
    text, replaced = frontmatter_edit.rewrite(data, {b"status:": b"status: z"})
    assert text == b"---\nstatus: z\nstatus: z\nother: c\n---\nstatus: body\n"
    assert replaced[b"status:"] == 2


def test_rewrite_only_first_leaves_later_lines():
    data = b"---\nk: a\nk: b\n---\n"
    text, replaced = frontmatter_edit.rewrite(data, {b"k:": b"k: z"}, only_first=True)
    assert text == b"---\nk: z\nk: b\n---\n"
    assert replaced[b"k:"] == 1


def test_rewrite_adds_a_missing_line_before_the_closing_delimiter():
    data = b"---\nstatus: a\n---\nbody"
    lines = {b"status:": b"status: z", b"k:": b"k: v"}
    text, replaced = frontmatter_edit.rewrite(data, lines, add_missing=b"k:")
    assert text == b"---\nstatus: z\nk: v\n---\nbody\n"
    assert replaced[b"k:"] == 0


def test_rewrite_adds_nothing_when_the_line_was_replaced_or_the_block_is_open():
    lines = {b"k:": b"k: z"}
    assert frontmatter_edit.rewrite(b"---\nk: a\n---\n", lines, add_missing=b"k:")[0] == b"---\nk: z\n---\n"
    assert frontmatter_edit.rewrite(b"---\nx: a\n", lines, add_missing=b"k:")[0] == b"---\nx: a\n"
