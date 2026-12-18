import pytest

from roomkeeper import Booking, conflicts, free_slots, utilisation
from roomkeeper.booking import to_minutes

DAY = (to_minutes("08:00"), to_minutes("18:00"))


def slots(*pairs):
    return [(to_minutes(start), to_minutes(end)) for start, end in pairs]


def test_an_empty_day_is_free():
    assert free_slots([], *DAY) == slots(("08:00", "18:00"))


def test_gaps_between_bookings():
    bookings = [Booking.parse("13:00", "14:00"), Booking.parse("09:00", "10:00")]
    expected = slots(("08:00", "09:00"), ("10:00", "13:00"), ("14:00", "18:00"))
    assert free_slots(bookings, *DAY) == expected


def test_back_to_back_bookings_leave_no_gap():
    bookings = [Booking.parse("08:00", "12:00"), Booking.parse("12:00", "18:00")]
    assert free_slots(bookings, *DAY) == []


def test_short_gaps_are_left_out():
    bookings = [Booking.parse("08:10", "12:00"), Booking.parse("12:15", "17:00")]
    assert free_slots(bookings, *DAY, min_minutes=30) == slots(("17:00", "18:00"))


def test_conflicts():
    first = Booking.parse("09:00", "10:00")
    second = Booking.parse("09:30", "11:00")
    third = Booking.parse("11:00", "12:00")
    assert conflicts([third, second, first]) == [(first, second)]


def test_utilisation():
    assert utilisation([Booking.parse("08:00", "13:00")], *DAY) == pytest.approx(0.5)
