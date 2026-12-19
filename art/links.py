"""Run python3 art/links.py to lay out the original product logos and labels."""

from header import dest, embed, gray, white

# Icons from OsmoGrep and Vibe Notch docs, Antimatter.app and the FreeUI docs site.
products = [
    ("osmogrep.svg", "OsmoGrep", "Coding agent", 43),
    ("vibe-notch.png", "Vibe Notch", "Agent monitor", 68),
    ("antimatter.png", "Antimatter", "Mac workspace", 60),
    ("freeui.png", "FreeUI", "UI components", 43),
]


def tile(logo, name, description, size, mobile):
    w, h = (168, 150) if mobile else (288, 112)
    x, y = (84, 54) if mobile else (48, 56)
    if mobile:
        size = round(size * 1.46)
    mime = "svg+xml" if logo.endswith(".svg") else "png"
    if mobile:
        label = f'<text x="84" y="130" text-anchor="middle" font-size="24" font-weight="700">{name}</text>'
    else:
        label = f"""<text x="88" y="51" font-size="23" font-weight="700">{name}</text>
<text x="88" y="79" font-size="19" fill="{gray}">{description}</text>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{2 * w}" height="{2 * h}">
<title>{name} · {description}</title>
<style>
@font-face{{font-family:Plex;src:url(data:font/woff2;base64,{embed("plex.woff2")})}}
@font-face{{font-family:Plex;src:url(data:font/woff2;base64,{embed("plexbold.woff2")});font-weight:700}}
</style>
<rect width="100%" height="100%" fill="#080a0c"/>
<image x="{x - size / 2}" y="{y - size / 2}" width="{size}" height="{size}" xlink:href="data:image/{mime};base64,{embed("logos/" + logo)}"/>
<g fill="{white}" font-family="Plex,monospace">{label}</g>
</svg>
"""


if __name__ == "__main__":
    for product in products:
        for mobile in (False, True):
            filename = product[0].split(".")[0] + ("-mobile" if mobile else "") + ".svg"
            (dest / filename).write_text(tile(*product, mobile))
