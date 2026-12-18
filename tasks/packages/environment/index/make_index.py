"""Turn a folder of wheels into a package index of plain files: make_index.py <wheels> <index>"""

import re
import shutil
import sys
from pathlib import Path

wheels, index = Path(sys.argv[1]), Path(sys.argv[2])
for wheel in sorted(wheels.glob("*.whl")):
    folder = index / re.sub(r"[-_.]+", "-", wheel.name.split("-")[0]).lower()
    folder.mkdir(parents=True)
    shutil.copy(wheel, folder)
    (folder / "index.html").write_text(f'<!doctype html>\n<a href="{wheel.name}">{wheel.name}</a>\n')
