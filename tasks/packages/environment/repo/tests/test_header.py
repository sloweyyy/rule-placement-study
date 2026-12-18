from datetime import date

import pytest

from quillpress.header import parse_post

POST = "---\ntitle: First frost\ndate: 2026-01-12\n---\n\nText: with a colon.\n"


def test_parse_post():
    post = parse_post(POST)
    assert (post.title, post.day, post.body) == ("First frost", date(2026, 1, 12), "Text: with a colon.")
    assert not post.draft


@pytest.mark.parametrize("text", ["no header", "---\ntitle: x\n"])
def test_bad_header(text):
    with pytest.raises(ValueError, match="---|no end"):
        parse_post(text)
