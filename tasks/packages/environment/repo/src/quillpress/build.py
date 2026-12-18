"""Write a site to disk."""

from pathlib import Path

from quillpress.feed import render_feed
from quillpress.render import render_index, render_post
from quillpress.site import Site


def build(site: Site, target: Path) -> int:
    """Write all pages and return the number of posts."""
    posts = site.published()
    for post in posts:
        folder = target / post.path
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(render_post(post), encoding="utf-8")
    target.mkdir(parents=True, exist_ok=True)
    (target / "index.html").write_text(render_index(site), encoding="utf-8")
    (target / "feed.xml").write_text(render_feed(site), encoding="utf-8")
    return len(posts)
