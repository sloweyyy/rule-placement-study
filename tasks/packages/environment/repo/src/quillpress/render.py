"""Turn posts into HTML pages."""

from html import escape

from markdown import markdown

from quillpress.post import Post
from quillpress.site import Site

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>{title}</title>
{body}
</html>
"""


def render_post(post: Post) -> str:
    """Return the page of one post."""
    body = f"<h1>{escape(post.title)}</h1>\n<time>{post.day}</time>\n{markdown(post.body)}"
    return PAGE.format(title=escape(post.title), body=body)


def render_index(site: Site) -> str:
    """Return the page that links to all posts."""
    items = [
        f'<li><time>{post.day}</time> <a href="/{post.path}/">{escape(post.title)}</a></li>'
        for post in site.published()
    ]
    body = f"<h1>{escape(site.title)}</h1>\n<ul>\n" + "\n".join(items) + "\n</ul>"
    return PAGE.format(title=escape(site.title), body=body)
