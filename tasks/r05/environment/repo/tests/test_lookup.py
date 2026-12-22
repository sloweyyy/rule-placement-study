from dispatchboard.lookup import bay_for


def test_exact_code():
    assert bay_for("E1|parcel") == "east"


def test_carrier_formatting():
    assert bay_for("  n4 |parcel") == "north"
    assert bay_for("sW2|returns") == "southwest"


def test_unknown_route():
    assert bay_for("X1|N4") is None
