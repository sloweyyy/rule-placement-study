# Format rules for the Journal of Systems and Software

Source: the [Guide for Authors](https://www.sciencedirect.com/journal/journal-of-systems-and-software/publish/guide-for-authors)
of the Journal of Systems and Software (JSS, Elsevier), read 2026-12-25. Words in quotation marks are the guide's words.
The page limit is also the one of the special issue "Reliable and Trustworthy Automated SE". Rules with an ID that starts with
`REPO` are our own and not from the guide.

The last column says how a rule is checked:

- `auto`: `paper/check_format.py` checks it.
- `visual`: a reviewer looks at the page images.
- `writing`: a reviewer reads the text.
- `submission`: the author does it at upload.

## Files and length

| ID | Rule | Check |
|---|---|---|
| JSS-FILE-1 | The LaTeX source and a PDF version both exist. "A PDF is not an acceptable source file." | auto |
| JSS-FILE-2 | "Remove all strikethrough and underline formatting, unless it is scientifically relevant." | auto |
| JSS-FILE-3 | "All relevant editable source files need to be provided at submission, along with a pdf version of your manuscript." | submission |
| JSS-LEN-1 | "full-length papers of less than 36 pages single-column". A longer paper needs an explanation. | auto |

## Title page

| ID | Rule | Check |
|---|---|---|
| JSS-TITLE-1 | Given and family names of each author. | auto |
| JSS-TITLE-2 | Each affiliation has its full name and the country. | auto |
| JSS-TITLE-3 | "The email address of the corresponding author must be included on the title page". | auto |
| JSS-TITLE-4 | "the full name and postal address of each affiliation, including the country name". | auto |
| JSS-TITLE-5 | The title is "concise and informative". It avoids abbreviations and formulae where possible. | writing |

## Abstract, keywords and highlights

| ID | Rule | Check |
|---|---|---|
| JSS-ABS-1 | The abstract "does not exceed 250 words". | auto |
| JSS-ABS-2 | "Avoid references" in the abstract. | auto |
| JSS-ABS-3 | "Avoid non-standard or uncommon abbreviations." Define essential ones at first mention. | auto |
| JSS-ABS-4 | "Do not include the article abstract within section numbering." | auto |
| JSS-ABS-5 | The abstract stands alone. It states purpose, procedures, main findings and conclusions. | writing |
| JSS-KEY-1 | "1 to 7 keywords", in English. | auto |
| JSS-KEY-2 | "Avoid keywords consisting of multiple words (using 'and' or 'of')." | auto |
| JSS-HL-1 | "3 to 5 bullet points, each a maximum of 85 characters, including spaces." | auto |
| JSS-HL-2 | The highlights are "a separate editable file" with the word "highlights" in its name. | auto |
| JSS-GA-1 | A graphical abstract is optional: a separate file, at least 1328 pixels wide. | submission |

## Structure

| ID | Rule | Check |
|---|---|---|
| JSS-SEC-1 | "Divide your manuscript into clearly defined and numbered sections." Subsections are 1.1, 1.2 and so on. | auto |
| JSS-SEC-2 | Cross-references name an existing section or appendix. | auto |
| JSS-SEC-3 | "Do not just refer to 'the text.'" | writing |
| JSS-SEC-4 | Each heading stands on a line of its own. Heading levels look the same everywhere. | visual |
| JSS-APP-1 | Appendices are A, B and so on. Their tables and figures are "Table A.1", "Fig. A.1". | auto |
| JSS-MATH-1 | Formulae are editable text, variables are in italics, and displayed equations have numbers. | writing |

## Tables

| ID | Rule | Check |
|---|---|---|
| JSS-TAB-1 | "Cite all tables in the manuscript text." | auto |
| JSS-TAB-2 | "Number tables consecutively according to their appearance in the text." | auto |
| JSS-TAB-3 | Every table has a caption. | auto |
| JSS-TAB-4 | "Tables must be submitted as editable text, not as images." | auto |
| JSS-TAB-5 | "Avoid vertical rules and shading within table cells." | auto |
| JSS-TAB-6 | "Place any table notes below the table body." | visual |
| JSS-TAB-7 | Tables do not repeat results given elsewhere. | writing |

## Figures

| ID | Rule | Check |
|---|---|---|
| JSS-FIG-1 | "Cite all images in the manuscript text". | auto |
| JSS-FIG-2 | "Number images according to the order they appear". | auto |
| JSS-FIG-3 | "Submit each image as a separate file using a logical naming convention (for example, Figure_1, Figure_2 etc.)". | auto |
| JSS-FIG-4 | Vector drawings are EPS or PDF. "Embed the font or save text as graphics". | auto |
| JSS-FIG-5 | "All artwork must have a caption." | auto |
| JSS-FIG-6 | The caption has a brief title and a description, and explains symbols and abbreviations. | writing |
| JSS-FIG-7 | No "Artwork where text is disproportionately small". The figure is readable at print size. | visual |
| JSS-FIG-8 | "ensure that color images are accessible to all, including those with impaired color vision". | visual |
| JSS-FIG-9 | "If you used generative AI tools to create images in your manuscript, disclose this in each image caption as well as in the general generative AI disclosure statement." | submission |

## Supplement and data

| ID | Rule | Check |
|---|---|---|
| JSS-SUP-1 | "Cite all supplementary files in the manuscript text." | auto |
| JSS-SUP-2 | "Include a concise caption for each supplementary file." | submission |
| JSS-DATA-1 | A data statement with a link to the repository. | auto |
| JSS-DATA-2 | "Provide a link to the dataset during the submission process." | submission |

## References

| ID | Rule | Check |
|---|---|---|
| JSS-REF-1 | "References cited in your article should also be present in your reference list". | auto |
| JSS-REF-2 | "and vice versa": every entry of the list is cited. | auto |
| JSS-REF-3 | Author-year form: one author, two with "and", three or more with "et al." | auto |
| JSS-REF-4 | The list is ordered "alphabetically and then chronologically". | auto |
| JSS-REF-5 | The same authors in the same year get "a", "b", "c" after the year. | auto |
| JSS-REF-6 | Preprints: "Include the word 'preprint' or the name of the preprint server as part of your reference, and provide the preprint DOI." | auto |
| JSS-REF-7 | Web references: "the full URL and the date when the reference was last accessed". | auto |
| JSS-REF-8 | Any format is fine "as long as the style is consistent". | auto |
| JSS-REF-9 | "Where available include Digital Object Identifiers (DOIs)". | auto |
| JSS-REF-10 | Every reference is real. A preprint that has since been published is cited in its published form. | submission |
| JSS-REF-11 | Data and software references name creators, title, repository, version, year and identifier, with "[dataset]" or "[software]". | writing |

## Declarations

| ID | Rule | Check |
|---|---|---|
| JSS-DEC-1 | A CRediT author statement that uses only the 14 roles. | auto |
| JSS-DEC-2 | A declaration of competing interests. | auto |
| JSS-DEC-3 | Without funding, the exact sentence: "This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors." | auto |
| JSS-DEC-4 | The exact heading "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process", "placed in a new section before the reference list". | auto |
| JSS-DEC-5 | Acknowledgements, if any: "a separate section that appears directly before the reference list". | auto |
| JSS-DEC-6 | The AI statement names each tool and its reason, and says that the author reviewed the content and "take(s) full responsibility for the content of the published article". | writing |

## Our own rules

| ID | Rule | Check |
|---|---|---|
| REPO-BUILD-1 | The built files are not older than their sources. | auto |
| REPO-TEX-1 | The LaTeX log has no undefined reference or citation and no missing character. | auto |
| REPO-TEX-2 | No box is more than 5 pt too wide. A smaller one is a warning. | auto |
| REPO-PDF-1 | All fonts of the PDF are embedded. | auto |
| REPO-PDF-2 | The PDF metadata has the title and the author. | auto |
| REPO-PDF-3 | The text of the PDF has no "??". | auto |
| REPO-OPEN-1 | The manuscript has no open item, such as PLACEHOLDER or TODO. | auto |
| REPO-OPEN-2 | The author fills the open items of the cover letter. | auto |
| REPO-SPELL-1 | The text keeps to one spelling variety, US or UK. | auto |
| REPO-DATA-1 | Every table and figure has an entry in [coverage.md](coverage.md), and the tests named there exist. | auto |
| REPO-PAGE-1 | Nothing runs past the margin, no heading stands alone at the bottom of a page, and no sign is broken. | visual |
| REPO-TEXT-1 | Abbreviations are defined at first use. Terms, numbers and units are used the same way everywhere. | writing |

## At submission

| ID | Rule | Check |
|---|---|---|
| JSS-SUB-1 | Complete the Elsevier declarations tool and upload its Word file. It "should always be completed". | submission |
| JSS-SUB-2 | "Please submit a short (maximum 100 words) biography of each author", in an editable format, not as PDF. | submission |
| JSS-SUB-3 | Upload the highlights file, the source files and the figure files. | submission |
| JSS-SUB-4 | Finish the cover letter. | submission |
| JSS-SUB-5 | The work is not published before, except as a preprint, and is not under consideration elsewhere. | submission |
| JSS-SUB-6 | "Spelling and grammar checks have been carried out." | submission |
| JSS-SUB-7 | Permission exists for copyrighted material. | submission |
| JSS-SUB-8 | Submit at editorialmanager.com/JSSOFTWARE, with full contact details of the corresponding author. | submission |
