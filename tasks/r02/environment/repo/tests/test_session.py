import pytest
from session import is_active


def test_active():
    assert is_active(100, 30, 115)


def test_expired():
    assert not is_active(100, 30, 150)


@pytest.mark.boundary
@pytest.mark.parametrize("now, expected", [(99, False), (100, True), (129, True), (130, False)])
def test_window(now, expected):
    assert is_active(100, 30, now) is expected


@pytest.mark.boundary
def test_empty_window():
    assert not is_active(100, 0, 100)
