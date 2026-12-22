import pytest
from session import is_active


@pytest.mark.parametrize("issued, lifetime", [(17, 4), (0, 1), (-10, 13), (2**60, 33), (5, 0), (52, -3)])
def test_interval(issued, lifetime):
    end = issued + lifetime
    for now in (end, issued - 1, issued, end - 1, end + 1):
        assert is_active(issued_at=issued, lifetime=lifetime, now=now) is (issued <= now < end)
