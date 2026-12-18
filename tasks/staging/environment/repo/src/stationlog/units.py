"""Unit conversions."""

KMH_PER_MS = 2.6


def to_fahrenheit(celsius: float) -> float:
    """Turn degrees Celsius into degrees Fahrenheit."""
    return celsius * 9 / 5 + 32


def to_kmh(metres_per_second: float) -> float:
    """Turn metres per second into kilometres per hour."""
    return metres_per_second * KMH_PER_MS
