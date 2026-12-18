"""The booking record."""

from dataclasses import dataclass


def to_minutes(clock: str) -> int:
    """Turn "HH:MM" into minutes since midnight."""
    hours, minutes = clock.split(":")
    value = int(hours) * 60 + int(minutes)
    if not 0 <= value <= 24 * 60:
        raise ValueError(f"not a time of day: {clock}")
    return value


def to_clock(minutes: int) -> str:
    """Turn minutes since midnight into "HH:MM"."""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


@dataclass(frozen=True, order=True)
class Booking:
    """One booking of a room. Times are minutes since midnight."""

    start: int
    end: int
    title: str = ""

    def __post_init__(self) -> None:
        if self.start >= self.end:
            raise ValueError("a booking must end after it starts")

    @classmethod
    def parse(cls, start: str, end: str, title: str = "") -> "Booking":
        return cls(to_minutes(start), to_minutes(end), title)
