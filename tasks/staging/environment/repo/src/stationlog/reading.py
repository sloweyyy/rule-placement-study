"""One reading of a station."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    """What the sensors said at one time. None means that a sensor gave no value."""

    station: str
    time: str
    temperature: float | None = None
    humidity: float | None = None
    wind: float | None = None
