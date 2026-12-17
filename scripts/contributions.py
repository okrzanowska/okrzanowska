"""Generate the contribution map with the yearly total (assets/contributions-<theme>.svg).

Runs daily in GitHub Actions (.github/workflows/contributions.yml). It reads the
contribution calendar of the last year from the GitHub GraphQL API, with the token
from the GITHUB_TOKEN environment variable. Standard library only.
"""

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

from theme import BODY_Y, PAD, THEMES, WIDTH, card

LOGIN = "okrzanowska"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

CELL, GAP = 13, 3
STEP = CELL + GAP


def fetch(token: str) -> list[tuple[dt.date, int]]:
    """Return (date, count) for every day of the last year, oldest first."""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(dt.date.fromisoformat(d["date"]), d["contributionCount"])
            for w in weeks for d in w["contributionDays"]]


def level(count: int, top: int) -> int:
    """Map a day's count to 0 (none) .. 4, relative to the busiest day."""
    if count == 0:
        return 0
    return min(4, 1 + int(3 * count / max(top, 1)))


def render(t: dict, days: list[tuple[dt.date, int]]) -> str:
    total = sum(c for _, c in days)
    top = max((c for _, c in days), default=0)
    ox, oy = PAD, BODY_Y
    first = days[0][0]
    offset = (first.weekday() + 1) % 7  # weeks start on Sunday, like on GitHub
    cells = []
    for i, (day, count) in enumerate(days):
        col, row = divmod(i + offset, 7)
        lv = level(count, top)
        fill = t["off"] if lv == 0 else t["levels"][lv - 1]
        cls = ' class="pop"' if lv else ""
        delay = f' style="animation-delay:{0.2 + col * 0.03 + row * 0.01:.2f}s"' if lv else ""
        cells.append(
            f'<rect{cls}{delay} x="{ox + col * STEP}" y="{oy + row * STEP}" width="{CELL}" '
            f'height="{CELL}" rx="3" fill="{fill}"><title>{day}: {count}</title></rect>'
        )
    stats_y = oy + 7 * STEP + 40
    s = [
        f'<g class="in" style="animation-delay:1.6s">'
        f'<text x="{ox}" y="{stats_y}" class="mono" font-size="26" font-weight="700" fill="{t["levels"][3]}">{total}</text>'
        f'<text x="{ox}" y="{stats_y + 22}" class="mono" font-size="13" fill="{t["muted"]}">contributions in the last year</text></g>'
    ]
    label = f"Contribution map: {total} contributions in the last year"
    return card(t, WIDTH, stats_y + 22 + PAD, '$ git log --since="1 year ago"', "".join(cells) + "".join(s), label)


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN to read the contribution calendar.")
    days = fetch(token)
    out = Path(__file__).resolve().parent.parent / "assets"
    for theme, t in THEMES.items():
        (out / f"contributions-{theme}.svg").write_text(render(t, days), encoding="utf-8")
    print("days:", len(days), "total:", sum(c for _, c in days))
