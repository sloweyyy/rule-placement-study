from raven.utils.text import display_width


def test_width():
    assert display_width("ΩあＡZ🚀") == 8
    assert display_width("a\u0301") == 2
