"""Render the study draft to a standalone, printable HTML file without remote assets."""

import re
from pathlib import Path

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
STYLE = """
html {background:#f3f5f4;color:#182c34}
body {max-width:52rem;margin:2rem auto;background:white;padding:4rem 5rem;
      font:1.13rem/1.62 Georgia,serif}
h1,h2,h3,h4,table,header {font-family:system-ui,sans-serif;line-height:1.25}
h1 {font-size:2.45rem;letter-spacing:-.035em}
h2 {margin:2.25rem 0 .6rem;padding-top:.7rem;border-top:1px solid #abc4bf}
h3,a,header {color:#006458}
a {text-underline-offset:3px;overflow-wrap:anywhere}
header {font-size:.79rem;letter-spacing:.12em;font-weight:650}
table {width:100%;border-collapse:collapse;margin:1.25rem 0;font-size:.87rem}
th,td {padding:.45rem;border-bottom:1px solid #d4e1e1;text-align:left}
th {background:#123d43;color:white} tr:nth-child(even) {background:#eff6f5}
svg {max-width:100%;height:auto}
code {font-size:.86em;overflow-wrap:anywhere} pre {white-space:pre-wrap}
@media(max-width:800px){body{padding:1rem;margin:0}table{display:block;overflow:auto}}
@media print {body{margin:0;padding:0;font-size:10pt} html{background:white}
h1,h2,h3,h4{break-after:avoid}tr{break-inside:avoid}table{font-size:8pt}
th{color:black;background:white;border-bottom:1.5px solid black}}
"""


def inline_figures(body):
    """Put each SVG of paper/figures into the page, so that the HTML stays one file."""
    return re.sub(
        r'<img src="(figures/[\w-]+\.svg)"[^>]*>', lambda found: (HERE / found[1]).read_text("utf-8"), body
    )


if __name__ == "__main__":
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    body = md.render((HERE / "manuscript.md").read_text())
    body = body.replace("&lt;small&gt;", "<small>").replace("&lt;/small&gt;", "</small>")
    body = body.replace('href="data/', 'href="../paper/data/')
    body = inline_figures(body)
    output = (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Rule placement study</title><style>{STYLE}</style>"
        "<body><header>RESEARCH DRAFT &nbsp; / &nbsp; 22 DECEMBER 2026</header>"
        f"<main>{body}</main></body></html>"
    )
    target = HERE.parent / "build" / "manuscript.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(output)
