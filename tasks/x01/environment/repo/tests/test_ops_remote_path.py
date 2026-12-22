# Modified for this study. Registry parsing is outside this excerpt.
import pytest

from raven.ops import remote_path
from raven.ops.remote_path import looks_remote


@pytest.mark.parametrize(
    "text",
    [
        "./a:b.txt",
        "/abs/a:b",
        "C:\\x",
        "c:/x",
        "C:",
        "\\\\?\\C:\\x\\review_marker.txt",
        "\\\\server\\share\\f",
        "http://x.org/a",
        "https://x.org/a:b",
        "~/x",
        "dir/a:b",
        ":x",
        "",
    ],
)
def test_a_local_path_is_left_to_this_computer(text):
    assert not looks_remote(text)


def test_a_drive_relative_path_is_this_computer_s_on_a_windows_host_and_scp_s_elsewhere(monkeypatch):
    monkeypatch.setattr(remote_path, "_WINDOWS", True)
    assert not looks_remote("C:review_marker.txt")

    monkeypatch.setattr(remote_path, "_WINDOWS", False)
    assert looks_remote("c:review_marker.txt"), "what scp reads as machine c"
