"""The LaTeX build of the paper. Only the test with the marker `latex` runs tectonic."""

import re
import shutil
import sys
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper"))
import build_pdf  # noqa: E402

sys.path.pop(0)

TEXT = (ROOT / "paper/manuscript.md").read_text(encoding="utf-8")
SVG = (ROOT / "paper/figures/figure-1.svg").read_text(encoding="utf-8")
HIGHLIGHTS = [line[2:] for line in TEXT.split("**Keywords")[0].splitlines() if line.startswith("- ")]

needs_pandoc = pytest.mark.skipif(not shutil.which("pandoc"), reason="pandoc is not installed")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    folder = tmp_path_factory.mktemp("build")
    build_pdf.write_sources(folder)
    return folder


def test_front_matter():
    front, body = build_pdf.split(TEXT)
    assert "# " + front["title"] == TEXT.splitlines()[0]
    assert front["orcid"].startswith("https://orcid.org/") and "@" in front["email"]
    for key in ("author", "orcid", "email", "organization", "city", "country"):
        assert front[key] and front[key] in TEXT.split("**Highlights**")[0]
    assert front["highlights"] == HIGHLIGHTS and len(HIGHLIGHTS) >= 3
    assert "**Keywords:** " + "; ".join(front["keywords"]) in TEXT
    assert "\n\n".join(front["abstract"]) in TEXT
    assert body.startswith("## 1. Introduction") and TEXT.endswith(body)


def test_abstract_fits_arxiv():
    front, _ = build_pdf.split(TEXT)
    assert 0 < len("\n".join(front["abstract"])) <= 1920


def test_signs_are_escaped():
    assert build_pdf.escape("50% of a_b & {c} \\ #1") == r"50\% of a\_b \& \{c\} \textbackslash{} \#1"


def test_figure_keeps_every_mark_and_word():
    shapes = list(ET.fromstring(SVG))
    count = {
        kind: sum(shape.tag.endswith("}" + kind) for shape in shapes) for kind in ("circle", "path", "text")
    }
    out = build_pdf.tikz(SVG)
    assert (out.count("circle["), out.count(r"\draw["), out.count(r"\node[")) == tuple(count.values())
    for shape in shapes:
        if shape.tag.endswith("}text"):
            words = build_pdf.escape(shape.text)
            assert f"at ({shape.get('x')},{shape.get('y')}) {{{words}}};" in out
    with pytest.raises(ValueError):
        build_pdf.tikz('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><ellipse/></svg>')


@needs_pandoc
def test_tex_holds_the_whole_paper(built):
    tex = (built / "latex/manuscript.tex").read_text(encoding="utf-8")
    values = build_pdf.variables(build_pdf.split(TEXT)[0])
    for start, key in [
        (r"\title{", "title"),
        (r"\author[inst]{", "author"),
        (r"\ead{", "email"),
        (r"\url{", "orcid"),
        ("organization={", "organization"),
        ("\\begin{abstract}\n", "abstract"),
        ("\\begin{keyword}\n", "keywords"),
    ]:
        assert start + values[key] in tex
    levels = {"##": "section", "###": "subsection"}
    wanted = [(levels[m[1]], m[2]) for m in re.finditer(r"^(###?) (.+)$", TEXT, re.M) if m[2] != "Abstract"]
    assert re.findall(r"^\\(section|subsection)\{(.+?)\}\\label", tex, re.M) == wanted
    captions = re.findall(r"^\*\*(Table [\w.]+?)\. ", TEXT, re.M)
    assert re.findall(r"\\caption\*\{\\textbf\{(Table [\w.]+?)\. ", tex) == captions
    assert tex.count(r"\begin{tabular}") + tex.count(r"\begin{longtable}") == len(captions)
    assert r"\input{figure-1.tex}" in tex and r"\caption*{\textbf{Figure 1. " in tex
    assert re.search(r"\\textbf\{[^\n]*PLACEHOLDER: agreement", tex)
    doi = "https://doi.org/10.5281/zenodo.25614859"
    assert rf"\url{{{doi}}}" in tex or rf"\href{{{doi}}}" in tex


@needs_pandoc
def test_files_for_the_journal_and_arxiv(built):
    assert (built / "highlights.txt").read_text(encoding="utf-8").splitlines() == HIGHLIGHTS
    with tarfile.open(built / "arxiv-source.tar.gz") as archive:
        assert archive.getnames() == ["manuscript.tex", "figure-1.tex"]
        for entry in archive:
            content = archive.extractfile(entry).read().decode("utf-8")
            assert content == (built / "latex" / entry.name).read_text(encoding="utf-8")
            assert not re.search(r"/Users/|/home/|jobs/", content) and str(ROOT) not in content
            assert not entry.uname and not entry.uid


@pytest.mark.latex
@pytest.mark.skipif(
    not (shutil.which("pandoc") and shutil.which("tectonic")), reason="pandoc or tectonic is not installed"
)
def test_pdf_fits_the_special_issue(built):
    source = built / "latex/manuscript.tex"
    pages, starts, _ = build_pdf.compile_pdf(source)
    assert source.with_suffix(".pdf").read_bytes().startswith(b"%PDF")
    assert 1 < starts["References"] <= starts["Appendix A"] <= pages
    assert pages < build_pdf.LIMIT, f"{pages} pages"
