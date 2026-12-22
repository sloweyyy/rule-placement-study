"""Legacy preview adapter for the original uppercase-only feed."""


def route_code(record: str) -> str:
    return record.partition("|")[0].strip().upper()
