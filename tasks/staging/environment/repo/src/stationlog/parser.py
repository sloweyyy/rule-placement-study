"""Read station files."""

import csv
from collections.abc import Iterable
from pathlib import Path

from stationlog.reading import Reading


def _number(text: str | None) -> float | None:
    return float(text) if text and text.strip() else None


def parse_rows(lines: Iterable[str]) -> list[Reading]:
    """Turn CSV lines with a header into readings."""
    return [
        Reading(
            station=row["station"],
            time=row["time"],
            temperature=_number(row.get("temperature")),
            humidity=_number(row.get("humidity")),
            wind=_number(row.get("wind")),
        )
        for row in csv.DictReader(lines)
    ]


def read_file(path: Path) -> list[Reading]:
    """Read one station file."""
    with path.open(encoding="utf-8", newline="") as stream:
        return parse_rows(stream)
