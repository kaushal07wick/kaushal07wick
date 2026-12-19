"""Rebuild the linked project illustrations with python3 art/links.py."""

from PIL import Image, ImageDraw
from story import ASSETS, BG, INK, MINT, PAL, G, H, Pen, W, font, print_frame


def osmogrep(p):
    # A passing test on a CRT.
    p.fill(68, -96, -63, -60, -82, 87, -72, 101, -53, 96, 30, 75, 50, -86, 50, -99, 36)
    p.fill(21, 64, -50, 98, -56, 94, 29, 70, 46)
    for i in range(6):
        p.line(3, 3, 78, -31 + 7 * i, 91, -37 + 7 * i)
    p.fill(92, -93, -62, -62, -78, 88, -70, 68, -52)
    p.fill(54, -97, -61, 62, -54, 71, -43, 68, 41, 60, 49, -91, 43, -98, 32)
    p.line(100, 3, -97, -60, 62, -53, 70, -46)
    p.fill(8, -86, -49, 52, -43, 58, -35, 55, 24, 47, 31, -81, 24, -89, 15)
    p.fill(G + 9, -79, -45, 47, -39, 51, -32, 48, 17, 41, 24, -75, 18, -81, 12)
    p.line(100, 3, -82, 24, 46, 31, 55, 24)
    p.line(G + 34, 16, -49, -14, -26, 6, 14, -29)
    p.line(G + 100, 9, -49, -14, -26, 6, 14, -29)
    p.line(4, 4, -76, 34, -42, 35)
    p.oval(G + 100, 47, 40, 4)
    p.fill(27, -68, 45, 60, 50, 61, 59, -70, 55)
    p.fill(87, -87, 54, 58, 60, 82, 75, 80, 83, -114, 74, -112, 67)
    p.fill(31, -113, 67, 82, 75, 80, 83, -114, 74)
    for j in range(3):
        for i in range(13):
            x = -87 + i * 11 - j * 5
            y = 57 + i * 0.5 + 4 * j
            p.line(6, 3, x, y, x + 7, y)
    p.line(45, 2, 96, 19, 117, 24, 127, 39, 124, 55, 105, 60, 101, 68)
    p.oval(63, 102, 73, 16, 9)
    p.line(7, 2, 101, 65, 100, 72)


def streamssn(p):
    # Audio trace around a studio mic.
    for side in (-1, 1):
        for i, h in enumerate([7, 21, 37, 14, 26, 11, 3]):
            x = side * (67 + 12 * i)
            p.line(G + 89, 5, x, -13 - h, x, -13 + h)
    p.oval(76, 0, 72, 54, 10)
    p.oval(29, 0, 68, 51, 8)
    p.line(57, 16, 0, 38, 0, 70)
    p.line(98, 4, -5, 42, -5, 68)
    p.line(76, 9, -46, -15, -46, 12, -38, 29, -21, 40, 20, 40, 38, 29, 46, 10, 46, -15)
    for x in (-46, 46):
        p.oval(89, x, -12, 9)
        p.oval(6, x, -12, 4)
    for offset in (-47, -8):
        p.oval(82, 0, offset, 33, 33)
    p.fill(84, -33, -47, 33, -47, 33, -8, -33, -8)
    p.fill(29, 12, -74, 26, -65, 33, -50, 33, -6, 27, 11, 14, 20, 10, 0)
    for y in range(-62, 1, 10):
        p.line(1, 5, -26, y, -5, y)
        p.line(1, 5, 6, y, 26, y)
    p.line(99, 3, -27, -55, -21, -66, -7, -74, 8, -74)
    p.line(98, 4, -3, -68, -3, 8)
    p.oval(4, 0, 11, 7)
    p.oval(G + 99, 0, 11, 4)


def mem0(p):
    # Isometric storage layers and a latency trace.
    for z in (43, 4, -35):
        p.fill(73, -100, z, 0, z - 40, 100, z, 100, z + 13, 0, z + 54, -100, z + 13)
        p.fill(23, 0, z + 40, 99, z, 99, z + 13, 0, z + 54)
        p.fill(46, -100, z, 0, z + 40, 0, z + 53, -100, z + 13)
        p.line(96, 3, -100, z, 0, z + 40, 100, z)
        p.line(5, 3, -93, z + 14, 0, z + 51, 96, z + 13)
        for x in (20, 31, 42):
            p.oval(G + 100, x, z + 47 - x * 0.4, 3)
    p.fill(7, -87, -35, 0, -69, 87, -35, 0, -1)
    for i in range(-2, 3):
        p.line(31, 1, -42 + i * 15, -18 + i * 6, 42 + i * 15, -52 + i * 6)
        p.line(31, 1, -42 + i * 15, -52 - i * 6, 42 + i * 15, -18 - i * 6)
    path = (-78, -35, -43, -35, -29, -52, -8, -18, 15, -72, 35, -35, 76, -35)
    p.line(G + 36, 11, *path)
    p.line(G + 100, 5, *path)


def project(name, draw):
    surface = Image.new("L", (W, H))
    p = Pen(surface, 256, 113)
    draw(p)
    for x, y, r in [(-128, -59, 7), (121, -47, 10), (136, -60, 3), (-137, 47, 4)]:
        p.line(G + 76, 2, x - r, y, x + r, y)
        p.line(G + 76, 2, x, y - r, x, y + r)
    art = print_frame(surface)
    art.putpalette(PAL)
    for mobile in (False, True):
        w, h = (380, 302) if mobile else (512, 277)
        image = Image.new("RGB", (w, h), BG)
        image.paste(art.crop((256 - w // 2, 0, 256 + w // 2, 218)))
        d = ImageDraw.Draw(image)
        face = font(min(48, int((w - 40) / (0.6 * len(name)))) if mobile else 33)
        y = 252 if mobile else 237
        tw = face.getlength(name)
        label_width = tw if mobile else tw + 32
        assert label_width < w
        x = (w - label_width) / 2
        d.text((x, y), name, font=face, fill=INK, anchor="lm")
        a = round(x + tw) + 12
        if mobile:
            a, y = w - 41, 36
        d.line((a, y + 8, a + 18, y - 10), fill=MINT, width=4)
        d.line((a, y - 10, a + 18, y - 10, a + 18, y + 8), fill=MINT, width=4)
        stem = name.lower() + ("-mobile" if mobile else "")
        image.save(ASSETS / (stem + ".png"), optimize=True)


if __name__ == "__main__":
    project("OsmoGrep", osmogrep)
    project("StreamSSN", streamssn)
    project("mem0-analytics", mem0)
