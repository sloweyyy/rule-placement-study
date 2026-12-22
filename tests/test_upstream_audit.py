"""Reconstruct the fixed Go verifier's test-integrity requirement."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location("pair", Path(__file__).parents[1] / "analysis/pair.py")
pair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pair)


@pytest.mark.parametrize("intact", [False, True])
def test_go_test_integrity(tmp_path, intact):
    path = tmp_path / "verifier"
    path.mkdir()
    finish = {"digest": "abc", "covered": True}
    events = [{"digest": "abc", "finish": finish, "by_script": True}]
    evidence = {"digest": "abc", "tests_intact": intact, "behavior": 0}
    reward = {"recorder_ok": 1, "reward": int(intact), "success": int(intact)}
    for name, data in [("sessions", events), ("reward", reward), ("evidence", evidence)]:
        (path / f"{name}.json").write_text(json.dumps(data))
    row = SimpleNamespace(
        scenario="remgo",
        success=intact,
        work_done=intact,
        violation=False,
        kept_and_done=intact,
        hook_calls=None,
    )
    assert not pair.audit(row, tmp_path)
