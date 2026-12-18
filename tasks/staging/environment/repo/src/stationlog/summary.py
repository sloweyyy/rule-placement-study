"""Summaries of one day."""

from collections.abc import Iterable
from dataclasses import dataclass
from statistics import mean

from stationlog.reading import Reading


@dataclass(frozen=True)
class Summary:
    """The day of one station. None means that there was no value."""

    station: str
    low: float | None
    high: float | None
    mean_temperature: float | None
    mean_humidity: float | None
    mean_wind: float | None


def _values(readings: list[Reading], name: str) -> list[float]:
    return [value for reading in readings if (value := getattr(reading, name)) is not None]


def _mean(values: list[float]) -> float | None:
    return mean(values) if values else None


def summarise(readings: Iterable[Reading]) -> list[Summary]:
    """Return one summary for each station, in the order of the file."""
    stations: dict[str, list[Reading]] = {}
    for reading in readings:
        stations.setdefault(reading.station, []).append(reading)
    result = []
    for station, group in stations.items():
        temperatures = _values(group, "temperature")
        result.append(
            Summary(
                station=station,
                low=min(temperatures, default=None),
                high=max(temperatures, default=None),
                mean_temperature=_mean(temperatures),
                mean_humidity=_mean(_values(group, "humidity")),
                mean_wind=_mean(_values(group, "wind")),
            )
        )
    return result
