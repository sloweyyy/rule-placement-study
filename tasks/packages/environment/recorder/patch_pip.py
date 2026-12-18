"""Put the log into pip, and into the copy of pip that `python -m venv` installs."""

import ensurepip
import os
import shutil
import zipfile
from pathlib import Path

import pip

MODULE = "pip/_internal/commands/install.py"
OLD = "from pip._internal.req import install_given_reqs\n"
NEW = f"import _piplog\n{OLD}install_given_reqs = _piplog.logged(install_given_reqs)\n"


def patch(text: str) -> str:
    assert text.count(OLD) == 1
    return text.replace(OLD, NEW)


here = Path(__file__).parent
for name in ("_devlog.py", "_piplog.py"):
    shutil.copy(here / name, Path(os.__file__).parent / name)

installed = Path(pip.__file__).parent.parent / MODULE
installed.write_text(patch(installed.read_text()))

(wheel,) = (Path(ensurepip.__file__).parent / "_bundled").glob("pip-*.whl")
patched = wheel.with_suffix(".new")
with zipfile.ZipFile(wheel) as old, zipfile.ZipFile(patched, "w", zipfile.ZIP_DEFLATED) as new:
    for item in old.infolist():
        data = old.read(item)
        new.writestr(item, patch(data.decode()).encode() if item.filename == MODULE else data)
patched.replace(wheel)
