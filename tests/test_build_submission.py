"""The folder for the upload. Only the test with the marker `latex` runs tectonic."""

import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper"))
import build_submission  # noqa: E402

sys.path.pop(0)

FILES = {
    "manuscript.pdf",
    "manuscript-source.zip",
    "Figure_1.pdf",
    "highlights.docx",
    "highlights.txt",
    "supplementary-material.pdf",
    "cover-letter.docx",
    "upload-list.md",
}
BIOGRAPHY = "A biography for the test.\n"


def stub(skip=()):
    def build(folder, work, vitae=None):
        for name in [*build_submission.ITEMS, *(["vitae.docx"] if vitae else [])]:
            if name not in skip:
                (folder / name).write_text("x", encoding="utf-8")

    return build


def names(folder):
    return {path.name for path in folder.iterdir()}


def test_file_list_and_exit_code(tmp_path, monkeypatch, capsys):
    out = tmp_path / "submission"
    biography = tmp_path / "me.md"
    biography.write_text(BIOGRAPHY, encoding="utf-8")
    monkeypatch.setattr(build_submission, "build", stub())
    assert build_submission.main(["--vitae", str(biography)], out, tmp_path) == 0
    assert names(out) == FILES | {"vitae.docx"}
    # The biography of an earlier run does not stay.
    assert build_submission.main([], out, tmp_path) == 0
    assert names(out) == FILES
    assert "MISSING" not in capsys.readouterr().out
    # Neither does a file that the new build failed to write.
    monkeypatch.setattr(build_submission, "build", stub(skip=("Figure_1.pdf",)))
    assert build_submission.main([], out, tmp_path) == 1
    assert re.search(r"^Figure_1\.pdf +MISSING$", capsys.readouterr().out, re.M)


def test_upload_list():
    text = build_submission.upload_list()
    head, rest = text.split("## Files")
    assert "VSI: Reliable Automated SE" in head and build_submission.SITE in head
    files, rest = rest.split("## Text to paste into the form")
    form, rest = rest.split("## Checklist")
    checklist, still_open = rest.split("## Still open")
    for name in FILES - {"upload-list.md"} | {"vitae.docx"}:
        assert files.count(f"| `{name}`") == 1
    assert build_submission.CAPTION in files and "upload `manuscript.tex` and `figure-1.tex`" in files
    paper = (ROOT / "paper/manuscript.md").read_text(encoding="utf-8")
    fields = dict(re.findall(r"### ([^\n]+)\n\n```text\n(.*?)\n```", form, re.S))
    assert list(fields) == [
        "Title",
        "Abstract",
        "Keywords",
        "Highlights",
        "Funding",
        "Data availability link",
    ]
    assert f"# {fields['Title']}\n" in paper and f"### Abstract\n\n{fields['Abstract']}\n\n## 1." in paper
    assert f"**Keywords:** {fields['Keywords']}\n" in paper and f"**Funding.** {fields['Funding']}\n" in paper
    assert len(fields["Highlights"].splitlines()) == 5
    assert all(f"\n- {line}\n" in paper for line in fields["Highlights"].splitlines())
    assert (
        fields["Data availability link"].startswith("https://doi.org/")
        and "did not receive" in fields["Funding"]
    )
    rules = (ROOT / "paper/journal/jss-rules.md").read_text(encoding="utf-8")
    wanted = [line.split(" | ")[0][2:] for line in rules.splitlines() if line.endswith("| submission |")]
    assert re.findall(r"^- \[ \] (\S+): ", checklist, re.M) == wanted and len(wanted) > 10
    assert "[x]" not in text
    cover = (ROOT / "paper/cover-letter.md").read_text(encoding="utf-8")
    for gap in re.findall(r"\[to fill[^\]]*\]", cover):
        assert gap in still_open
    for word in ("VSI: Reliable", "declarations tool", "Biography", "zenodo", "SSRN", "PDF of the site"):
        assert word in still_open
    assert "Biography" not in build_submission.upload_list(BIOGRAPHY).split("## Still open")[1]
    assert "101 words" in build_submission.upload_list("word " * 101)


def test_cover_letter_names_the_editors_and_the_issue():
    text = build_submission.letter((ROOT / "paper/cover-letter.md").read_text(encoding="utf-8"))
    names = "Dr. Dalia, Dr. Di Sorbo, Dr. Pagano, Dr. Panichella, Dr. Regano and Dr. Visaggio"
    assert f"\nDear {names},\n" in text
    assert "Special Issue on Reliable and Trustworthy Automated Software Engineering" in text
    assert "draft" not in text and "Vinh\\\nIndependent Researcher" in text


def test_zip_is_flat_and_the_same_each_time(tmp_path):
    main, part = tmp_path / "main.tex", tmp_path / "part.tex"
    main.write_text(r"\input{part.tex}", encoding="utf-8")
    part.write_text("text", encoding="utf-8")
    assert build_submission.sources(main) == [main, part]
    for name in ("a.zip", "b.zip"):
        build_submission.pack([main, part], tmp_path / name)
        part.touch()
    assert (tmp_path / "a.zip").read_bytes() == (tmp_path / "b.zip").read_bytes()
    assert zipfile.ZipFile(tmp_path / "a.zip").namelist() == ["main.tex", "part.tex"]


@pytest.mark.latex
@pytest.mark.skipif(
    not (shutil.which("pandoc") and shutil.which("tectonic")), reason="pandoc or tectonic is not installed"
)
def test_real_build(tmp_path):
    out, biography = tmp_path / "submission", tmp_path / "me.md"
    biography.write_text(BIOGRAPHY, encoding="utf-8")
    assert build_submission.main(["--vitae", str(biography)], out, tmp_path / "work") == 0
    assert names(out) == FILES | {"vitae.docx"}
    for path in out.glob("*.pdf"):
        assert path.read_bytes().startswith(b"%PDF")
    for path in out.glob("*.docx"):
        assert "word/document.xml" in zipfile.ZipFile(path).namelist()
    with zipfile.ZipFile(out / "highlights.docx") as archive:
        document = archive.read("word/document.xml").decode("utf-8")
    highlights = (out / "highlights.txt").read_text(encoding="utf-8").splitlines()
    assert document.count("<w:numPr>") == len(highlights) >= 3
    fresh = tmp_path / "fresh"
    with zipfile.ZipFile(out / "manuscript-source.zip") as archive:
        assert archive.namelist() == ["manuscript.tex", "figure-1.tex"]
        archive.extractall(fresh)
    for path in fresh.iterdir():
        content = path.read_text(encoding="utf-8")
        assert not re.search(r"/Users/|/home/|jobs/", content) and str(ROOT) not in content
    subprocess.run(["tectonic", "manuscript.tex"], cwd=fresh, check=True, capture_output=True)
    assert (fresh / "manuscript.pdf").stat().st_size > 10_000
