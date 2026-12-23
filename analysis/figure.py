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
WIDTH, LEFT, PLOT, STEP = 760, 118, 200, 26
START = {"small": LEFT, "frontier": LEFT + 330}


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


def words(x, y, content, anchor="start", size=12, color=INK, weight="normal"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}">{content}</text>'
    )


def mark(x, y, arm):
    fill = "white" if arm == "hook" else MARK
    return f'<circle cx="{x:.1f}" cy="{y}" r="4.5" fill="{fill}" stroke="{MARK}" stroke-width="1.8"/>'


def draw(found):
    """Return the figure as SVG text. The two marks of a row stand one above the other, so none is hidden."""
    body = [mark(LEFT + 6, 16, "hook"), words(LEFT + 17, 20, ARMS["hook"])]
    body += [mark(LEFT + 106, 16, "hook-script"), words(LEFT + 117, 20, ARMS["hook-script"])]
    top, y, rows, last = 78, 78, [], None
    for (client, task), counts in found.items():
        if client != last:
            y += 20 if last is None else 34
            rows.append(words(12, y - 8, CLIENTS[client], weight="600"))
            last = client
        y += STEP
        middle = y - STEP // 2
        rows.append(words(LEFT - 14, middle + 4, TASKS[task], "end"))
        for panel, start in START.items():
            rows.append(f'<path d="M{start} {y}H{start + PLOT + 92}" stroke="{GRID}" stroke-width="0.6"/>')
            for arm, shift, right in [("hook", -5, 46), ("hook-script", 5, 88)]:
                done, seen = counts[panel, arm]
                if seen:
                    rows.append(mark(start + PLOT * done / seen, middle + shift, arm))
                label = f"{done}/{seen}" if seen else "–"
                rows.append(words(start + PLOT + right, middle + 4, label, "end", 11))
    for panel, start in START.items():
        body.append(words(start, 50, PANELS[panel], size=13, weight="600"))
        body.append(words(start + PLOT + 46, 68, "Bare", "end", 11, MUTED))
        body.append(words(start + PLOT + 88, 68, "Rule", "end", 11, MUTED))
        for percent in (0, 50, 100):
            x = start + PLOT * percent // 100
            body.append(f'<path d="M{x} {top}V{y + 4}" stroke="{GRID}" stroke-width="1"/>')
            body.append(words(x, y + 19, f"{percent}%", "middle", 11, MUTED))
    body.append(words(LEFT, y + 40, "Compliant completion among trials with a denial", color=MUTED))
    height = y + 52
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
