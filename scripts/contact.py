"""Generate the contact cards of the profile README (assets/contact-<name>-<theme>.svg).

Links inside an SVG shown as <img> are not clickable, so README.md wraps each card in its
own <a> tag.
"""

from pathlib import Path

from theme import BODY_Y, MONO, PAD, THEMES, WIDTH, card, esc

# (file name, prompt, title, address shown on the card)
CONTACTS = [
    ("linkedin", "$ open linkedin", "LinkedIn", "linkedin.com/in/oliwia-krzanowska"),
]

W = WIDTH  # one card per row, as wide as the others
H = 138

# a small arrow drawn in pixels, pointing up and to the right
ARROW = ["..###", "...##", "..#.#", ".#...", "#...."]


def contact(t: dict, prompt: str, title: str, address: str) -> str:
    accent = t["levels"][3] if t["bg"] != "#ffffff" else t["levels"][2]
    body = [
        f'<g class="in" style="animation-delay:.3s">'
        f'<text x="{PAD}" y="{BODY_Y + 16}" font-family="{MONO}" font-size="22" font-weight="700" fill="{t["text"]}">{esc(title)}</text>'
        f'<text x="{PAD}" y="{BODY_Y + 42}" font-family="{MONO}" font-size="13" fill="{accent}">{esc(address)}</text></g>'
    ]
    size, x0, y0 = 6, W - PAD - 5 * 6, BODY_Y - 2
    for r, row in enumerate(ARROW):
        for c, v in enumerate(row):
            if v == "#":
                delay = 0.5 + (4 - r + c) * 0.05
                body.append(f'<rect class="pop" style="animation-delay:{delay:.2f}s" x="{x0 + c * size:g}" '
                            f'y="{y0 + r * size}" width="{size - 1}" height="{size - 1}" rx="1" fill="{accent}"/>')
    return card(t, W, H, prompt, "\n".join(body), f"{title}: {address}")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    for name, prompt, title, address in CONTACTS:
        for theme, t in THEMES.items():
            (out / f"contact-{name}-{theme}.svg").write_text(contact(t, prompt, title, address), encoding="utf-8")
    print("wrote", len(CONTACTS) * 2, "contact cards")
