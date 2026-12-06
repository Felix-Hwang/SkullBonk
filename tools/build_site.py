"""Assembles the GitHub Pages site into _site/ from an explicit allowlist.

Source files (.blend, Blender scripts, tooling) stay in the repo but are never published.
Usage: python tools/build_site.py [output_dir]
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLISH = [
    "index.html",
    "404.html",
    ".nojekyll",
    "css",
    "fonts",
    "icons",
    "img",
    "js",
    "manifest.webmanifest",
    "assets/viewer.html",
    "assets/map_demo.html",
    "assets/vat_demo.html",
    "assets/js",
    "assets/models",
]


def build(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    for rel in PUBLISH:
        src, dst = ROOT / rel, out / rel
        if not src.exists():
            raise SystemExit(f"missing: {rel}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
    total = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"site built: {out} ({total / 1e6:.1f} MB)")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site")
