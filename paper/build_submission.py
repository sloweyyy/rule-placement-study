"""Build every file of the upload to the journal. Needs pandoc and tectonic.

Usage: uv run python paper/build_submission.py [--vitae <path-to-markdown>]

Writes build/submission/. Start with upload-list.md there: it says which item type each file gets, which
text goes into the form and what the author must still do. The biography is not in the repository, so
vitae.docx needs --vitae. Prints the files with their sizes and exits with 1 if one is missing.
"""

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import build_pdf

HERE = Path(__file__).resolve().parent
ARTICLE_TYPE = "VSI: Reliable Automated SE"
SITE = "https://www2.cloud.editorialmanager.com/jssoftware/default2.aspx"
CAPTION = (
    "Supplementary material: details of the studies with small models, the texts of the messages, a list of "
    "the project reports and further post hoc analyses."
)
# Each file and its item type in Editorial Manager.
ITEMS = {
    "cover-letter.docx": "Cover letter",
    "manuscript.pdf": "Manuscript",
    "manuscript-source.zip": "LaTeX source files",
    "Figure_1.pdf": "Figure",
    "highlights.docx": "Highlights",
    "highlights.txt": "Do not upload. Plain text to paste if the site has a text field",
    "supplementary-material.pdf": "Supplementary material",
}
VITAE = "vitae.docx"
LIST = "upload-list.md"
VITAE_WORDS = 100


def sources(tex):
    """Return a .tex file and every file that it inputs, also through other files."""
    found = [tex]
    for path in found:
        for name in re.findall(r"\\(?:input|include)\{([^}]+)\}", path.read_text(encoding="utf-8")):
            other = tex.parent / name
            if other not in found:
                found.append(other)
    return found


def pack(files, target):
    """Write the files side by side to a .zip without the paths or the time of this machine."""
    with zipfile.ZipFile(target, "w") as archive:
        for path in files:
            entry = zipfile.ZipInfo(path.name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.create_system = 3
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, path.read_bytes())


def to_docx(markdown, target):
    command = ["pandoc", "--from=gfm", "--to=docx", f"--output={target}"]
    done = subprocess.run(command, input=markdown, capture_output=True, check=False, encoding="utf-8")
    if done.returncode:
        raise RuntimeError(f"pandoc: {done.stderr}")


def letter(text):
    """Return the cover letter without its heading, a note to us, and keep the lines of the signature."""
    body = re.sub(r"\A# .*\n+", "", text).rstrip()
    start, signature = body.rsplit("\n\n", 1)
    return start + "\n\n" + signature.replace("\n", "\\\n") + "\n"


def build(folder, work=build_pdf.BUILD, vitae=None):
    """Build the files of the upload in `folder`. The LaTeX runs in `work`."""
    tex = build_pdf.write_sources(work)
    build_pdf.compile_pdf(tex)
    supplement = build_pdf.write_supplement(work)
    build_pdf.compile_pdf(supplement, parts={})
    (folder / "manuscript.pdf").write_bytes(tex.with_suffix(".pdf").read_bytes())
    pack(sources(tex), folder / "manuscript-source.zip")
    (folder / "Figure_1.pdf").write_bytes(build_pdf.compile_figure(work).read_bytes())
    (folder / "supplementary-material.pdf").write_bytes(supplement.with_suffix(".pdf").read_bytes())
    highlights = (work / "highlights.txt").read_text(encoding="utf-8")
    (folder / "highlights.txt").write_text(highlights, encoding="utf-8")
    to_docx("".join(f"- {line}\n" for line in highlights.splitlines()), folder / "highlights.docx")
    to_docx(letter((HERE / "cover-letter.md").read_text(encoding="utf-8")), folder / "cover-letter.docx")
    if vitae:
        to_docx(vitae, folder / VITAE)


def checklist():
    """Return the ID and the text of each rule that the author must check at upload."""
    rules = (HERE / "journal/jss-rules.md").read_text(encoding="utf-8")
    return re.findall(r"^\| ([A-Z]+-[A-Z]+-\d+) \| (.+) \| submission \|$", rules, re.M)


def form_fields():
    """Return the texts for the fields of the form, as they stand in the paper."""
    text = (HERE / "manuscript.md").read_text(encoding="utf-8")
    front, body = build_pdf.split(text)
    funding = re.search(r"^\*\*Funding\.\*\* (.+)$", body, re.M)[1]
    data = re.search(r"^\*\*Data availability\.\*\* .*?(https://doi\.org/10\.5281/zenodo\.\d+)", body, re.M)[
        1
    ]
    return {
        "Title": front["title"],
        "Abstract": "\n\n".join(front["abstract"]),
        "Keywords": "; ".join(front["keywords"]),
        "Highlights": "\n".join(front["highlights"]),
        "Funding": funding,
        "Data availability link": data,
    }


def still_open(vitae=None):
    """Return what only the author can do."""
    cover = (HERE / "cover-letter.md").read_text(encoding="utf-8")
    doi = form_fields()["Data availability link"]
    items = [f"Article type: choose “{ARTICLE_TYPE}”."]
    items += [
        f"Cover letter: fill `{gap}` in `cover-letter.docx`."
        for gap in re.findall(r"\[to fill[^\]]*\]", cover)
    ]
    items.append(
        "Declarations: complete the Elsevier declarations tool and upload the Word file that it makes."
    )
    if not vitae:
        items.append(f"Biography: write at most {VITAE_WORDS} words and build again with `--vitae`.")
    elif len(vitae.split()) > VITAE_WORDS:
        items.append(f"Biography: it has {len(vitae.split())} words. The limit is {VITAE_WORDS} per author.")
    items.append(f"Zenodo: publish the record and confirm that {doi} opens. This script does not check it.")
    items.append("Preprint: decide on the free SSRN preprint that the site offers. It is optional.")
    items.append(
        "PDF of the site: read and approve the PDF that Editorial Manager builds from the LaTeX sources. "
        "It uses its own LaTeX. We only checked that pdfTeX knows every character."
    )
    return items


def upload_list(vitae=None):
    rows = [(f"`{name}`", kind) for name, kind in ITEMS.items()]
    author = "Author biography"
    rows.append(
        (f"`{VITAE}`", author) if vitae else (f"`{VITAE}` (not built, the author supplies it)", author)
    )
    rows.append(("Word file of the declarations tool (the author makes it)", "Declaration of interest"))
    return "\n".join(
        [
            "# Upload list",
            "",
            f"- Article type: {ARTICLE_TYPE}",
            f"- Submission site: {SITE}",
            "",
            "## Files",
            "",
            "Choose the closest item type if the menu of the site uses another name.",
            "",
            "| File | Item type |",
            "|---|---|",
            *(f"| {name} | {kind} |" for name, kind in rows),
            "",
            "If the site does not take a zip, upload `manuscript.tex` and `figure-1.tex` as separate "
            "LaTeX source items. Both are in `manuscript-source.zip`.",
            "",
            f"Caption of `supplementary-material.pdf`: {CAPTION}",
            "",
            "## Text to paste into the form",
            "",
            *(f"### {name}\n\n```text\n{text}\n```\n" for name, text in form_fields().items()),
            "## Checklist",
            "",
            "The author checks each rule. Nothing here is ticked by a script.",
            "",
            *(f"- [ ] {rule}: {text}" for rule, text in checklist()),
            "",
            "## Still open: the author must do these",
            "",
            *(f"- [ ] {item}" for item in still_open(vitae)),
            "",
        ]
    )


def main(argv=None, folder=build_pdf.BUILD / "submission", work=build_pdf.BUILD):
    parser = argparse.ArgumentParser(description="Build every file of the upload to the journal.")
    parser.add_argument(
        "--vitae", type=Path, help="the biography as Markdown; it stays out of the repository"
    )
    path = parser.parse_args(argv).vitae
    vitae = path.read_text(encoding="utf-8") if path else None
    wanted = [*ITEMS, *([VITAE] if vitae else []), LIST]
    folder.mkdir(parents=True, exist_ok=True)
    # An old file must not pass for a new one.
    for name in [*ITEMS, VITAE, LIST]:
        (folder / name).unlink(missing_ok=True)
    build(folder, work, vitae)
    (folder / LIST).write_text(upload_list(vitae), encoding="utf-8")
    missing = False
    for name in wanted:
        size = (folder / name).stat().st_size if (folder / name).exists() else 0
        missing |= not size
        print(f"{name:<28} {f'{size:>9,} bytes' if size else '  MISSING'}")
    return int(missing)


if __name__ == "__main__":
    sys.exit(main())
