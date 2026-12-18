"""Log each test session."""

import secrets

import _devlog
import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_sessionstart(session) -> None:
    config = session.config
    config._sessionlog_id = secrets.token_hex(8)
    collect_only = bool(config.option.collectonly)
    _devlog.write("start", session=config._sessionlog_id, collect_only=collect_only, **_devlog.origin("test"))


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus) -> None:
    _devlog.write(
        "finish",
        session=getattr(session.config, "_sessionlog_id", ""),
        exit_status=int(exitstatus),
        collected=session.testscollected,
        failed=session.testsfailed,
    )
