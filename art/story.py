"""Run python3 art/story.py with Pillow and NumPy to rebuild the profile story."""

from functools import cache
from math import cos, pi, sin
from pathlib import Path
from random import Random
from textwrap import wrap

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ART = Path(__file__).resolve().parent
ASSETS = ART.parent / "assets"
W, H = 544, 432
BG = (8, 10, 12)
INK = (229, 232, 221)
MINT = (166, 245, 157)
# Paint in two ramps of 101 tones each, then screen-print them with a glyph grid.
G = 128


def ramp(end):
    return [tuple(round(a + (b - a) * i / 7) for a, b in zip(BG, end)) for i in range(8)]


PALETTE = ramp(INK) + ramp(MINT)
PALETTE.extend([(203, 255, 193), (245, 255, 235)])
PAL = bytes(v for color in PALETTE for v in color)


@cache
def font(px, bold=True):
    return ImageFont.truetype(str(ART / ("plexbold.woff2" if bold else "plex.woff2")), px)


def ease(t, lo, hi):
    s = max(0, min(1, (t - lo) / (hi - lo)))
    return s * s * (3 - 2 * s)


def texture():
    glyphs = Image.new("L", (W, H))
    draw = ImageDraw.Draw(glyphs)
    rng = Random(42)
    for y in range(0, H, 9):
        line = "".join(rng.choice("#@*:.<>$x=018%+/\\?") for _ in range(W // 6 + 1))
        draw.text((0, y - 3), line, font=font(10), fill=255)
    bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
    return (np.array(glyphs, dtype=np.float32) / 255 - 0.21) * 1.65 + (np.tile(bayer, (H // 4, W // 4)) - 7.5) / 13


SCREEN = texture()


def print_frame(im):
    a = np.asarray(im)
    tone = (a % G).astype(np.float32) / 100
    value = tone + SCREEN * np.minimum(tone, 1 - tone)
    index = np.clip(np.rint(value * 7), 0, 7).astype("uint8")
    index[(a >= G) & (index > 0)] += 8
    index[a == 230] = 16
    index[a == 231] = 17
    return Image.fromarray(index)


class Pen:
    def __init__(self, im, x=0, y=0, scale=1, angle=0):
        self.draw = ImageDraw.Draw(im)
        self.x, self.y = x, y
        self.a, self.b = scale * cos(angle), scale * sin(angle)
        self.scale = scale

    def pt(self, x, y):
        return (round(self.x + self.a * x - self.b * y), round(self.y + self.b * x + self.a * y))

    def path(self, p):
        return [self.pt(x, y) for x, y in zip(p[::2], p[1::2])]

    def fill(self, c, *p):
        self.draw.polygon(self.path(p), fill=c)

    def line(self, c, w, *p):
        self.draw.line(self.path(p), fill=c, width=max(1, round(w * self.scale)), joint="curve")

    def oval(self, c, x, y, rx, ry=None):
        x, y = self.pt(x, y)
        rx, ry = round(rx * self.scale), round((ry if ry is not None else rx) * self.scale)
        self.draw.ellipse((x - rx, y - ry, x + rx, y + ry), fill=c)

    def text(self, c, x, y, s, size):
        self.draw.text(self.pt(x, y), s, font=font(size), fill=c, anchor="lt")


def face(im, x, y, scale, angle, t, *, turn=0, voice=False, light=0, headset=False):
    p = Pen(im, x, y, scale, angle)
    fill, line, oval = p.fill, p.line, p.oval
    rim = G + round(70 + 30 * light) if light else 96
    skin = 86
    # Jaw, temple, cheek and cast shadow from the fringe.
    fill(0, -77, -44, 5, -94, 72, -64, 83, -24, 79, 8, 94, 32, 79, 39, 72, 72, 54, 97, 23, 92, -45, 60, -75, 15)
    fill(skin, -71, -44, 7, -88, 68, -62, 80, -24, 75, 8, 90, 31, 74, 36, 69, 70, 52, 93, 20, 87, -44, 55, -70, 16)
    fill(42,
        -66, -28, 5, -84, 68, -62, 72, -45, 51, -29,
        18, -40, 1, -9, -15, 7, -8, 25, 4, 33,
        0, 46, 33, 81, 59, 81, 52, 93, 17, 85,
        -45, 55, -70, 14,
    )
    fill(13, -57, -14, -22, -20, -27, 13, -18, 38, 0, 60, 13, 74, -40, 51)
    fill(100, 1, -7, 22, -32, 50, -31, 18, -7, 4, 17, -6, 14)
    fill(68, 4, 23, 32, 12, 45, 13, 10, 33)
    fill(99, 35, 21, 52, 13, 57, 34, 75, 35, 68, 47, 29, 43)
    fill(52, 58, -4, 68, 9, 65, 25, 79, 34, 62, 32)
    line(3, 2, 60, 0, 63, 17, 71, 29, 66, 33)
    fill(0, 54, 33, 62, 32, 65, 36)
    if light:
        fill(G + 82, 79, -22, 75, 7, 90, 31, 75, 36, 71, 59, 69, 36, 81, 29, 68, 7)
        fill(G + 64, 56, 66, 69, 57, 69, 70, 53, 93, 22, 86, 49, 83)
    line(rim, 3, 72, -47, 80, -24, 75, 8, 90, 31, 74, 36, 69, 70, 52, 93)
    # The gaze follows the hand, then the screen.
    blink = min(abs(t - k) for k in (1.65, 3.2, 6.85, 8.9, 16, 17.5, 20.3, 23.7)) < 0.085
    for ex, ey, w in [(25, 0, 20), (68, -4, 9)]:
        brow = -5 + int(sin(4 * t) * 2) if voice else -2
        fill(2,
            ex - w - 6, ey - 14 + brow, ex - w + 3, ey - 20 + brow, ex + w, ey - 13, ex + w - 2, ey - 8, ex - w + 3, ey - 13 + brow,
        )
        if blink:
            line(1, 4, ex - w, ey - 1, ex, ey + 3, ex + w, ey - 1)
            continue
        fill(100, ex - w, ey, ex - 4, ey - 5, ex + w, ey, ex + w - 4, ey + 5, ex - 5, ey + 8)
        pupil = ex + turn * w * 0.43
        oval(0, pupil, ey + 1, w * 0.35, 7)
        oval(rim, pupil + 2, ey - 1, 1.8)
        fill(0,
            ex - w - 4, ey - 3, ex - w, ey - 2, ex - 4, ey - 7, ex + w, ey - 2, ex + w, ey + 1,
            ex - 4, ey - 3, ex - w + 1, ey + 2,
        )
        line(18, 1, ex - 6, ey + 9, ex + 5, ey + 8)
    # Speech and smile.
    opening = round(3 + 8 * abs(sin(t * 13))) if voice else 0
    corner = 44 if voice or turn < 0.3 else 50
    fill(1, 28, corner, 46, 48, 69, 45, 60, 51 + opening, 46, 51 + opening)
    if opening > 3:
        fill(99, 35, 48, 64, 47, 59, 50, 45, 51)
    line(30, 2, 45, 56 + opening, 55, 57 + opening, 60, 55 + opening)
    for j in range(11):
        xx = 10 + 4 * j
        yy = 67 + j * 1.5 + sin(j * 7) * 3
        line(16, 1, xx, yy, xx + 2, yy - 4)
    # Hair is built from tapered locks, with one moving forelock.
    sway = 3 * sin(t * 3)
    locks = (
        -68, 39, -92, 23, -83, 20, -109, -6, -94, -5, -109, -36, -99, -34,
        -107, -62, -89, -53, -96, -87, -72, -76, -70, -97, -40, -94, -6, -119,
        -11, -107, 18, -113, 46, -105, 79, -113, 69, -102, 102, -96, 86, -80,
        99, -78, 88, -61, 94, -40, 74, -56, 74, -32, 53, -54, 31 + sway, -28,
        33 + sway, -45, -2, -20, 3, -39, -20, -23, -29, 13, -42, 1, -55, 17,
    )
    line(72, 5, *locks[:44])
    fill(2, *locks)
    fill(26,
        -103, -58, -86, -50, -91, -81, -60, -68, -66, -91,
        -31, -91, -17, -102, -25, -89, 14, -103, 44, -99,
        75, -110, 43, -91, 5, -89, -26, -73, -44, -51,
        -45, -64, -67, -39, -65, -52, -89, -24,
    )
    fill(53, -93, -83, -58, -72, -31, -92, 15, -109, -41, -74, -45, -63)
    fill(43, -90, -18, -59, -46, -62, -25, -80, 4, -69, -26)
    fill(30, -44, -12, -10, -66, 31, -83, 68, -90, 92, -96, 75, -78, 50, -79, 26, -67, -5, -58)
    fill(57, -17, -75, 15, -93, 42, -91, 75, -105, 49, -87, 8, -86)
    fill(15, 6, -39, 26, -62, 76, -76, 88, -54, 62, -66, 44, -59, 38, -42, 38, -56)
    line(rim, 3, -63, -92, -39, -92, -8, -115, -13, -105, 16, -112, 47, -104, 78, -112, 69, -102, 99, -96, 85, -80)
    line(rim, 2, 49, -85, 77, -90, 91, -96)
    line(rim, 2, 57, -56, 71, -39, 70, -55, 91, -43, 87, -59)
    line(72, 1, -66, -63, -42, -81, -29, -83)
    # Ear and an optional call headset with a boom mic.
    fill(10, -29, 11, -50, -7, -64, 0, -64, 20, -48, 37, -34, 37, -28, 28)
    fill(69, -29, 15, -48, -3, -61, 2, -60, 18, -45, 34, -34, 32)
    line(19, 3, -53, 14, -52, 7, -39, 11, -43, 20, -36, 24)
    if headset:
        line(5, 19, 9, -109, -23, -87, -49, -34, -51, 1)
        line(87, 5, 8, -113, -23, -91, -49, -35, -54, 0)
        oval(79, -49, 8, 32, 43)
        oval(3, -48, 8, 30, 40)
        oval(44, -52, 8, 21, 31)
        oval(9, -53, 8, 18, 27)
        line(G + 95, 4, -60, 1, -51, 8, -60, 15)
        line(0, 9, -40, 30, -16, 59, 20, 65, 38, 61)
        line(83, 2, -40, 29, -15, 56, 20, 62, 36, 59)
        oval(2, 36, 60, 14, 7)
        line(G + 96, 3, 41, 58, 46, 58)


def hoodie(im, x, y, scale, light=0):
    p = Pen(im, x, y, scale)
    fill, line = p.fill, p.line
    rim = G + 75 if light else 80
    fill(32, -55, 6, -7, 28, 30, 75, 35, 126, -57, 82, -81, 64)
    fill(6, -53, 26, 30, 85, 30, 99, -47, 67)
    fill(64,
        -105, 84, -113, 51, -99, 30, -69, 24, -43, 45,
        -4, 79, 46, 95, 84, 79, 119, 111, 116, 128,
        157, 161, 175, 234, 181, 330, -177, 330, -165, 183,
        -157, 145, -143, 125, -106, 105,
    )
    fill(7,
        -105, 87, -109, 52, -95, 33, -69, 28, -47, 48,
        -4, 85, 49, 98, 86, 85, 114, 110, 110, 130,
        154, 164, 169, 234, 178, 330, -175, 330, -162, 188,
        -152, 147, -141, 129, -101, 107,
    )
    fill(29, -105, 51, -75, 43, -38, 71, 31, 107, 53, 131, 21, 120, -59, 87, -107, 78)
    fill(50, -102, 75, -41, 87, 45, 129, -64, 94)
    fill(31, -58, 111, -111, 117, -146, 143, -154, 164, -98, 136, -73, 144, -97, 130, -57, 123, -9, 138)
    fill(18, -38, 131, 50, 157, 64, 214, 20, 202, -13, 154)
    fill(24, 50, 134, 84, 96, 106, 108, 73, 122, 116, 119, 85, 131, 124, 157, 128, 215, 112, 182, 83, 153)
    fill(30, -164, 227, -146, 162, -102, 144, -73, 159, -104, 154, -143, 193, -136, 178)
    fill(20, -144, 255, -96, 201, -68, 184, -124, 244)
    line(rim, 3, 24, 96, 46, 100, 85, 83, 115, 110, 114, 129, 156, 163)
    line(40, 2, -68, 144, -45, 168, -31, 227, -2, 256)
    for a in (26, 76):
        p.oval(74, a, 137, 5)
        p.oval(3, a, 137, 3)
        line(58, 3, a, 139, a + 6, 173, a + 4, 213)
        line(89, 3, a + 4, 213, a + 4, 223)
    line(G + 90, 5, -37, 181, -25, 191, -37, 201)
    line(G + 90, 5, -21, 201, -6, 201)


def wave(im, x, y, angle):
    p = Pen(im, x, y, 1, angle)
    fill, line = p.fill, p.line
    # The fingers fan out with the wrist instead of sliding across the palm.
    fingers = [(-30, -62, -49, -127, 10), (-11, -75, -15, -146, 10), (9, -73, 18, -136, 9), (26, -60, 45, -110, 8)]
    for w, c in [(5, 1), (0, 83)]:
        for x0, y0, x1, y1, r in fingers:
            line(c, 2 * r + w, x0, y0, x1, y1)
            p.oval(c, x1, y1, r + w * 0.5)
    for x0, y0, x1, y1, r in fingers:
        line(40, 5, x0 + 4, y0, x1 + 5, y1)
        line(44, 1, x1 - 3, y1 + 17, x1 + 4, y1 + 16)
    fill(1, -23, 15, -35, -20, -69, -65, -67, -76, -57, -77, -37, -58, -34, -70, 34, -64, 29, -22, 22, 5, 26, 21)
    fill(85,
        -20, 13, -32, -20, -67, -66, -65, -73, -58, -74,
        -33, -51, -36, -72, -15, -79, 13, -79, 33, -65,
        26, -21, 20, 4, 22, 16,
    )
    fill(48, 28, -68, 13, -23, -1, -10, -5, 6, 20, 10, 26, -20)
    fill(53, -56, -63, -32, -47, -19, -39, -15, -25, -35, -47)
    line(16, 2, -27, -59, -7, -54, 9, -55)
    line(32, 2, -5, -49, -14, -39, -10, -18)
    line(31, 2, 20, -62, 9, -53, 0, -34)
    line(98, 2, -21, -15, -27, -22, -34, -35)
    if angle > 0.32:
        return
    for s in (-1, 1):
        for i in (0, 1):
            u = s * (59 + 12 * i)
            line(G + 90 - i * 21, 3, u, -147 + 11 * i, u + s * 11, -133, u + s * 15, -113 - i * 6)


def palm(im, x, y, scale, angle, light):
    p = Pen(im, x, y, scale, angle)
    fill, line = p.fill, p.line
    glow = G + 97 if light else 96
    # Fingers curl at different heights under the sphere.
    fill(65,
        -16, -14, 5, -28, 19, -54, 29, -60, 33, -54,
        28, -36, 17, -20, 52, -23, 90, -40, 111, -67,
        121, -69, 119, -57, 99, -31, 134, -51, 145, -50,
        142, -42, 108, -10, 31, 15,
    )
    line(glow, 3, -15, -15, 4, -30, 19, -54, 29, -59)
    line(16, 3, 46, -16, 91, -35, 115, -60)
    fill(26, -16, -13, 27, -19, 58, -17, 98, -21, 129, -41, 141, -43, 137, -34, 116, -13, 64, 17, 28, 23, 8, 29)
    fill(88,
        -18, -13, 8, -23, 46, -22, 66, -32, 83, -32,
        88, -27, 75, -19, 50, -10, 79, -11, 108, -21,
        123, -31, 132, -30, 124, -17, 100, 0, 74, 14,
        39, 24, 9, 32, -3, 22,
    )
    fill(49, -4, 12, 42, 9, 85, -3, 115, -18, 94, 0, 57, 17, 9, 32)
    fill(35, 12, -8, 36, -14, 78, -26, 56, -12, 39, -8)
    line(glow, 4, -18, -12, 9, -23, 46, -22, 67, -32, 84, -32)
    line(glow, 3, 73, -13, 110, -24, 138, -48)
    line(0, 2, 58, -14, 80, -16, 99, -23)
    line(6, 2, 67, 6, 92, -6, 115, -14)


def sleeve(im, x, y, spread):
    p = Pen(im)
    # Elbow stays low as the wrist rolls from the wave to an open hand.
    p.fill(0, x - 35, y - 8, x + 32, y + 6, x + 76, 414, x + 68, 435, x - 100, 435, x - 117, 372, x - 63, y + 63)
    p.fill(10,
        x - 33, y - 5, x + 30, y + 7, x + 37, y + 41, x + 54, y + 53, x + 51, y + 82,
        x + 67, 422, x + 60, 439, x - 96, 439, x - 112, 389, x - 55, y + 57,
    )
    p.fill(
        27, x - 34, y + 6, x + 19, y + 17, x - 25, y + 27, x - 51, y + 78, x - 86, 401, x - 102, 403, x - 54, y + 56
    )
    p.fill(43, x - 55, y + 57, x - 29, y + 43, x + 4, y + 46, x - 30, y + 49)
    p.fill(26, x + 31, y + 41, x + 50, y + 54, x + 8, y + 81, x + 38, y + 55, x - 6, y + 52)
    p.line(69, 3, x - 19, y + 3, x - 36, y + 6, x - 43, y + 43, x - 57, y + 57, x - 92, 393)
    p.line(80, 3, x + 29, y + 9, x + 38, y + 42, x + 53, y + 53, x + 51, y + 86, x + 67, 424)
    cuff = Pen(im, x, y, 1, 0.13 - 0.63 * spread)
    cuff.fill(38, -33, -3, 34, -4, 36, 30, -36, 33)
    cuff.line(90, 2, -34, -4, 34, -5, 36, 30)
    for i in range(-30, 34, 6):
        cuff.line(6, 3, i, 0, i - 1, 27)
    if spread > 0.55:
        cuff.line(G + 80, 3, -28, -3, 34, -5)


def plasma(im, x, y, r, t):
    if r < 1:
        return
    p = Pen(im, x, y, r / 74)
    # Concentric halftone glow and electrical filaments attached to the glass.
    for radius, c in [
        (105, 4),
        (95, 7),
        (85, 12),
        (77, 45),
        (74, 92),
        (72, 28),
        (68, 16),
        (60, 10),
        (51, 6),
        (35, 10),
        (24, 17),
        (16, 35),
    ]:
        p.oval(G + c, 0, 0, radius)
    for i in range(10):
        angle = i * pi / 5 + sin(t * 2 + i * 3) * 0.32 + t * 0.59
        trail = []
        for j in range(13):
            d = 6 + j * 5.5
            a = angle + 0.20 * sin(t * 7.2 + i * 2 + j * 0.6) + 0.095 * cos(j * 7 + t * 14 + i * 22)
            trail.extend((d * cos(a), d * sin(a)))
        p.line(G + 44, 5, *trail)
        p.line(230 if i % 2 else G + 92, 2, *trail)
        p.oval(231, *trail[-2:], 2)
        p.line(G + 69, 1,
            *trail[8:14], 51 * cos(angle - 0.3), 51 * sin(angle - 0.3), 63 * cos(angle - 0.23), 63 * sin(angle - 0.23),
        )
    for i in range(2):
        a = t * 3.3 + i * pi
        arc = []
        for j in range(13):
            b = a + j * 0.052
            arc.extend((74 * cos(b), 74 * sin(b)))
        p.line(231, 3, *arc)
    p.oval(G + 93, 0, 0, 13)
    p.oval(231, 0, 0, 8)
    p.line(231, 2, -26, 0, 26, 0)
    p.line(231, 2, 0, -21, 0, 21)
    # The plasma settles into a network as the signal reaches the output layer.
    reveal = ease(t, 4.32, 4.96)
    if reveal:
        p.oval(G + 5, 0, 0, 61 * reveal)
        net = Pen(im, x, y, reveal * r / 74)
        layers = [(-26, 0, 26), (-36, -12, 12, 36), (-15, 15)]
        pulse = ((t - 4.32) * 2) % 2
        for i, nodes in enumerate(layers):
            left = (i - 1) * 38
            if i < 2:
                for start in nodes:
                    for end in layers[i + 1]:
                        net.line(G + 48, 2, left, start, left + 38, end)
                        if i <= pulse < i + 1:
                            net.oval(231, left + (pulse - i) * 38, start + (pulse - i) * (end - start), 2)
            for h in nodes:
                net.oval(G + 16, left, h, 8)
                net.oval(231 if abs(pulse - i) < 0.28 else G + 95, left, h, 5)
    rng = Random(16)
    for i in range(24):
        phase = (rng.random() + t * 0.6) % 1
        a = rng.random() * 2 * pi + t * 0.35
        d = 79 + phase * 44
        xx, yy = d * cos(a), d * sin(a)
        c = G + int(96 * (1 - phase))
        if i % 4 == 0 and r > 45:
            p.text(c, xx - 2, yy - 4, "01+*<>"[i // 4], 12)
        else:
            p.oval(c, xx, yy, 2)


def robot(im, x, y, t):
    """The two feet stay planted while the chassis bobs and the claw waves."""
    p = Pen(im, x, y)
    bob = round(3 * sin(t * 5))
    for s in (-1, 1):
        foot = 19 * s
        p.line(42, 14, foot, -13, 13 * s, -44 + bob)
        p.oval(91, foot, -18, 10)
        p.oval(12, foot, -18, 6)
        p.oval(81, foot, -5, 16, 8)
        p.line(18, 3, foot - 14, -2, foot + 14, -2)

    p = Pen(im, x, y + bob)
    lift = ease(t, FAREWELL - 0.9, FAREWELL - 0.12)
    for s in (-1, 1):
        # Shoulder, elbow and wrist are linked by two fixed-length segments.
        raised = lift if s == 1 else 0
        upper = 0.44 + 1.03 * raised
        lower = 0.22 + raised * (2.84 + 0.52 * sin(8 * t))
        elbow = (s * (34 + 39 * sin(upper)), -71 + 39 * cos(upper))
        wrist = (elbow[0] + s * 36 * sin(lower), elbow[1] + 36 * cos(lower))
        p.line(39, 13, s * 34, -71, *elbow, *wrist)
        p.line(96, 3, s * 34, -74, *elbow, *wrist)
        p.oval(91, *elbow, 10)
        p.oval(8, *elbow, 7)
        p.oval(G + 80, *elbow, 3)
        claw = Pen(im, *p.pt(*wrist), angle=-s * lower)
        claw.oval(54, 0, 0, 10)
        for finger in (-1, 1):
            claw.line(95, 5, 0, 0, finger * 12, 7, finger * 12, 17, finger * 7, 21)

    p.fill(87, -38, -83, 38, -83, 29, -34, 18, -26, -18, -26, -29, -34)
    p.fill(46, -38, -83, -20, -66, -16, -33, 26, -33, 18, -26, -18, -26, -29, -34)
    p.oval(1, 1, -55, 17)
    p.oval(G + 58, 1, -55, 12)
    p.oval(230, 1, -55, 7)
    p.line(53, 21, 0, -102, 0, -83)
    head = Pen(im, x, y - 129 + bob, angle=0.12 * sin(3 * t))
    head.line(72, 4, 0, -32, 0, -57)
    head.oval(G + 85, 0, -58, 7)
    head.oval(231, 0, -58, 3)
    head.line(48, 24, -61, 0, 61, 0)
    head.fill(92, -56, -27, -43, -40, 43, -40, 56, -27, 56, 21, 41, 35, -41, 35, -56, 21)
    head.fill(46, -56, -27, -44, -14, -41, 22, 48, 22, 41, 35, -41, 35, -56, 21)
    head.fill(1, -46, -16, -36, -26, 36, -26, 46, -16, 46, 11, 36, 22, -36, 22, -46, 11)
    for ex in (-21, 21):
        if t < FAREWELL:
            head.oval(G + 98, ex - 3, -3, 5, 10 if abs(t - ROBOT_START - 1) > 0.1 else 1)
        else:
            head.line(G + 96, 5, ex - 8, -1, ex, -10, ex + 8, -1)
    head.line(90, 3, -7, 6, 0, 10, 7, 6)


def hello(im, t):
    a = ease(t, 2.68, 3.46)
    power = ease(t, 3.40, 4.51)
    z = sin(t * 3)
    x = 196 - 13 * a
    y = 156 + 4 * z + 6 * a
    hoodie(im, x, y, 1.07, power)
    face(
        im,
        x + 3 * z,
        y,
        1.07,
        -0.05 + 0.07 * sin(t * 3.5) + 0.10 * a,
        t,
        turn=a - ease(t, FAREWELL - 0.24, FAREWELL + 0.32),
        voice=(0.18 < t < 1.3 or 1.55 < t < 2.48 or FAREWELL + 0.25 < t < FAREWELL + 1.72),
        light=power,
    )
    hand_x = 412 - 73 * a
    hand_y = 248 + 74 * a + 4 * sin(t * 3.4)
    if t >= ROBOT_START:
        robot(im, hand_x + 59, hand_y - 27, t)
    elif power:
        plasma(im, 410 + 6 * sin(t * 3.4), 242 - power * (79 + 8 * sin(t * 3)), (73 + 4 * sin(7 * t)) * power, t)
    if a < 0.52:
        wave(im, hand_x, hand_y, 0.29 * sin(t * 7.6) + 1.12 * ease(a, 0.1, 0.53))
    else:
        palm(im, hand_x, hand_y, 0.86, -0.15 - 0.7 * (1 - a), power)
    sleeve(im, hand_x, hand_y, a)


def city(p, t):
    rng = Random(98)
    for x in range(0, W, 28):
        y = rng.randrange(42, 154)
        p.fill(5, x, y, x + 23, y, x + 23, 259, x, 259)
        if x % 3 == 0:
            p.line(21, 1, x + 10, y, x + 10, y - 20)
            p.oval(55 if sin(5 * t) > 0 else 9, x + 10, y - 20, 1)
        for j in range(y + 6, 214, 11):
            for k in range(x + 4, x + 22, 6):
                if rng.random() > 0.58:
                    p.line(rng.choice([13, 20, 28, 38]), 2, k, j, k + 2, j)
    for j in range(70):
        x, y = rng.randrange(W), rng.randrange(130)
        p.oval(35 + round(27 * sin(t * 2 + j)), x, y, 1)
    p.line(15, 3, 0, 213, W, 213)
    for x in (29, 270, 497):
        p.line(0, 12, x, 19, x, 211)
        p.line(13, 3, x, 19, x, 211)


# Positions in key pitches, measured from the hinge. Both camera angles and
# each fingertip use these same coordinates.
KEYS = {}
for row, (offset, chars) in enumerate(((0.5, "`1234567890-="), (2, "qwertyuiop[]\\"), (2.25, "asdfghjkl;'"), (2.75, "zxcvbnm,./"))):
    for col, key in enumerate(chars):
        KEYS[key] = (offset + col, 1.35 + row, 1)
KEYS.update(
    {
        "del": (14, 1.35, 2),
        "tab": (0.75, 2.35, 1.5),
        "caps": (0.875, 3.35, 1.75),
        "enter": (13.875, 3.35, 2.25),
        "shift": (1.125, 4.35, 2.25),
        "rshift": (13.625, 4.35, 2.75),
        "fn": (0.625, 5.35, 1.25),
        "alt": (1.875, 5.35, 1.25),
        "cmd": (3.25, 5.35, 1.5),
        " ": (7.25, 5.35, 6.5),
        "opt": (11.25, 5.35, 1.5),
        "left": (12.5, 5.35, 1),
        "up/down": (13.5, 5.35, 1),
        "right": (14.5, 5.35, 1),
    }
)
# Both cameras use the same keystrokes, including Shift+, and Shift+Enter to run.
TEST, BACK, FIX, RETEST = 135, 151, 164, 172
DOWN, LIFT = 0.04, 0.86
STROKES = [(90 + 3 * i, key) for i, key in enumerate("return pct < 20")]
STROKES += [(TEST, "enter"), (BACK, "left"), (BACK + 3, "left"), (BACK + 6, "left"), (FIX, "="), (RETEST, "enter")]
HOMES = "asdfjkl; "
FINGER = {"r": 3, "e": 2, "t": 3, "u": 4, "n": 4, " ": 8, "p": 7, "c": 2, "<": 5, "2": 1, "0": 7, "enter": 7, "left": 7, "=": 7}
PRESSES = [(when, FINGER[key], "," if key == "<" else key) for when, key in STROKES]
PRESSES += [(when, 0, "shift") for when, key in STROKES if key in ("<", "enter")]


def typing_state(frame):
    code, cursor, result = "", 0, None
    for when, key in STROKES:
        if when > frame:
            break
        if key == "left":
            cursor -= 1
        elif key == "enter":
            result = code == "return pct <= 20"
        else:
            code = code[:cursor] + key + code[cursor:]
            cursor += 1
            result = None
    return code, cursor, result


def display(frame):
    code, cursor, result = typing_state(frame)
    lcd = Image.new("L", (412, 244))
    d = ImageDraw.Draw(lcd)
    d.rounded_rectangle((0, 0, 411, 243), 12, fill=12, outline=89, width=3)
    d.rounded_rectangle((7, 7, 404, 233), 7, fill=1)
    d.ellipse((204, 4, 208, 8), fill=47)
    for i in range(3):
        d.ellipse((21 + i * 12, 24, 27 + i * 12, 30), fill=G + 85 if not i else 43)
    d.text((67, 28), "battery.py", font=font(17), fill=84, anchor="lm")
    d.rounded_rectangle((350, 21, 381, 34), 3, outline=84, width=2)
    d.rectangle((383, 25, 385, 30), fill=84)
    d.rectangle((354, 24, 359, 31), fill=G + 89)
    d.line((10, 47, 401, 47), fill=23, width=2)
    face = font(23)
    for index, line in enumerate(("def low_battery(pct):", "    " + code)):
        y = 77 + 38 * index
        d.text((24, y), str(index + 1), font=font(19), fill=45, anchor="lm")
        d.text((53, y), line, font=face, fill=94, anchor="lm")
        k = 3 if not index else 10
        d.text((53, y), line[:k], font=face, fill=G + 96, anchor="lm")
    cx = 53 + face.getlength("    " + code[:cursor])
    if result is None or BACK <= frame < RETEST:
        d.rectangle((cx - 1, 102, cx + 1, 128), fill=G + 100)
    if frame >= FIX:
        d.text((53 + face.getlength("    return pct "), 115), "<=", font=face, fill=G + 100, anchor="lm")
    d.line((10, 151, 401, 151), fill=27, width=2)
    if result is not None:
        d.text((25, 190), "Alert at 20%", font=font(22), fill=89, anchor="lm")
        status, color = ("PASS", G + 100) if result else ("FAIL", 99)
        d.text((380, 190), status, font=font(25), fill=color, anchor="rm")
        if result:
            d.line((274, 189, 281, 197, 295, 180), fill=color, width=5)
        else:
            d.line((278, 182, 292, 196), fill=color, width=4)
            d.line((292, 182, 278, 196), fill=color, width=4)
    else:
        d.text((25, 190), "Test at 20%", font=font(20), fill=68, anchor="lm")
        d.text((380, 190), "Shift + Enter", font=font(16), fill=54, anchor="rm")
    return lcd


def wide(u, v, z=0):
    return (279 + 14 * (u + 0.75) - 10.1 * v, 251 + 3 * (u + 0.75) + 7.8 * v - 16 * z)


def close(u, v, z=0):
    return (272 + (u - 7.5) * (25 + 0.55 * v), 252 + 15.5 * v - 19 * z)


def laptop(im, frame, project):
    p = Pen(im)
    lcd = display(frame)
    if project is close:
        im.paste(lcd, (66, 8))
    else:
        # Project the editor onto the tilted lid, keeping its base on the hinge.
        x, y = wide(-0.75, 0)
        end_x, end_y = wide(15.75, 0)
        matrix = np.array([[(end_x - x) / 412, -19 / 244, x + 19], [(end_y - y) / 412, 163 / 244, y - 163], [0, 0, 1]])
        projected = lcd.transform(im.size, Image.Transform.AFFINE, np.linalg.inv(matrix)[:2].flatten(), Image.Resampling.BILINEAR)
        im.paste(projected, mask=projected.point(lambda v: 255 if v else 0))

    def plate(tone, u, v, w, h, z=0):
        p.fill(tone, *project(u, v, z), *project(u + w, v, z), *project(u + w, v + h, z), *project(u, v + h, z))

    plate(1, -0.85, 0, 16.7, 10.7, -0.65)
    plate(34, -0.75, 0, 16.5, 10.65, -0.4)
    plate(72, -0.75, 0, 16.5, 10.65)
    plate(9, 0.6, 0, 13.8, 0.34)
    plate(30, 4.5, 6.48, 6, 3.53)
    plate(66, 4.58, 6.59, 5.84, 3.31)
    plate(39, 6.3, 10.42, 2.4, 0.23)
    p.line(97, 2, *project(-0.75, 10.65), *project(15.75, 10.65))
    pressed = {key: abs(when - frame) for when, _, key in PRESSES if abs(when - frame) <= 1}
    for key, (u, v, width) in KEYS.items():
        active = pressed.get(key) == 0
        h = DOWN if active else 0.17
        plate(G + 97 if key in pressed else 25, u - width / 2, v - 0.48, width, 0.96)
        plate(G + 99 if active else G + 47 if key in pressed else 5, u - width / 2 + 0.06, v - 0.42, width - 0.12, 0.84, h)
        if key == "up/down":
            p.line(53, 1, *project(u - 0.45, v, h), *project(u + 0.45, v, h))
            for direction in (-1, 1):
                p.line(
                    86,
                    1,
                    *project(u - 0.12, v + direction * 0.13, h),
                    *project(u, v + direction * 0.32, h),
                    *project(u + 0.12, v + direction * 0.13, h),
                )
        elif project is close and key != " ":
            label = {"left": "<", "right": ">", "rshift": "shift"}.get(key, key)
            p.draw.text(
                project(u, v, h), label.upper(), font=font(10 if len(label) > 1 else 12), fill=0 if active else 70, anchor="mm"
            )
        elif key != " ":
            p.line(45, 1, *project(u - 0.1, v, h), *project(u + 0.1, v, h))


def fingertip(frame, i):
    u, v, _ = KEYS[HOMES[i]]
    if i == 8:
        u = 6.52
    v += (0.66, -0.04, -0.32, 0.2, 0.2, -0.32, -0.04, 0.66, 0)[i]
    lift = 0.55 + 0.10 * sin(frame * 0.51 + i * 1.4)
    for when, finger, key in PRESSES:
        distance = abs(when - frame)
        if finger == i and distance < 3:
            tx, ty, _ = KEYS[key]
            reach = ease(3 - distance, 0, 2)
            u += (tx - u) * reach
            v += (ty - v) * reach
            lift = DOWN if distance == 0 else LIFT
    return u, v, lift


def typing_hand(im, frame, project, right):
    p = Pen(im)
    near = project is close
    width = 18 if near else 11
    tone = 89 if right or near else 68
    first = 4 if right else 0
    tips = [fingertip(frame, first + i) for i in range(4)]
    # Let the wrist follow the reach while the other fingers hover over home row.
    offset = sum(tip[0] - KEYS[HOMES[first + i]][0] for i, tip in enumerate(tips)) * 0.38
    reach = sum(tip[1] - 3.475 for tip in tips) * 0.34
    cx = (9.75 if right else 3.75) + offset
    knuckles = [(cx + i - 1.5, 5.8 + reach + 0.29 * abs(i - 1.5), 1.15) for i in range(4)]
    wx = cx + (0.7 if right else -0.7)
    wrist = 9 + reach * 0.62
    if near:
        p.fill(
            12,
            *project(wx - 1.78, wrist - 0.45, 0.7),
            *project(wx + 1.78, wrist - 0.45, 0.7),
            *project(wx + 2.38, 13),
            *project(wx - 2.38, 13),
        )

    def segment(points, c, r):
        for thickness, col in [(r + 4, 2), (r, c - 28), (r - 4, c)]:
            p.line(col, thickness, *(coord for point in points for coord in point))
            for point in points:
                p.oval(col, *point, thickness / 2)

    thumb = (7.53 + offset * 0.75, 6.37 + reach, 0.56) if right else fingertip(frame, 8)
    side = -1 if right else 1
    segment([project(wx, wrist - 1, 0.74), project(cx + side * 1.68, 7.25 + reach, 0.61), project(*thumb)], tone - 10, width + 3)
    for i, (base, tip) in enumerate(zip(knuckles, tips)):
        x, v, _ = base
        tx, tv, tz = tip
        if DOWN < tz < LIFT:
            tx += offset * 0.55
            tv += reach * 0.45
        arch = 1.07 + tz * 0.56
        points = [
            project(*base),
            project(0.56 * x + 0.44 * tx, 0.5 * (v + tv), arch),
            project(0.15 * x + 0.85 * tx, 0.2 * v + 0.8 * tv, (arch + tz) * 0.6),
            project(tx, tv, tz),
        ]
        finger_width = width - 3 if first + i in (0, 7) else width
        segment(points, tone, finger_width)
        p.line(98, 3, *points[1], *points[2])
        p.line(tone - 45, 2, points[1][0] - 4, points[1][1], points[1][0] + 3, points[1][1] - 1)
        p.oval(G + 100 if tz == DOWN else 99, *points[-1], finger_width * 0.32, finger_width * 0.26)
    a = project(cx - 1.79, 6.24 + reach, 1.15)
    b = project(cx + 1.79, 6.24 + reach, 1.15)
    l = project(wx - 1.36, wrist, 0.68)
    r = project(wx + 1.36, wrist, 0.68)
    p.fill(
        tone, *a, *project(cx, 5.8 + reach, 1.15), *b, *project(cx + 1.85, 7 + reach, 0.8), *r, *l, *project(cx - 1.85, 7 + reach, 0.8)
    )
    p.fill(
        tone - 33,
        *a,
        *project(cx - 1.1, 6.2 + reach, 1.18),
        *project(wx - 0.56, wrist - 0.5, 0.8),
        *r,
        *l,
        *project(cx - 1.85, 7 + reach, 0.8),
    )
    for i in range(3):
        p.line(tone - 31, 2, *project(cx + i - 1, 6.2 + reach, 1.15), *project(wx + (i - 1) * 0.75, wrist - 1.3, 1))
    p.line(90, 2, *b, *project(cx + 1.85, 7 + reach, 0.8), *r)
    if near:
        p.line(43, 15, *project(wx - 1.68, wrist, 0.66), *project(wx + 1.68, wrist, 0.66))
        for i in range(-8, 9):
            p.line(7, 3, *project(wx + i * 0.2, wrist - 0.38, 0.7), *project(wx + i * 0.2, wrist + 0.6, 0.63))
    return project(wx, wrist - 0.2, 0.75)


def desk(im, t):
    p = Pen(im)
    city(p, t)
    fill, line = p.fill, p.line
    # Desk, chair, and the pool of light under the laptop.
    fill(13, 0, 257, W, 257, W, 405, 0, 405)
    fill(24, 291, 267, 538, 344, 331, 390, 167, 342)
    for j in range(19):
        x = round((j * 163) % W)
        line(31, 1, x, 260 + j * 7, x + 48, 260 + j * 7)
    line(76, 3, 0, 405, W, 405)
    line(18, 9, 0, 412, W, 412)
    fill(45, 0, 110, 41, 110, 68, 131, 116, 432, 17, 432)
    fill(7, 0, 118, 38, 116, 55, 131, 99, 432, 10, 432)
    line(24, 7, 9, 133, 22, 246, 47, 335, 49, 432)
    z = sin(t * 3.4)
    hoodie(im, 137, 131 + z * 2, 0.706, 0.7)
    face(im, 148 + 4 * z, 131 + 3 * z, 0.72, 0.29 + 0.04 * sin(t * 4) - 0.17 * ease(t, 8.6, 9.4), t, turn=1, light=0.6)
    frame = round(t * 1000 / FRAME_MS)
    laptop(im, frame, wide)
    # A match cut carries the same ball of light into the code editor.
    a = ease(t, DESK, DESK + 0.72)
    if a < 1:
        plasma(im, 407, 160 + 26 * a, 74 * (1 - a), t)
    x, y = typing_hand(im, frame, wide, False)
    fill(26, 198, 222, 212, 257, x - 11, y - 22, x + 6, y + 14, 180, 326, 154, 276)
    line(70, 3, 205, 234, x - 11, y - 22)
    line(4, 13, x - 9, y - 19, x + 1, y + 12)
    x, y = typing_hand(im, frame, wide, True)
    fill(7, 59, 231, 108, 224, 151, 305, x - 13, y - 23, x + 2, y + 17, 110, 374, 80, 366, 53, 268)
    line(69, 3, 59, 231, 108, 224, 151, 305, x - 13, y - 23, x + 2, y + 17, 110, 374, 80, 366, 53, 268)
    fill(36, 62, 233, 91, 222, 124, 244, 111, 242, 93, 234, 67, 259, 91, 341, 71, 312)
    fill(28, 84, 347, 127, 321, 152, 331, 133, 344, 121, 353, 138, 337, x - 23, y - 18, x - 16, y - 9, 176, 333, 136, 359)
    fill(27, 97, 368, x - 18, y + 9, 151, 364)
    line(2, 19, x - 14, y - 19, x, y + 16)
    for j in range(5):
        line(47, 2, x - 25 + 5 * j, y - 17 - 2 * j, x - 11 + 5 * j, y + 20 - 2 * j)
    # Steam trails rise from the cup.
    for j in range(2):
        for i in range(23):
            xx = 460 + j * 15 + 6 * sin(i * 0.25 + 4 * t + j)
            p.oval(round((24 - abs(i - 10)) * 1.7), xx, 349 - ((i * 2 + 17 * t) % 46), 1)
    p.oval(65, 503, 376, 16, 17)
    p.oval(7, 503, 376, 12, 12)
    fill(58, 444, 350, 494, 350, 490, 394, 485, 398, 452, 398, 448, 394)
    fill(19, 456, 351, 492, 351, 488, 393, 481, 397, 465, 397)
    p.oval(94, 469, 350, 25, 5)
    p.oval(3, 469, 350, 21, 3)
    p.text(G + 96, 461, 369, ">_", 15)


def detail(im, t):
    frame = round(t * 1000 / FRAME_MS)
    p = Pen(im)
    p.fill(10, 0, 0, W, 0, W, H, 0, H)
    for i in range(16):
        p.line(21, 1, 0, i * 29, W, i * 29)
    laptop(im, frame, close)
    for right in (False, True):
        typing_hand(im, frame, close, right)


def audio(p, x, y, t):
    for i in range(5):
        height = 2 + round(abs(sin(i * 1.7 + t * 11)) * (13 - abs(i - 2) * 4))
        p.line(G + 93, 4, x + i * 7, y - height, x + i * 7, y + height)


def customer(im, y, t, second, talking):
    panel = Image.new("L", (216, 155), 7)
    pen = Pen(panel)
    pen.line(20, 7, 0, 105, 216, 105)
    for j in range(4):
        pen.line(15, 4, 150, 19 + j * 11, 207, 19 + j * 11)
    xx = 104 + sin(t * 2) * 3
    yy = 70 + 2 * sin(t * 6) if talking else 69 + 2 * cos(t * 3)
    p = Pen(panel, xx, yy, 1, 0.045 * sin(4 * t + second))
    fill, oval, line = p.fill, p.oval, p.line
    skin = 84 if second else 57
    if second:
        oval(38, 15, -31, 37)
        oval(1, 15, -31, 35)
        oval(26, 1, -10, 44, 50)
        oval(1, 2, -8, 42, 49)
    else:
        oval(19, 0, -12, 43, 44)
        for i in range(8):
            a = i * 0.38
            oval(38, 32 * cos(a), -21 - 25 * sin(a), 12)
            oval(0, 31 * cos(a), -19 - 23 * sin(a), 12)
    for sign in (-1, 1):
        oval(skin, 36 * sign, 2, 7, 12)
    fill(34, -16, 29, 14, 28, 21, 55, 55, 74, -58, 74, -22, 53)
    fill(skin, -35, -23, -24, -37, -7, -40, 18, -32, 34, -26, 35, 8, 27, 29, 10, 43, -10, 43, -30, 28, -36, 8)
    fill(32, 18, -31, 34, -26, 35, 12, 24, 31, 8, 41, 23, 15)
    if second:
        fill(4, -40, -14, -31, -39, 1, -47, 29, -30, 20, -4, 17, -22, -2, -32, -23, -11, -20, -20)
    else:
        fill(9, -39, -8, -36, -39, 30, -41, 38, -15, 24, -27, 13, -22, 19, -30, 0, -26, -18, -30, -32, -18)
        fill(11, -35, 0, -21, 23, -13, 16, 10, 16, 22, 26, 34, 3, 30, 30, 13, 45, -12, 45, -31, 28)
    for sign in (-1, 1):
        ex = sign * 17
        line(2, 3, ex - 10, -11, ex, -14, ex + 9, -12)
        if not second:
            oval(1, ex, -1, 16, 14)
            oval(71, ex, -1, 13, 11)
            line(99, 2, ex + 3, -7, ex + 8, -4)
        line(3, 2, ex - 8, -2, ex - 3, -4, ex + 5, -2)
        if (t + 0.5 * second) % 3 > 0.15:
            oval(0, ex - 2, -1, 3, 5)
    line(15, 2, -3, 0, -6, 10, 0, 12)
    if talking:
        fill(1, -15, 19, 10, 19, 6, 23 + 5 * abs(sin(14 * t)), -8, 23 + 5 * abs(sin(14 * t)))
        line(99, 2, -9, 21, 5, 21)
        audio(p, -89, -30, t)
    else:
        line(1 if second else 82, 2, -13, 19, -5, 23, 5, 23, 11, 20)
    fill(68 if second else 31, -85, 100, -74, 67, -25, 51, 0, 69, 26, 52, 71, 66, 87, 100)
    line(15, 4, -22, 52, -1, 73, 23, 54)
    if talking:
        pen.line(G + 92, 4, 0, 0, 0, 154)
    im.paste(panel, (300, y))


def call(im, t):
    p = Pen(im)
    elapsed = t - CALL
    voice = elapsed > 2.08
    tilt = sin(t * 6 if voice else t * 3)
    hoodie(im, 141, 168 + tilt * 3, 0.93, 0.5)
    face(im, 142, 167 + tilt * 4, 0.92, 0.03 + 0.06 * tilt, t, turn=1, voice=voice, headset=True, light=0.5)
    if voice:
        audio(p, 234, 218, t)
    customer(im, 31, t, False, 0 < elapsed < 0.96)
    customer(im, 196, t, True, 1 < elapsed < 1.96)
    # The monitor stand sits behind the speaker's hand.
    p.fill(18, 301, 353, 515, 353, 515, 367, 300, 367)
    p.line(48, 2, 301, 366, 515, 366)
    p.oval(G + 96, 500, 360, 2)
    p.fill(42, 391, 368, 422, 368, 426, 398, 463, 402, 463, 406, 351, 406, 351, 402, 387, 398)
    p.line(70, 2, 391, 368, 387, 398, 351, 402)
    p.line(30, 3, 276, 409, 535, 409)
    a = ease(elapsed, 1.84, 2.56)
    if a > 0:
        x = 253 + 12 * a
        y = 478 - 140 * a + 7 * sin(6 * t)
        palm(im, x, y, 0.73, -0.36 + 0.10 * sin(6 * t), 0.3)
        p.fill(12, 145, 432, 197, y + 47, x - 16, y - 10, x + 21, y + 19, x - 14, y + 90, 265, 441)
        p.line(65, 3, 145, 432, 197, y + 47, x - 16, y - 10, x + 21, y + 19, x - 16, y + 90)
        p.line(42, 5, x - 39, y + 7, x + 8, y + 48)
        p.line(65, 2, x - 44, y + 13, x + 4, y + 54)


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


# A single timeline selects both the shot and its caption.
FRAME_MS = 80
DESK, DETAIL, CALL, ROBOT_START, FAREWELL = 6.4, 9.6, 15.36, 19.04, 21.76
CUES = [
    (0.0, hello, 36, ("Hi, I’m Kaushal.",)),
    (2.88, hello, 34, ("I work on ML.",)),
    (DESK, desk, 34, ("I build utilities.",)),
    (DETAIL, detail, 30, ("Sometimes I go down", "a rabbit hole to get", "one tiny detail right.")),
    (CALL, call, 31, ("I talk to the people", "who use my tools.")),
    (ROBOT_START, hello, 34, ("I love software", "and robotics.")),
    (FAREWELL, hello, 36, ("Nice to meet you!",)),
]
N_FRAMES = 312
PANEL_WIDTH = 440
ACCENTS = {"Kaushal.", "ML.", "utilities.", "people", "rabbit", "hole", "software", "robotics.", "you!"}


@cache
def identity():
    bar = Image.new("RGB", (PANEL_WIDTH, H), BG)
    draw = ImageDraw.Draw(bar)
    for i, row in enumerate(rows):
        edge = "".join(
            "+" if i < 6 and ch == "#" and (j == 0 or row[j - 1] == " ") else ch for j, ch in enumerate(row)
        )
        draw.text((3, 53 + i * 10), row.replace("#", ":"), font=font(11), fill=PALETTE[3], anchor="ls")
        draw.text((0, 49 + i * 10), edge, font=font(11), fill=INK, anchor="ls")
    draw.text((0, 150), "Systems engineer", font=font(18), fill=INK, anchor="ls")
    draw.text((188, 150), "/", font=font(18), fill=MINT, anchor="ls")
    draw.text((214, 150), "Technical writer", font=font(18), fill=INK, anchor="ls")
    draw.text((0, 181), "India  ·  UTC+05:30", font=font(17, False), fill=PALETTE[5], anchor="ls")
    return bar


def panel(t=None):
    bar = identity().copy()
    draw = ImageDraw.Draw(bar)
    if t is None:
        # The reduced-motion poster carries the whole introduction.
        lines = wrap(" ".join(line for *_, parts in CUES for line in parts), width=37)
        size, elapsed, remaining = 18, 10, 10
    else:
        index = max(i for i, cue in enumerate(CUES) if cue[0] <= t)
        start, _, size, lines = CUES[index]
        end = CUES[index + 1][0] if index + 1 < len(CUES) else N_FRAMES * FRAME_MS / 1000
        elapsed, remaining = t - start, end - t

    face = font(size)
    line_height = round(size * 1.44)
    top = 302 - (len(lines) - 1) * line_height / 2
    fade = ease(remaining, 0, 0.32)
    delay = 0
    for i, line in enumerate(lines):
        assert face.getlength(line) <= PANEL_WIDTH, line
        # Lift words into place in reading order, then fade the sentence as one.
        x = 0
        delay = max(delay, i * 0.27)
        for j, word in enumerate(line.split()):
            if t is not None and start == DETAIL and word == "to":
                # Finish “to get one tiny detail right” on the equals key.
                delay = FIX * FRAME_MS / 1000 - start - 0.70
            phase = ease(elapsed - delay, 0, 0.40)
            delay += 0.06
            if t is not None and start == 0 and j == 0:
                phase = 1
            ink = MINT if word in ACCENTS else INK
            color = tuple(round(a + (b - a) * phase * fade) for a, b in zip(BG, ink))
            y = top + i * line_height + round(15 * (1 - phase) - 7 * (1 - fade))
            draw.text((x, round(y)), word, font=face, fill=color, anchor="lm")
            x += face.getlength(word + " ")
    palette = Image.new("P", (1, 1))
    palette.putpalette(PAL)
    return bar.quantize(palette=palette, dither=Image.Dither.NONE)


def scene(t):
    im = Image.new("L", (W, H))
    draw = next(draw for start, draw, *_ in reversed(CUES) if start <= t)
    draw(im, t)
    return print_frame(im)


def panel_origin(phone):
    return ((W - PANEL_WIDTH) // 2, H) if phone else (560, 0)


def compose(im, info, phone):
    canvas = Image.new("P", (W, H * 2) if phone else (1024, H))
    canvas.putpalette(PAL)
    canvas.paste(im, (0, 0))
    canvas.paste(info, panel_origin(phone))
    return canvas


def render():
    for frame, finger, key in PRESSES:
        assert fingertip(frame, finger) == (*KEYS[key][:2], DOWN), (frame, key)
    assert typing_state(TEST) == ("return pct < 20", 15, False)
    assert typing_state(FIX - 1)[1] == 12
    assert typing_state(FIX) == ("return pct <= 20", 13, None)
    assert typing_state(RETEST) == ("return pct <= 20", 13, True)
    frames = []
    for i in range(N_FRAMES):
        t = i * FRAME_MS / 1000
        frames.append((scene(t), panel(t)))
    ASSETS.mkdir(exist_ok=True)
    for phone in (False, True):
        stem = "story-mobile" if phone else "story"
        dest = ASSETS / (stem + ".gif")
        still = compose(scene(5.18), panel(), phone)
        still.save(ASSETS / (stem + ".png"))
        first = compose(*frames[0], phone)
        first.save(
            dest,
            save_all=True,
            append_images=(compose(*f, phone) for f in frames[1:]),
            duration=FRAME_MS,
            loop=0,
            disposal=1,
            optimize=True,
        )
        with Image.open(dest) as animation:
            assert animation.n_frames == N_FRAMES and animation.info["loop"] == 0
            assert animation.info["duration"] == FRAME_MS
            # Check that both the art and the narration change in the encoded GIF.
            left, top = panel_origin(phone)
            for box in [(0, 0, W, H), (left, top + 200, left + PANEL_WIDTH, top + H)]:
                samples = set()
                for start, *_ in CUES:
                    animation.seek(round((start + 1.2) * 1000 / FRAME_MS))
                    samples.add(animation.crop(box).convert("RGB").tobytes())
                assert len(samples) == len(CUES)
            print(stem, animation.size, animation.n_frames, dest.stat().st_size, flush=True)


if __name__ == "__main__":
    render()
