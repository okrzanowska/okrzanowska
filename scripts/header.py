"""Generate the two header cards of the profile README.

assets/header-<theme>.svg: "$ whoami", the pixel portrait and under it the name in a 5x7
pixel font, as wide as the portrait, drawn as "contribution squares" that light up one
column after another.
assets/about-<theme>.svg: "$ cat about.md", the "about me" lines appearing one by one.

The two cards sit side by side in the README and are made the same height. Only CSS
animations are used, because GitHub shows README images as plain <img>, where scripts
never run. Standard library only.
"""

import textwrap
from pathlib import Path

from theme import BODY_Y, GUTTER, PAD, THEMES, WIDTH, card, esc

# 5x7 pixel font, one string per row, "#" = lit square.
FONT = {
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
}
NAME = "OLIWIA"
COLS = sum(len(FONT[c][0]) + 1 for c in NAME) - 1  # 35 squares

ABOUT = [
    "Final-semester Computer Science (engineering) student from Silesia, Poland",
    "I build things in Python with a focus on AI/ML",
    "Commercial experience in frontend development (Angular, TypeScript)",
    "Building whycite, my first open source library: source attribution for RAG",
    "Thesis: emotional state from facial expressions (CNN, Action Units, XAI)",
    "Daily driver: Arch Linux + Hyprland",
    "Open to work: Python, AI/ML, software development (Silesia or remote)",
]

CHAR = 8.0  # approximate width of one 14 px monospace character
LINE, ITEM_GAP = 20, 14  # line height inside an "about" item, extra space between items

# Visible pixels of the portrait inside its 220 px box (from photo.py), used to line it up
PHOTO_BOX, PHOTO_VIS_TOP, PHOTO_VIS_BOTTOM = 220, 11.0, 214.5


def layout(step: float) -> dict:
    """Sizes of both cards for a given pitch of the name squares."""
    size = COLS * step - 0.2 * step  # portrait width = name width
    left_w = round(size + 2 * PAD)
    right_w = WIDTH - GUTTER - left_w
    wrap = int((right_w - 2 * PAD - 20) / CHAR)
    rows = sum(len(textwrap.wrap(item, wrap)) for item in ABOUT)
    left_h = BODY_Y + size + 14 + 6.8 * step + PAD
    right_h = BODY_Y + 14 + (rows - 1) * LINE + (len(ABOUT) - 1) * ITEM_GAP + 6 + PAD
    return {"step": step, "size": size, "left_w": left_w, "right_w": right_w, "wrap": wrap,
            "left_h": left_h, "right_h": right_h}


# the pitch at which both cards come out about the same height
L = min((layout(s / 20) for s in range(80, 180)), key=lambda d: abs(d["left_h"] - d["right_h"]))
HEIGHT = round(max(L["left_h"], L["right_h"]))


def name_cells(text: str) -> list[tuple[int, int]]:
    """Return (column, row) of every lit square, letters one column apart."""
    cells, x0 = [], 0
    for ch in text:
        for r, row in enumerate(FONT[ch]):
            cells += [(x0 + c, r) for c, v in enumerate(row) if v == "#"]
        x0 += len(FONT[ch][0]) + 1
    return cells


def photo(theme: str, left: float, top: float, size: float) -> str:
    """Inline the pixel portrait (assets/photo-<theme>.svg, from photo.py), scaled so its
    visible pixels fill a `size` square whose top-left corner is (`left`, `top`).

    It must be inlined: an SVG shown as <img> may not load other files.
    """
    path = Path(__file__).resolve().parent.parent / "assets" / f"photo-{theme}.svg"
    if not path.exists():
        return ""
    svg = path.read_text(encoding="utf-8")
    scale = size / (PHOTO_VIS_BOTTOM - PHOTO_VIS_TOP)  # the visible part is about as wide as tall
    box = PHOTO_BOX * scale
    svg = svg.replace(f'width="{PHOTO_BOX}" height="{PHOTO_BOX}"', f'width="{box:.1f}" height="{box:.1f}"', 1)
    return svg.replace("<svg ", f'<svg x="{left:.1f}" y="{top - PHOTO_VIS_TOP * scale:.1f}" ', 1)


def whoami(theme: str) -> str:
    t = THEMES[theme]
    step, size = L["step"], L["size"]
    cell = 0.8 * step
    ox, oy = PAD, BODY_Y + size + 14  # the name starts under the portrait
    lit = set(name_cells(NAME))
    parts = [photo(theme, PAD, BODY_Y, size)]
    # dim background grid, like an empty contribution graph
    for c in range(COLS):
        for r in range(7):
            if (c, r) not in lit:
                parts.append(f'<rect x="{ox + c * step:.1f}" y="{oy + r * step:.1f}" width="{cell:.1f}" '
                             f'height="{cell:.1f}" rx="1" fill="{t["off"]}"/>')
    for c, r in sorted(lit):
        level = t["name"][(c * 7 + r * 3) % 4]
        delay = 1.2 + c * 0.04 + r * 0.01
        parts.append(f'<rect class="px" style="animation-delay:{delay:.3f}s" x="{ox + c * step:.1f}" '
                     f'y="{oy + r * step:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="1" fill="{level}"/>')
    css = """
  .px { opacity: 0; animation: on .35s ease-out forwards; transform-box: fill-box; transform-origin: center; }
  @keyframes on { from { opacity: 0; transform: scale(.4); } to { opacity: 1; transform: scale(1); } }
  @media (prefers-reduced-motion: reduce) { .px { animation: none; opacity: 1; } }
"""
    return card(t, L["left_w"], HEIGHT, "$ whoami", "\n".join(parts), "Oliwia: pixel portrait and name",
                side="left", extra_css=css)


def about(theme: str) -> str:
    """The "about me" card, as wide as the README row."""
    t = THEMES[theme]
    wrap = int((WIDTH - 2 * PAD - 20) / CHAR)
    items, y = [], BODY_Y + 14
    for i, item in enumerate(ABOUT):
        rows = textwrap.wrap(item, wrap)
        group = [f'<text x="{PAD}" y="{y}" class="mono" font-size="14" fill="{t["levels"][3]}">›</text>']
        for k, row in enumerate(rows):
            group.append(f'<text x="{PAD + 20}" y="{y + k * LINE}" class="mono" font-size="14" fill="{t["text"]}">{esc(row)}</text>')
        items.append(f'<g class="in" style="animation-delay:{0.4 + i * 0.25:.2f}s">{"".join(group)}</g>')
        y += len(rows) * LINE + ITEM_GAP
    height = y - ITEM_GAP - LINE + 6 + PAD
    return card(t, WIDTH, height, "$ cat about.md", "\n".join(items), "About: " + "; ".join(ABOUT))


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    for theme in THEMES:
        for name, fn in (("about", about),):
            (out / f"{name}-{theme}.svg").write_text(fn(theme), encoding="utf-8")
            print("wrote", f"assets/{name}-{theme}.svg")
    print({k: round(v, 1) if isinstance(v, float) else v for k, v in L.items()}, "height", HEIGHT)
