"""Texts for values and their units."""

from stationlog.units import to_fahrenheit, to_kmh


def temperature_label(celsius: float, fahrenheit: bool = False) -> str:
    """Show a temperature, such as "7.0 C"."""
    return f"{to_fahrenheit(celsius):.1f} F" if fahrenheit else f"{celsius:.1f} C"


def humidity_label(percent: float) -> str:
    """Show the humidity, such as "71 %"."""
    return f"{percent:.0f} %"


def wind_label(metres_per_second: float) -> str:
    """Show a wind speed in kilometres per hour."""
    return f"{to_kmh(metres_per_second):.0f} km"
