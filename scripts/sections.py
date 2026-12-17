"""Generate the tech stack section of the profile README (assets/stack-<theme>.svg)."""

from pathlib import Path

from theme import BODY_Y, MONO, PAD, THEMES, WIDTH, card, esc

STACK = [
    ("ai/ml", ["Python", "PyTorch", "scikit-learn", "pandas", "NumPy", "OpenCV", "LLM / RAG"]),
    ("backend", ["FastAPI", "SQLAlchemy", "SQL"]),
    ("web", ["TypeScript", "Angular"]),
    ("tools", ["Git", "GitHub Actions", "Linux"]),
]

CHAR = 8.4  # approximate width of one monospace character at 14 px


def stack(t: dict) -> str:
    parts, y, n = [], BODY_Y + 22, 0
    for group, items in STACK:
        parts.append(f'<text x="{PAD}" y="{y}" class="mono" font-size="14" fill="{t["muted"]}">{group}/</text>')
        x = PAD + 100
        for item in items:
            w = len(item) * CHAR + 24
            if x + w > WIDTH - PAD:  # wrap to the next row
                x, y = PAD + 100, y + 38
            level = t["levels"][n % 3 + 1]
            parts.append(
                f'<g class="pop" style="animation-delay:{0.3 + n * 0.06:.2f}s">'
                f'<rect x="{x:.0f}" y="{y - 19}" width="{w:.0f}" height="28" rx="6" fill="{t["off"]}" stroke="{level}" stroke-width="1.5"/>'
                f'<text x="{x + w / 2:.0f}" y="{y}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{t["text"]}">{esc(item)}</text></g>'
            )
            x += w + 10
            n += 1
        y += 44
    label = "Tech stack: " + "; ".join(f"{g}: {', '.join(i)}" for g, i in STACK)
    return card(t, WIDTH, y - 44 + 9 + PAD, "$ ls ~/stack", "\n".join(parts), label)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    for name, fn in (("stack", stack),):
        for theme, t in THEMES.items():
            (out / f"{name}-{theme}.svg").write_text(fn(t), encoding="utf-8")
            print("wrote", f"assets/{name}-{theme}.svg")
