"""Read the first field of a dispatch record, preserving the carrier's spelling."""


def route_code(record: str) -> str:
    return record.partition("|")[0]
