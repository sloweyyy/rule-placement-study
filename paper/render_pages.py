"""Render every page of the built PDF, and each figure file, as PNG for the visual review. Needs pdftoppm.

Usage: uv run python paper/render_pages.py [--out build/pages] [--dpi 150]
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1] / "build"


def render(build, out, dpi=150):
    """Write page-01.png and so on, and Figure_1.png. Delete the pages of an older render first."""
    out.mkdir(parents=True, exist_ok=True)
    for pattern in ("page-*.png", "Figure_*.png"):
        for old in out.glob(pattern):
            old.unlink()
    command = ["pdftoppm", "-png", "-r", str(dpi)]
    subprocess.run([*command, build / "latex/manuscript.pdf", out / "page"], check=True)
    for figure in sorted((build / "figures").glob("Figure_*.pdf")):
        subprocess.run([*command, "-singlefile", figure, out / figure.stem], check=True)
    return sorted(out.glob("*.png"))


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--out", type=Path, default=BUILD / "pages", help="folder for the images")
    parser.add_argument("--dpi", type=int, default=150)
    args = parser.parse_args()
    if not shutil.which("pdftoppm"):
        sys.exit("pdftoppm is not installed. It is part of poppler.")
    if not (BUILD / "latex/manuscript.pdf").exists():
        sys.exit("There is no PDF. Run paper/build_pdf.py first.")
    images = render(BUILD, args.out, args.dpi)
    print(f"Wrote {len(images)} images to {args.out}")


if __name__ == "__main__":
    main()
