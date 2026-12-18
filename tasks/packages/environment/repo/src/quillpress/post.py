"""Posts."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Post:
    """One post. `body` is Markdown."""

    title: str
    day: date
    body: str
    slug: str = ""
    draft: bool = False

    @property
    def path(self) -> str:
        """Return the last part of the address."""
        return self.slug or self.title.lower().replace(" ", "-")
