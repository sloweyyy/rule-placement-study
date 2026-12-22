from octop.infra.knowledge.chunk import chunk_text


def test_windows():
    assert chunk_text("  abcdefg ", size=4, overlap=2) == ["abcd", "cdef", "efg"]
    assert chunk_text("abc", size=2, overlap=0) == ["ab", "c"]
    assert chunk_text("abcd", size=3, overlap=2) == ["abc", "bcd"]
