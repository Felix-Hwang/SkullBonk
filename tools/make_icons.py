"""Rasterizes game/icons/icon.svg into the favicon, touch icon and PWA icons, plus the 1200x630 share card.

Usage: uv run tools/make_icons.py
"""
from pathlib import Path

import resvg_py

GAME = Path(__file__).resolve().parent.parent / "game"
ICONS = GAME / "icons"
SIZES = {"favicon-32.png": 32, "apple-touch-icon.png": 180, "icon-192.png": 192, "icon-512.png": 512}


def maskable_svg(svg: str) -> str:
    """Full-bleed plate with the art shrunk into the maskable safe zone (inner 80%)."""
    svg = svg.replace('rx="116"', 'rx="0"')
    return svg.replace('<g id="art">', '<g id="art" transform="translate(51 51) scale(.8)">')


def render(svg: str, size: int, name: str) -> None:
    png = resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size)
    (ICONS / name).write_bytes(bytes(png))
    print(f"wrote {name} ({size}px)")


def share_card(icon_svg: str) -> None:
    """Inlines the icon art as #icon into og.svg and renders game/img/og.png."""
    art = icon_svg[icon_svg.index("<defs>"):icon_svg.rindex("</svg>")]
    art = art.replace('<rect id="plate"', '<g id="icon"><rect id="plate"') + "</g>"
    card = (GAME / "img" / "og.svg").read_text(encoding="utf-8").replace("</defs>", "</defs>" + f"<defs>{art}</defs>", 1)
    png = resvg_py.svg_to_bytes(svg_string=card, width=1200, height=630)
    (GAME / "img" / "og.png").write_bytes(bytes(png))
    print("wrote og.png (1200x630)")


def main() -> None:
    svg = (ICONS / "icon.svg").read_text(encoding="utf-8")
    for name, size in SIZES.items():
        render(svg, size, name)
    render(maskable_svg(svg), 512, "icon-maskable-512.png")
    share_card(svg)


if __name__ == "__main__":
    main()
