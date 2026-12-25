"""Build the paper as an Elsevier (elsarticle) PDF from paper/manuscript.md. Needs pandoc and tectonic.

Usage: uv run python paper/build_pdf.py

Writes build/latex/manuscript.tex, figure-1.tex and manuscript.pdf, build/highlights.txt and
build/arxiv-source.tar.gz. The figure also gets a file of its own, build/figures/Figure_1.pdf.
paper/supplement.md becomes build/latex/supplement.tex and supplement.pdf in the same style.
Prints the page counts. The first run downloads LaTeX packages.

If the SVG of the figure ever gets a shape that tikz() does not know, headless Chrome can print it to a PDF
for \\includegraphics instead.
"""

import gzip
import io
import os
import re
import subprocess
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build"
LIMIT = 36
SVG = "{http://www.w3.org/2000/svg}"
SPECIAL = {
    "\\": r"\textbackslash{}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    **{sign: "\\" + sign for sign in "{}$&#%_"},
}


def escape(text):
    return "".join(SPECIAL.get(sign, sign) for sign in text)


def split(text):
    """Return the front matter as a dict of plain text, and the Markdown from the first section on."""
    head, body = text.split("\n## ", 1)
    head, abstract = head.split("### Abstract")
    field = dict(re.findall(r"^\*\*([\w ]+):\*\* (.+)$", head, re.M))
    author, orcid = re.fullmatch(r"(.+) \(ORCID: (\S+)\)", field["Author"]).groups()
    name, email = field["Corresponding author"].rsplit(", ", 1)
    if name != author:
        raise ValueError("The corresponding author is not the author")
    organization, city, country = field["Affiliation"].split(", ")
    front = {
        "title": head.splitlines()[0].removeprefix("# "),
        "author": author,
        "orcid": orcid,
        "email": email,
        "organization": organization,
        "city": city,
        "country": country,
        "highlights": re.findall(r"^- (.+)$", head, re.M),
        "keywords": field["Keywords"].split("; "),
        "abstract": re.split(r"\n\s*\n", abstract.strip()),
    }
    return front, "## " + body


def split_supplement(text, front):
    """Return the front matter of the supplement and its Markdown from the introduction on.

    The author comes from the paper. The supplement has no abstract, no keywords and no highlights.
    """
    head, title, body = text.split("\n\n", 2)
    if head != "# Supplement" or title != f"**{front['title']}**":
        raise ValueError("The supplement does not start with the title of the paper")
    kept = ("author", "orcid", "email", "organization", "city", "country")
    return {"title": f"Supplementary material for “{front['title']}”"} | {
        key: front[key] for key in kept
    }, body


def variables(front):
    """Return the front matter as LaTeX for the template. The highlights are a file of their own."""
    out = {key: escape(value) for key, value in front.items() if isinstance(value, str)}
    if "abstract" in front:
        out["keywords"] = " \\sep ".join(map(escape, front["keywords"]))
        out["abstract"] = "\n\n".join(map(escape, front["abstract"]))
    return out


def to_latex(front, body):
    """Return the .tex text of a front matter and a Markdown body. Needs pandoc."""
    command = [
        "pandoc",
        "--from=gfm-tex_math_dollars",
        "--to=latex",
        "--shift-heading-level-by=-1",
        "--wrap=none",
    ]
    command += [f"--template={HERE / 'latex/template.tex'}", f"--lua-filter={HERE / 'latex/filter.lua'}"]
    command += [f"--variable={key}={value}" for key, value in variables(front).items()]
    tex = subprocess.run(command, input=body, capture_output=True, check=False, encoding="utf-8")
    if tex.returncode or tex.stderr:
        raise RuntimeError(f"pandoc: {tex.stderr}")
    return tex.stdout


def tikz(svg, width=310):
    """Return the SVG of analysis/figure.py as TikZ, `width` points wide."""
    root = ET.fromstring(svg)
    unit = width / float(root.get("viewBox").split()[2])
    colors, lines = {}, []

    def color(value):
        value = {"white": "#ffffff"}.get(value, value)
        return colors.setdefault(value, f"figure{value[1:]}")

    for shape in root:
        kind, get = shape.tag.removeprefix(SVG), shape.get
        if kind == "circle":
            style = f"draw={color(get('stroke'))},fill={color(get('fill'))}"
            style += f",line width={float(get('stroke-width')) * unit:.2f}pt"
            radius = float(get("r")) * unit
            lines.append(rf"\path[{style}] ({get('cx')},{get('cy')}) circle[radius={radius:.2f}pt];")
        elif kind == "path":
            x, y, way, end = re.fullmatch(r"M([\d.]+) ([\d.]+)([HV])([\d.]+)", get("d")).groups()
            target = f"({end},{y})" if way == "H" else f"({x},{end})"
            style = f"{color(get('stroke'))},line width={float(get('stroke-width')) * unit:.2f}pt"
            lines.append(rf"\draw[{style}] ({x},{y}) -- {target};")
        elif kind == "text":
            anchor = {"start": "base west", "middle": "base", "end": "base east"}[get("text-anchor")]
            size = float(get("font-size")) * unit
            font = rf"\fontsize{{{size:.1f}}}{{{size * 1.2:.1f}}}\selectfont"
            font += r"\bfseries" if get("font-weight") == "600" else ""
            style = f"anchor={anchor},inner sep=0pt,text={color(get('fill'))},font={{{font}}}"
            lines.append(rf"\node[{style}] at ({get('x')},{get('y')}) {{{escape(shape.text)}}};")
        elif kind not in ("title", "rect"):
            raise ValueError(f"The figure has an unknown shape: {kind}")
    return "\n".join(
        [
            "% Made from paper/figures/figure-1.svg by paper/build_pdf.py.",
            *(rf"\definecolor{{{name}}}{{HTML}}{{{value[1:].upper()}}}%" for value, name in colors.items()),
            rf"\begin{{tikzpicture}}[x={unit:.4f}pt,y=-{unit:.4f}pt]",
            *lines,
            r"\end{tikzpicture}",
            "",
        ]
    )


def write_sources(build=BUILD):
    """Write the highlights, the figure, the .tex file and the archive for arXiv. Needs pandoc."""
    folder = build / "latex"
    folder.mkdir(parents=True, exist_ok=True)
    front, body = split((HERE / "manuscript.md").read_text(encoding="utf-8"))
    (build / "highlights.txt").write_text("\n".join(front["highlights"]) + "\n", encoding="utf-8")
    svg = (HERE / "figures/figure-1.svg").read_text(encoding="utf-8")
    (folder / "figure-1.tex").write_text(tikz(svg), encoding="utf-8")
    (folder / "manuscript.tex").write_text(to_latex(front, body), encoding="utf-8")
    pack([folder / "manuscript.tex", folder / "figure-1.tex"], build / "arxiv-source.tar.gz")
    return folder / "manuscript.tex"


def write_supplement(build=BUILD):
    """Write the .tex file of the supplement. Needs pandoc."""
    folder = build / "latex"
    folder.mkdir(parents=True, exist_ok=True)
    front, _ = split((HERE / "manuscript.md").read_text(encoding="utf-8"))
    text = (HERE / "supplement.md").read_text(encoding="utf-8")
    target = folder / "supplement.tex"
    target.write_text(to_latex(*split_supplement(text, front)), encoding="utf-8")
    return target


def pack(files, target):
    """Write the files to a .tar.gz without the user, the paths or the time of this machine."""
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w") as archive:
        for path in files:
            entry = tarfile.TarInfo(path.name)
            entry.size = path.stat().st_size
            with path.open("rb") as stream:
                archive.addfile(entry, stream)
    target.write_bytes(gzip.compress(raw.getvalue(), mtime=0))


# The parts of the paper and the LaTeX labels of their headings.
PARTS = {
    "Declarations": "declarations",
    "References": "references",
    "Appendix A": r"appendix-a-[\w-]+",
    "Appendix B": r"appendix-b-[\w-]+",
    "Appendix C": r"appendix-c-[\w-]+",
}


def compile_pdf(source, parts=PARTS):
    """Run tectonic. Return the page count, the first pages of the parts, and the lines that are too wide."""
    for ending in (".aux", ".log", ".out", ".pdf"):
        source.with_suffix(ending).unlink(missing_ok=True)
    command = ["tectonic", "--keep-logs", "--keep-intermediates", source.name]
    done = subprocess.run(command, cwd=source.parent, capture_output=True, check=False, encoding="utf-8")
    if done.returncode:
        raise RuntimeError(f"tectonic: {done.stderr}")
    log = source.with_suffix(".log").read_text(encoding="utf-8", errors="replace")
    if "Missing character" in log:
        raise RuntimeError("The font lacks a character: " + re.search("Missing character.*", log)[0])
    aux = source.with_suffix(".aux").read_text(encoding="utf-8")
    starts = {}
    for name, label in parts.items():
        starts[name] = int(re.search(rf"\\newlabel{{{label}}}{{{{.*?}}{{(\d+)}}", aux)[1])
    pages = int(re.search(r"Output written on .*?\((\d+) pages?", log, re.S)[1])
    return pages, starts, re.findall(r"^Overfull \\hbox.*", log, re.M)


# One page of the size of the drawing, with the font of the paper.
FIGURE = r"""\documentclass{article}
\usepackage{fontspec}
\usepackage{tikz}
\begin{document}
\setbox0=\hbox{\input{%s}}
\pdfpagewidth=\dimexpr\wd0+4pt\relax
\pdfpageheight=\dimexpr\ht0+\dp0+4pt\relax
\hoffset=\dimexpr2pt-1in\relax
\voffset=\dimexpr2pt-1in\relax
\shipout\box0
\end{document}
"""


def compile_figure(build=BUILD, number=1):
    """Write the figure as a vector PDF for the journal, without the time of this machine."""
    folder = build / "figures"
    folder.mkdir(parents=True, exist_ok=True)
    drawing = f"figure-{number}.tex"
    (folder / drawing).write_bytes((build / "latex" / drawing).read_bytes())
    source = folder / f"Figure_{number}.tex"
    source.write_text(FIGURE % drawing, encoding="utf-8")
    command = ["tectonic", "-Z", "deterministic-mode", source.name]
    done = subprocess.run(
        command,
        cwd=folder,
        capture_output=True,
        check=False,
        encoding="utf-8",
        env=os.environ | {"SOURCE_DATE_EPOCH": "0"},
    )
    if done.returncode:
        raise RuntimeError(f"tectonic: {done.stderr}")
    return source.with_suffix(".pdf")


if __name__ == "__main__":
    pages, starts, wide = compile_pdf(write_sources())
    compile_figure()
    print(f"{pages} pages. The special issue wants fewer than {LIMIT}.")
    for name, page in starts.items():
        print(f"{name} starts on page {page}.")
    pages, _, more = compile_pdf(write_supplement(), parts={})
    print(f"The supplement has {pages} pages.")
    for line in wide + more:
        print(line)
