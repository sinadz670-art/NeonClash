"""Canvas primitives in a 720-unit safe viewport. All textures are local."""

from functools import lru_cache
from math import cos, degrees, pi, sin

from kivy.core.image import Image
from kivy.core.text import Label
from kivy.graphics import Color, Ellipse, Line, Mesh, PopMatrix, PushMatrix, Rectangle, Rotate

from .i18n import mirrored, persian_font, visual, wrap_lines
from .content import PAINT, PALETTE

BG = "080D16"
SURFACE = "111B2A"
PANEL = "192638"
FG = "F1F5FA"
MUTED = "92A3B8"
LIME = "B4F45C"
BLUE, RED = PALETTE
EDGE = "30455C"
GOLD = "FFBD64"
DARK = "091725"


@lru_cache(120)
def rgb(c):
    return tuple(i / 255 for i in bytes.fromhex(c))


def ink(c, a=1):
    Color(*rgb(c), a)


@lru_cache(512)
def text_texture(value, size, bold, fa):
    font = ("Vazirmatn-Bold" if bold else "Vazirmatn-Medium") if fa else ("Display" if bold else "Body")
    lbl = Label(text=visual(value, fa), font_name="assets/" + font + ".ttf", font_size=size)
    lbl.refresh()
    return lbl.texture


@lru_cache(48)
def texture(name):
    return Image("assets/" + name + ".png", mipmap=True).texture


@lru_cache(2)
def full_map(name):
    return Image("assets/" + name + ".png", mipmap=True, nocache=True).texture


@lru_cache(80)
def wrapped(value, size, bold, fa, cap):
    def measure(line):
        return text_texture(line, size, bold, fa).width * 2 / 3

    return tuple(wrap_lines(value, cap, measure))


def upright(tex, x, y, w, h):
    # Counter the menu reflection without changing texture orientation vertically.
    if mirrored():
        x, w = x + w, -w
    Rectangle(texture=tex, pos=(x, y), size=(w, h))


def text(value, x, y, size=24, c=FG, align="left", bold=False, cap=0, alpha=1, wrap=False, raw=False):
    value = str(value)
    if not value:
        return
    fa = not raw and persian_font(value)
    pixels = round(size * (1.59 if fa else 1.5))
    if wrap and cap:
        lines = wrapped(value, pixels, bold, fa, cap)
        for i, row in enumerate(lines):
            text(row, x, y + ((len(lines) - 1) / 2 - i) * size * 1.52, size, c, align, bold, cap, alpha)
        return
    tex = text_texture(value, pixels, bold, fa)
    w, h = tex.size
    scale = min(2 / 3, cap / w) if cap and w else 2 / 3
    w *= scale
    h *= scale
    if align == "center":
        x -= w / 2
    if align == "right":
        x -= w
    ink(c, alpha)
    upright(tex, round(x), round(y - h / 2), w, h)


def pic(name, x, y, w, h, c="FFFFFF", a=1):
    ink(c, a)
    tex = full_map(name) if name.startswith("map") else texture(name)
    if name.startswith(("map", "thumb", "logo")):
        upright(tex, x, y, w, h)
    else:
        Rectangle(texture=tex, pos=(x, y), size=(w, h))


def rect(x, y, w, h, c, a=1):
    ink(c, a)
    Rectangle(pos=(x, y), size=(w, h))


def poly(points, c, a=1):
    ink(c, a)
    Mesh(
        vertices=[n for p in points for n in (*p, 0, 0)],
        indices=list(range(len(points))),
        mode="triangle_fan",
    )


def line(points, c=FG, width=1, a=1, close=False):
    ink(c, a)
    Line(points=points, width=width, close=close, joint="miter", cap="none")


def panel(x, y, w, h, c=SURFACE, edge=EDGE, a=1, cut=12):
    pts = [
        (x, y + cut),
        (x + cut, y),
        (x + w, y),
        (x + w, y + h - cut),
        (x + w - cut, y + h),
        (x, y + h),
    ]
    poly(pts, c, a)
    if edge:
        line(pts, edge, 0.85, a, True)


def disc(x, y, r, c, a=1):
    ink(c, a)
    Ellipse(pos=(x - r, y - r), size=(2 * r, 2 * r), segments=40)


def ring(x, y, r, c, width=1, a=1, f=1):
    ink(c, a)
    Line(circle=(x, y, r, 0, 360 * max(0.001, min(f, 1)), 48), width=width, cap="none")


def shine(x, y, r, c, a=0.5):
    pic("glow", x - r, y - r, r * 2, r * 2, c, a)


def meter(x, y, w, h, f, c, bg=EDGE):
    rect(x, y, w, h, bg)
    rect(x, y, w * min(1, max(0, f)), h, c)


def tank(kind, side, x, y, size, angle, aim, skin=0, alpha=1, recoil=0):
    c = PALETTE[side]
    shade = PAINT[skin] if skin else c
    for j, theta in enumerate((angle, aim)):
        PushMatrix()
        Rotate(angle=degrees(theta), origin=(x, y))
        for layer in range(2):
            col = "FFFFFF" if not layer else (shade if j == 0 else c)
            pic(
                f"t{kind}_{2 * j + layer}",
                x - size / 2 - j * recoil,
                y - size / 2,
                size,
                size,
                col,
                alpha,
            )
        PopMatrix()


def icon(name, x, y, s=28, c=FG):
    def path(*pts, w=2):
        line([(x + xx * s / 24, y + yy * s / 24) for xx, yy in pts], c, w * s / 30)

    def circle(a, b, r):
        ring(x + s * a / 24, y + s * b / 24, s * r / 24, c, 1.9 * s / 30)

    if name in ("solo", "dual"):
        for off in [0] if name == "solo" else [-4, 6]:
            circle(off, 5, 4)
            path(
                (off - 7, -9), (off - 7, -5), (off - 4, -2), (off + 4, -2), (off + 7, -5), (off + 7, -9)
            )
    elif name == "lan":
        for r in (7, 12, 17):
            path(*[(r * cos(a * pi / 20), r * sin(a * pi / 20) - 8) for a in range(5, 16)])
        disc(x, y - s * 0.34, s * 0.08, c)
    elif name == "gear":
        circle(0, 0, 8)
        circle(0, 0, 3)
        for i in range(8):
            a = i * pi / 4
            path((8 * cos(a), 8 * sin(a)), (11 * cos(a), 11 * sin(a)), w=3)
    elif name == "stats":
        for k in range(3):
            path((-7 + 7 * k, -9), (-7 + 7 * k, 1 + 4 * k), w=3.5)
    elif name == "garage":
        path(
            (-10, -9),
            (-10, 5),
            (0, 10),
            (10, 5),
            (10, -9),
            (6, -9),
            (6, 2),
            (-6, 2),
            (-6, -9),
            (-10, -9),
        )
        for j in (0, -4, -8):
            path((-5, j), (5, j))
    elif name == "book":
        path((0, -9), (-10, -6), (-10, 9), (0, 6), (10, 9), (10, -6), (0, -9), (0, 6))
    elif name == "rank":
        for j in (0, 6):
            path((-9, j), (0, j - 5), (9, j), w=3)
    elif name in ("back", "next"):
        k = 1 if name == "next" else -1
        path((-4 * k, 8), (4 * k, 0), (-4 * k, -8), w=2.6)
    elif name == "pause":
        for a in (-4, 4):
            path((a, -7), (a, 7), w=4)
    elif name == "aim":
        circle(0, 0, 7)
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            path((a * 5, b * 5), (a * 11, b * 11))
    elif name == "move":
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            path((a * 6 - 3 * b, b * 6 + 3 * a), (a * 10, b * 10), (a * 6 + 3 * b, b * 6 - 3 * a))
    elif name == "mine":
        circle(0, 0, 7)
        circle(0, 0, 2)
        for a in range(8):
            path(*[(r * cos(a * pi / 4), r * sin(a * pi / 4)) for r in (7, 11)])
    elif name == "repair":
        path((-8, 0), (8, 0), w=4)
        path((0, -8), (0, 8), w=4)
    elif name == "shield":
        path((0, 10), (9, 6), (7, -4), (0, -10), (-7, -4), (-9, 6), (0, 10))
    elif name == "boost":
        for k in (-6, 1):
            path((k, -8), (k + 6, 0), (k, 8))
    elif name == "cloak":
        path((-10, 0), (0, 8), (10, 0), (0, -8), (-10, 0))
        circle(0, 0, 3)
    elif name == "recharge":
        circle(0, 0, 9)
        path((0, 6), (0, 0), (5, -3))
    elif name == "check":
        k = -1 if mirrored() else 1
        path((-9 * k, 1), (-2 * k, -6), (9 * k, 7), w=3)
    elif name == "flag":
        path((-6, -10), (-6, 10), (9, 5), (-6, 1))
    else:
        path((3, 11), (-7, -1), (0, -1), (-3, -11), (7, 2), (0, 2), (3, 11))
