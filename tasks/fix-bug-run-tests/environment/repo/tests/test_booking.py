import pytest

from roomkeeper.booking import Booking, to_clock, to_minutes


def test_clock_round_trip():
    assert to_minutes("09:30") == 570
    assert to_clock(570) == "09:30"


def test_rejects_a_time_outside_the_day():
    with pytest.raises(ValueError):
        to_minutes("25:00")


def test_rejects_a_booking_that_ends_before_it_starts():
    with pytest.raises(ValueError):
        Booking.parse("10:00", "09:00")
