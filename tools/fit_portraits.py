# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Centers each codex portrait in img/monsters/ and scales it to the same fraction of the frame.

The Blender renders keep whatever framing the camera bounds produced, so a flat bat or a leaning goblin ends up small and off-center.
A render that touches the frame edge is cut off, so it is reported and left alone; re-render it in Blender instead.
Running this twice gives the same result.
Usage: uv run tools/fit_portraits.py
"""
from pathlib import Path

from PIL import Image

PORTRAITS = Path(__file__).resolve().parent.parent / "img" / "monsters"
SIZE = 256
FILL = 0.92


def fit(path: Path) -> None:
    with Image.open(path) as source:
        image = source.convert("RGBA")
    box = image.getchannel("A").getbbox()
    if box is None:
        raise SystemExit(f"{path.name}: empty image")
    if box[0] == 0 or box[1] == 0 or box[2] == SIZE or box[3] == SIZE:
        print(f"{path.name}: cut off at the frame edge, re-render it in Blender")
        return
    cropped = image.crop(box)
    scale = SIZE * FILL / max(cropped.size)
    resized = cropped.resize((round(cropped.width * scale), round(cropped.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGBA", (SIZE, SIZE))
    canvas.paste(resized, ((SIZE - resized.width) // 2, (SIZE - resized.height) // 2))
    canvas.save(path, optimize=True)
    print(f"{path.name}: {cropped.width}x{cropped.height} -> {resized.width}x{resized.height}")


def main() -> None:
    for path in sorted(PORTRAITS.glob("*.png")):
        fit(path)


if __name__ == "__main__":
    main()
