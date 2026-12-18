from datetime import date

from quillpress import Post, Site
from quillpress.feed import render_feed
from quillpress.render import render_index, render_post

OLD = Post("Old & new", date(2026, 1, 1), "*text*")
NEW = Post("Newer", date(2026, 2, 1), "text")
DRAFT = Post("Draft", date(2026, 3, 1), "text", draft=True)
SITE = Site("Notes", "https://notes.example.com/", [OLD, DRAFT, NEW])


def test_published_is_sorted_and_has_no_drafts():
    assert SITE.published() == [NEW, OLD]


def test_index_links_to_posts():
    page = render_index(SITE)
    assert '<a href="/newer/">Newer</a>' in page
    assert "Draft" not in page


def test_post_page():
    page = render_post(OLD)
    assert "<h1>Old &amp; new</h1>" in page
    assert "<em>text</em>" in page


def test_feed():
    assert "https://notes.example.com/newer/" in render_feed(SITE)
