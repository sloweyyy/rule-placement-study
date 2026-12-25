"""The format check of the paper: each rule on small texts, then the whole check on the real manuscript."""

import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper"))
import build_pdf  # noqa: E402
import check_format as cf  # noqa: E402

sys.path.pop(0)

RULES = cf.rules((ROOT / "paper/journal/jss-rules.md").read_text(encoding="utf-8"))
# The rules that the current text breaks, each with its reason. Never add one to make a test pass.
KNOWN_OPEN = {}

PAPER = """# A short title

**Author:** Ada Lovelace (ORCID: https://orcid.org/0000)

**Affiliation:** Some Institute, 1 Main Street, London, United Kingdom

**Corresponding author:** Ada Lovelace, ada@example.org

**Highlights**

- One.
- Two.
- Three.

**Keywords:** hooks; coding agents

### Abstract

We tested one thing.

## 1. Introduction

Kim et al. (2026) and Li and Wu (2025) agree (Holm, 1979; Xiao, 2026a, 2026b).
See Section 2.1, Table 1 and Figure 1. Supplement S1 and Appendix A have more.

## 2. Methods

### 2.1. Design

**Table 1. Arms.** All arms.

| Arm |
|---|
| One |

![Alt](figures/figure-1.svg)

**Figure 1. Result.** A description.

## Declarations

**CRediT authorship contribution statement.** Ada Lovelace: Software, Writing – review & editing.

**Declaration of competing interest.** None.

**Funding.** This research did not receive any specific grant from funding agencies in the public, \
commercial, or not-for-profit sectors.

**Declaration of generative AI and AI-assisted technologies in the manuscript preparation process.** None.

**Data availability.** The data are at https://doi.org/10.5281/zenodo.1.

## References

Holm, S., 1979. A test. Journal 6, 65–70. https://doi.org/10.1000/1.

Kim, D., Kim, E., Min, M.-F., 2026. A preprint. arXiv preprint arXiv:2612.20784v1. https://doi.org/10.48550/arXiv.2612.20784.

Li, J., Wu, T., 2025. A page. https://example.org/page (accessed 22 December 2026).

Xiao, X., 2026a. First. Journal 1, 1–2. https://doi.org/10.1000/2.

Xiao, X., 2026b. Second. Journal 1, 3–4. https://doi.org/10.1000/3.

## Appendix A. More

Table A.1 has the rest.

**Table A.1. Rest.**

| Arm |
|---|
| Two |
"""
SUPPLEMENT = """# Supplement

## S1. Details

Table S1 has details.

**Table S1. Details.** All.

| Arm |
|---|
| Three |
"""
NOTES = """| Table 1 | not recomputed | - | words |
| Table A.1 | not recomputed | - | words |
| Table S1 | not recomputed | - | words |
| Figure 1 | recomputed | `test_check_format.py::test_a_clean_paper_passes` | - |
"""


def status(paper=PAPER, supplement=SUPPLEMENT, letter="Dear editor", notes=NOTES):
    return {result.rule: result for result in cf.check_text(paper, supplement, letter, notes)}


def test_a_clean_paper_passes():
    found = {rule: result for rule, result in status().items() if result.status != "PASS"}
    # The AI declaration of this text is a paragraph of Declarations. The guide wants a section.
    assert found.keys() == {"JSS-DEC-4"} and found["JSS-DEC-4"].status == "WARN"


@pytest.mark.parametrize(
    "rule,old,new,wanted",
    [
        ("JSS-TITLE-1", "**Author:** Ada Lovelace", "**Author:** Ada", "FAIL"),
        ("JSS-TITLE-2", ", 1 Main Street, London, United Kingdom", ", London", "FAIL"),
        ("JSS-TITLE-3", "ada@example.org", "ada", "FAIL"),
        ("JSS-TITLE-4", "1 Main Street, ", "", "WARN"),
        ("JSS-ABS-1", "We tested one thing.", "word " * 251, "FAIL"),
        ("JSS-ABS-2", "one thing.", "one thing (Holm, 1979).", "FAIL"),
        ("JSS-ABS-3", "one thing.", "one API.", "WARN"),
        ("JSS-ABS-4", "### Abstract", "### 1. Abstract", "FAIL"),
        ("JSS-KEY-1", "hooks; coding agents", "a; b; c; d; e; f; g; h", "FAIL"),
        ("JSS-KEY-2", "coding agents\n", "use of agents\n", "FAIL"),
        ("JSS-HL-1", "- Three.\n", "", "FAIL"),
        ("JSS-HL-1", "- Three.", "- " + "x" * 86, "FAIL"),
        ("JSS-SEC-1", "## 2. Methods", "## 3. Methods", "FAIL"),
        ("JSS-SEC-1", "### 2.1. Design", "### Design", "FAIL"),
        ("JSS-SEC-2", "See Section 2.1", "See Section 2.4", "FAIL"),
        ("JSS-SEC-2", "and Appendix A have", "and Appendix B have", "FAIL"),
        ("JSS-APP-1", "## Appendix A.", "## Appendix B.", "FAIL"),
        ("JSS-APP-1", "**Table A.1. Rest", "**Table 2. Rest", "FAIL"),
        ("JSS-TAB-1", "Table 1 and Figure 1", "Figure 1", "FAIL"),
        ("JSS-TAB-1", "Table A.1 has the rest.", "The rest.", "FAIL"),
        ("JSS-TAB-2", "**Table 1. Arms", "**Table 2. Arms", "FAIL"),
        ("JSS-TAB-3", "**Table A.1. Rest.**\n\n", "", "FAIL"),
        ("JSS-TAB-4", "![Alt](figures/figure-1.svg)", "![Alt](figures/table-1.png)", "FAIL"),
        ("JSS-FIG-1", "Table 1 and Figure 1", "Table 1", "FAIL"),
        ("JSS-FIG-2", "**Figure 1.", "**Figure 2.", "FAIL"),
        ("JSS-FIG-5", "**Figure 1. Result.**", "Result.", "FAIL"),
        ("JSS-SUP-1", "Supplement S1", "The supplement", "FAIL"),
        ("JSS-REF-1", "(Holm, 1979;", "(Holm, 1979; Wu, 2020;", "FAIL"),
        ("JSS-REF-1", "Kim et al. (2026)", "Kim et al. (2024)", "FAIL"),
        ("JSS-REF-1", "2026a, 2026b)", "2026a, 2026b, 2026c)", "FAIL"),
        ("JSS-REF-2", "Holm, 1979; ", "", "FAIL"),
        ("JSS-REF-3", "Kim et al. (2026)", "Kim (2026)", "FAIL"),
        ("JSS-REF-3", "Li and Wu (2025)", "Li et al. (2025)", "FAIL"),
        ("JSS-REF-3", "(Holm, 1979;", "(as Holm said in 1979;", "FAIL"),
        ("JSS-REF-4", "Holm, S., 1979.", "Zorn, S., 1979.", "FAIL"),
        ("JSS-REF-5", "Xiao, X., 2026b.", "Xiao, X., 2026.", "FAIL"),
        (
            "JSS-REF-6",
            "https://doi.org/10.48550/arXiv.2612.20784",
            "https://arxiv.org/abs/2612.20784",
            "FAIL",
        ),
        ("JSS-REF-7", " (accessed 22 December 2026)", "", "FAIL"),
        ("JSS-REF-8", "Holm, S., 1979. A test.", "S. Holm (1979) A test.", "FAIL"),
        ("JSS-REF-9", " https://doi.org/10.1000/1.", "", "WARN"),
        ("JSS-DEC-1", "Lovelace: Software", "Lovelace: Coding", "FAIL"),
        ("JSS-DEC-2", "**Declaration of competing interest.** None.", "", "FAIL"),
        ("JSS-DEC-3", "any specific grant", "any grant", "FAIL"),
        ("JSS-DEC-4", "**Declaration of generative AI and", "**Use of AI and", "FAIL"),
        ("JSS-DEC-5", "**Funding.**", "**Acknowledgements.** Thanks.\n\n**Funding.**", "FAIL"),
        ("JSS-DATA-1", "https://doi.org/10.5281/zenodo.1", "on request", "FAIL"),
        ("JSS-FILE-2", "All arms.", "~~All~~ arms.", "FAIL"),
        ("REPO-OPEN-1", "All arms.", "TODO", "FAIL"),
        ("REPO-SPELL-1", "All arms.", "The colour and the behavior.", "WARN"),
        ("REPO-SPELL-1", "All arms.", "We randomised and randomized.", "WARN"),
    ],
)
def test_a_broken_rule_is_found(rule, old, new, wanted):
    assert PAPER.count(old) >= 1
    assert status(PAPER.replace(old, new, 1))[rule].status == wanted


def test_the_supplement_does_not_cite_for_the_paper():
    text, extra = PAPER.replace("Table 1 and Figure 1", "Figure 1"), "Table 1 of the paper has more."
    result = status(text, SUPPLEMENT.replace("Table S1 has details.", f"Table S1 has details. {extra}"))
    assert result["JSS-TAB-1"].status == "FAIL" and "Table 1" in result["JSS-TAB-1"].detail


def test_an_ai_section_and_acknowledgements_can_pass():
    heading = f"## {cf.AI_HEADING}\n\nNone.\n\n## Acknowledgements\n\nThanks.\n\n## References"
    text = re.sub(r"\*\*Declaration of generative AI.*\n", "", PAPER).replace("## References", heading)
    found = status(text)
    assert (found["JSS-DEC-4"].status, found["JSS-DEC-5"].status) == ("PASS", "PASS")


def test_the_cover_letter_is_for_the_author():
    assert status(letter="[to fill: date]")["REPO-OPEN-2"].status == "MANUAL"


def test_spelling_allows_what_both_varieties_share():
    text = PAPER.replace("All arms.", "The analyses favor `colour` in a catalogue.")
    assert "analyses" not in status(text)["REPO-SPELL-1"].detail
    assert status(PAPER.replace("All arms.", "Two analyses favor it."))["REPO-SPELL-1"].status == "PASS"


@pytest.mark.parametrize(
    "text,wanted",
    [
        ("Tables 5 and S3", ["5", "S3"]),
        ("Tables 1, 2 and 4", ["1", "2", "4"]),
        ("Tables 2–4", ["2", "3", "4"]),
        ("Tables S1 to S3", ["S1", "S2", "S3"]),
        ("Table A.1", ["A.1"]),
        ("Table 12", ["12"]),
        ("Tableau 3", []),
    ],
)
def test_lists_and_ranges_of_tables(text, wanted):
    assert cf.numbers(text, "Table", cf.LABEL) == wanted


def test_citation_forms():
    text = "Kim et al. (2026), Beurer-Kellner (2025a), Höst and Li (2024) (Yan, 2026; Xiao, 2026a, 2026b)."
    text += " In 2020 (May)."
    found, odd = cf.citations(text)
    assert set(found) == {
        ("Kim et al.", "2026"),
        ("Beurer-Kellner", "2025a"),
        ("Höst and Li", "2024"),
        ("Yan", "2026"),
        ("Xiao", "2026a"),
        ("Xiao", "2026b"),
    }
    assert not odd


@pytest.mark.parametrize(
    "notes",
    [
        NOTES.replace("| Table 1 |", "| Table 9 |"),
        NOTES.replace("test_a_clean_paper_passes", "test_that_does_not_exist"),
        NOTES.replace("| Table 1 | not recomputed", "| Table 1 | recomputed"),
        NOTES.replace("| Table 1 | not recomputed", "| Table 1 | maybe"),
    ],
)
def test_a_wrong_coverage_map_is_found(notes):
    assert status(notes=notes)["REPO-DATA-1"].status == "FAIL"


def test_tables_in_the_tex_file():
    good = "\\begin{tabular}{@{}p{3pt}@{}}\nA & B \\\\\n\\end{tabular}"
    assert cf.check_tex(good)[0].status == "PASS"
    for old, new in [
        ("{@{}p{3pt}@{}}", "{|l|l|}"),
        ("A & B", r"\cellcolor{red} A"),
        ("A & B", r"\includegraphics{a}"),
    ]:
        assert cf.check_tex(good.replace(old, new))[0].status == "FAIL"


@pytest.mark.parametrize(
    "line,wanted",
    [
        ("all fine", ("PASS", "PASS")),
        ("LaTeX Warning: Reference `a' on page 1 undefined on input line 3.", ("FAIL", "PASS")),
        ("Missing character: There is no x in font y!", ("FAIL", "PASS")),
        ("Overfull \\hbox (2.6pt too wide) in paragraph", ("PASS", "WARN")),
        ("Overfull \\hbox (5.1pt too wide) in paragraph", ("PASS", "FAIL")),
    ],
)
def test_the_latex_log(line, wanted):
    assert tuple(result.status for result in cf.check_log(line)) == wanted


def test_what_poppler_prints():
    head = "name  type  encoding  emb sub uni object ID\n----  ----  ----  --- --- --- ----\n"
    fonts = head + "AB+LMRoman CID Type 0C Identity-H yes yes yes 5 0\nHelvetica Type 1 Custom no no no 7 0\n"
    assert cf.loose_fonts(fonts) == ["Helvetica"]
    info = "Title:  T: a title\nAuthor:  A\nPages:  35\n"
    assert [r.status for r in cf.check_info(info, "T: a title", "A")] == ["PASS", "PASS"]
    info = info.replace("35", "36").replace("Author:  A", "Author:")
    assert [r.status for r in cf.check_info(info, "T: a title", "A")] == ["FAIL", "FAIL"]


def test_without_a_build_only_the_files_fail(tmp_path):
    found = {result.rule: result.status for result in cf.check_build(PAPER, tmp_path / "none")}
    assert {rule for rule, state in found.items() if state == "FAIL"} == {
        "JSS-FILE-1",
        "JSS-HL-2",
        "JSS-FIG-3",
    }
    assert set(found.values()) == {"FAIL", "SKIP"}


def test_without_poppler_its_rules_are_skipped(tmp_path, monkeypatch):
    monkeypatch.setattr(cf.shutil, "which", lambda tool: None)
    for name in ("latex/manuscript.tex", "latex/manuscript.pdf", "figures/Figure_1.pdf", "highlights.txt"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("x")
    found = {result.rule: result.status for result in cf.check_build(PAPER, tmp_path)}
    assert "FAIL" not in found.values()
    assert {rule for rule, state in found.items() if state == "SKIP"} >= {
        "JSS-LEN-1",
        "JSS-FIG-4",
        "REPO-PDF-1",
        "REPO-PDF-2",
        "REPO-PDF-3",
    }


def test_every_automatic_rule_has_a_check(tmp_path):
    results = cf.check_text(*cf.load()) + cf.check_build(cf.load()[0], tmp_path)
    lines = cf.report(results, RULES)
    assert [line.rule for line in lines] == list(RULES)
    assert {way for _, way in RULES.values()} == {"auto", "visual", "writing", "submission"}
    with pytest.raises(ValueError):
        cf.report(results[1:], RULES)


def test_a_title_without_a_registered_doi_is_no_warning():
    title = "A simple sequentially rejective multiple test procedure"
    text = PAPER.replace(
        "1979. A test. Journal 6, 65–70. https://doi.org/10.1000/1.", f"1979. {title}. Journal 6."
    )
    result = status(text)["JSS-REF-9"]
    assert result.status == "PASS" and "Holm, 1979: no DOI registered" in result.detail


def test_all_texts_of_the_submission_share_one_spelling():
    names = ["manuscript", "supplement", "cover-letter", "response-to-referee"]
    first, *others = [(ROOT / f"paper/{name}.md").read_text(encoding="utf-8") for name in names]
    result = cf.check_spelling(first, "\n".join(others))[0]
    assert result.status == "PASS", result.detail


def test_the_ai_declaration_is_the_section_before_the_references():
    heads = re.findall(r"^## (.+)$", cf.load()[0], re.M)
    assert heads[heads.index("References") - 1] == cf.AI_HEADING


def test_the_manuscript_breaks_only_the_known_rules():
    failed = {result.rule for result in cf.check_text(*cf.load()) if result.status == "FAIL"}
    assert failed == set(KNOWN_OPEN)


@pytest.mark.latex
@pytest.mark.skipif(
    not (shutil.which("pandoc") and shutil.which("tectonic")), reason="pandoc or tectonic is not installed"
)
def test_the_built_files_pass(tmp_path):
    build_pdf.compile_pdf(build_pdf.write_sources(tmp_path))
    first = build_pdf.compile_figure(tmp_path).read_bytes()
    assert build_pdf.compile_figure(tmp_path).read_bytes() == first
    results = cf.check_build(cf.load()[0], tmp_path)
    assert not [str(result) for result in results if result.status == "FAIL"]
    if all(map(shutil.which, ("pdfinfo", "pdffonts", "pdftotext"))):
        assert "SKIP" not in {result.status for result in results}
