# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools", "brotli"]
# ///
"""Builds the UI font from Do Hyeon (SIL OFL 1.1, fontsource build on jsDelivr).

The Hangul and Latin files are subset to the glyphs the game text uses (i18n dictionaries, index.html, ASCII)
minus CJK ideographs, so Chinese text falls back to a system font for every Han character.
Usage: uv run tools/subset_fonts.py
"""
import re
import tempfile
import urllib.request
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "fonts"
PACKAGE = "https://cdn.jsdelivr.net/npm/@fontsource/do-hyeon@5.3.1"
FILES = {"korean": "DoHyeon-korean.sub.woff2", "latin": "DoHyeon-latin.sub.woff2"}
TEXT_SOURCES = [*(ROOT / "js" / "i18n").glob("*.js"), ROOT / "index.html"]
EXTRA = "×·…←→↑↓▲▼■□●○★☆✓✕%+-/:"
HAN = re.compile(r"[⺀-⿟　-〿㐀-䶿一-鿿豈-﫿＀-￯]")


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=60) as resp:
        return resp.read()


def used_text() -> str:
    text = "".join(p.read_text(encoding="utf-8") for p in TEXT_SOURCES)
    chars = {c for c in text + EXTRA if c.isprintable()} | {chr(c) for c in range(0x20, 0x7F)}
    return "".join(sorted(c for c in chars if not HAN.match(c)))


def build(script: str, text: str) -> None:
    src = Path(tempfile.gettempdir()) / "skullbonk-fonts" / f"do-hyeon-{script}.woff2"
    src.parent.mkdir(exist_ok=True)
    if not src.exists():
        src.write_bytes(fetch(f"{PACKAGE}/files/do-hyeon-{script}-400-normal.woff2"))
    font = TTFont(src)
    sub = subset.Subsetter(subset.Options(flavor="woff2", layout_features=["kern"], hinting=False, notdef_outline=True))
    sub.populate(text=text)
    sub.subset(font)
    font.flavor = "woff2"
    target = OUT / FILES[script]
    font.save(target)
    print(f"{target.name}: {target.stat().st_size / 1024:.0f} KB")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    text = used_text()
    print(f"{len(text)} glyphs")
    for script in FILES:
        build(script, text)
    (OUT / "OFL-DoHyeon.txt").write_bytes(fetch(f"{PACKAGE}/LICENSE"))


if __name__ == "__main__":
    main()
