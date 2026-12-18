from pathlib import Path

from quillpress.build import build
from quillpress.site import load_site

CONTENT = Path(__file__).parent.parent / "content"


def test_build_sample_site(tmp_path):
    assert build(load_site(CONTENT), tmp_path) == 2
    assert (tmp_path / "first-frost/index.html").is_file()
    assert (tmp_path / "seeds/index.html").is_file()
    assert (tmp_path / "feed.xml").is_file()
