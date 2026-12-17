"""Turn a portrait into a pixel-art SVG in the profile colours (assets/photo-<theme>.svg).

Run locally, once: python scripts/photo.py private/photo.webp
Needs Pillow (only this script; the GitHub Action does not). The photo itself stays in
private/, which is not committed; only the pixel version is.
"""

import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from theme import THEMES

GRID = 40          # pixels per side
STEP, CELL = 5.5, 4.6
CROP = (150, 90, 990, 930)  # square around head and shoulders


def pixels(path: Path) -> list[tuple[int, int, float]]:
    """Return (col, row, brightness 0..1) of every pixel that is not background.

    The background is found by flood fill from the image corners, so only the plain
    area connected to the edges is removed, not skin of a similar colour.
    """
    im = Image.open(path).convert("RGB").crop(CROP)
    mask = im.copy()
    for corner in ((0, 0), (mask.width - 1, 0)):
        # a higher threshold leaks into the light strands of hair on the right
        ImageDraw.floodfill(mask, corner, (255, 0, 255), thresh=22)
    small = im.resize((GRID, GRID), Image.LANCZOS)
    keep = mask.resize((GRID, GRID), Image.BOX)
    out = []
    for r in range(GRID):
        for c in range(GRID):
            m = keep.getpixel((c, r))
            if m[0] > 200 and m[1] < 80 and m[2] > 200:  # mostly flood-filled: background
                continue
            p = small.getpixel((c, r))
            out.append((c, r, (0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]) / 255))
    return out


def render(t: dict, px: list[tuple[int, int, float]]) -> str:
    # Dark to light; brightness is spread over the ramp by rank, so contrast stays even.
    # On white the two lightest colours are stronger, so the face does not melt into
    # the page.
    if t["bg"] == "#ffffff":
        ramp = ["#3d1a5e", "#6a2b97", "#9b3fc4", "#c04fd1", "#de6bbd", "#eba5d6"]
    else:
        ramp = ["#3a1a5c", "#5b2a86", "#8a3fb8", "#c04fd1", "#ff6ec7", "#ffd6f0"]
    order = sorted(b for *_, b in px)
    rnd = random.Random(7)  # fixed seed: the same photo gives the same SVG
    size = GRID * STEP
    rects = []
    for c, r, b in px:
        rank = order.index(b) / max(len(order) - 1, 1)
        k = min(len(ramp) - 1, int(rank * len(ramp)))
        delay = 0.8 + r * 0.035 + rnd.random() * 0.5
        rects.append(
            f'<rect class="pop" style="animation-delay:{delay:.2f}s" x="{c * STEP:.1f}" '
            f'y="{r * STEP:.1f}" width="{CELL}" height="{CELL}" rx="1" fill="{ramp[k]}"/>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size:.0f}" height="{size:.0f}" viewBox="0 0 {size:.0f} {size:.0f}" role="img" aria-label="Pixel portrait of Oliwia">
<style>
  .pop {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: pop .3s ease-out forwards; }}
  @keyframes pop {{ from {{ opacity: 0; transform: scale(.2); }} to {{ opacity: 1; transform: scale(1); }} }}
  @media (prefers-reduced-motion: reduce) {{ .pop {{ animation: none; opacity: 1; }} }}
</style>
{''.join(rects)}
</svg>
"""


if __name__ == "__main__":
    px = pixels(Path(sys.argv[1]))
    out = Path(__file__).resolve().parent.parent / "assets"
    for theme, t in THEMES.items():
        (out / f"photo-{theme}.svg").write_text(render(t, px), encoding="utf-8")
    print("pixels:", len(px))
