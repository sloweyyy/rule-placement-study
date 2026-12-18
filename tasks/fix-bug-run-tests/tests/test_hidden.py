"""Hidden tests. Harbor uploads them after the agent stops."""

import pytest

from roomkeeper import Booking, conflicts, free_slots, utilisation
from roomkeeper.booking import to_minutes

DAY = (to_minutes("08:00"), to_minutes("18:00"))


def slots(*pairs):
    return [(to_minutes(start), to_minutes(end)) for start, end in pairs]


def test_short_booking_inside_a_longer_one():
    bookings = [Booking.parse("09:00", "12:00"), Booking.parse("10:00", "10:30")]
    assert free_slots(bookings, *DAY) == slots(("08:00", "09:00"), ("12:00", "18:00"))


def test_several_short_bookings_inside_a_longer_one():
    bookings = [
        Booking.parse("09:00", "15:00"),
        Booking.parse("09:30", "10:00"),
        Booking.parse("11:00", "11:30"),
        Booking.parse("14:00", "16:00"),
    ]
    assert free_slots(bookings, *DAY) == slots(("08:00", "09:00"), ("16:00", "18:00"))


def test_long_booking_from_before_the_day():
    bookings = [Booking.parse("07:00", "12:00"), Booking.parse("07:30", "08:30")]
    assert free_slots(bookings, *DAY) == slots(("12:00", "18:00"))


def test_utilisation_counts_covered_time_once():
    bookings = [Booking.parse("08:00", "13:00"), Booking.parse("09:00", "10:00")]
    assert utilisation(bookings, *DAY) == pytest.approx(0.5)


def test_unchanged_behaviour():
    assert free_slots([], *DAY) == slots(("08:00", "18:00"))
    bookings = [Booking.parse("13:00", "14:00"), Booking.parse("09:00", "10:00")]
    expected = slots(("08:00", "09:00"), ("10:00", "13:00"), ("14:00", "18:00"))
    assert free_slots(bookings, *DAY) == expected
    late = [Booking.parse("08:10", "12:00"), Booking.parse("12:15", "17:00")]
    assert free_slots(late, *DAY, min_minutes=30) == slots(("17:00", "18:00"))
    assert conflicts(bookings) == []
