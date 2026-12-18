"""Print summaries as text."""

from stationlog.alerts import has_frost
from stationlog.labels import humidity_label, temperature_label, wind_label
from stationlog.summary import Summary


def _temperatures(summary: Summary, fahrenheit: bool) -> str:
    low, high, mean = (
        temperature_label(value, fahrenheit)
        for value in (summary.low, summary.high, summary.mean_temperature)
    )
    return f"{low.split()[0]} to {high}, mean {mean}"


def render(summary: Summary, wind: bool = False, fahrenheit: bool = False) -> str:
    """Return the summary of one station as text."""
    rows = [summary.station]
    if summary.mean_temperature is not None:
        rows.append(f"  temperature  {_temperatures(summary, fahrenheit)}")
    if summary.mean_humidity is not None:
        rows.append(f"  humidity     {humidity_label(summary.mean_humidity)}")
    if wind and summary.mean_wind is not None:
        rows.append(f"  wind         {wind_label(summary.mean_wind)}")
    if has_frost(summary):
        rows.append("  warning      frost")
    return "\n".join(rows)
