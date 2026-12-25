---
name: jss-format-check
description: Check the paper in this repository against the format rules of the Journal of Systems and Software (JSS) before a submission or after a change to its text, tables, figure or LaTeX build. Covers the automatic rules, the page images, the writing, the numbers in the tables and the list of things to do at upload.
---

# Check the paper for JSS

The rules are in `paper/journal/jss-rules.md`. Each has an ID and a way of checking: `auto`, `visual`, `writing` or
`submission`. Use only these rules. Report what you find. Do not edit the text of the paper: a fix needs the author's word.

## 1. Run the automatic checks

```sh
uv run python paper/build_pdf.py
uv run python paper/check_format.py
uv run pytest
uv run pytest -m latex
```

Keep the full output of `check_format.py`. It needs the poppler tools for the PDF rules. A `SKIP` is not a pass, so report it.
`KNOWN_OPEN` in `tests/test_check_format.py` lists the failures that the author knows about. Report them too.

## 2. Look at the pages

```sh
uv run python paper/render_pages.py
```

This writes one image per page and one of each figure to `build/pages/`. Start a new subagent that has not written or edited the
paper. Give it the images and the rules marked `visual`. Ask it to open every page and to report, with the page number:

- a table, a line of code or a link that runs past the margin
- text in the figure that is tiny or hard to read at print size
- a caption or a table note in the wrong place
- heading levels that do not look the same, or a heading alone at the bottom of a page
- broken or missing signs
- colours that do not separate in greyscale or for colour-blind readers

It also says which pages it opened. If a page is missing from that list, the review is not complete.

## 3. Read the text

Start another new subagent. Give it `paper/manuscript.md`, `paper/supplement.md` and the rules marked `writing`. Ask it to report,
with the line number, and never to edit:

- errors in spelling and grammar, and a mix of US and UK spelling
- abbreviations that are not defined at first use
- one thing with two names, or one name for two things
- numbers and units that are written in different ways
- a reference to "the text", or to a section or table without its number

Check each finding of both subagents yourself before you report it.

## 4. Check the numbers

`paper/journal/coverage.md` says which test recomputes each table and figure. The tests must pass. List every item that is
`partly` or `not recomputed`, with its reason. If a table changed, check that its row in the map is still true.

## 5. Print the list for the upload

```sh
uv run python paper/build_submission.py
```

This writes every file of the upload to `build/submission/`. Add `--vitae <path-to-markdown>` if the author gives a biography.
Print `build/submission/upload-list.md`: the files with their item types, every rule marked `submission` as a list for the
author to tick, and the items that are still open. These need a person, so never mark one as done.

## 6. Report

Write one list. Put `FAIL` first, then the confirmed findings of steps 2 and 3, then `WARN`, then `SKIP`. Give each item its
rule ID and its page or line. Then add the list of step 4 and the list of step 5. Suggest a fix where it is clear, and leave
the choice to the author.
