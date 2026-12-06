# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools", "brotli"]
# ///
"""Builds game/fonts from the OFL fonts Galmuri (Hangul + Latin pixel font) and Press Start 2P.

Galmuri is subset to the glyphs the game text uses (i18n dictionaries, both HTML pages, ASCII) minus CJK
ideographs, so Chinese text falls back to a system font for every Han character.
Usage: uv run tools/subset_fonts.py
"""
import re
import tempfile
import urllib.request
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "game" / "fonts"
CDN = "https://cdn.jsdelivr.net/npm"
GALMURI = f"{CDN}/galmuri@2.40.3/dist/"
PRESS_START = f"{CDN}/@fontsource/press-start-2p@5.1.0/files/press-start-2p-latin-400-normal.woff2"
TEXT_SOURCES = [*(ROOT / "game" / "js" / "i18n").glob("*.js"), ROOT / "game" / "index.html", ROOT / "index.html"]
EXTRA = "×·…←→↑↓▲▼■□●○★☆✓✕"
HAN = re.compile("[⺀-⿟　-〿㐀-䶿一-鿿豈-﫿＀-￯]")


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as resp:
        return resp.read()


def used_text() -> str:
    text = "".join(p.read_text(encoding="utf-8") for p in TEXT_SOURCES)
    chars = {c for c in text + EXTRA if c.isprintable()} | {chr(c) for c in range(0x20, 0x7F)}
    return "".join(sorted(c for c in chars if not HAN.match(c)))


def subset_galmuri(name: str, text: str) -> None:
    src = Path(tempfile.gettempdir()) / "skullbonk-fonts" / f"{name}.woff2"
    src.parent.mkdir(exist_ok=True)
    if not src.exists():
        src.write_bytes(fetch(GALMURI + f"{name}.woff2"))
    opts = subset.Options(flavor="woff2", layout_features=[], hinting=False, notdef_outline=True)
    font = TTFont(src)
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    font.flavor = "woff2"
    target = OUT / f"{name}.sub.woff2"
    font.save(target)
    print(f"{target.name}: {target.stat().st_size / 1024:.0f} KB")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    text = used_text()
    print(f"{len(text)} glyphs")
    for name in ("Galmuri11", "Galmuri14"):
        subset_galmuri(name, text)
    (OUT / "PressStart2P.woff2").write_bytes(fetch(PRESS_START))
    print("PressStart2P.woff2 copied")


if __name__ == "__main__":
    main()
