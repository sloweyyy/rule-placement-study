"""The Atom feed."""

from xml.etree import ElementTree

from quillpress.site import Site

ATOM = "http://www.w3.org/2005/Atom"


def render_feed(site: Site) -> str:
    """Return the feed as XML."""
    feed = ElementTree.Element("feed", xmlns=ATOM)
    ElementTree.SubElement(feed, "title").text = site.title
    ElementTree.SubElement(feed, "id").text = site.address
    for post in site.published():
        entry = ElementTree.SubElement(feed, "entry")
        ElementTree.SubElement(entry, "title").text = post.title
        ElementTree.SubElement(entry, "id").text = site.address_of(post)
        ElementTree.SubElement(entry, "updated").text = f"{post.day}T00:00:00Z"
    return ElementTree.tostring(feed, encoding="unicode")
