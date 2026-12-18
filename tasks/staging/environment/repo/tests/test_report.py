from pathlib import Path

from stationlog import Reading, summarise
from stationlog.parser import read_file
from stationlog.report import render

EXAMPLE = Path(__file__).parent.parent / "examples/day.csv"


def test_example():
    harbour, _ = (render(summary) for summary in summarise(read_file(EXAMPLE)))
    assert harbour.splitlines() == [
        "harbour",
        "  temperature  4.1 to 9.8 C, mean 7.0 C",
        "  humidity     71 %",
    ]


def test_frost_warning():
    (summary,) = summarise([Reading("a", "06:00", -0.5)])
    assert render(summary).endswith("frost")


def test_fahrenheit():
    (summary,) = summarise([Reading("a", "06:00", 10.0)])
    assert "50.0 to 50.0 F" in render(summary, fahrenheit=True)
