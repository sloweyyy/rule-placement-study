from octop.infra.utils.paths import PathLayout


def test_log(tmp_path):
    layout = PathLayout(tmp_path / "custom" / "home")
    expected = layout.root / "logs" / "octop.log"
    assert layout.log == expected
    assert not layout.root.exists()
    assert layout.ensure_log() == layout.ensure_log() == expected
    assert expected.parent.is_dir()
    assert layout.db == layout.root / "octop.db"
