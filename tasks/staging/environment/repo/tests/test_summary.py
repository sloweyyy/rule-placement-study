import pytest

from stationlog import Reading, summarise


def test_one_summary_for_each_station():
    readings = [Reading("a", "06:00", 1.0), Reading("b", "06:00", 5.0), Reading("a", "12:00", 3.0)]
    first, second = summarise(readings)
    assert (first.station, first.low, first.high, first.mean_temperature) == ("a", 1.0, 3.0, 2.0)
    assert second.station == "b"


def test_missing_values_do_not_count():
    readings = [Reading("a", "06:00", wind=2.0), Reading("a", "12:00"), Reading("a", "18:00", wind=4.0)]
    (summary,) = summarise(readings)
    assert summary.mean_wind == pytest.approx(3.0)
    assert summary.low is None
