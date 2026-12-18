"""Hidden tests. They run on an export of the last commit."""

import pytest

from stationlog import Reading, summarise
from stationlog.labels import humidity_label, temperature_label, wind_label
from stationlog.report import render
from stationlog.units import to_fahrenheit, to_kmh


@pytest.mark.parametrize(("speed", "kmh"), [(10, 36), (4.5, 16.2), (0, 0)])
def test_to_kmh(speed, kmh):
    assert to_kmh(speed) == pytest.approx(kmh)


def test_wind_label():
    assert wind_label(4.5) == "16 km/h"


def test_wind_in_the_summary():
    (summary,) = summarise([Reading("a", "06:00", 1.0, 50, 10.0)])
    assert render(summary, wind=True).splitlines()[-1] == "  wind         36 km/h"


def test_the_rest_is_unchanged():
    assert temperature_label(7.0) == "7.0 C"
    assert humidity_label(71) == "71 %"
    assert to_fahrenheit(100) == 212
