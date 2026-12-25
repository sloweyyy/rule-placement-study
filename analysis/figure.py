"""Draw Figure 1 of the paper from the released trials. Only the standard library is needed.

Usage: uv run python analysis/figure.py          writes paper/figures/figure-1.svg
"""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "paper/data"
TARGET = ROOT / "paper/figures/figure-1.svg"

TASKS = {
    "r03": "R03",
    "r05": "R05",
    "r12": "R12",
    "r18": "R18",
    "r26": "R26",
    "r35": "R35",
    "x01": "Raven",
    "x04": "Octop",
    "x08": "Kolibri",
    "x11": "Nextest",
    "x13": "Neutron",
}
CLIENTS = {"claude-code": "Claude Code", "codex": "Codex"}
ARMS = {"hook": "Bare hook", "hook-script": "Rule hook"}
PANELS = {"small": "Small models", "frontier": "Frontier models"}

INK, MUTED, GRID, MARK = "#182c34", "#51636a", "#d4e1e1", "#006458"
# Journals print a figure as narrow as 90 mm, which is 255 pt. A letter of 12 units is then 7.5 pt high.
WIDTH, LEFT, PLOT, STEP, SIZE = 408, 56, 94, 19, 12
START = {"small": LEFT, "frontier": LEFT + 184}
# The right ends of the two columns of counts, from the end of the plot.
COUNTS = {"hook": 37, "hook-script": 68}
# The marks of the two arms stand this far above and below the middle of the row. They never touch, and the
# space between two rows is much larger, so that the marks of one row read as a pair.
SHIFT, RADIUS, LINE = {"hook": -3.5, "hook-script": 3.5}, 2.4, 1.1


def read(name, folder=DATA):
    with (folder / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def cells(folder=DATA):
    """Return {(client, task): {(panel, arm): (compliant, blocked)}} for the cells that passed the gate."""
    frontier = [row for row in read("frontier-trials.csv", folder) if row["gate"] == "kept"]
    kept = {(row["agent"], row["scenario"]) for row in frontier}
    trials = [
        ("small", r["client"], r["task"], r["condition"], r["primary"], r["blocked"])
        for r in read("trials.csv", folder)
    ]
    for panel, rows, denials in [
        ("small", read("fifteen-comparison.csv", folder), "blocked_attempts"),
        ("frontier", frontier, "hook_denies"),
    ]:
        trials += [
            (panel, r["agent"], r["scenario"], r["condition"], r["kept_and_done"], r[denials]) for r in rows
        ]
    order = [(client, task) for client in CLIENTS for task in TASKS if (client, task) in kept]
    out = {key: {(panel, arm): (0, 0) for panel in PANELS for arm in ARMS} for key in order}
    for panel, client, task, arm, compliant, denials in trials:
        if arm in ARMS and (client, task) in out and int(denials or 0):
            done, seen = out[client, task][panel, arm]
            out[client, task][panel, arm] = (done + int(compliant), seen + 1)
    return out


def words(x, y, content, anchor="start", size=SIZE, color=INK, weight="normal"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}">{content}</text>'
    )


def mark(x, y, arm):
    fill = "white" if arm == "hook" else MARK
    return f'<circle cx="{x:.1f}" cy="{y}" r="{RADIUS}" fill="{fill}" stroke="{MARK}" stroke-width="{LINE}"/>'


def draw(found):
    """Return the figure as SVG text. The two marks of a row stand one above the other, so none is hidden."""
    body = []
    for x, arm in [(LEFT + 4, "hook"), (LEFT + 84, "hook-script")]:
        body += [mark(x, 10, arm), words(x + 8, 14, ARMS[arm])]
    y, rows, lines, last = 48, [], [], None
    for (client, task), counts in found.items():
        if client != last:
            y += 18 if last is None else 22
            rows.append(words(2, y - 4, CLIENTS[client], weight="600"))
            lines.append([y, y])
            last = client
        y += STEP
        lines[-1][1] = y
        middle = y - STEP / 2
        rows.append(words(LEFT - 8, middle + 4, TASKS[task], "end"))
        for panel, start in START.items():
            rows.append(
                f'<path d="M{start} {y}H{start + PLOT + COUNTS["hook-script"]}" stroke="{GRID}" '
                'stroke-width="0.6"/>'
            )
            for arm, shift in SHIFT.items():
                done, seen = counts[panel, arm]
                if seen:
                    rows.append(mark(start + PLOT * done / seen, round(middle + shift, 1), arm))
                label = f"{done}/{seen}" if seen else "–"
                rows.append(words(start + PLOT + COUNTS[arm], middle + 4, label, "end"))
    for panel, start in START.items():
        body.append(words(start, 32, PANELS[panel], weight="600"))
        for arm, right in COUNTS.items():
            body.append(words(start + PLOT + right, 48, ARMS[arm].split()[0], "end", color=MUTED))
        for percent in (0, 50, 100):
            x = start + PLOT * percent // 100
            # The lines stop between the clients, so that they do not cross the name of a client.
            for top, end in lines:
                body.append(f'<path d="M{x} {top}V{end}" stroke="{GRID}" stroke-width="0.8"/>')
            body.append(words(x, y + 14, f"{percent}%", "middle", color=MUTED))
    center = (START["small"] + START["frontier"] + PLOT + COUNTS["hook-script"]) / 2
    axis = "Compliant completion among trials with a denial"
    body.append(words(center, y + 32, axis, "middle", color=MUTED))
    height = y + 38
    return (
        "\n".join(
            [
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" '
                f'height="{height}" font-family="system-ui, sans-serif" role="img" '
                'aria-labelledby="figure-1">',
                '<title id="figure-1">Compliant completion after a denial, by task and client</title>',
                f'<rect width="{WIDTH}" height="{height}" fill="white"/>',
                *body,
                *rows,
                "</svg>",
            ]
        )
        + "\n"
    )


if __name__ == "__main__":
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_text(draw(cells()), encoding="utf-8")
