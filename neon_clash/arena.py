from math import atan2, ceil, cos, hypot, sin
from random import uniform

from kivy.graphics import PopMatrix, PushMatrix, Scale, Translate

from .i18n import rtl, tr
from .content import ITEMS, PALETTE, SPAWNS
from .draw import (
    BG,
    BLUE,
    DARK,
    FG,
    GOLD,
    LIME,
    MUTED,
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

HUES = (LIME, BLUE, GOLD, "789BFF", "FF88F4", "D9AEFF")


class Effects:
    def __init__(self):
        self.live = []
        self.pool = [[0] * 8 for _ in range(180)]
        self.shake = 0
        self.impacts = []

    def burst(self, x, y, c, n, speed=110, length=0.36):
        for _ in range(min(len(self.pool), n)):
            p = self.pool.pop()
            t = uniform(0.5, 1) * length
            p[:] = [x, y, uniform(-speed, speed), uniform(-speed, speed), c, t, t, uniform(1, 3)]
            self.live.append(p)

    def update(self, dt):
        for mark in self.impacts:
            mark[0] -= dt
        if self.impacts:
            self.impacts[:] = [p for p in self.impacts if p[0] > 0]
        self.shake = max(0, self.shake - dt * 35)
        for j in range(len(self.live) - 1, -1, -1):
            p = self.live[j]
            p[5] -= dt
            if p[5] <= 0:
                self.pool.append(self.live.pop(j))
                continue
            p[0] += p[2] * dt
            p[1] += p[3] * dt

    def draw(self):
        for x, y, vx, vy, c, t, start, r in self.live:
            line([(x, y), (x - 0.036 * vx, y - 0.036 * vy)], c, r, t / start)


def draw_pickup(x, y, i, time):
    color = HUES[i]
    shine(x, y, 47 + 5 * sin(time * 3), color, 0.47)
    disc(x, y, 19, BG)
    ring(x, y, 19 + sin(time * 4), color, 1.4)
    icon(("repair", "boost", "power", "shield", "recharge", "cloak")[i], x, y, 24, color)


class ArenaView:
    def effects(self, events):
        for name, x, y, i in events:
            self.audio.play(name)
            n = min(self.cfg["particles"], 2 if self.cfg["quality"] else 1)
            if name in ("boom", "shield", "hit", "bank", "spark"):
                duration = 3 if name == "boom" else 0.28
                self.fx.impacts.append([duration, name, x, y, i])
                del self.fx.impacts[:-18]
            if name in ("hit", "boom", "break"):
                if self.cfg["shake"] and not self.cfg["motion"]:
                    self.fx.shake = 6 if name == "boom" else 2.7
                if i == self.side and name != "break":
                    self.audio.buzz()
                self.fx.burst(x, y, GOLD, n * (21 if name == "boom" else 7), 195, 0.5)
            elif name.startswith("shot"):
                t = self.game.players[i]
                self.fx.burst(x + 27 * cos(t.aim), y + 27 * sin(t.aim), FG, 3 * n, 65, 0.17)
            elif name == "pickup":
                self.fx.burst(x, y, LIME, 9 * n, 150, 0.45)
            elif name in ("bank", "spark", "ability"):
                self.fx.burst(x, y, PALETTE[i], n * 6, 160)

    def playfield(self):
        m = self.game
        g = self.gutter
        time = self.time
        rect(-g - 2, -40, 1284 + 2 * g, 800, BG)
        z = self.zoom
        ox, oy = self.origin
        shake = self.fx.shake
        PushMatrix()
        Translate(ox + uniform(-shake, shake), oy + uniform(-shake, shake))
        Scale(z, z, 1)
        pic("map" + str(m.rules.arena), 0, 0, 1000, 520)
        quality = self.cfg["quality"]
        flash = not self.cfg["flash"] and not self.cfg["motion"]
        if quality == 1 and not self.cfg["motion"] and self.cfg["particles"]:
            for j in range(12):
                disc((97 * j + time * 8) % 1000, (143 * j + time * 11) % 520, 1.3, BLUE, 0.4)
        for life, name, x, y, i in self.fx.impacts:
            if name == "boom":
                disc(x, y, 34, BG, 0.77 * life / 3)
                age = 3 - life
                if age < 0.5:
                    ring(x, y, 18 + age * 138, GOLD, 3, 1 - age * 2)
                    if quality and flash:
                        shine(x, y, 145, GOLD, 1 - age * 2)
                    for j in range(5 if quality else 1):
                        disc(
                            x + cos(j * 5) * age * 55,
                            y + age * (30 + j * 16),
                            8 + age * 24,
                            MUTED,
                            0.35 * (1 - age * 2),
                        )
            elif name == "shield":
                ring(x, y, 31 + (0.28 - life) * 37, BLUE, 3, life * 3)
            elif name == "hit":
                enemy = m.players[1 - i]
                a = atan2(enemy.y - y, enemy.x - x)
                line(
                    [
                        (x + cos(a + k) * r, y + sin(a + k) * r)
                        for k, r in [(-0.28, 31), (0, 39), (0.28, 31)]
                    ],
                    GOLD,
                    3,
                    life * 3.5,
                )
            elif quality and flash:
                shine(x, y, 49, GOLD, life * 3)
        for x, y, r in m.map.zones:
            c = BLUE if m.rules.arena == 3 else RED if m.hot else GOLD
            disc(x, y, r, c, 0.28 if m.hot else 0.095)
            ring(x, y, r, c, 2, 0.85 if not m.warning or not flash else 0.52 + 0.47 * sin(time * 18))
            if m.warning or m.hot:
                text("!", x, y, 35, c, "center", True)
        if m.rules.kind == 2 and m.safe_radius < 566:
            ring(500, 260, m.safe_radius, RED, 2, 0.76)
        if m.rules.kind == 3:
            for j, (x, y) in enumerate(SPAWNS):
                ring(x, y, 35, PALETTE[j], 2)
                if not m.players[1 - j].flag:
                    icon("flag", x, y, 32, PALETTE[j])
        for (x, y, w, h), hp in m.crates.items():
            panel(x + 1, y + 1, 38, 38, "473629", GOLD, cut=5)
            for k in (1, -1):
                line([(x + 8, y + 20 - 12 * k), (x + 32, y + 20 + 12 * k)], GOLD, 2, 0.75)
            meter(x + 5, y + 3, 30, 2, hp / 42, GOLD, BG)
        for x, y, i in m.items:
            draw_pickup(x, y, i, time)
        for x, y, i, life in m.mines:
            disc(x, y, 13, DARK)
            icon("mine", x, y, 25, PALETTE[i])
            ring(x, y, 16, PALETTE[i], 1, 0.5 + 0.4 * sin(time * 12))
        self.fx.draw()
        for b in m.bolts:
            kit = self.kits[b.owner]
            c = (PALETTE[b.owner], GOLD, LIME)[kit[3]]
            if quality:
                shine(b.x, b.y, (25, 42, 18, 34, 40, 29, 55)[b.style], c, 0.78)
            if b.style in (3, 6):
                line([(b.x, b.y), (b.x - b.vx * 0.085, b.y - b.vy * 0.085)], FG, 1.4, 0.85)
            elif b.style in (1, 4, 5):
                ring(b.x, b.y, b.radius + 3, GOLD if b.style == 4 else c, 1.2)
            line([(b.x, b.y), (b.x - b.vx * 0.055, b.y - b.vy * 0.055)], c, b.radius * 0.72, 0.7)
            disc(b.x, b.y, b.radius + 1, c)
            disc(b.x, b.y, b.radius * 0.66, FG)
            if kit[3] == 2:
                icon("repair", b.x, b.y, 22, c)
        for t in m.players:
            i = t.id
            c = PALETTE[i]
            if not t.hp:
                continue
            x, y = (
                self.room.render[i].pos
                if self.room and not self.room.host and self.room.render
                else t.pos
            )
            if t.hidden and self.mode != 1 and i != self.side and not t.flag:
                continue
            alpha = 0.32 if t.hidden else 1
            kit = self.kits[i]
            if t.protected:
                disc(x, y, 33, c, 0.12)
                ring(x, y, 32 + sin(time * 6), c, 1.6, 0.86)
            if t.active and t.kind == 4:
                ring(x, y, 155 * (1 - t.active / 0.35), c, 2, t.active / 0.35)
            if t.active and t.kind == 3:
                shine(x + 26 * cos(t.aim), y + 26 * sin(t.aim), 32, LIME)
            recoil = max(0, 1 - (t.spec.delay - t.reload) * 9)
            if self.cfg["quality"]:
                shine(x, y, 63, c, 0.52 * alpha)
            if hypot(t.vx, t.vy) > 40 and self.cfg["particles"] and not t.hidden and m.phase == "live":
                self.fx.burst(
                    x - cos(t.face) * 19, y - sin(t.face) * 19, (c, GOLD, LIME)[kit[2]], 1, 22, 0.28
                )
            disc(x, y - 4, 20, BG, 0.75 * alpha)
            if quality and hypot(t.vx, t.vy) > 30 and not self.cfg["motion"] and not t.hidden:
                for sign in (-1, 1):
                    d = -18 - (time * 72) % 8
                    xx = x + d * cos(t.face) - sign * 13 * sin(t.face)
                    yy = y + d * sin(t.face) + sign * 13 * cos(t.face)
                    line([(xx, yy), (xx - 6 * cos(t.face), yy - 6 * sin(t.face))], c, 1.9, 0.46)
            tank(t.kind, i, x, y, 88, t.face, t.aim, kit[1], alpha, recoil * 4)
            if t.hp < t.spec.hp * 0.33 and not t.hidden:
                for j in range((3 if quality else 1) if self.cfg["particles"] else 0):
                    age = (time * 1.6 + j / 3) % 1
                    disc(
                        x - 12 * cos(t.face) + age * 7,
                        y - 12 * sin(t.face) + age * 36,
                        4 + 10 * age,
                        MUTED,
                        0.64 * (1 - age),
                    )
            if t.flash and flash:
                disc(x, y, 20, FG, t.flash * 3.6)
            if recoil > 0.25 and flash:
                shine(x + 31 * cos(t.aim), y + 31 * sin(t.aim), 36, FG, recoil)
            if not t.hidden or t.flag:
                yy = y + 38 if y < 469 else y - 37
                if t.flag:
                    icon("flag", x, yy, 24, PALETTE[1 - i])
                else:
                    text(tr("hud.tag", n=i + 1), x, yy, 16, c, "center", True)
                    if i == 0:
                        line([(x - 6, yy - 7), (x, yy - 11), (x + 6, yy - 7)], c, 1.4)
                    else:
                        line([(x - 7, yy - 8), (x + 7, yy - 8)], c, 1.4)
        PopMatrix()
        self.hud()
        self.pads()
        if m.phase in ("count", "round"):
            panel(477, 285, 326, 120, BG, BLUE, 0.95)
            if m.phase == "count":
                text(tr("hud.round", n=m.round), 640, 372, 21, MUTED, "center", True)
                text(max(1, ceil(m.wait)), 640, 323, 55, FG, "center", True)
            else:
                text(tr("hud.end"), 640, 362, 26, FG, "center", True)
                text(f"{m.score[0]}    /    {m.score[1]}", 640, 316, 32, BLUE, "center", True)
        if self.room and not self.room.running:
            panel(333, 290, 614, 102, BG, RED)
            text(
                tr("hud.hold", state=tr(self.room.link.status_key)),
                640,
                341,
                23,
                FG,
                "center",
                True,
                562,
            )
        if self.training:
            prompt = tr(f"dual.{self.lesson}" if self.mode == 1 else f"tutorial.{self.lesson}")
            if self.mode == 1:
                panel(306, 5, 292, 51, SURFACE, LIME)
                panel(682, 5, 292, 51, SURFACE, LIME)
                for i, x in enumerate((452, 828)):
                    text(prompt, x, 30, 18, PALETTE[i], "center", True, 270, wrap=True)
                return
            panel(320, 4, 640, 51, SURFACE, LIME)
            text(
                tr("tutorial.step", n=min(self.lesson + 1, 5), prompt=prompt),
                640,
                30,
                20,
                LIME,
                "center",
                True,
                605,
            )
        elif self.mode == 1:
            text(tr("hud.controls", n=1), 250, 36, 17, BLUE, "center", True)
            text(tr("hud.controls", n=2), 1030, 36, 17, RED, "center", True)
        elif self.room:
            text(tr("hud.ping", n=self.room.link.rtt), 640, 26, 18, LIME, "center", True)
        else:
            text(tr(m.map.name).upper(), 640, 26, 17, MUTED, "center", True)

    def hud(self):
        m = self.game
        scale = self.cfg["hud"] / 100
        for i, t in enumerate(m.players):
            x = (47, 824)[i]
            c = PALETTE[i]
            text(
                tr("hud.player", n=i + 1, tank=tr(t.spec.name).upper()),
                x + 405 if rtl() else x,
                688,
                int(22 * scale),
                c,
                "right" if rtl() else "left",
                bold=True,
                cap=166,
            )
            text(
                f"{t.hp} / {t.spec.hp}",
                x if rtl() else x + 405,
                688,
                int(20 * scale),
                FG,
                "left" if rtl() else "right",
                True,
                103,
            )
            meter(x, 656, 405, 12, t.hp / t.spec.hp, c)
            for j in range(1, 10):
                rect(x + 40.5 * j, 656, 2, 12, BG)
            if t.ttl or t.active or not t.hp:
                label = "hud.respawn" if not t.hp else ITEMS[t.buff] if t.ttl else t.spec.ability
                life = t.dead if not t.hp else t.ttl or t.active
                text(
                    tr("hud.status", label=tr(label).upper(), sec=life),
                    x + (170 if rtl() else 235),
                    688,
                    16,
                    LIME,
                    "center",
                    True,
                    119,
                )
        text(m.score[0], 496, 680, 42, BLUE, "center", True)
        text(m.score[1], 782, 680, 42, RED, "center", True)
        secs = ceil(max(0, m.left))
        text(
            f"{secs // 60:02d}:{secs % 60:02d}",
            640,
            688,
            int(34 * scale),
            FG if secs > 10 else RED,
            "center",
            True,
        )
        text(
            tr("hud.extra") if m.ot else tr("hud.round", n=m.round),
            640,
            657,
            15,
            GOLD if m.ot else MUTED,
            "center",
            True,
        )
        if self.mode == 1:
            self.button(606, 3, 68, 52, "", self.pause, symbol="pause")
        else:
            self.button(52 - min(106, self.gutter * 0.8), 536, 62, 64, "", self.pause, symbol="pause")

    def pads(self):
        for key, (x, y, r) in self.controls.zones.items():
            p, name = key
            c = PALETTE[p]
            t = self.game.players[p]
            active = key in self.controls.values
            disc(x, y, r, SURFACE, self.cfg["opacity"] / 100)
            ring(x, y, r, c, 1.8, 0.97 if active else 0.72 * self.cfg["opacity"] / 100)
            if name in ("move", "aim"):
                ring(x, y, r * 0.85, c, 1, 0.19)
                dx, dy = self.controls.values.get(key, (0, 0))
                div = max(1, hypot(dx, dy))
                x += r * dx / div * 0.57
                y += r * dy / div * 0.57
                disc(x, y, r * 0.45, c, 0.35 if active else 0.19)
                ring(x, y, r * 0.45, c, 1, 0.58)
                icon(name, x, y, r * 0.55, c)
                if name == "aim" and t.reload:
                    ring(x, y, r - 6, FG, 2.2, 0.85, 1 - t.reload / t.spec.delay)
                if self.mode != 1 and not active and not self.data["layouts"].get("solo"):
                    text(
                        tr("hud.move")
                        if name == "move"
                        else tr("hud.fire" if self.cfg["auto"] else "hud.release"),
                        x,
                        y - r - 21,
                        16,
                        MUTED,
                        "center",
                        True,
                        141,
                    )
            else:
                special = name == "special"
                left = t.cool if special else t.trap
                maximum = t.spec.recharge if special else 8
                ring(x, y, r - 4, c, 2, 0.9, 1 - left / maximum)
                if left:
                    text(ceil(left), x, y, 24, c, "center", True)
                else:
                    icon(name, x, y, r * 0.86, LIME if special else c)
                if self.mode != 1 and not self.data["layouts"].get("solo"):
                    text(
                        tr(t.spec.ability).upper() if special else tr("hud.mine"),
                        x,
                        y - r - 18,
                        16,
                        FG,
                        "center",
                        True,
                        140,
                    )
