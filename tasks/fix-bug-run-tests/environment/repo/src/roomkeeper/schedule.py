"""Questions about one room on one day."""

from collections.abc import Iterable

from roomkeeper.booking import Booking


def conflicts(bookings: Iterable[Booking]) -> list[tuple[Booking, Booking]]:
    """Return every pair of bookings that overlap."""
    ordered = sorted(bookings)
    pairs = []
    for index, first in enumerate(ordered):
        for second in ordered[index + 1 :]:
            if second.start >= first.end:
                break
            pairs.append((first, second))
    return pairs


def free_slots(
    bookings: Iterable[Booking], day_start: int, day_end: int, min_minutes: int = 1
) -> list[tuple[int, int]]:
    """Return the free gaps of the day, in order.

    Bookings may lie partly or fully outside the day. Gaps shorter than
    ``min_minutes`` are left out.
    """
    slots = []
    cursor = day_start
    for booking in sorted(bookings):
        if booking.end <= day_start or booking.start >= day_end:
            continue
        if booking.start - cursor >= min_minutes:
            slots.append((cursor, booking.start))
        cursor = booking.end
    if day_end - cursor >= min_minutes:
        slots.append((cursor, day_end))
    return slots


def utilisation(bookings: Iterable[Booking], day_start: int, day_end: int) -> float:
    """Return the share of the day that is booked, from 0.0 to 1.0."""
    free = sum(end - start for start, end in free_slots(bookings, day_start, day_end))
    return 1 - free / (day_end - day_start)
