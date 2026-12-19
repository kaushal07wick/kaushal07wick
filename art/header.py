"""Read GitHub's GraphQL response from stdin and build both activity strips."""

import itertools
import json
import sys
from base64 import b64encode
from datetime import date, timedelta
from pathlib import Path
from xml.etree import ElementTree

art = Path(__file__).resolve().parent
dest = art.parent / "assets"


def activity(user):
    repos = user["repositories"]["totalCount"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    dates = [date.fromisoformat(day["date"]) for day in days]
    counts = [day["contributionCount"] for day in days]
    if len(days) < 7 or any(b - a != timedelta(days=1) for a, b in itertools.pairwise(dates)):
        raise ValueError("Incomplete contribution calendar")
    if any(type(n) is not int or n < 0 for n in [repos, *counts]):
        raise ValueError("Invalid profile counts")
    streak = 0
    # Today is still in progress, so an empty day only breaks the streak tomorrow.
    for count in reversed(counts if counts[-1] else counts[:-1]):
        if not count:
            break
        streak += 1
    return repos, counts[-7:], streak


def label(n, unit):
    return f"{n} {unit}{'' if n == 1 else 's'}"


white = "#e5e8dd"
gray = "#a6aeae"
green = "#a6f59d"


def embed(n):
    return b64encode((art / n).read_bytes()).decode()


def render(phone, repos, week, streak):
    w, h = (606, 128) if phone else (1152, 84)
    total = label(sum(week), "contribution")
    run = label(streak, "day")
    title = f"{repos} repositories, {total} over seven days, {run} in a row."

    def pair(x, y, key, value):
        offset = x + (120 if key == "last 7d" else 116)
        return (
            f'<text x="{x}" y="{y}" fill="{gray}">{key}</text>'
            f'<text x="{offset}" y="{y}" fill="{white}" font-weight="700">{value}</text>'
        )

    parts = [pair(35, 50, "repos", repos), pair(323 if phone else 286, 50, "streak", run)]
    x, y = (35, 99) if phone else (563, 50)
    parts.append(pair(x, y, "last 7d", total))
    peak = max(1, max(week))
    for i, count in enumerate(week):
        size = 4 + round(26 * count / peak)
        parts.append(
            f'<rect x="{w - 182 + 22 * i}" y="{y - size}" width="14" height="{size}" fill="{green if count else "#43494a"}"/>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{2 * w}" height="{2 * h}">
<title>{title}</title>
<style>
@font-face{{font-family:Plex;src:url(data:font/woff2;base64,{embed("plex.woff2")})}}
@font-face{{font-family:Plex;src:url(data:font/woff2;base64,{embed("plexbold.woff2")});font-weight:700}}
text{{font-family:Plex,monospace;font-size:23px}}
</style>
<rect width="100%" height="100%" fill="#101417"/>
{"".join(parts)}
</svg>
"""
    ElementTree.fromstring(svg)
    return svg


if __name__ == "__main__":
    data = json.load(sys.stdin)
    if data.get("errors"):
        raise ValueError("GitHub returned a GraphQL error")
    profile = activity(data["data"]["user"])
    dest.mkdir(exist_ok=True)
    for phone, name in [(False, "activity.svg"), (True, "activity-mobile.svg")]:
        (dest / name).write_text(render(phone, *profile))
