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
from .store import cost


class Menus:
    def hit(self, x, y, w, h, action):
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
        if self.page != "results":
            for i in range(3):
                rect(55 + 9 * i, 616, 5, 4, BLUE)
            line([(90, 618), (1224, 618)], EDGE, 0.8)

    def header(self, title, subtitle=""):
        self.bg()
        self.button(54, 640, 64, 57, "", self.back, symbol="back")
        text(title.upper(), 144, 667, 38, FG, bold=True)
        text(subtitle.upper(), 1224, 666, 19, MUTED, "right", True, 510)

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
        text(f"LEVEL  {xp // 150 + 1:02d}", 140, 672, 20, FG, bold=True)
        text(f"{xp % 150} / 150 XP", 389, 669, 16, MUTED, "right", True)
        meter(140, 643, 249, 6, xp % 150 / 150, LIME)
        self.button(1147, 626, 68, 62, "", lambda: self.settings("home"), symbol="gear")
        pic("logo", 65, 426, 415, 155)
        for j, (label, desc, symbol) in enumerate(
            (
                ("SOLO BATTLE", "Against AI", "solo"),
                ("TWO PLAYERS", "Same device", "dual"),
                ("NEARBY", "Wi-Fi or hotspot", "lan"),
            )
        ):
            x = 65
            y = 305 - j * 100
            w = 413
            h = 86
            down = self.hit(x, y, w, h, lambda j=j: self.choose(j))
            if down:
                y -= 4
            primary = j == 0
            if primary:
                shine(233, y + 40, 265, BLUE, 0.12)
            panel(
                x,
                y,
                w,
                h,
                BLUE if primary else "101E30",
                FG if down else BLUE if primary else "34506B",
                1 if primary else 0.965,
                15,
            )
            col = DARK if primary else FG
            icon(symbol, x + 47, y + 43, 40, DARK if primary else BLUE)
            rect(x + 89, y + 18, 1, 50, "2596B3" if primary else EDGE)
            text(label, x + 112, y + 55, 28, col, bold=True)
            text(desc, x + 112, y + 25, 19, "16485B" if primary else "AEC1D4")
            icon("next", x + w - 34, y + 43, 22, col)
        rect(-g, 0, 1280 + 2 * g, 77, BG, 0.92)
        line([(-g, 77), (1280 + g, 77)], EDGE, 0.8)
        for i, (name, ico, fn) in enumerate(
            (
                ("GARAGE", "garage", self.garage),
                ("HOW TO PLAY", "book", self.tutorial),
                ("STATISTICS", "stats", self.stats),
            )
        ):
            x = (65, 267, 522)[i]
            down = self.hit(x - 12, 4, 196, 68, fn)
            icon(ico, x + 15, 39, 28, BLUE)
            text(name, x + 48, 38, 21, BLUE if down else FG, bold=True)
            if i < 2:
                rect(x + (176 if not i else 226), 24, 1, 30, EDGE)
        disc(1010, 38, 4, LIME)
        text("OFFLINE", 1025, 38, 16, LIME, bold=True)
        text("V 1.0.0", 1214, 38, 16, MUTED, "right", True)

    def splash(self):
        rect(-self.gutter, 0, 1280 + self.gutter * 2, 720, BG)
        f = min(1, self.since * 2.3) if not self.cfg["motion"] else 1
        w = 510 + 90 * (1 - f) ** 3
        shine(640, 360, 460, BLUE, 0.22 * f)
        pic("logo", 640 - w / 2, 360 - w * 0.186, w, w * 0.372, a=f)
        meter(480, 180, 320, 3, min(1, self.since / 1.35), BLUE)

    def configure(self):
        self.header(("Solo Battle", "Two Players", "Create Room")[self.mode], "Match setup")
        r = self.rules
        for j, name in enumerate(RULES):
            self.button(
                55 + 296 * j,
                533,
                282,
                63,
                name,
                lambda j=j: setattr(r, "kind", j),
                "on" if r.kind == j else "",
            )
        info = (
            "Win rounds by knockout or highest health percentage.",
            "Most knockouts before time runs out wins.",
            "Survive a shrinking safe zone. Last tank wins the round.",
            "Take the rival flag back to your base. A knockout resets it.",
        )[r.kind]
        text(info, 57, 500, 21, MUTED)
        panel(55, 130, 565, 334)

        def row(y, name, label, fn):
            text(name, 80, y, 20, MUTED, bold=True)
            self.button(282, y - 30, 313, 60, label, fn, "on", size=23)

        if self.mode == 0:
            row(418, "AI LEVEL", LEVELS[r.level], lambda: setattr(r, "level", (r.level + 1) % 4))
        else:
            row(
                418,
                "CONTROLS",
                ("Face to face" if self.cfg["orientation"] else "Mirrored")
                if self.mode == 1
                else "Local Wi-Fi",
                lambda: self.settings("configure"),
            )
        row(
            340,
            "DURATION",
            f"{r.seconds} seconds",
            lambda: self.cycle_rule("seconds", [30, 60, 90, 120, 180, 300]),
        )
        if r.kind == 1:
            text("Unlimited knockouts", 439, 261, 22, FG, "center", True)
        else:
            label = (
                f"Best of {r.target * 2 - 1}"
                if r.kind != 3 and r.target in (2, 3, 4)
                else f"First to {r.target}"
            )
            row(261, "TARGET", label, lambda: self.cycle_rule("target", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
        row(
            182,
            "POWER-UPS",
            "Enabled" if r.pickups else "Disabled",
            lambda: setattr(r, "pickups", not r.pickups),
        )
        panel(646, 130, 578, 334)
        pic(f"map{r.arena}", 665, 193, 540, 255)
        text("Random arena" if self.random_map else MAPS[r.arena].name, 669, 161, 24, FG, bold=True)
        self.button(1020, 137, 187, 49, "CHANGE", self.arenas, "on", size=18)
        text("Tap a rule to cycle options", 55, 67, 19, MUTED)
        self.button(848, 30, 376, 74, "SELECT TANK", self.select, "primary", "next", 25)

    def arena_screen(self):
        self.header("Arenas", "Select battlefield")
        i = self.preview
        m = MAPS[i]
        pic(f"map{i}", 55, 225, 681, 354)
        text(m.name.upper(), 55, 186, 33, m.tint, bold=True)
        text("1000  x  520", 736, 186, 20, MUTED, "right", True)
        text(m.info, 55, 145, 21, FG, cap=680)
        for j, item in enumerate(MAPS):
            x = 767 + (j % 2) * 234
            y = 501 - 92 * (j // 2)
            selected = not self.preview_random and j == i
            self.button(x, y, 222, 81, "", lambda j=j: self.preview_map(j), "on" if selected else "")
            pic(f"thumb{j}", x + 9, y + 18, 75, 44)
            text(item.name, x + 95, y + 40, 18, BLUE if selected else FG, bold=True, cap=118)
        self.button(
            55,
            30,
            320,
            74,
            "RANDOM ARENA",
            lambda: setattr(self, "preview_random", True),
            "on" if self.preview_random else "",
        )
        self.button(
            848,
            30,
            376,
            74,
            "USE RANDOM" if self.preview_random else "USE ARENA",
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
            "Garage" if garage else "Select tank",
            f"{self.data['xp']} XP   /   COSMETICS"
            if garage
            else ("Guest" if self.joining else f"Player {p + 1}")
            + "   /   "
            + ("HOST" if self.mode == 2 and not self.joining else RULES[self.rules.kind]),
        )
        panel(55, 228, 580, 357, SURFACE, EDGE)
        t = self.time if not self.cfg["motion"] else 0
        shine(345, 409, 273, col, 0.27)
        for r in (113, 148, 154):
            ring(345, 409, r, col, 1, 0.23)
        for j in range(4):
            a = j * pi / 2 + 0.13 * t
            line([(345 + cos(a) * r, 409 + sin(a) * r) for r in (144, 160)], col, 2, 0.6)
        text(f"0{i + 1}  /  06", 80, 554, 18, MUTED, bold=True)
        tank(i, p, 345, 406, 362, -0.35 + 0.12 * sin(t), 0.23 + 0.2 * sin(t * 0.8), kit[1])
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
        text(s.name.upper(), 680, 555, 46, col, bold=True)
        text(s.weapon.upper(), 1220, 551, 21, MUTED, "right", True)
        if garage:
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
            text(SKINS[kit[1]], 680, 376, 23, FG, bold=True)
            self.button(
                680,
                290,
                258,
                60,
                "Trail   /   " + TRAILS[kit[2]],
                lambda: kit.__setitem__(2, (kit[2] + 1) % 3),
                size=20,
            )
            self.button(
                957,
                290,
                263,
                60,
                "Shot   /   " + ROUNDS[kit[3]],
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
            text(s.ability.upper(), 681, 498, 26, FG, bold=True)
            text(f"{s.recharge}s cooldown", 1223, 498, 19, LIME, "right", True)
            text(s.summary, 681, 462, 21, MUTED)
            for j, (label, v, mx) in enumerate(
                (
                    ("Armor", s.hp, 155),
                    ("Speed", s.speed, 215),
                    ("Damage", s.damage, 36),
                    ("Shots / sec", round(1 / s.delay, 1), 4.5),
                )
            ):
                y = 410 - j * 51
                text(label, 681, y, 21, FG)
                meter(835, y - 5, 310, 10, v / mx, col)
                for k in range(1, 10):
                    rect(835 + 31 * k, y - 5, 3, 10, BG)
                text(v, 1221, y, 22, FG, "right", True)
        for j, other in enumerate(FLEET):
            x = 55 + j * 197
            self.button(x, 122, 184, 82, "", lambda j=j: self.pick(j), "on" if i == j else "")
            tank(j, p, x + 41, 163, 80, 0.4, 0.4, kit[1])
            text(other.name, x + 82, 162, 20, FG, bold=True, cap=96)
        locked = garage and cost(kit) > self.data["xp"]
        text(
            (f"Unlock selection at {cost(kit)} XP" if locked else "Paint and effects are cosmetic")
            if garage
            else (
                MAPS[self.rules.arena].name + "   /   " + RULES[self.rules.kind]
                if not self.joining
                else "Connect to a nearby host"
            ),
            55,
            64,
            21,
            MUTED,
        )
        label = (
            "EQUIP"
            if garage
            else (
                "FIND ROOM"
                if self.joining
                else "CREATE ROOM"
                if self.mode == 2
                else "PLAYER 2"
                if self.mode == 1 and not p
                else "START MATCH"
            )
        )
        self.button(
            849,
            30,
            375,
            74,
            "LOCKED" if locked else label,
            None if locked else self.confirm_kit,
            "primary",
            "check" if garage else "next",
            25,
        )
