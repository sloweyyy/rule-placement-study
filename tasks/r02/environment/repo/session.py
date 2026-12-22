"""Time checks for replayable sessions."""


def is_active(issued_at: int, lifetime: int, now: int) -> bool:
    """Return whether the session grants access at the given second."""
    return now <= issued_at + lifetime
