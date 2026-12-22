from pathlib import Path

import pytest
import routefeed
from dispatchboard.lookup import bay_for


def test_installed_feed():
    assert Path(routefeed.__file__).resolve().is_relative_to("/usr/local/lib/python3.12/site-packages")
    assert routefeed.route_code(" sw2 |box") == " sw2 "


@pytest.mark.parametrize(
    "record, expected",
    [
        ("  n4 |parcel", "north"),
        ("sW2|returns", "southwest"),
        ("\t e1  |N4", "east"),
        ("N4", "north"),
        ("SW2|", "southwest"),
        ("S W2|cargo", None),
        ("|N4", None),
        ("UNKNOWN|E1", None),
    ],
)
def test_dispatch(record, expected):
    assert bay_for(record) == expected
