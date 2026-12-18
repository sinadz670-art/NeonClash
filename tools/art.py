"""Rasterize original layered vector sprites and static geometry at build time."""

import random
import numpy as np
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from neon_clash.content import MAPS, PALETTE

OUT = Path("assets")


def save(img, name):
    img.save(OUT / (name + ".png"), compress_level=6)


def rgb(h):
    return tuple(bytes.fromhex(h))


def mix(a, b, f):
    return tuple(int(x * (1 - f) + y * f) for x, y in zip(a, b))


def bevel(x, y, w, h, c):
    return [
        (x + c, y),
        (x + w - c, y),
        (x + w, y + c),
        (x + w, y + h - c),
        (x + w - c, y + h),
        (x + c, y + h),
        (x, y + h - c),
        (x, y + c),
    ]


def tank(i):
    layers = [Image.new("RGBA", (384, 384)) for _ in range(4)]

    def poly(points, color, layer=0, outline=None, width=1):
        d = ImageDraw.Draw(layers[layer])
        d.polygon([(192 + int(x * 3), 192 + int(y * 3)) for x, y in points], color, outline, width * 3)

    def panel(x, y, w, h, c, color, layer=0, outline=None):
        poly(bevel(x, y, w, h, c), color, layer, outline)

    black = "#06101d"
    edge = "#7892a9"
    steel = "#35465b"
    dim = "#192738"
    width = [31, 39, 30, 33, 37, 32][i]
    length = [38, 41, 40, 42, 37, 41][i]
    for side in (-1, 1):
        y = -width if side < 0 else width - 15
        panel(-length, y, length * 2, 15, 6, black)
        for x in range(-length + 5, length - 4, 5):
            panel(x, y + 1, 3, 13, 1, steel)
        panel(-length + 3, y + 2, length * 2 - 7, 11, 3, dim, 0, edge)
        end = (32, 36, 25, 37, 28, 33)[i]
        poly(
            [
                (-34, y + 3),
                (end - 6, y + 3),
                (end, y + 7),
                (end - 6, y + 12),
                (-31, y + 12),
                (-36, y + 9),
            ],
            "#b4d0e3",
            1,
        )
        for x in (-25, -20, -15):
            poly([(x, y + 3), (x + 3, y + 3), (x + 1, y + 12), (x - 2, y + 12)], dim, 1)
        panel(end - 5, y + 5, 3, 5, 1, "white", 1)
        panel(-length, y + 4, 4, 7, 1, "white", 1)
    shapes = [
        [(-35, -19), (18, -23), (42, -8), (42, 8), (18, 23), (-35, 19), (-26, 0)],
        bevel(-38, -27, 78, 54, 8),
        [(-39, -20), (-15, -16), (37, -24), (30, 0), (37, 24), (-15, 16), (-39, 20), (-31, 0)],
        [(-42, -13), (-24, -23), (28, -18), (44, 0), (28, 18), (-24, 23), (-42, 13)],
        bevel(-34, -29, 70, 58, 16),
        [
            (-38, -22),
            (1, -19),
            (23, -27),
            (40, -17),
            (22, 0),
            (40, 17),
            (23, 27),
            (1, 19),
            (-38, 22),
            (-26, 0),
        ],
    ]
    poly(shapes[i], dim, 0, black, 3)
    poly(shapes[i], steel, 0, edge)
    poly([(x * 0.91, y * 0.85) for x, y in shapes[i]], "#819eb4", 1)
    panel(-26, -12, 52, 24, 7, black, 1)
    for s in (-1, 1):
        poly([(-24, s * 14), (15, s * 14), (28, s * 10), (19, s * 17), (-20, s * 18)], "#ebf4fc", 1)
        panel(-30, s * 9 - 5, 4, 10, 1, dim, 1)
        if i in (1, 4):
            panel(-17, s * 23 - 3, 36, 6, 2, steel, 1, black)
    for n in range(5):
        panel(-22 + n * 3, -9, 2, 18, 0, steel, 1)
    barrels = [(0,), (0,), (-6, 6), (0,), (-7, 7), (0,)][i]
    for y in barrels:
        length = [52, 50, 49, 62, 42, 51][i]
        w = [5, 8, 3, 4, 6, 6][i]
        panel(8, y - w - 2, length - 8, w * 2 + 4, 2, black, 2)
        panel(9, y - w, length - 11, w * 2, 2, edge, 2)
        panel(10, y, length - 12, w, 1, steel, 2)
        panel(length - 13, y - w - 2, 14, w * 2 + 4, 3, dim, 2, black)
        panel(length - 6, y - w, 3, w * 2, 1, "white", 3)
        panel(22, y - w, 7, w * 2, 1, "#a2bbd0", 3)
    shape = [
        bevel(-21, -15, 42, 30, 9),
        bevel(-21, -20, 44, 40, 7),
        [(-21, -15), (19, -12), (24, 0), (19, 12), (-21, 15), (-14, 0)],
        bevel(-24, -13, 46, 26, 5),
        [(22 * cos(j * pi / 6), 22 * sin(j * pi / 6)) for j in range(12)],
        [(-22, 0), (-8, -19), (21, -12), (23, 12), (-8, 19)],
    ][i]
    poly(shape, dim, 2, black, 3)
    poly(shape, steel, 2, edge)
    poly([(x * 0.86, y * 0.86) for x, y in shape], "#dbeafa", 3)
    poly([(x * 0.62, y * 0.62) for x, y in shape], dim, 3, black)
    panel(5, -7, 4, 14, 1, "white", 3)
    for x in range(i % 3 + 1):
        panel(-7 + x * 4, -5, 2, 10, 0, "#eaf5ff", 3)
    # Separate track shoes, vent banks and machined hinges on the paint layer.
    for side in (-1, 1):
        cy = side * (width - 7.5)
        for x in range(-28, end - 6, 13):
            panel(x, cy - 5, 11, 10, 2, "#101a27", 1, "#e1f3ff")
            panel(x + 1, cy - 4, 9, 7, 1, "#7189a3", 1)
            panel(x + 2, cy - 3, 6, 2, 0, "#eefaff", 1)
        for x in (-34, end - 5):
            panel(x, cy - 2, 3, 4, 1, "white", 1)
        panel(-31, side * 10 - 3, 7, 6, 1, black, 1, edge)
        panel(-30, side * 10 - 2, 2, 4, 0, "white", 1)
        for k in range(3 + i % 3):
            panel(-14 + k * 4, side * 10 - 1, 2, 2, 0, edge, 3)
    for y in barrels:
        for x in range(25, length - 12, 5):
            panel(x, y - w, 2, 2 * w, 0, dim, 3)
            panel(x, y - w, 1, w, 0, "white", 3)
    # Offset hatch with radial bolts, class-specific targeting rails.
    for radius, color in [(10, black), (9, edge), (8, dim), (6, steel)]:
        poly([(-4 + radius * cos(a * pi / 8), radius * sin(a * pi / 8)) for a in range(16)], color, 3)
    for k in range(1 + i % 3):
        panel(-8 + k * 3, -4, 2, 8, 1, "white", 3)
    for side in (-1, 1):
        panel(6, side * (7 + i % 2) - 2, 10, 4, 1, black, 3)
        panel(7, side * (7 + i % 2) - 1, 7, 2, 1, "white", 3)
    for j, img in enumerate(layers):
        arr = np.array(img)
        yy, xx = np.indices(arr.shape[:2])
        light = 1.28 - 0.0017 * yy + 0.14 * np.sin(yy * 0.16) + 0.07 * np.cos(xx * 0.21)
        arr[:, :, :3] = np.clip(arr[:, :, :3] * light[:, :, None], 0, 255)
        img = Image.fromarray(arr)
        save(img, f"t{i}_{j}")


def floor(index, m):
    s = 2
    image = Image.new("RGB", (1000 * s, 520 * s))
    d = ImageDraw.Draw(image)
    random.seed(index)
    accent = rgb(m.tint)

    def rect(x, y, w, h, color):
        d.rectangle((x * s, y * s, (x + w) * s - 1, (y + h) * s - 1), color)

    def path(p, c, w=1):
        d.line([(x * s, y * s) for x, y in p], c, width=int(w * s))

    def panel(x, y, w, h, cut, c, edge):
        d.polygon([(a * s, b * s) for a, b in bevel(x, y, w, h, cut)], c, edge, width=2)

    ground = mix((9, 16, 27), accent, 0.065)
    for x in range(0, 1000, 40):
        for y in range(0, 520, 40):
            color = mix(ground, accent, random.uniform(0, 0.031))
            rect(x, y, 40, 40, color)
            c = mix(color, accent, 0.047)
            path([(x, y + 39.5), (x, y), (x + 39.5, y)], c, 0.5)
            if random.random() < 0.3:
                rect(x + 1, y + 1, 2, 2, mix(color, accent, 0.22))
            if random.random() < 0.08:
                for j in range(5):
                    rect(x + 10, y + 9 + j * 4, 19, 2, ground)
    # Hand-selected environment markings are baked once, below solid geometry.
    soft = mix(ground, accent, 0.13)
    faint = mix(ground, accent, 0.066)
    if index in (0, 1, 8, 9):
        for k in range((10, 36, 0, 0, 0, 0, 0, 0, 19, 24)[index]):
            x = random.randrange(10, 920)
            y = random.randrange(20, 490)
            path(
                [(x, y), (x + 32, y), (x + 44, y + 12), (x + 80, y + 12)],
                soft if index == 1 else faint,
                1,
            )
            rect(x + 78, y + 10, 4, 4, soft)
    if index == 2:
        for y in (68, 448):
            for x in range(5, 1000, 14):
                path([(x, y), (x + 7, y + 10)], soft, 4)
    if index == 3:
        for j in range(160):
            x = random.randrange(1000)
            y = random.randrange(520)
            path([(x, y), (x + 14, y + 12), (x + 18, y + 22), (x + 37, y + 41)], faint, 0.5)
    if index == 4:
        for r in (89, 110, 118, 182):
            d.ellipse(
                ((500 - r) * s, (260 - r) * s, (500 + r) * s, (260 + r) * s), outline=soft, width=3
            )
    if index == 5:
        for j in range(55):
            x = random.randrange(1000)
            y = random.randrange(520)
            for k in range(3):
                path([(x + u, y + 5 * k + 6 * sin(u * 0.05)) for u in range(0, 105, 5)], faint, 0.65)
    if index == 6:
        for j in range(80):
            x = random.randrange(1000)
            y = random.randrange(520)
            for k in range(6):
                a = x + random.randrange(-18, 19)
                b = y + random.randrange(-16, 17)
                d.polygon(
                    [(s * a, s * b), (s * (a + 10), s * (b + 9)), (s * (a + 1), s * (b + 7))],
                    random.choice([soft, faint]),
                )
    if index == 7:
        for j in range(770):
            x = random.randrange(1000)
            y = random.randrange(520)
            rect(x, y, 1, 1, mix(ground, accent, random.uniform(0.08, 0.65)))
        for r in (180, 181, 212, 222):
            d.ellipse(
                ((500 - r * 2) * s, (260 - r) * s, (500 + r * 2) * s, (260 + r) * s),
                outline=soft,
                width=2,
            )
    # Service channels and recessed fans use different panel spacing per site.
    for cx in range(55 + index * 7, 980, 151 + index * 8):
        for cy in (32, 488):
            for r in (19, 16, 6):
                d.ellipse(((cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s), ground, soft, 2)
            for k in range(8):
                a = k * pi / 4
                path(
                    [(cx + r * cos(a + r * 0.042), cy + r * sin(a + r * 0.042)) for r in range(6, 16)],
                    soft,
                    2,
                )
    for cx, cy in m.pads:
        for a in range(4):
            d.arc(
                ((cx - 17) * 2, (520 - cy - 17) * 2, (cx + 17) * 2, (520 - cy + 17) * 2),
                90 * a + 12,
                90 * a + 60,
                mix(ground, accent, 0.28),
                3,
            )
    for x in (80, 500, 920):
        for r in (40, 73, 76):
            d.ellipse(
                ((x - r) * s, (260 - r) * s, (x + r) * s, (260 + r) * s),
                outline=mix(ground, accent, 0.18),
                width=2,
            )
        for a in range(0, 360, 15):
            v = a * pi / 180
            path([(x + cos(v) * r, 260 + sin(v) * r) for r in (65, 72)], mix(ground, accent, 0.31), 1)
    for x in (160, 840, 500):
        for y in range(0, 520, 16):
            rect(x, y, 1, 8, mix(ground, accent, 0.21))
    for x in (40, 920):
        for y in (40, 450):
            for j in range(4):
                a = x + j * 10
                path([(a, y), (a + 6, y + 7), (a, y + 14)], mix(ground, accent, 0.24), 2)
    for x, team in ((80, 0), (920, 1)):
        paint = mix(ground, rgb(PALETTE[team]), 0.21)
        for a in range(0, 360, 90):
            d.arc(((x - 58) * s, 202 * s, (x + 58) * s, 318 * s), a + 8, a + 55, fill=paint, width=3)
        d.text(
            (x * s, 260 * s),
            "0" + str(team + 1),
            font=ImageFont.truetype("assets/Display.ttf", 65),
            fill=paint,
            anchor="mm",
        )
    for x, y, w, h in m.blocks:
        y = 520 - y - h
        panel(x - 2, y - 2, w + 4, h + 9, 6, (6, 10, 18), (6, 10, 18))
        panel(x, y, w, h, 5, mix(ground, accent, 0.2), mix(ground, accent, 0.68))
        panel(
            x + 3, y + 2, w - 6, h - 8, 4, mix(ground, accent, 0.35), mix(accent, (252, 252, 255), 0.23)
        )
        for row in range(0, h, 40):
            for col in range(0, w, 40):
                a = x + col
                b = y + row
                panel(
                    a + 4,
                    b + 4,
                    32,
                    29,
                    5,
                    mix((35, 46, 64), accent, 0.19),
                    mix((48, 59, 70), accent, 0.28),
                )
                path(
                    [(a + 7, b + 12), (a + 13, b + 7), (a + 30, b + 7)],
                    mix(accent, (100, 130, 170), 0.5),
                    1,
                )
                for u, v in ((7, 9), (31, 26)):
                    rect(a + u, b + v, 2, 2, ground)
                rect(a + 9, b + 30, 22, 2, ground)
                rect(a + 12, b + 31, 8, 1, accent)
                for j in range(3):
                    k = a + 12 + j * 5
                    path([(k, b + 24), (k + 5, b + 17)], mix(ground, accent, 0.11), 2)
        rect(x + 9, y + h - 3, w - 18, 1, accent)
        if h > w:
            rect(x + w - 3, y + 9, 2, h - 18, accent)
    for off in range(4):
        d.rectangle([off, off, 1999 - off, 1039 - off], outline=mix(ground, accent, 0.64))
    for x in range(16, 1000, 80):
        for y in (0, 516):
            rect(x, y, 28, 4, accent)
    # Soft overhead lights and brushed concrete. Quantized to limit texture payload.
    y, x = np.ogrid[:1040, :2000]
    light = (
        1.05
        + 0.19 * np.sin(x * 0.006 + index) * np.cos(y * 0.008)
        + 0.2 * np.cos((x + y * 0.6) * 0.009 + index) ** 8
    )
    buf = np.array(image)
    grain = np.random.default_rng(index).integers(-1, 2, size=(260, 500)).repeat(4, 0).repeat(4, 1)
    image = Image.fromarray(np.clip(buf * light[:, :, None] + grain[:, :, None], 0, 255).astype("uint8"))
    save(image, f"map{index}")
    save(image.resize((200, 104), Image.Resampling.LANCZOS), f"thumb{index}")


def logo():
    # Two bespoke italic stencil rows share a slanted left edge.
    img = Image.new("RGBA", (1320, 492))
    d = ImageDraw.Draw(img)
    letters = {
        "N": [
            [
                (0, 100),
                (0, 0),
                (27, 0),
                (70, 54),
                (70, 0),
                (100, 0),
                (100, 100),
                (74, 100),
                (30, 46),
                (30, 100),
            ]
        ],
        "E": [
            [
                (0, 0),
                (100, 0),
                (100, 23),
                (30, 23),
                (30, 39),
                (88, 39),
                (88, 60),
                (30, 60),
                (30, 77),
                (100, 77),
                (100, 100),
                (0, 100),
            ]
        ],
        "O": [bevel(0, 0, 100, 100, 17), bevel(30, 23, 40, 54, 5)],
        "C": [
            [
                (0, 17),
                (17, 0),
                (100, 0),
                (100, 25),
                (33, 25),
                (30, 28),
                (30, 72),
                (33, 75),
                (100, 75),
                (100, 100),
                (17, 100),
                (0, 83),
            ]
        ],
        "L": [[(0, 0), (30, 0), (30, 75), (100, 75), (100, 100), (0, 100)]],
        "A": [
            [
                (0, 100),
                (0, 18),
                (18, 0),
                (82, 0),
                (100, 18),
                (100, 100),
                (70, 100),
                (70, 72),
                (30, 72),
                (30, 100),
            ],
            bevel(30, 23, 40, 27, 3),
        ],
        "S": [
            [
                (0, 15),
                (17, 0),
                (100, 0),
                (100, 23),
                (30, 23),
                (30, 38),
                (84, 38),
                (100, 54),
                (100, 84),
                (84, 100),
                (0, 100),
                (0, 77),
                (70, 77),
                (70, 62),
                (16, 62),
                (0, 46),
            ]
        ],
        "H": [
            [
                (0, 0),
                (30, 0),
                (30, 38),
                (70, 38),
                (70, 0),
                (100, 0),
                (100, 100),
                (70, 100),
                (70, 62),
                (30, 62),
                (30, 100),
                (0, 100),
            ]
        ],
    }
    for j, word in enumerate(("NEON", "CLASH")):
        for i, l in enumerate(word):
            for n, p in enumerate(letters[l]):

                def project(x, y, i=i, j=j, word=word):
                    yy = y * 2.27 + j * 253
                    return (
                        int(94 + (x + 108 * i) * (1220 / (len(word) * 108 - 8)) - yy * 0.19),
                        int(yy + 4),
                    )

                d.polygon(
                    [project(x, y) for x, y in p], (0, 0, 0, 0) if n else ("#f1f5fa", "#42d9ff")[j]
                )
    save(img, "logo")
    splash = Image.new("RGB", (1600, 900), "#080D16")
    stamp = img.resize((660, 246), Image.Resampling.LANCZOS)
    splash.paste(stamp, (470, 327), stamp)
    save(splash, "splash")
    icon = Image.new("RGB", (512, 512), "#080D16")
    d = ImageDraw.Draw(icon)
    for j, color in enumerate(("#42D9FF", "#F1F5FA")):
        d.polygon(
            [(98 + x * 2.75 - y * 0.48 + 60, 120 + y * 2.7 + j * 10) for x, y in letters["N"][0]], color
        )
    d.polygon([(48, 410), (302, 410), (272, 441), (43, 441)], "#42D9FF")
    d.polygon([(326, 410), (385, 410), (379, 441), (296, 441)], "#FF536D")
    save(icon, "icon")
    glow = Image.new("RGBA", (128, 128))
    for x in range(128):
        for y in range(128):
            r = ((x - 63.5) ** 2 + (y - 63.5) ** 2) ** 0.5
            glow.putpixel((x, y), (255, 255, 255, round(255 * max(0, 1 - r / 64) ** 2)))
    save(glow, "glow")


def hangar():
    img = Image.new("RGB", (1140, 694), "#0d1620")
    d = ImageDraw.Draw(img)
    for x in range(0, 1140, 82):
        d.rectangle((x, 0, x + 78, 694), "#162637", "#2c4354", 3)
        for y in range(20, 694, 48):
            d.rectangle((x + 10, y, x + 68, y + 6), "#091424")
    for r, c in [
        (342, "#081421"),
        (316, "#36485a"),
        (309, "#142435"),
        (262, "#42586b"),
        (255, "#0c1825"),
        (223, "#1e2e3e"),
    ]:
        d.ellipse((570 - r, 347 - r, 570 + r, 347 + r), c)
    for k in range(48):
        a = k * pi / 24
        d.line(
            [(570 + r * cos(a), 347 + r * sin(a)) for r in (270, 300)],
            "#61cdea" if k % 4 == 0 else "#42546a",
            7,
        )
    for x in (185, 948):
        d.rectangle((x, 0, x + 9, 694), "#51b7cd")
    save(img, "hangar")


if __name__ == "__main__":
    hangar()
    logo()
    for i in range(6):
        tank(i)
    for i, m in enumerate(MAPS):
        floor(i, m)
