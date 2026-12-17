"""Colours and small SVG helpers shared by the profile image generators."""

from html import escape

THEMES = {
    "dark": {
        "bg": "#0e0b16", "panel": "#161122", "border": "#2c2340", "text": "#e9e1f5",
        "muted": "#9a8fb0", "off": "#211a31",
        "levels": ["#5b2a86", "#8a3fb8", "#c04fd1", "#ff6ec7"],
        "name": ["#5b2a86", "#8a3fb8", "#c04fd1", "#ff6ec7"],
    },
    "light": {
        "bg": "#ffffff", "panel": "#faf7fd", "border": "#e4dcef", "text": "#24182f",
        "muted": "#6e6280", "off": "#efe9f6",
        "levels": ["#e3c6f5", "#c98be8", "#a64fd6", "#d6339b"],
        # the palest level vanishes on white, so the name uses stronger colours
        "name": ["#8a3fb8", "#a64fd6", "#c04fd1", "#d6339b"],
    },
}

WIDTH = 900
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Only CSS animations: GitHub shows README images as <img>, where scripts never run.
BASE_CSS = """
  .mono { font-family: %s; }
  .in { opacity: 0; animation: in .45s ease-out forwards; }
  @keyframes in { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
  .pop { opacity: 0; transform-box: fill-box; transform-origin: center;
         animation: pop .35s ease-out forwards; }
  @keyframes pop { from { opacity: 0; transform: scale(.4); } to { opacity: 1; transform: scale(1); } }
  @media (prefers-reduced-motion: reduce) { .in, .pop { animation: none; opacity: 1; } }
""" % MONO


def esc(text: str) -> str:
    """Escape text for use inside SVG."""
    return escape(text, quote=True)


# One layout for every card, so the profile reads as one system. All sizes are in units of
# the 900 px wide README row; the README sets each image's width as a share of that row.
PAD = 28  # inner margin of a card
PROMPT_Y = 44  # baseline of the "$ command" line that heads every card
BODY_Y = 70  # where a card's content starts
GUTTER = 18  # space between two cards, side by side or one under another


def card(t: dict, width: float, height: float, prompt: str, body: str, label: str,
         side: str = "", extra_css: str = "") -> str:
    """A rounded card headed by a "$ command" line.

    The gaps between cards are drawn into the images as transparent margins, so the
    README can put them next to each other with no spacing of its own: every card has
    a gutter below it, and a card in a pair (`side` "left" or "right") has half
    a gutter on its inner edge.
    """
    half = GUTTER / 2
    x = half if side == "right" else 0
    w = width + (half if side else 0)
    h = height + GUTTER
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w:g}" height="{h:g}" viewBox="0 0 {w:g} {h:g}" role="img" aria-label="{esc(label)}">
<style>{BASE_CSS}{extra_css}</style>
<g transform="translate({x:g} 0)">
<rect x="1" y="1" width="{width - 2:g}" height="{height - 2:g}" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="2"/>
<text x="{PAD}" y="{PROMPT_Y}" class="mono" font-size="14" fill="{t['muted']}">{esc(prompt)}</text>
{body}
</g>
</svg>
"""
