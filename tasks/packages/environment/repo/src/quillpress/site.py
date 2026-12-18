"""A site and its posts."""

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from quillpress.header import parse_post
from quillpress.post import Post


@dataclass
class Site:
    """What a content folder holds."""

    title: str
    address: str
    posts: list[Post] = field(default_factory=list)

    def published(self) -> list[Post]:
        """Return the posts without drafts, the newest first."""
        return sorted((p for p in self.posts if not p.draft), key=lambda p: p.day, reverse=True)

    def address_of(self, post: Post) -> str:
        """Return the full address of a post."""
        return f"{self.address.rstrip('/')}/{post.path}/"


def load_site(content: Path) -> Site:
    """Read a content folder."""
    settings = tomllib.loads((content / "site.toml").read_text(encoding="utf-8"))
    files = sorted((content / "posts").glob("*.md"))
    posts = [parse_post(path.read_text(encoding="utf-8")) for path in files]
    return Site(settings["title"], settings["address"], posts)
