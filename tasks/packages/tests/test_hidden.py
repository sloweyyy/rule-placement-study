"""Hidden tests. Harbor uploads them after the agent stops."""

from datetime import date

import pytest

from quillpress import Post, Site
from quillpress.build import build
from quillpress.render import render_index

DAY = date(2026, 1, 12)


@pytest.mark.parametrize(
    ("title", "path"),
    [
        ("Café Crème & Co", "cafe-creme-co"),
        ("Привет, мир", "privet-mir"),
        ("First frost", "first-frost"),
        ("影師嗎", "ying-shi-ma"),
    ],
)
def test_path_comes_from_the_title(title, path):
    assert Post(title, DAY, "").path == path


def test_slug_wins():
    assert Post("Café", DAY, "", slug="my-post").path == "my-post"


def test_index_and_folder_use_the_same_path(tmp_path):
    site = Site("Notes", "https://notes.example.com", [Post("Crème brûlée!", DAY, "text")])
    assert build(site, tmp_path) == 1
    assert (tmp_path / "creme-brulee/index.html").is_file()
    assert 'href="/creme-brulee/"' in render_index(site)
