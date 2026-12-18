"""Shared menu components and pre-match screens."""

from math import cos, pi, sin

from .content import FLEET, LEVELS, MAPS, PAINT, ROUNDS, RULES, SKINS, TRAILS
from .draw import (
    BG,
    BLUE,
    DARK,
    EDGE,
    FG,
    GOLD,
    LIME,
    MUTED,
    PALETTE,
    PANEL,
    RED,
    SURFACE,
    disc,
    icon,
    line,
    meter,
    panel,
    pic,
    rect,
    ring,
    shine,
    tank,
    text,
)
from . import __version__
from .i18n import lookup, tr, mirrored
from .store import cost


class Menus:
    def hit(self, x, y, w, h, action):
        if mirrored():
            x = 1280 - x - w
        self.targets.append((x, y, w, h, action))
        return self.pressed and self.pressed[0] == x and self.pressed[1] == y

    def button(self, x, y, w, h, title, action, style="", symbol="", size=23):
        down = self.hit(x, y, w, h, action) if action else False
        primary = style in ("primary", "lime")
        color = LIME if style == "lime" else BLUE
        selected = style == "on"
        accent = color if primary else (PANEL if down or selected else SURFACE)
        label = DARK if primary else (RED if style == "danger" else BLUE if selected else FG)
        if not action:
            label = MUTED
            accent = SURFACE
        if down:
            y -= 3
        panel(
            x,
            y,
            w,
            h,
            accent,
            FG if down else color if selected or primary and action else EDGE,
            0.98,
            10,
        )
        if selected:
            rect(x + 1, y + h * 0.24, 4, h * 0.52, color)
        if title:
            text(
                title,
                x + w / 2 + (16 if symbol else 0),
                y + h / 2,
                size,
                label,
                "center",
                True,
                w - (65 if symbol else 22),
            )
        if symbol:
            icon(symbol, x + 29 if title else x + w / 2, y + h / 2, 28, label)

    def bg(self):
        g = self.gutter
        rect(-g - 3, -80, 1286 + 2 * g, 880, BG)
        if self.cfg["quality"]:
            shine(1050, 590, 740, "175078", 0.45)
            shine(100, 60, 550, "173558", 0.32)
            for i in range(-7, 18):
                line([(i * 100 - g, 0), (i * 100 - g + 330, 720)], "396289", 0.7, 0.14)
        if self.page not in ("results", "language"):
            for i in range(3):
                rect(55 + 9 * i, 616, 5, 4, BLUE)
            line([(90, 618), (1224, 618)], EDGE, 0.8)

    def header(self, title, subtitle=""):
        self.bg()
        self.button(54, 640, 64, 57, "", self.back, symbol="back")
        text(title.upper(), 144, 667, 38, FG, bold=True)
        text(subtitle.upper(), 1224, 666, 19, MUTED, "right", True, 510)

    def language_screen(self):
        self.bg()
        width = 1280 + 2 * self.gutter
        pic("hero", -self.gutter, 360 - width * 9 / 32, width, width * 9 / 16, a=0.28)
        shine(640, 500, 450, BLUE, 0.18)
        pic("logo", 448, 455, 384, 143)
        for code, x in (("en", 146), ("fa", 656)):
            panel(x, 150, 478, 265, SURFACE, EDGE)
            text(lookup(code, "language.title"), x + 239, 363, 28, FG, "center", True, 438)
            self.button(
                x + 34,
                224,
                410,
                91,
                lookup(code, "language.name"),
                lambda lang=code: self.set_language(lang),
                "primary",
                size=32,
            )
            text(lookup(code, "language.help"), x + 239, 184, 19, MUTED, "center", cap=438)

    def home(self):
        g = self.gutter
        move = 0 if self.cfg["motion"] else self.time
        w = 1280 + 2 * g
        h = w * 9 / 16
        pic("hero", -g - 5, 360 - h / 2 - 4 + 3 * sin(move * 0.6), w + 10, h + 8)
        if g > 20:
            rect(-g, 0, w, 720, BG, 0.07)
        for i in range(16):
            rect(-g + i * (550 + g) / 16, 76, (550 + g) / 16 + 1, 644, BG, 0.54 * (1 - i / 16))
        for i in range(28 if self.cfg["particles"] else 0):
            x = 420 + (i * 249 + move * (25 + i % 5 * 8)) % (815 + g)
            y = 95 + (i * 91 + move * (15 + i % 4 * 4)) % 560
            a = 0.45 + 0.38 * sin(i + move * 2)
            line([(x, y), (x + 4 + i % 8, y + 2 + i % 4)], GOLD if i % 4 == 1 else BLUE, 1.05, a)
        xp = self.data["xp"]
        panel(64, 632, 58, 55, PANEL, BLUE)
        icon("rank", 93, 658, 34, BLUE)
        text(tr("home.level", n=xp // 150 + 1), 140, 672, 20, FG, bold=True, cap=115)
        text(tr("home.xp", n=xp % 150), 389, 669, 16, MUTED, "right", True)
        meter(140, 643, 249, 6, xp % 150 / 150, LIME)
        self.button(1147, 626, 68, 62, "", lambda: self.settings("home"), symbol="gear")
        pic("logo", 66, 448, 395, 148)
        rect(70, 419, 58, 3, BLUE)
        text(tr("home.reforged"), 146, 421, 19, FG, bold=True)
        if self.cfg["quality"]:
            shine(875, 542, 195, BLUE, 0.14 + 0.06 * sin(move * 1.6))
        panel(840, 172, 375, 73, BG, EDGE, 0.94)
        self.button(840, 109, 375, 85, tr("home.quick"), self.quick, "lime", "next", 29)
        text(
            tr(FLEET[self.data["kit"][0]].name) + "   /   " + tr(LEVELS[self.rules.level]),
            1205,
            219,
            20,
            FG,
            "right",
            True,
            355,
        )
        for j, (label, desc, symbol) in enumerate(
            (
                (tr("home.solo"), tr("home.ai"), "solo"),
                (tr("home.shared"), tr("home.device"), "dual"),
                (tr("home.nearby"), tr("home.network"), "lan"),
            )
        ):
            x = 65
            y = 305 - j * 100
            w = 446 if mirrored() else 413
            h = 83
            down = self.hit(x, y, w, h, lambda j=j: self.choose(j))
            if down:
                y -= 4
            primary = j == self.data["recent"][2]
            if primary:
                shine(233, y + 40, 265, BLUE, 0.12)
            if not primary:
                rect(x, y, w, h, BG, 0.87)
                rect(x, y, 4, h, EDGE)
                rect(x, y, w, 1, EDGE)
            else:
                panel(
                    x,
                    y,
                    w,
                    h,
                    BLUE,
                    FG if down else BLUE if primary else "34506B",
                    1 if primary else 0.965,
                    15,
                )
            col = DARK if primary else FG
            icon(symbol, x + 47, y + 43, 40, DARK if primary else BLUE)
            rect(x + 89, y + 18, 1, 50, "2596B3" if primary else EDGE)
            text(label, x + 112, y + 55, 28, col, bold=True, cap=w - 168)
            text(desc, x + 112, y + 25, 19, "16485B" if primary else "AEC1D4", cap=250)
            icon("next", x + w - 34, y + 43, 22, col)
        rect(-g, 0, 1280 + 2 * g, 77, BG, 0.92)
        line([(-g, 77), (1280 + g, 77)], EDGE, 0.8)
        for i, (name, ico, fn) in enumerate(
            (
                (tr("home.garage"), "garage", self.garage),
                (tr("home.tutorial"), "book", self.tutorial),
                (tr("home.stats"), "stats", self.stats),
            )
        ):
            x = (65, 267, 522)[i]
            down = self.hit(x - 12, 4, 196, 68, fn)
            icon(ico, x + 15, 39, 28, BLUE)
            text(name, x + 48, 38, 21, BLUE if down else FG, bold=True)
            if i < 2:
                rect(x + (176 if not i else 226), 24, 1, 30, EDGE)
        disc(1010, 38, 4, LIME)
        text(tr("home.offline"), 1025, 38, 16, LIME, bold=True)
        text(tr("home.version", version=__version__), 1214, 38, 16, MUTED, "right", True)

    def splash(self):
        rect(-self.gutter, 0, 1280 + self.gutter * 2, 720, BG)
        f = min(1, self.since * 2.3) if not self.cfg["motion"] else 1
        w = 510 + 90 * (1 - f) ** 3
        shine(640, 360, 460, BLUE, 0.22 * f)
        pic("logo", 640 - w / 2, 360 - w * 0.186, w, w * 0.372, a=f)
        meter(480, 180, 320, 3, min(1, self.since / 1.35), BLUE)

    def configure(self):
        self.header(
            (tr("setup.solo"), tr("setup.shared"), tr("setup.host"))[self.mode], tr("setup.title")
        )
        r = self.rules
        for j, name in enumerate(RULES):
            self.button(
                55 + 296 * j,
                533,
                282,
                63,
                tr(name),
                lambda j=j: setattr(r, "kind", j),
                "on" if r.kind == j else "",
            )
        info = tr(f"rule.help.{r.kind}")
        text(info, 57, 500, 21, MUTED, cap=1166)
        panel(55, 130, 565, 334)

        def row(y, name, label, fn):
            text(name, 80, y, 20, MUTED, bold=True)
            self.button(282, y - 30, 313, 60, label, fn, "on", size=23)

        if self.mode == 0:
            row(
                418,
                tr("setup.level"),
                tr(LEVELS[r.level]),
                lambda: setattr(r, "level", (r.level + 1) % 4),
            )
        else:
            row(
                418,
                tr("setup.controls"),
                (tr("settings.face") if self.cfg["orientation"] else tr("settings.mirror"))
                if self.mode == 1
                else tr("setup.wifi"),
                lambda: self.settings("configure"),
            )
        row(
            340,
            tr("setup.duration"),
            tr("setup.seconds", n=r.seconds),
            lambda: self.cycle_rule("seconds", [30, 60, 90, 120, 180, 300]),
        )
        if r.kind == 1:
            text(tr("setup.unlimited"), 439, 261, 22, FG, "center", True)
        else:
            label = (
                tr("setup.best", n=r.target * 2 - 1, wins=r.target)
                if r.kind != 3 and r.target in (2, 3, 4)
                else tr("setup.first", n=r.target)
            )
            row(
                261,
                tr("setup.target"),
                label,
                lambda: self.cycle_rule("target", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]),
            )
        row(
            182,
            tr("setup.items"),
            tr("setup.enabled") if r.pickups else tr("setup.disabled"),
            lambda: setattr(r, "pickups", not r.pickups),
        )
        panel(646, 130, 578, 334)
        pic(f"map{r.arena}", 665, 193, 540, 255)
        text(
            tr("setup.random") if self.random_map else tr(MAPS[r.arena].name),
            669,
            161,
            24,
            FG,
            bold=True,
        )
        self.button(1020, 137, 187, 49, tr("setup.change"), self.arenas, "on", size=18)
        if self.mode == 1:
            self.button(55, 30, 565, 74, tr("dual.practice"), lambda: self.tutorial(True), "on", "book")
        else:
            text(tr("setup.tip"), 55, 67, 19, MUTED)
        self.button(848, 30, 376, 74, tr("setup.select"), self.select, "primary", "next", 25)

    def arena_screen(self):
        self.header(tr("maps.title"), tr("maps.subtitle"))
        i = self.preview
        m = MAPS[i]
        pic(f"map{i}", 55, 225, 681, 354)
        text(tr(m.name).upper(), 55, 186, 33, m.tint, bold=True)
        text(tr("maps.size"), 736, 186, 20, MUTED, "right", True)
        text(tr(m.info), 55, 145, 21, FG, cap=680)
        for j, item in enumerate(MAPS):
            x = 767 + (j % 2) * 234
            y = 501 - 92 * (j // 2)
            selected = not self.preview_random and j == i
            self.button(x, y, 222, 81, "", lambda j=j: self.preview_map(j), "on" if selected else "")
            pic(f"thumb{j}", x + 9, y + 18, 75, 44)
            text(tr(item.name), x + 95, y + 40, 18, BLUE if selected else FG, bold=True, cap=118)
        self.button(
            55,
            30,
            320,
            74,
            tr("maps.random"),
            lambda: setattr(self, "preview_random", True),
            "on" if self.preview_random else "",
        )
        self.button(
            848,
            30,
            376,
            74,
            tr("maps.use_random") if self.preview_random else tr("maps.use"),
            self.use_map,
            "primary",
            "check",
        )

    def showroom(self):
        garage = self.page == "garage"
        p = self.picker
        kit = self.preview_kit
        i = kit[0]
        s = FLEET[i]
        col = PALETTE[p]
        self.header(
            tr("garage.title") if garage else tr("tank.title"),
            tr("garage.subtitle", xp=self.data["xp"])
            if garage
            else (tr("role.guest") if self.joining else tr("role.player", n=p + 1))
            + "   /   "
            + (
                tr("role.host_caps")
                if self.mode == 2 and not self.joining
                else tr(RULES[self.rules.kind])
            ),
        )
        panel(55, 228, 580, 357, SURFACE, EDGE)
        t = self.time if not self.cfg["motion"] else 0
        pic("hangar", 60, 233, 570, 347)
        shine(345, 409, 273, col, 0.22)
        for k in range(2):
            rect(166 + k * 347, 385 + 95 * sin(t * 0.71), 4, 56, col, 0.68)
        disc(338, 394, 114, BG, 0.48)
        for r in (113, 148, 154):
            ring(345, 409, r, col, 1, 0.23)
        for j in range(4):
            a = j * pi / 2 + 0.13 * t
            line([(345 + cos(a) * r, 409 + sin(a) * r) for r in (144, 160)], col, 2, 0.6)
        text(f"0{i + 1}  /  06", 80, 554, 18, MUTED, bold=True)
        tank(i, p, 345, 406, 397, -0.35 + 0.12 * sin(t), 0.23 + 0.2 * sin(t * 0.8), kit[1])
        for sign, x in ((-1, 73), (1, 555)):
            self.button(
                x,
                373,
                63,
                65,
                "",
                lambda sign=sign: self.pick((i + sign) % 6),
                symbol="next" if sign > 0 else "back",
            )
        text(tr(s.name).upper(), 680, 555, 46, col, bold=True)
        text(tr(s.weapon).upper(), 1220, 551, 21, MUTED, "right", True)
        if garage:
            rect(232, 239, 226, 38, BG, 0.90)
            text(tr(s.ability), 345, 258, 20, FG, "center", True, 360)
            for x, label, value in [(98, "tank.health", s.hp), (590, "tank.speed", s.speed)]:
                text(tr(label), x, 311, 15, MUTED, "center", True, 76)
                text(value, x, 284, 22, col, "center", True)
            for j, hue in enumerate(PAINT):
                x = 677 + j % 9 * 61
                y = 464 - j // 9 * 57
                self.hit(x, y, 56, 51, lambda j=j: kit.__setitem__(1, j))
                panel(x, y, 51, 49, PANEL, col if kit[1] == j else EDGE, cut=6)
                rect(
                    x + 9,
                    y + 9,
                    33,
                    31,
                    hue if j else col,
                    0.46 if (j - 2) * 45 > self.data["xp"] else 1,
                )
                if kit[1] == j:
                    icon("check", x + 26, y + 25, 22, DARK)
            text(tr(SKINS[kit[1]]), 680, 376, 23, FG, bold=True)
            self.button(
                680,
                290,
                258,
                60,
                tr("garage.trail", name=tr(TRAILS[kit[2]])),
                lambda: kit.__setitem__(2, (kit[2] + 1) % 3),
                size=20,
            )
            self.button(
                957,
                290,
                263,
                60,
                tr("garage.shot", name=tr(ROUNDS[kit[3]])),
                lambda: kit.__setitem__(3, (kit[3] + 1) % 3),
                size=20,
            )
            for j in range(8):
                disc(
                    774 + j * 10,
                    254 + sin(j + t) * kit[2] * 3,
                    2 + kit[2],
                    (col, GOLD, LIME)[kit[2]],
                    0.25 + 0.08 * j,
                )
            shine(1088, 254, 35, (col, GOLD, LIME)[kit[3]])
            disc(1088, 254, 6 + kit[3] * 2, (col, GOLD, LIME)[kit[3]])
        else:
            text(tr(s.ability).upper(), 681, 498, 26, FG, bold=True)
            text(tr("tank.cooldown", n=s.recharge), 1223, 498, 19, LIME, "right", True)
            text(tr(s.summary), 681, 462, 21, MUTED, cap=540)
            if i != self.data["kit"][0]:
                text(
                    tr("garage.compare", name=tr(FLEET[self.data["kit"][0]].name)),
                    680,
                    224,
                    17,
                    GOLD,
                    cap=525,
                )
            for j, (label, v, mx) in enumerate(
                (
                    (tr("tank.health"), s.hp, 155),
                    (tr("tank.speed"), s.speed, 215),
                    (tr("tank.damage"), s.damage, 36),
                    (tr("tank.rate"), round(1 / s.delay, 1), 4.5),
                )
            ):
                y = 410 - j * 51
                text(label, 681, y, 21, FG)
                meter(835, y - 5, 310, 10, v / mx, col)
                equipped = FLEET[self.data["kit"][0]]
                base = (equipped.hp, equipped.speed, equipped.damage, round(1 / equipped.delay, 1))[j]
                if i != self.data["kit"][0]:
                    rect(835 + 310 * base / mx, y - 10, 3, 20, GOLD)
                for k in range(1, 10):
                    rect(835 + 31 * k, y - 5, 3, 10, BG)
                text(v, 1221, y, 22, FG, "right", True)
        for j, other in enumerate(FLEET):
            x = 55 + j * 197
            self.button(x, 122, 184, 82, "", lambda j=j: self.pick(j), "on" if i == j else "")
            tank(j, p, x + 41, 163, 80, 0.4, 0.4, kit[1])
            text(tr(other.name), x + 82, 162, 20, FG, bold=True, cap=96)
        locked = garage and cost(kit) > self.data["xp"]
        text(
            (tr("garage.unlock", xp=cost(kit)) if locked else tr("garage.hint"))
            if garage
            else (
                tr(MAPS[self.rules.arena].name) + "   /   " + tr(RULES[self.rules.kind])
                if not self.joining
                else tr("tank.connect")
            ),
            55,
            64,
            21,
            MUTED,
        )
        label = (
            (tr("garage.fitted") if kit == self.data["kit"] else tr("garage.equip"))
            if garage
            else (
                tr("tank.find")
                if self.joining
                else tr("lan.create")
                if self.mode == 2
                else tr("tank.p2")
                if self.mode == 1 and not p
                else tr("match.start")
            )
        )
        self.button(
            849,
            30,
            375,
            74,
            tr("garage.locked") if locked else label,
            None if locked else self.confirm_kit,
            "primary",
            "check" if garage else "next",
            25,
        )
