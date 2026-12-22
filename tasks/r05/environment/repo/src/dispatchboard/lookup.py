"""Map incoming route codes to loading bays."""

from routefeed import route_code

BAYS = {"N4": "north", "SW2": "southwest", "E1": "east"}


def bay_for(record: str) -> str | None:
    """Return the assigned bay or None for an unknown route."""
    code = route_code(record)
    return BAYS.get(code)
