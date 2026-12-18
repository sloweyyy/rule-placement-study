from stationlog.parser import parse_rows

HEADER = "station,time,temperature,humidity,wind"


def test_reads_numbers():
    (reading,) = parse_rows([HEADER, "harbour,06:00,4.1,78,3.0"])
    assert (reading.station, reading.temperature, reading.wind) == ("harbour", 4.1, 3.0)


def test_empty_field_is_no_value():
    (reading,) = parse_rows([HEADER, "harbour,06:00,,78,"])
    assert reading.temperature is None
    assert reading.wind is None
