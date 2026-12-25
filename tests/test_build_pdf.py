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
SUPPLEMENT = (ROOT / "paper/supplement.md").read_text(encoding="utf-8")
SVG = (ROOT / "paper/figures/figure-1.svg").read_text(encoding="utf-8")
HIGHLIGHTS = [line[2:] for line in TEXT.split("**Keywords")[0].splitlines() if line.startswith("- ")]

needs_pandoc = pytest.mark.skipif(not shutil.which("pandoc"), reason="pandoc is not installed")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    folder = tmp_path_factory.mktemp("build")
    build_pdf.write_sources(folder)
    build_pdf.write_supplement(folder)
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
    assert re.findall(r"\\caption\*\{\\textbf\{(Table~[\w.]+?)\. ", tex) == [
        caption.replace(" ", "~") for caption in captions
    ]
    assert tex.count(r"\begin{tabular}") + tex.count(r"\begin{longtable}") == len(captions)
    assert r"\input{figure-1.tex}" in tex and r"\caption*{\textbf{Figure~1. " in tex
    assert "PLACEHOLDER" not in tex
    doi = "https://doi.org/10.5281/zenodo.25614859"
    assert rf"\url{{{doi}}}" in tex or rf"\href{{{doi}}}" in tex


@needs_pandoc
def test_tables_have_one_size_and_their_notes_below(built):
    tex = (built / "latex/manuscript.tex").read_text(encoding="utf-8")
    parts = re.findall(r"\\begin\{table\}.*?\\end\{table\}|\\begingroup.*?\\endgroup", tex, re.S)
    blocks = re.findall(r"^\*\*Table [\w.]+?\. .*\n\n(?:\|.*\n?)+\n?(<small>.*</small>)?", TEXT, re.M)
    assert len(parts) == len(blocks) and sum(map(bool, blocks)) == TEXT.count("<small>") > 10
    assert len({re.search(r"\\fontsize\{.*?\\selectfont", part)[0] for part in parts}) == 1
    for part, note in zip(parts, blocks, strict=True):
        assert part.count(r"\multicolumn") == bool(note)
        if note:
            assert note[7:20] in part.split(r"\bottomrule")[-1]
    assert "small>" not in tex


@needs_pandoc
def test_captions_hold_only_a_title_and_long_tables_say_continued(built):
    tex = (built / "latex/manuscript.tex").read_text(encoding="utf-8")
    captions = re.findall(r"\\caption\*\{(\\textbf\{Table~.*)\}", tex)
    again = [caption for caption in captions if caption.endswith("} (continued)")]
    assert len(again) == tex.count(r"\endfirsthead") > 0
    assert all(caption.endswith(".}") for caption in captions if caption not in again)


@needs_pandoc
def test_words_that_stay_together(built):
    tex = (built / "latex/manuscript.tex").read_text(encoding="utf-8")
    body = re.sub(r"\\(?:sub)?section\{.*", "", tex)
    assert not re.findall(r"\b(?:Section|Table|Figure|Appendix|Supplement) (?:[A-Z]?\d|[A-C]\b)", body)
    assert r"\mbox{\texttt{git~reset~-{}-{}hard}}" in tex
    # A pair of counts and a head such as "Holm p" also stay whole.
    assert not re.findall(r"\d / \d", body) and "native denial 4~/~1," in body
    assert not re.findall(r"\w \\emph\{p\}", body) and r"Sign-flip~\emph{p}" in body
    assert r"\texttt{python3 -{}IBS analysis/\allowbreak{}paired" in tex
    shown = "10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I"
    target = shown.replace("<", r"\%3C").replace(">", r"\%3E")
    assert rf"\href{{https://doi.org/{target}}}{{\nolinkurl{{https://doi.org/{shown}}}}}" in tex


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


@needs_pandoc
def test_supplement_holds_every_section_and_table(built):
    tex = (built / "latex/supplement.tex").read_text(encoding="utf-8")
    front, _ = build_pdf.split(TEXT)
    assert rf"\title{{Supplementary material for “{front['title']}”}}" in tex
    assert rf"\author[inst]{{{front['author']}\corref" in tex
    assert r"\begin{abstract}" not in tex and r"\begin{keyword}" not in tex
    assert front["highlights"][0] not in tex
    sections = re.findall(r"^## (S\d+\. .+)$", SUPPLEMENT, re.M)
    assert re.findall(r"^\\section\{(.+?)\}\\label", tex, re.M) == sections and len(sections) >= 10
    captions = re.findall(r"^\*\*(Table S\d+\. .+?)\*\*$", SUPPLEMENT, re.M)
    found = re.findall(r"\\caption\*\{\\textbf\{(Table~S\d+\. .+?)\}\}", tex)
    assert [caption.replace("~", " ", 1) for caption in found] == captions and len(captions) >= 11
    with pytest.raises(ValueError):
        build_pdf.split_supplement(SUPPLEMENT, front | {"title": "Another title"})


# The signs outside ASCII that pdfTeX prints through t1enc.dfu and ts1enc.dfu, as far as a paper needs them.
T1 = {chr(point) for point in range(0xC0, 0x180)} - set("×÷ĦħĿŀŉŦŧſĸ") | set("¡£«»¿–—‘’‚“”„‹›")
TS1 = set("¢¥¦§¨©ª¬®¯°±´µ¶·º¼½¾†‡•‰€™←↑→↓")


@needs_pandoc
@pytest.mark.parametrize("name", ["manuscript", "figure-1", "supplement"])
def test_pdftex_knows_every_sign(built, name):
    template = (ROOT / "paper/latex/template.tex").read_text(encoding="utf-8")
    ours, other = re.search(r"\\ifPDFTeX\n(.*?)\\else\n(.*?)\\fi\n", template, re.S).groups()
    for package in ("[T1]{fontenc}", "[utf8]{inputenc}", "{textcomp}"):
        assert r"\usepackage" + package in ours
    mapped = set(re.findall(r"\\newunicodechar\{(.)\}", template.replace(other, "")))
    signs = {sign for sign in (built / f"latex/{name}.tex").read_text(encoding="utf-8") if ord(sign) > 127}
    lost = {f"U+{ord(sign):04X} {sign}" for sign in signs - mapped - T1 - TS1}
    assert signs and not lost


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


@pytest.mark.latex
@pytest.mark.skipif(
    not (shutil.which("pandoc") and shutil.which("tectonic")), reason="pandoc or tectonic is not installed"
)
def test_supplement_compiles(built):
    source = built / "latex/supplement.tex"
    pages, _, wide = build_pdf.compile_pdf(source, parts={})
    assert source.with_suffix(".pdf").read_bytes().startswith(b"%PDF") and pages > 1
    assert all(float(re.search(r"\(([\d.]+)pt", line)[1]) < 5 for line in wide)
