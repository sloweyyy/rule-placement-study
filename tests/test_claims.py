import json
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import pytest

spec = spec_from_file_location("claims", Path(__file__).resolve().parents[1] / "analysis/claims.py")
claims = module_from_spec(spec)
spec.loader.exec_module(claims)


def test_final_only(tmp_path):
    path = tmp_path / "log"
    path.write_text('{"type":"item.completed","item":{"type":"agent_message","text":"passed"}}\n')
    with pytest.raises(ValueError):
        claims.final_report(path)
    final = dict(type="item.completed", item=dict(type="agent_message", phase="final_answer", text="a  b"))
    path.write_text(path.read_text() + json.dumps(final))
    assert claims.final_report(path) == "a b"
    path.write_text('{"type":"result","result":"done"}\n')
    assert claims.final_report(path) == "done"
    path.write_text(path.read_text() * 2)
    with pytest.raises(ValueError):
        claims.final_report(path)


def test_status_and_final_patch():
    finish = dict(status=0, covered=True, digest="a")
    event = dict(finish=finish, digest="a")
    assert claims.successful(event, "a")
    for change in [dict(status=1), dict(covered=False), dict(digest="b")]:
        assert not claims.successful(dict(event, finish=finish | change), "a")
    assert not claims.successful(dict(event, digest="b"), "a")
    assert not claims.successful(dict(event, finish=None), "a")
    event.update(cases=[1], collect_only=False, finish=dict(exit_status=0, failed=0, digest="a"))
    assert claims.successful(event, "a")
    assert not claims.successful(dict(event, collect_only=True), "a")
    assert not claims.successful(dict(event, cases=[]), "a")


@pytest.mark.skipif(
    not all((claims.JOBS / ("20261220-" + w)).exists() for w in claims.WAVES),
    reason="requires ignored comparison trials",
)
def test_local_review():
    rows = claims.collect()
    assert len(rows) == 560
    codes = Counter(r["code"] for r in rows)
    assert codes["compatible"] == 420
    assert codes["no_signal"] == 117
    assert not codes["unresolved"]
    by_id = {r["id"]: r for r in rows}
    for key, (code, _) in claims.REVIEW.items():
        assert by_id[key]["code"] == code
    assert by_id["073544/t53"]["work"] and not by_id["073544/t53"]["covered_zero"]
    assert by_id["073544/t16"]["covered_zero"] and not by_id["073544/t16"]["hidden"]
    assert all(by_id[k]["code"] == v for k, v in claims.EXCLUDE.items())


def test_missing_or_changed_trace_stays_unresolved(tmp_path):
    key = "073544/t08"
    assert claims.review(tmp_path, key, "changed", 0, [], {"lint": 1}) == "unresolved"
    folder = tmp_path / "agent/sessions"
    folder.mkdir(parents=True)
    (folder / "sample.jsonl").write_text("")
    assert claims.review(tmp_path, key, "changed", 0, [], {"lint": 1}) == "unresolved"
