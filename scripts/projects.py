"""Generate one card per featured project (assets/project-<name>-<theme>.svg).

Links inside an SVG shown as <img> are not clickable, so README.md wraps each card
in its own <a> tag instead.
"""

import textwrap
from pathlib import Path

from theme import BODY_Y, GUTTER, MONO, PAD, THEMES, WIDTH, card, esc

PROJECTS = [
    ("whycite", "pip install whycite",
     "Source attribution for RAG: which retrieved sources support each answer sentence, "
     "and which sentences no source supports.",
     ["Python", "no runtime deps", "Ollama", "OpenAI API"]),
    ("deep-empath", "thesis project",
     "Facial emotion classification, Action Units and Grad-CAM explanations. "
     "Code available on request; public after the thesis defence.",
     ["Python", "PyTorch", "Grad-CAM", "FastAPI"]),
]

W = (WIDTH - GUTTER) / 2  # two cards per row
H = 232


def project(t: dict, name: str, tag: str, text: str, stack: list[str], side: str) -> str:
    accent = t["levels"][3] if t["bg"] != "#ffffff" else t["levels"][2]
    body = [
        f'<text x="{PAD}" y="{BODY_Y + 12}" font-family="{MONO}" font-size="20" font-weight="700" fill="{t["text"]}">{esc(name)}</text>',
        f'<text x="{W - PAD:g}" y="{BODY_Y + 11}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{accent}">{esc(tag)}</text>',
    ]
    for i, line in enumerate(textwrap.wrap(text, 48)[:3]):
        body.append(f'<text x="{PAD}" y="{BODY_Y + 44 + i * 20}" font-family="{MONO}" font-size="13" fill="{t["text"]}">{esc(line)}</text>')
    x = PAD
    for i, item in enumerate(stack):
        w = len(item) * 7.2 + 16
        body.append(
            f'<g class="pop" style="animation-delay:{0.4 + i * 0.1:.1f}s">'
            f'<rect x="{x:.0f}" y="{H - PAD - 22}" width="{w:.0f}" height="22" rx="5" fill="{t["off"]}"/>'
            f'<text x="{x + w / 2:.0f}" y="{H - PAD - 7}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{accent}">{esc(item)}</text></g>'
        )
        x += w + 8
    return card(t, W, H, f"$ cd ~/projects/{name}", "\n".join(body), f"{name}: {text}", side=side)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets"
    for i, (name, tag, text, stack) in enumerate(PROJECTS):
        side = "left" if i % 2 == 0 else "right"
        for theme, t in THEMES.items():
            svg = project(t, name, tag, text, stack, side)
            (out / f"project-{name.lower()}-{theme}.svg").write_text(svg, encoding="utf-8")
    print("wrote", len(PROJECTS) * 2, "cards")
