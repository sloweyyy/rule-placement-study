"""Check the paper against the format rules in paper/journal/jss-rules.md.

Usage: uv run python paper/check_format.py

It prints one line per rule: the ID, PASS, FAIL, WARN, SKIP or MANUAL, and a detail. It exits with 1 on
any FAIL. Build the PDF first with paper/build_pdf.py. The poppler tools read the PDF. Without them, or
without a build, the rules that need them are skipped.
"""

import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = ROOT / "build"
PAGE_LIMIT = 36
WIDE = 5
ROLES = {
    "Conceptualization",
    "Data curation",
    "Formal analysis",
    "Funding acquisition",
    "Investigation",
    "Methodology",
    "Project administration",
    "Resources",
    "Software",
    "Supervision",
    "Validation",
    "Visualization",
    "Writing – original draft",
    "Writing – review & editing",
}
NO_FUNDING = (
    "This research did not receive any specific grant from funding agencies in the public, commercial, or "
    "not-for-profit sectors."
)
AI_HEADING = "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process"
# Titles that have no DOI in Crossref. Last looked up on 25 December 2026.
NO_DOI = {"A simple sequentially rejective multiple test procedure"}
OPEN = r"PLACEHOLDER|TODO|TBD|\[to fill[^\]]*\]|\[DOI\]"
# UK and US stems. A word that starts with a stem belongs to that variety.
SPELLINGS = [
    ("analyse", "analyze"),
    ("analysing", "analyzing"),
    ("artefact", "artifact"),
    ("behaviour", "behavior"),
    ("cancelled", "canceled"),
    ("catalogue", "catalog"),
    ("centre", "center"),
    ("colour", "color"),
    ("defence", "defense"),
    ("favour", "favor"),
    ("grey", "gray"),
    ("judgement", "judgment"),
    ("labelled", "labeled"),
    ("labelling", "labeling"),
    ("licence", "license"),
    ("modelled", "modeled"),
    ("modelling", "modeling"),
    ("neighbour", "neighbor"),
    ("programme", "program"),
    ("travelled", "traveled"),
]


@dataclass(frozen=True)
class Result:
    rule: str
    status: str
    detail: str

    def __str__(self):
        return f"{self.rule:<13} {self.status:<6} {self.detail}"


def verdict(rule, problems, good, bad="FAIL"):
    """Return PASS with `good`, or `bad` with the list of problems."""
    return Result(rule, bad if problems else "PASS", "; ".join(problems) if problems else good)


# The text


def plain(text):
    """Return the prose without code, links and the marks of Markdown."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", " ", text)
    return re.sub(r"https?://\S+", " ", text).replace("*", "")


def without(text, heading):
    """Return the text without one section."""
    return re.sub(rf"^## {re.escape(heading)}\n.*?(?=^## |\Z)", "", text, flags=re.M | re.S)


def section(text, heading):
    found = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return found[1].strip() if found else ""


def check_title(text):
    head = text.split("### Abstract")[0]
    field = dict(re.findall(r"^\*\*([\w ]+):\*\* (.+)$", head, re.M))
    authors = [re.sub(r"\s*\(.*?\)", "", name).strip() for name in field.get("Author", "").split(";")]
    parts = [part.strip() for part in field.get("Affiliation", "").split(",")]
    email = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", field.get("Corresponding author", ""))
    street = any(re.search(r"\d", part) for part in parts)
    return [
        verdict(
            "JSS-TITLE-1",
            [f"no given and family name: '{name}'" for name in authors if len(name.split()) < 2],
            f"{len(authors)} author",
        ),
        verdict(
            "JSS-TITLE-2",
            [] if len(parts) >= 3 and all(parts) else ["the affiliation needs a name, a city and a country"],
            f"country: {parts[-1]}",
        ),
        verdict("JSS-TITLE-3", [] if email else ["no email of the corresponding author"], "email present"),
        verdict("JSS-TITLE-4", [] if street else ["no street or postcode"], "postal address present", "WARN"),
    ]


def check_abstract(text):
    found = re.search(r"^#+ ([^\n]*Abstract)\n(.*?)(?=^#)", text, re.M | re.S)
    if not found:
        return [Result(f"JSS-ABS-{n}", "FAIL", "no abstract") for n in (1, 2, 3, 4)]
    heading, body = found.groups()
    count = len(body.split())
    cited = [name for name, _ in citations(body)[0]]
    short = sorted(set(re.findall(r"\b[A-Z][A-Z0-9]+s?\b", plain(body))))
    return [
        verdict("JSS-ABS-1", [f"{count} words"] if count > 250 else [], f"{count} words"),
        verdict("JSS-ABS-2", [f"cites {name}" for name in cited], "no citation"),
        verdict("JSS-ABS-3", [f"review: {', '.join(short)}"] if short else [], "no abbreviation", "WARN"),
        verdict("JSS-ABS-4", [f"heading '{heading}'"] if heading != "Abstract" else [], "no number"),
    ]


def check_keywords(text):
    found = re.search(r"^\*\*Keywords:\*\* (.+)$", text, re.M)
    words = [word.strip() for word in found[1].split(";")] if found else []
    joined = [f"'{word}'" for word in words if re.search(r" (and|of) ", word)]
    return [
        verdict("JSS-KEY-1", [] if 1 <= len(words) <= 7 else [f"{len(words)} keywords"], f"{len(words)}"),
        verdict("JSS-KEY-2", joined, "none has 'and' or 'of'"),
    ]


def check_highlights(text):
    found = re.search(r"^\*\*Highlights\*\*\n(.*?)^\*\*Keywords", text, re.M | re.S)
    lines = re.findall(r"^- (.+)$", found[1], re.M) if found else []
    problems = [] if 3 <= len(lines) <= 5 else [f"{len(lines)} highlights"]
    problems += [f"{len(line)} characters: '{line}'" for line in lines if len(line) > 85]
    longest = max(map(len, lines), default=0)
    return [verdict("JSS-HL-1", problems, f"{len(lines)} highlights, the longest has {longest} characters")]


def check_sections(text, supplement):
    heads = re.findall(r"^(#+) (.+)$", text, re.M)
    problems, main, sub = [], 0, 0
    for marks, head in heads:
        number = re.match(r"(\d+(?:\.\d+)*)\. ", head)
        if marks == "##" and number:
            main, sub = main + 1, 0
            if number[1] != str(main):
                problems.append(f"'{head}' should be {main}")
        elif marks == "###" and number:
            sub += 1
            if number[1] != f"{main}.{sub}":
                problems.append(f"'{head}' should be {main}.{sub}")
        elif marks == "###" and head != "Abstract":
            problems.append(f"'{head}' has no number")
    known = {m[1] for _, head in heads if (m := re.match(r"(\d+(?:\.\d+)*)\. ", head))}
    letters = [m[1] for _, head in heads if (m := re.match(r"Appendix (\w+)\. ", head))]
    both = text + supplement
    lost = [f"Section {n}" for n in numbers(both, "Section", r"\d+(?:\.\d+)*") if n not in known]
    lost += [f"Appendix {n}" for n in numbers(both, "Appendix", r"[A-Z]") if n not in letters]
    wrong = [] if letters == [chr(65 + i) for i in range(len(letters))] else [f"appendices {letters}"]
    for letter, body in re.findall(r"^## Appendix (\w)\. .*?\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        for kind, label in labels(body):
            if not label.startswith(letter + "."):
                wrong.append(f"{kind} {label} is in Appendix {letter}")
    return [
        verdict("JSS-SEC-1", problems, f"{main} sections in order"),
        verdict("JSS-SEC-2", lost, "every section and appendix named exists"),
        verdict("JSS-APP-1", wrong, f"appendices {', '.join(letters)}"),
    ]


# Tables and figures

LABEL = r"(?:S\d+|[A-Z]\.\d+|\d+)"


def labels(text):
    """Return the kind and the number of each caption, in order."""
    return re.findall(rf"^\*\*(Table|Figure) ({LABEL})\. ", text, re.M)


def numbers(text, kind, one):
    """Return the numbers that the text names after a word, also in lists and ranges, in order."""
    plural = {"Appendix": "Appendi(?:x|ces)", "Figure": r"(?:Figures?|Figs?\.)"}.get(kind, kind + "s?")
    found = []
    for listed in re.findall(rf"\b{plural} ({one}(?:(?:, | and |, and | to |–){one})*)(?!\w)", text):
        for first, last in re.findall(rf"({one})(?:(?:–| to )({one}))?", listed):
            found.append(first)
            if last:
                stem = re.match(r"\D*(?:\d+\.)*", first)[0]
                start, stop = int(first[len(stem) :]), int(last.removeprefix(stem))
                found += [f"{stem}{n}" for n in range(start + 1, stop + 1)]
    return found


def uncited(text, kind, wanted):
    """Return the labels that no paragraph names, apart from their own caption."""
    parts = re.split(r"\n\s*\n", text)
    missing = []
    for label in wanted:
        own = f"**{kind} {label}. "
        if not any(label in numbers(part, kind, LABEL) for part in parts if not part.startswith(own)):
            missing.append(f"{kind} {label}")
    return missing


def out_of_order(found):
    """Compare the labels with 1, 2, 3 in each series: main text, each appendix and the supplement."""
    series = defaultdict(list)
    for label in found:
        stem = re.match(r"S|[A-Z]\.|", label)[0]
        series[stem].append(label)
    return [
        f"{', '.join(got)}"
        for stem, got in series.items()
        if got != [f"{stem}{n}" for n in range(1, len(got) + 1)]
    ]


def check_tables(text, supplement):
    both = text + "\n\n" + supplement
    found = [label for kind, label in labels(text) + labels(supplement) if kind == "Table"]
    parts = re.split(r"\n\s*\n", both)
    bare = [
        block.splitlines()[0][:60]
        for before, block in zip(["", *parts], parts, strict=False)
        if block.startswith("|") and not re.match(rf"\*\*Table {LABEL}\. ", before)
    ]
    images = re.findall(r"!\[[^\]]*\]\([^)]*table[^)]*\)", both, re.I)
    return [
        verdict(
            "JSS-TAB-1",
            # The supplement is a file of its own, so it does not count for the tables of the paper.
            uncited(text, "Table", [label for label in found if not label.startswith("S")])
            + uncited(both, "Table", [label for label in found if label.startswith("S")]),
            f"all {len(found)} tables are cited",
        ),
        verdict("JSS-TAB-2", out_of_order(found), "numbered in order"),
        verdict("JSS-TAB-3", [f"no caption: {line}" for line in bare], "every table has a caption"),
        verdict("JSS-TAB-4", images, "all tables are text"),
    ]


def check_figures(text, supplement):
    both = text + "\n\n" + supplement
    found = [label for kind, label in labels(text) + labels(supplement) if kind == "Figure"]
    parts = re.split(r"\n\s*\n", both)
    bare = [
        part
        for part, after in zip(parts, [*parts[1:], ""], strict=True)
        if part.startswith("![") and not re.match(rf"\*\*Figure {LABEL}\. ", after)
    ]
    return [
        verdict("JSS-FIG-1", uncited(both, "Figure", found), f"all {len(found)} figures are cited"),
        verdict("JSS-FIG-2", out_of_order(found), "numbered in order"),
        verdict("JSS-FIG-5", [f"no caption: {image}" for image in bare], "every figure has a caption"),
    ]


def check_supplement(text, supplement):
    parts = re.findall(r"^## (S\d+)\. ", supplement, re.M)
    named = numbers(text, "Supplement", r"S\d+")
    lost = [f"Supplement {part} is not cited in the manuscript" for part in parts if part not in named]
    return [verdict("JSS-SUP-1", lost, f"S1 to S{len(parts)} are cited in the manuscript")]


# References


@dataclass(frozen=True)
class Entry:
    authors: tuple[tuple[str, str], ...]
    year: str
    rest: str

    @property
    def name(self):
        """The name as the text cites it."""
        first = self.authors[0][0]
        if len(self.authors) == 1:
            return first
        return f"{first} et al." if len(self.authors) > 2 else f"{first} and {self.authors[1][0]}"

    @property
    def order(self):
        return tuple((fold(last), fold(given)) for last, given in self.authors), self.year


def fold(text):
    kept = unicodedata.normalize("NFKD", text)
    return "".join(sign for sign in kept if not unicodedata.combining(sign)).casefold()


def references(text):
    """Return the entries of the list, and the lines without the shape 'Authors, year. Title. Rest.'"""
    entries, odd = [], []
    for line in filter(None, map(str.strip, re.split(r"\n\s*\n", section(text, "References")))):
        found = re.fullmatch(r"(.+?), (\d{4}[a-z]?)\. (.+\.)", line, re.S)
        if not found:
            odd.append(line)
            continue
        names, year, rest = found.groups()
        people = re.findall(r"([^,]+), ((?:-?[A-Z]\.)+)(?:, |$)", names)
        if people and ", ".join(f"{last}, {given}" for last, given in people) != names:
            odd.append(line)
            continue
        entries.append(Entry(tuple(people) or ((names, ""),), year, rest))
    return entries, odd


SURNAME = r"[A-ZÀ-Þ][\w’'-]+"
YEARS = r"(\d{4}[a-z]?(?:, \d{4}[a-z]?)*)"


def citations(text):
    """Return each citation as (name, year), and each bracket with a year that is not understood."""
    text = plain(text)
    found, odd = [], []
    names = rf"({SURNAME}(?: et al\.| and {SURNAME})?)"
    for name, years in re.findall(rf"{names} \({YEARS}\)", text):
        found += [(name, year) for year in years.split(", ")]
    # The year of such a citation is alone in its bracket, so the next pattern does not see it.
    for inside in re.findall(r"\(([^()]*\b(?:19|20)\d\d[a-z]?)\)", text):
        if re.fullmatch(YEARS, inside):
            continue
        for part in inside.split("; "):
            match = re.fullmatch(rf"(?:see |e\.g\., )?((?:{SURNAME} )*{names}), {YEARS}", part)
            if match:
                found += [(match[1], year) for year in match[3].split(", ")]
            else:
                odd.append(part)
    for name, years in re.findall(rf"(\S+) \({YEARS}\)", text):
        if not re.fullmatch(rf"{SURNAME}|al\.", name):
            odd.append(f"{name} ({years})")
    return found, odd


def check_references(text, supplement):
    entries, odd = references(text)
    cited, unread = citations(without(text, "References") + "\n" + supplement)
    exact = {(entry.name, entry.year) for entry in entries}
    used = set(cited) & exact
    lost, form = [], []
    for name, year in sorted(set(cited) - exact):
        start = fold(re.split(r" et al\.| and ", name)[0].split()[-1])
        # The first author and the year fit an entry, so only the form of the name is wrong.
        near = {
            (entry.name, entry.year)
            for entry in entries
            if entry.year == year and fold(entry.authors[0][0].split()[-1]) == start
        }
        used |= near
        if near:
            form.append(f"'{name}, {year}' should be '{sorted(near)[0][0]}, {year}'")
        else:
            lost.append(f"{name}, {year}")
    idle = [f"{entry.name}, {entry.year}" for entry in entries if (entry.name, entry.year) not in used]
    right = sorted(entries, key=lambda entry: entry.order)
    moved = [f"{a.name}, {a.year}" for a, b in zip(entries, right, strict=True) if a != b]
    suffix = []
    groups = defaultdict(list)
    for entry in entries:
        groups[entry.authors, entry.year[:4]].append(entry.year[4:])
    for (authors, year), got in groups.items():
        wanted = [""] if len(got) == 1 else [chr(97 + i) for i in range(len(got))]
        if sorted(got) != wanted:
            suffix.append(f"{authors[0][0]}, {year}: {got}")
    same = Counter((entry.name, entry.year) for entry in entries)
    twice = [f"{k} entries read '{name}, {year}'" for (name, year), k in same.items() if k > 1]
    preprints, web, plainly, unregistered = [], [], [], []
    count = 0
    for entry in entries:
        label = f"{entry.name}, {entry.year}"
        doi = re.search(r"https://doi\.org/10\.\d+/\S+", entry.rest)
        server = re.search(r"preprint|arXiv|SSRN|bioRxiv", entry.rest, re.I)
        if server:
            count += 1
            if not doi:
                known = re.search(r"arXiv:(\d{4}\.\d{5})", entry.rest)
                hint = f": add https://doi.org/10.48550/arXiv.{known[1]}" if known else ""
                preprints.append(f"{label} has no DOI{hint}")
        elif "http" in entry.rest and not doi:
            if not re.search(r"\(accessed \d{1,2} \w+ \d{4}\)", entry.rest):
                web.append(f"{label} has no access date")
        elif not doi and any(entry.rest.startswith(title + ".") for title in NO_DOI):
            unregistered.append(f"{label}: no DOI registered")
        elif not doi:
            plainly.append(f"{label} has no DOI")
    return [
        verdict("JSS-REF-1", lost, f"{len(set(cited))} different citations, all in the list"),
        verdict("JSS-REF-2", idle, f"all {len(entries)} entries are cited"),
        verdict("JSS-REF-3", form + [f"not understood: {part}" for part in unread], "author-year form"),
        verdict("JSS-REF-4", [f"out of order: {name}" for name in moved], "alphabetical, then by year"),
        verdict("JSS-REF-5", suffix + twice, "letters after the year where needed"),
        verdict("JSS-REF-6", preprints, f"{count} preprints have a DOI"),
        verdict("JSS-REF-7", web, "web references have an access date"),
        verdict(
            "JSS-REF-8", [f"another shape: {line[:70]}" for line in odd], "every entry has the same shape"
        ),
        verdict(
            "JSS-REF-9",
            plainly,
            "; ".join(["every article and book with a registered DOI has it", *unregistered]),
            "WARN",
        ),
    ]


# Declarations and wording


def check_declarations(text):
    order = [head for head in re.findall(r"^## (.+)$", text, re.M)]
    body = section(text, "Declarations")
    parts = dict(re.findall(r"^\*\*(.+?)\.?\*\* (.+)$", body, re.M))
    before = "References" in order and "Declarations" in order[: order.index("References")]
    credit = next((v for k, v in parts.items() if k.startswith("CRediT")), "")
    roles = [role.strip(" .") for role in credit.partition(":")[2].split(",") if role.strip(" .")]
    strange = [f"'{role}' is not a CRediT role" for role in roles if role not in ROLES]
    interest = next((v for k, v in parts.items() if "competing interest" in k), "")
    funding = parts.get("Funding", "")
    data = next((v for k, v in parts.items() if k.startswith("Data")), "")
    ai = AI_HEADING in parts or AI_HEADING in order
    problems = [] if ai else ["the exact heading is missing"]
    problems += [] if before or AI_HEADING in order else ["it is not before the reference list"]
    thanks = next((head for head in order if head.lower().startswith("acknowledg")), None)
    late = thanks and order[order.index(thanks) + 1 : order.index(thanks) + 2] != ["References"]
    inline = any(k.lower().startswith("acknowledg") for k in parts)
    own = AI_HEADING in order
    dec4 = verdict("JSS-DEC-4", problems, "exact heading, before the reference list")
    if not problems and not own:
        dec4 = Result(
            "JSS-DEC-4",
            "WARN",
            "exact heading, before the reference list, but as a paragraph of Declarations. "
            "The guide says 'in a new section'",
        )
    return [
        verdict("JSS-DEC-1", strange if roles else ["no CRediT statement"], f"{len(roles)} CRediT roles"),
        verdict("JSS-DEC-2", [] if interest else ["no declaration"], "present"),
        verdict("JSS-DEC-3", [] if NO_FUNDING in funding else ["not the exact sentence"], "exact sentence"),
        dec4,
        verdict(
            "JSS-DEC-5",
            ["the acknowledgements are not a section directly before the references"]
            if late or inline
            else [],
            "acknowledgements directly before the references" if thanks else "no acknowledgements",
        ),
        verdict(
            "JSS-DATA-1",
            [] if re.search(r"https?://\S+", data) else ["no data statement with a link"],
            "data statement with a link",
        ),
    ]


def check_marks(text, letter):
    struck = re.findall(r"~~.+?~~|<u>.+?</u>|<s>.+?</s>", text)
    left = re.findall(OPEN, text)
    fill = re.findall(OPEN, letter)
    return [
        verdict("JSS-FILE-2", struck, "no strikethrough or underline"),
        verdict("REPO-OPEN-1", [f"{n} × {item}" for item, n in Counter(left).items()], "no open item"),
        verdict("REPO-OPEN-2", [f"{n} × {item}" for item, n in Counter(fill).items()], "none", "MANUAL"),
    ]


def check_spelling(text, supplement):
    """Warn if words of both varieties occur. A quote or a name can be right, so a person decides."""
    prose = plain(without(text, "References") + "\n" + supplement)
    words = Counter(word.lower() for word in re.findall(r"[A-Za-z]+", prose))
    seen = {"UK": Counter(), "US": Counter()}
    mixed = []
    for british, american in SPELLINGS:
        found = {}
        # "analyses" is also the plural of a noun, in both varieties. "catalog" also starts "catalogue".
        for variety, stem, other in [("UK", british, american), ("US", american, british)]:
            found[variety] = {
                w: n
                for w, n in words.items()
                if w != "analyses"
                and w.startswith(stem)
                and not (other.startswith(stem) and w.startswith(other))
            }
            seen[variety].update(found[variety])
        if found["UK"] and found["US"]:
            mixed.append(f"both {british} and {american}")
    for word in words:
        # -ize is also right in British English, so only a word with both forms counts.
        match = re.fullmatch(r"(\w{3,})is(e|ed|es|ing|ation|ations)", word)
        if match and (other := f"{match[1]}iz{match[2]}") in words:
            mixed.append(f"both {word} and {other}")
    if seen["UK"] and seen["US"]:
        shown = [f"{v}: " + ", ".join(f"{w} {n}" for w, n in sorted(seen[v].items())) for v in seen]
        mixed += shown
    return [verdict("REPO-SPELL-1", mixed, "one spelling variety", "WARN")]


# The map of the recomputed numbers


def coverage(text):
    """Return (kind, number) -> (status, tests) from the rows of coverage.md."""
    found = {}
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        match = re.fullmatch(rf"(Table|Figure) ({LABEL})", cells[0])
        if match:
            found[match[1], match[2]] = (cells[1], re.findall(r"`(\w+\.py)::(\w+)`", line))
    return found


def check_coverage(text, supplement, notes, tests=ROOT / "tests"):
    found, wanted = coverage(notes), labels(text) + labels(supplement)
    problems = [f"{kind} {label} has no entry" for kind, label in wanted if (kind, label) not in found]
    problems += [f"{kind} {label} does not exist" for kind, label in found if (kind, label) not in wanted]
    for (kind, label), (status, names) in found.items():
        if status not in ("recomputed", "partly", "not recomputed"):
            problems.append(f"{kind} {label} has an unknown status")
        if status != "not recomputed" and not names:
            problems.append(f"{kind} {label} names no test")
        for file, name in names:
            path = tests / file
            if not path.exists() or f"def {name}(" not in path.read_text(encoding="utf-8"):
                problems.append(f"{kind} {label}: no test {file}::{name}")
    count = Counter(status for status, _ in found.values())
    shown = ", ".join(f"{count[s]} {s}" for s in ("recomputed", "partly", "not recomputed"))
    return [verdict("REPO-DATA-1", problems, shown)]


# The built files


def check_tex(tex):
    tables = re.findall(r"\\begin\{(?:tabular|longtable)\}(.*?)\\end\{(?:tabular|longtable)\}", tex, re.S)
    problems = []
    for body in tables:
        shape = body.splitlines()[0]
        if "|" in shape or r"\vline" in body:
            problems.append("a table has a vertical rule")
        if re.search(r"\\(cell|row|column)color", body):
            problems.append("a table has shading")
        if r"\includegraphics" in body:
            problems.append("a table holds an image")
    return [verdict("JSS-TAB-5", problems, f"{len(tables)} tables without vertical rules or shading")]


def check_log(log):
    lost = re.findall(r"(?:Reference|Citation) [`'].+?' .*?undefined|Missing character.*", log)
    boxes = [
        (float(m[1]), m[0])
        for m in re.finditer(r"^Overfull \\[hv]box \(([\d.]+)pt too (?:wide|high)\).*", log, re.M)
    ]
    worst = [line for size, line in boxes if size > WIDE]
    small = [line for size, line in boxes if size <= WIDE]
    return [
        verdict("REPO-TEX-1", lost, "no undefined reference and no missing character"),
        verdict("REPO-TEX-2", worst, "")
        if worst
        else verdict("REPO-TEX-2", small, "no box is too wide", "WARN"),
    ]


def loose_fonts(listing):
    """Return the fonts that pdffonts reports as not embedded."""
    out = []
    for line in listing.splitlines()[2:]:
        flags = re.search(r"\s(yes|no)\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$", line)
        if flags is None or flags[1] == "no":
            out.append(line.split()[0])
    return out


def check_info(info, title, author):
    field = {key: value.strip() for key, _, value in (line.partition(":") for line in info.splitlines())}
    pages = int(field["Pages"])
    problems = [] if field.get("Title") == title else [f"title '{field.get('Title', '')}'"]
    problems += [] if field.get("Author") == author else [f"author '{field.get('Author', '')}'"]
    return [
        verdict("JSS-LEN-1", [f"{pages} pages"] if pages >= PAGE_LIMIT else [], f"{pages} pages"),
        verdict("REPO-PDF-2", problems, "title and author are set"),
    ]


def run(tool, *arguments):
    return subprocess.run([tool, *map(str, arguments)], capture_output=True, check=True, text=True).stdout


def check_build(text, build=BUILD, sources=()):
    """Check the files of paper/build_pdf.py. Without a build only the missing files fail."""
    tex, pdf = (build / f"latex/manuscript.{ending}" for ending in ("tex", "pdf"))
    log = pdf.with_suffix(".log")
    lost = [path.name for path in (tex, pdf) if not path.exists()]
    out = [verdict("JSS-FILE-1", [f"no {name}. Run paper/build_pdf.py" for name in lost], "both exist")]
    lists = [p.name for p in build.glob("*highlights*") if p.suffix != ".pdf"] if build.exists() else []
    out.append(verdict("JSS-HL-2", [] if lists else ["no highlights file"], ", ".join(lists)))
    drawn = [label for kind, label in labels(text) if kind == "Figure"]
    figures = [build / f"figures/Figure_{label}.pdf" for label in drawn]
    absent = [path.name for path in figures if not path.exists()]
    out.append(
        verdict("JSS-FIG-3", [f"no {n}" for n in absent], ", ".join(path.name for path in figures) or "none")
    )

    def skip(why, *rules):
        out.extend(Result(rule, "SKIP", why) for rule in rules)

    if tex.exists():
        out += check_tex(tex.read_text(encoding="utf-8"))
    else:
        skip("no .tex file", "JSS-TAB-5")
    if log.exists():
        out += check_log(log.read_text(encoding="utf-8", errors="replace"))
    else:
        skip("no LaTeX log", "REPO-TEX-1", "REPO-TEX-2")
    made = [path for path in (tex, pdf, *figures) if path.exists()]
    if lost:
        skip("no PDF", "REPO-BUILD-1", "JSS-LEN-1", "REPO-PDF-1", "REPO-PDF-2", "REPO-PDF-3")
    else:
        oldest = min(path.stat().st_mtime for path in made)
        newer = [f"{path.name} is newer" for path in sources if path.stat().st_mtime > oldest]
        out.append(verdict("REPO-BUILD-1", newer, "the build is newer than its sources"))
        if shutil.which("pdfinfo"):
            author = re.search(r"^\*\*Author:\*\* (.+?)(?: \(|$)", text, re.M)[1]
            out += check_info(run("pdfinfo", pdf), text.splitlines()[0].removeprefix("# "), author)
        else:
            skip("no pdfinfo", "JSS-LEN-1", "REPO-PDF-2")
        if shutil.which("pdffonts"):
            out.append(verdict("REPO-PDF-1", loose_fonts(run("pdffonts", pdf)), "all fonts are embedded"))
        else:
            skip("no pdffonts", "REPO-PDF-1")
        if shutil.which("pdftotext"):
            marks = run("pdftotext", pdf, "-").count("??")
            out.append(verdict("REPO-PDF-3", [f"{marks} × ??"] if marks else [], "no ??"))
        else:
            skip("no pdftotext", "REPO-PDF-3")
    if absent or not shutil.which("pdffonts"):
        skip("no figure file or no pdffonts", "JSS-FIG-4")
    else:
        loose = [f"{p.name}: {font}" for p in figures for font in loose_fonts(run("pdffonts", p))]
        out.append(verdict("JSS-FIG-4", loose, "vector PDF, all fonts are embedded"))
    return out


# The report


def rules(text):
    """Return ID -> (rule, way of checking) from the tables of jss-rules.md, in order."""
    rows = re.findall(r"^\| ((?:JSS|REPO)-[A-Z]+-\d+) \| (.+) \| (\w+) \|$", text, re.M)
    if len({row[0] for row in rows}) != len(rows):
        raise ValueError("a rule ID occurs twice")
    return {rule: (words, way) for rule, words, way in rows}


def check_text(text, supplement, letter, notes):
    """Return the results that need only the text."""
    return [
        *check_title(text),
        *check_abstract(text),
        *check_keywords(text),
        *check_highlights(text),
        *check_sections(text, supplement),
        *check_tables(text, supplement),
        *check_figures(text, supplement),
        *check_supplement(text, supplement),
        *check_references(text, supplement),
        *check_declarations(text),
        *check_marks(text, letter),
        *check_spelling(text, supplement),
        *check_coverage(text, supplement, notes),
    ]


def load():
    names = ["manuscript.md", "supplement.md", "cover-letter.md", "journal/coverage.md"]
    return [(HERE / name).read_text(encoding="utf-8") for name in names]


def report(results, known):
    """Return one line per rule in the order of the rules file. A rule for a person is MANUAL."""
    found = {result.rule: result for result in results}
    wanted = {rule for rule, (_, way) in known.items() if way == "auto"}
    if len(found) != len(results) or found.keys() != wanted:
        raise ValueError(f"rules and checks differ: {sorted(found.keys() ^ wanted)}")
    return [
        found.get(rule) or Result(rule, "MANUAL", f"{way}: {words}") for rule, (words, way) in known.items()
    ]


def main():
    texts = load()
    sources = [HERE / name for name in ("manuscript.md", "figures/figure-1.svg", "build_pdf.py")]
    sources += [HERE / "latex/template.tex", HERE / "latex/filter.lua"]
    results = check_text(*texts) + check_build(texts[0], BUILD, sources)
    lines = report(results, rules((HERE / "journal/jss-rules.md").read_text(encoding="utf-8")))
    print("\n".join(map(str, lines)))
    count = Counter(line.status for line in lines)
    print("\n" + ", ".join(f"{count[s]} {s}" for s in ("PASS", "FAIL", "WARN", "SKIP", "MANUAL")))
    return int(count["FAIL"] > 0)


if __name__ == "__main__":
    sys.exit(main())
