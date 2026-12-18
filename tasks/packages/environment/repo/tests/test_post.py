from datetime import date

from quillpress import Post

DAY = date(2026, 1, 12)


def test_path_comes_from_the_title():
    assert Post("First frost", DAY, "").path == "first-frost"


def test_slug_wins():
    assert Post("First frost", DAY, "", slug="frost").path == "frost"
