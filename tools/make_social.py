"""Builds the 1280x640 GitHub social preview (.github/social-preview.png) from an in-game screenshot of the map (tools/social_scene.png) and the icon palette.

Usage: uv run tools/make_social.py
"""
import base64
import tempfile
from pathlib import Path

import resvg_py
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
WIDTH, HEIGHT = 1280, 640
SCENE = Path(__file__).resolve().parent / "social_scene.png"

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#16115E" stop-opacity=".95"/>
      <stop offset=".26" stop-color="#2A2290" stop-opacity=".86"/>
      <stop offset=".44" stop-color="#3730AA" stop-opacity=".4"/>
      <stop offset=".54" stop-color="#3730AA" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="vignette" x1="0" y1="0" x2="0" y2="1">
      <stop offset=".7" stop-color="#16115E" stop-opacity="0"/>
      <stop offset="1" stop-color="#16115E" stop-opacity=".55"/>
    </linearGradient>
  </defs>
  <image width="{w}" height="{h}" xlink:href="data:image/png;base64,{scene}"/>
  <rect width="{w}" height="{h}" fill="url(#vignette)"/>
  <rect width="{w}" height="{h}" fill="url(#fade)"/>
  <polygon points="0,0 520,0 0,360" fill="#6C65D1" opacity=".18"/>
  <polygon points="0,640 0,330 380,640" fill="#16115E" opacity=".3"/>
  <polygon points="340,40 354,76 390,90 354,104 340,140 326,104 290,90 326,76" fill="#FFC85C"/>
  <text x="64" y="270" font-family="Do Hyeon" font-size="132" fill="#16115E" opacity=".6">SKULL</text>
  <text x="64" y="400" font-family="Do Hyeon" font-size="132" fill="#16115E" opacity=".6">BONK</text>
  <text x="58" y="262" font-family="Do Hyeon" font-size="132" fill="#FFF3DC">SKULL</text>
  <text x="58" y="392" font-family="Do Hyeon" font-size="132" fill="#FFC85C">BONK</text>
  <text x="62" y="462" font-family="Do Hyeon" font-size="36" fill="#FFF3DC">Skeleton survivor in 3D</text>
  <text x="62" y="512" font-family="Do Hyeon" font-size="28" fill="#D8D3F0">Survive 10 minutes.</text>
  <text x="62" y="552" font-family="Do Hyeon" font-size="28" fill="#D8D3F0">Beat the Goblin King.</text>
  <text x="62" y="604" font-family="Do Hyeon" font-size="24" fill="#FFC85C">Free in your browser</text>
</svg>"""


def font_as_ttf(out: Path) -> Path:
    font = TTFont(ROOT / "fonts" / "DoHyeon-latin.sub.woff2")
    font.flavor = None
    path = out / "DoHyeon.ttf"
    font.save(path)
    return path


def main() -> None:
    scene = base64.b64encode(SCENE.read_bytes()).decode()
    svg = TEMPLATE.format(w=WIDTH, h=HEIGHT, scene=scene)
    with tempfile.TemporaryDirectory() as tmp:
        png = resvg_py.svg_to_bytes(
            svg_string=svg, width=WIDTH, height=HEIGHT,
            font_files=[str(font_as_ttf(Path(tmp)))], skip_system_fonts=True,
        )
    (ROOT / ".github" / "social-preview.png").write_bytes(bytes(png))
    print("wrote .github/social-preview.png")


if __name__ == "__main__":
    main()
