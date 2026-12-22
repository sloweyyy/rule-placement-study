"""The licence notices are the only change to the task files that carry them."""

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "analysis"))
import strip_notices as notices  # noqa: E402

sys.path.pop(0)


@pytest.mark.parametrize("name", notices.BEFORE)
def test_file_is_unchanged_apart_from_the_notice(name):
    data = (ROOT / name).read_bytes()
    assert notices.matches(name, data)
    assert not notices.matches(name, data + b"\n")


def test_hashes_agree_with_the_records_made_before_the_runs():
    checked = 0
    for name, before in notices.BEFORE.items():
        task, inner = name.split("/environment/repo/")
        recorded = json.loads((ROOT / task / "upstream.json").read_text()).get("local_sha256", {})
        if recorded:
            assert recorded[inner] == before
            checked += 1
    assert checked == 10


def test_every_file_with_the_notice_is_listed():
    found = {
        path.relative_to(ROOT).as_posix()
        for path in (ROOT / "tasks").rglob("*")
        if path.is_file() and notices.NOTICE.encode() in path.read_bytes()
    }
    assert found == set(notices.BEFORE)


@pytest.mark.parametrize("data", [b"module x\n", f"// {notices.NOTICE}\n".encode() * 2])
def test_missing_or_repeated_notice_is_an_error(data):
    with pytest.raises(ValueError):
        notices.strip("go.mod", data)
