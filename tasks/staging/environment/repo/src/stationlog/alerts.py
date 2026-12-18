"""Warnings for a day."""

from stationlog.summary import Summary


def has_frost(summary: Summary) -> bool:
    """Return whether the temperature went below zero."""
    return summary.low is not None and summary.low < 0
