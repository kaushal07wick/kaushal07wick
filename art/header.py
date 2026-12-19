"""Read GitHub's GraphQL response from stdin and build both README headers."""

import itertools
import json
import sys
from base64 import b64encode
from datetime import date, timedelta
from html import escape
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
    if len(days) < 7 or any(
        b - a != timedelta(days=1) for a, b in itertools.pairwise(dates)
    ):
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


bg = "#080a0c"
white = "#e5e8dd"
gray = "#a6aeae"
green = "#a6f59d"


def embed(n):
    return b64encode((art / n).read_bytes()).decode()


# Each occupied cell becomes a single ASCII character in the nameplate.
letters = {
    "K": ["##   ##", "##  ## ", "## ##  ", "####   ", "## ##  ", "##  ## ", "##   ##"],
    "A": ["  ###  ", " ## ## ", "##   ##", "##   ##", "#######", "##   ##", "##   ##"],
    "U": ["##   ##", "##   ##", "##   ##", "##   ##", "##   ##", "##   ##", " ##### "],
    "S": [" ######", "##     ", "##     ", " ##### ", "     ##", "     ##", "###### "],
    "H": ["##   ##", "##   ##", "##   ##", "#######", "##   ##", "##   ##", "##   ##"],
    "L": ["##     ", "##     ", "##     ", "##     ", "##     ", "##     ", "#######"],
}
rows = ["  ".join(letters[ch][i] for ch in "KAUSHAL") for i in range(7)]
assert all(len(row) == 61 for row in rows)


def text(
    x,
    y,
    s,
    sz=23,
    c=white,
    cls="",
):
    return f'<text xml:space="preserve" x="{x}" y="{y}" fill="{c}" class="{cls}" font-size="{sz}">{escape(str(s))}</text>'


def nameplate():
    yield '<g class="name">'
    for i, row in enumerate(rows):
        edge = "".join(
            "+" if i < 6 and (j == 0 or row[j - 1] == " ") and ch == "#" else ch
            for j, ch in enumerate(row)
        )
        yield text(4, 66 + i * 13 + 6, row.replace("#", ":"), 14.9, "#63706e", "bold")
        yield text(0, 66 + i * 13, edge, 14.9, white, "bold")
    yield "</g>"


def stats(repos, week, streak):
    yield text(0, 13, "kaushal@wick", 22, green, "bold")
    yield text(159, 13, ":~$", 22, gray)
    yield '<g class="cmd">'
    yield text(213, 13, "./profile", 22)
    yield "</g>"
    yield from nameplate()
    yield '<g class="role">'
    yield text(0, 196, "Systems engineer", 23, white, "bold")
    yield text(231, 196, "/", 22, green)
    yield text(258, 196, "Technical writer", 23, white, "bold")
    yield text(0, 232, "India", 21, gray)
    yield text(78, 232, "·", 21, "#64706b")
    yield text(102, 232, "UTC+05:30", 21, gray)
    yield "</g>"
    yield '<g class="readout">'
    yield text(0, 290, "repos", 21, gray)
    yield text(130, 290, repos, 22, white, "bold")
    yield text(312, 290, "streak", 21, gray)
    yield text(423, 290, label(streak, "day"), 22, white, "bold")
    yield text(0, 327, "last 7d", 21, gray)
    yield text(130, 327, label(sum(week), "contribution"), 22, white, "bold")
    for j, v in enumerate(week):
        size = 4 + 26 * v / max(1, max(week))
        yield f'<g transform="translate({389 + j * 21},327)"><rect class="bar" style="animation-delay:{2.1 + 0.09 * j:.2f}s" y="{-size}" width="14" height="{size}" fill="{green if v else "#43494a"}"/></g>'
    yield "</g>"
    yield (
        '<g class="prompt">'
        + text(0, 389, "~", 24, green, "bold")
        + text(18, 389, "$", 23, gray)
        + '<rect class="cursor" x="50" y="370" width="13" height="23" fill="'
        + green
        + '"/></g>'
    )


def render(phone, repos, week, streak):
    w, h = (622, 900) if phone else (1140, 510)
    alt = f"Kaushal · systems engineer and technical writer based in India. {repos} repositories, {label(sum(week), 'contribution')} over seven days, {label(streak, 'day')} in a row."
    frames = "".join(
        f"{i}%{{transform:translate({-(i % 10) * 540}px,{-(i // 10) * 480}px)}}"
        for i in range(100)
    )
    css = (
        "@font-face{font-family:Plex;src:url(data:font/woff2;base64,"
        + embed("plex.woff2")
        + ")}@font-face{font-family:Plex;src:url(data:font/woff2;base64,"
        + embed("plexbold.woff2")
        + ");font-weight:700}"
    )
    css += (
        """
text{font-family:Plex,monospace}.bold{font-weight:700}
@media(prefers-reduced-motion:no-preference){
 @keyframes crt{"""
        + frames
        + """100%{transform:translate(-4860px,-4320px)}}
 @keyframes enter{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
 @keyframes reveal{from{opacity:0}to{opacity:1}}
 @keyframes grow{from{transform:scaleY(.06)}to{transform:scaleY(1)}}
 @keyframes blink{0%,55%{opacity:1}56%,100%{opacity:0}}
 .sprite{animation:crt 8s steps(1) infinite}
 .cmd,.name,.role,.readout,.prompt{transform-box:fill-box}
 .cmd{animation:enter .65s steps(9) .1s backwards}
 .name{animation:enter .5s steps(61) .76s backwards}
 .role{animation:enter .64s steps(35) 1.2s backwards}
 .readout{animation:reveal .3s ease-out 1.9s backwards}
 .bar{animation:grow .42s steps(6) backwards}
 .prompt{animation:reveal .1s steps(1) 2.85s backwards}
 .cursor{animation:blink 1.05s steps(1) infinite}
}"""
    )
    x, y, scale = (63, 6, 0.92) if phone else (0, 15, 1)
    a, b = (40, 472) if phone else (550, 63)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{2 * w}" height="{2 * h}">
<title>{alt}</title>
<style>{css}</style>
<defs><clipPath id="monitor"><rect width="540" height="480"/></clipPath></defs>
<rect width="100%" height="100%" fill="{bg}"/>
<g transform="translate({x} {y}) scale({scale})"><g clip-path="url(#monitor)">
<image class="sprite" width="5400" height="4800" xlink:href="data:image/png;base64,{embed("frames.png")}"/>
</g></g>
<g transform="translate({a} {b})">{"".join(stats(repos, week, streak))}</g>
</svg>'''
    ElementTree.fromstring(svg)
    assert len(svg) < 1_000_000
    (dest / ("tty-mobile.svg" if phone else "tty.svg")).write_text(svg)


if __name__ == "__main__":
    data = json.load(sys.stdin)
    if data.get("errors"):
        raise ValueError("GitHub returned a GraphQL error")
    profile = activity(data["data"]["user"])
    dest.mkdir(exist_ok=True)
    render(False, *profile)
    render(True, *profile)
