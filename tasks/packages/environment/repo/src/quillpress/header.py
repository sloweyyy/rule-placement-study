"""The header of a post."""

from datetime import date

from quillpress.post import Post

FENCE = "---"


def split_header(text: str) -> tuple[dict[str, str], str]:
    """Return the header fields and the body."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != FENCE:
        raise ValueError("a post must start with ---")
    try:
        end = lines.index(FENCE, 1)
    except ValueError:
        raise ValueError("the header has no end") from None
    fields = dict(line.split(":", 1) for line in lines[1:end] if line.strip())
    return {key.strip(): value.strip() for key, value in fields.items()}, "\n".join(lines[end + 1 :]).strip()


def parse_post(text: str) -> Post:
    """Read one post."""
    fields, body = split_header(text)
    return Post(
        title=fields["title"],
        day=date.fromisoformat(fields["date"]),
        body=body,
        slug=fields.get("slug", ""),
        draft=fields.get("draft", "no") == "yes",
    )
