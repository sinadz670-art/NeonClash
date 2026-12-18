from .arena import draw_pickup
from .i18n import lookup, tr, rtl, mirrored
from .content import ITEMS, FLEET, MAPS, RULES
from .draw import (
    BLUE,
    EDGE,
    disc,
    ring,
    GOLD,
    FG,
    LIME,
    MUTED,
    PALETTE,
    PANEL,
    RED,
    SURFACE,
    icon,
    panel,
    pic,
    shine,
    tank,
    text,
)
from .lan import valid_ip
from .store import BADGES, MODES

OPTIONS_UI = [
    (
        ("master", "settings.master"),
        ("music", "settings.music"),
        ("effects", "settings.effects"),
        ("vibration", "settings.vibration"),
        ("shake", "settings.shake"),
        ("particles", "settings.particles"),
        ("quality", "settings.quality"),
        ("fps", "settings.fps"),
    ),
    (
        ("sensitivity", "settings.sensitivity"),
        ("size", "settings.size"),
        ("orientation", "settings.orientation"),
        ("dead", "settings.dead"),
        ("assist", "settings.assist"),
        ("motion", "settings.motion"),
    ),
    (),
    (
        ("floating", "settings.float"),
        ("lefty", "settings.left"),
        ("auto", "settings.auto"),
        ("opacity", "settings.opacity"),
        ("second", "settings.second"),
        ("flash", "settings.flash"),
        ("hud", "settings.hud"),
    ),
]
LABELS = dict(
    orientation=("settings.mirror", "settings.face"),
    quality=("settings.low", "settings.high", "settings.medium"),
    particles=("settings.off", "settings.low", "settings.full"),
)


def pct(a, b):
    return f"{round(a * 100 / max(1, b))}%"


class Panels:
    def editor(self, shared):
        self.edit_shared = shared
        self.slot = "shared" if shared else "solo"
        self.go("editor")

    def drag_pad(self, key, x, y):
        c = self.controls
        p, name = key
        if p:
            x = 1280 - x
            if self.cfg["orientation"]:
                y = 666 - y
        old = c.zones.copy()
        for side in range(1 + int(self.edit_shared)):
            k = side, name
            c.zones[k] = (
                round(1280 - x if side else x),
                round(666 - y if side and self.cfg["orientation"] else y),
                old[k][2],
            )
        if not c.valid():
            c.zones = old
            return
        flip = self.cfg["lefty"] and not self.edit_shared
        self.data["layouts"][self.slot] = [
            [round(1280 - a if flip else a), round(b)] for (i, _), (a, b, r) in c.zones.items() if not i
        ]

    def editor_screen(self):
        self.bg()
        c = self.controls
        c.layout(self.edit_shared, 0, self.cfg, 0, self.data["layouts"])
        text(tr("layout.title"), 640, 668, 34, FG, "center", True)
        text(tr("layout.hint"), 640, 528, 21, MUTED, "center", True, 520)
        for i, k in enumerate(("layout.solo", "layout.shared")):
            self.button(
                368 + 278 * i,
                392,
                266,
                72,
                tr(k),
                lambda i=i: self.editor(bool(i)),
                "on" if self.edit_shared == i else "",
                size=20,
            )
        self.button(
            420, 265, 440, 64, tr("layout.reset"), lambda: self.data["layouts"].pop(self.slot, None)
        )
        self.button(420, 125, 440, 78, tr("settings.done"), self.back, "primary", "check")
        for (i, name), (x, y, r) in c.zones.items():
            disc(x, y, r, PANEL, 1)
            ring(x, y, r, PALETTE[i], 2)
            icon(name, x, y, r * 0.84, PALETTE[i])

    def settings_screen(self):
        self.header(tr("settings.title"), tr("settings.profile"))
        for i, name in enumerate(
            (tr("settings.audio"), tr("settings.controls"), tr("settings.save"), tr("settings.more"))
        ):
            self.button(
                55 + i * 296,
                522,
                280,
                66,
                name,
                lambda i=i: setattr(self, "tab", i),
                "on" if i == self.tab else "",
            )
        if self.tab != 2:
            for i, (k, label) in enumerate(OPTIONS_UI[self.tab]):
                x = 55 + i % 2 * 592
                y = 416 - i // 2 * 89
                value = self.cfg[k]
                if k in LABELS:
                    value = tr(LABELS[k][value])
                elif k in (
                    "master",
                    "music",
                    "effects",
                    "sensitivity",
                    "size",
                    "dead",
                    "opacity",
                    "second",
                    "hud",
                ):
                    value = f"{value}%"
                elif k != "fps":
                    value = (tr("settings.off"), tr("settings.on"))[value]
                panel(x, y, 574, 77)
                text(tr(label), x + 22, y + 39, 22, FG, bold=True, cap=230)
                for delta in (-1, 1):
                    x1 = x + (269 if delta < 0 else 503)
                    self.button(
                        x1,
                        y + 9,
                        60,
                        59,
                        "",
                        lambda k=k, d=delta: self.modify(k, d),
                        symbol="back" if delta < 0 else "next",
                    )
                text(value, x + 415, y + 39, 22, BLUE, "center", True, 162)
            if self.tab == 3:
                self.button(649, 149, 571, 77, tr("layout.title"), lambda: self.editor(False), "primary")
            if self.tab == 1:
                text(tr("settings.sticks"), 58, 200, 20, MUTED, cap=1162, wrap=True)
                text(tr("settings.keyboard"), 58, 159, 18, MUTED, cap=1162)
                text(tr("settings.keyboard2"), 58, 126, 18, MUTED, cap=1162)
        else:
            text(tr("backup.title"), 55, 448, 31, BLUE, bold=True)
            text(
                tr("backup.info"),
                55,
                394,
                23,
                cap=1164,
            )
            text(
                tr("backup.warning"),
                55,
                349,
                22,
                MUTED,
                cap=1164,
            )
            self.button(55, 225, 340, 75, tr("backup.make"), lambda: self.backup(False))
            self.button(
                420,
                225,
                340,
                75,
                tr("backup.restore"),
                lambda: self.confirm(tr("backup.confirm"), lambda: self.backup(True)),
                "danger",
            )
        self.button(
            55,
            30,
            350,
            70,
            tr("settings.reset"),
            lambda: self.confirm(tr("settings.confirm"), self.reset_settings),
            "danger",
        )
        other = "en" if rtl() else "fa"
        self.button(
            434,
            30,
            394,
            70,
            tr("language.switch", name=lookup(other, "language.name")),
            lambda: self.set_language(other),
            "on",
            "next",
            23,
        )
        self.button(857, 30, 365, 70, tr("settings.done"), self.back, "primary", "check")

    def stats_screen(self):
        self.header(
            tr("stats.title"), tr("stats.level", level=1 + self.data["xp"] // 150, xp=self.data["xp"])
        )
        for j, name in enumerate((*map(tr, MODES), tr("stats.history"))):
            self.button(
                55 + j * 296,
                523,
                281,
                63,
                name,
                lambda j=j: setattr(self, "tab", j),
                "on" if self.tab == j else "",
            )
        if self.tab == 3:
            if not self.data["history"]:
                text(tr("stats.empty"), 640, 320, 27, MUTED, "center")
            for j, (mode, arena, kind, result, a, b) in enumerate(self.data["history"][:7]):
                y = 466 - j * 63
                panel(55, y - 26, 1168, 53)
                for x, val in zip(
                    (81, 324, 641, 883, 1100),
                    (
                        tr(MODES[mode]),
                        tr(MAPS[arena].name),
                        tr(FLEET[kind].name),
                        (tr("outcome.win"), tr("outcome.loss"), tr("outcome.draw"))[result],
                        f"{a}  /  {b}",
                    ),
                ):
                    text(
                        val, x, y, 22, FG if x != 883 else (LIME, RED, MUTED)[result], bold=True, cap=210
                    )
            return
        s = self.data["stats"][self.tab]
        favorite = tr(FLEET[s["tanks"].index(max(s["tanks"]))].name) if s["matches"] else "—"
        for j, (label, value) in enumerate(
            (
                (tr("stats.matches"), s["matches"]),
                (tr("stats.wins"), s["wins"]),
                (tr("stats.losses"), s["losses"]),
                (tr("stats.rate"), pct(s["wins"], s["matches"])),
                (tr("stats.favorite"), favorite),
                (tr("stats.accuracy"), pct(s["hits"], s["shots"])),
                (tr("stats.best"), s["best"]),
                (tr("stats.items"), s["items"]),
            )
        ):
            x = 55 + j % 4 * 296
            y = 359 - j // 4 * 139
            panel(x, y, 281, 122)
            text(label, x + 21, y + 89, 19, MUTED, bold=True)
            text(value, x + 21, y + 44, 38, BLUE if j in (1, 4) else FG, bold=True, cap=238)
        text(tr("stats.badges"), 56, 172, 21, MUTED, bold=True)
        for j, name in enumerate(BADGES):
            x = 55 + j * 197
            done = self.store.badges[j]
            panel(x, 44, 184, 96, PANEL, LIME if done else EDGE)
            icon("check" if done else "rank", x + 92, 108, 26, LIME if done else MUTED)
            text(tr(name), x + 92, 74, 19, FG if done else MUTED, "center", True, 164)

    def nearby(self):
        self.header(tr("lan.title"), tr("lan.subtitle"))
        for i, (title, symbol, action, caption) in enumerate(
            (
                (tr("lan.create"), "lan", self.host_setup, tr("lan.choose")),
                (tr("lan.find"), "dual", self.join_setup, tr("lan.discover")),
            )
        ):
            x = 55 + 596 * i
            panel(x, 230, 573, 350)
            shine(x + 286, 468, 170, BLUE, 0.21)
            icon(symbol, x + 286, 465, 89, BLUE)
            text(caption, x + 286, 375, 23, FG, "center")
            self.button(x + 35, 256, 503, 78, title, action, "primary" if not i else "on", size=26)
        text(
            tr("lan.help1"),
            60,
            169,
            22,
            FG,
            cap=1158,
        )
        text(
            tr("lan.help2"),
            60,
            118,
            22,
            FG,
            cap=1158,
        )
        text(
            tr("lan.help3"),
            60,
            67,
            22,
            MUTED,
            cap=1158,
        )

    def find_screen(self):
        self.header(tr("lan.search"), tr("home.network"))
        panel(55, 93, 555, 488)
        text(tr("lan.rooms"), 86, 539, 24, BLUE, bold=True)
        found = list(self.scanner.found)
        if not found:
            icon("lan", 333, 375, 66, MUTED)
            text(
                tr(self.scanner.status_key)
                + ("." * (1 + int(self.time * 2) % 3) if self.scanner.status_key == "net.scan" else ""),
                333,
                295,
                23,
                MUTED,
                "center",
                cap=498,
                wrap=True,
            )
            text(tr("lan.try"), 333, 220, 21, FG, "center", cap=490)
            text(tr("lan.blocked"), 333, 152, 18, MUTED, "center", cap=495, wrap=True)
        for i, addr in enumerate(found[:5]):
            self.button(81, 426 - i * 76, 502, 66, addr, lambda ip=addr: self.connect(ip), "on", "lan")
        text(tr("lan.manual"), 663, 557, 23, FG, bold=True)
        panel(660, 454, 562, 74)
        text(
            self.ip or tr("lan.address"),
            685,
            491,
            30,
            BLUE if self.ip else MUTED,
            bold=True,
            raw=bool(self.ip),
        )
        for i, key in enumerate("123456789.0<"):
            self.button(
                660 + (2 - i % 3 if mirrored() else i % 3) * 191,
                368 - i // 3 * 80,
                180,
                68,
                key if key != "<" else tr("lan.delete"),
                lambda key=key: self.keypad(key),
            )
        self.button(
            660,
            39,
            562,
            73,
            tr("lan.join"),
            lambda: self.connect(self.ip),
            "primary" if valid_ip(self.ip) else "",
        )

    def lobby(self):
        r = self.room
        link = r.link
        self.header(
            tr("lobby.title"),
            (tr("role.host") if r.host else tr("role.guest"))
            + "   /   "
            + (tr("net.ping", n=link.rtt) if link.connected else tr(link.status_key)),
        )
        for j, role in enumerate((tr("role.host_caps"), tr("role.guest_caps"))):
            y = 397 - 196 * j
            active = link.connected or j == self.side
            panel(55, y, 549, 182, SURFACE, PALETTE[j] if active else EDGE)
            if active and (r.host or r.serial or r.age < 1 or j == 1):
                kit = r.kits[j]
                tank(kit[0], j, 164, y + 90, 190, 0.18, 0.22, kit[1])
                text(tr(FLEET[kit[0]].name), 280, y + 91, 33, FG, bold=True)
            else:
                text(tr("lobby.wait"), 280, y + 91, 28, MUTED)
            text(
                role + (tr("lobby.you") if j == self.side else ""),
                280,
                y + 141,
                19,
                PALETTE[j],
                bold=True,
            )
            text(
                tr("lobby.ready") if r.ready[j] and active else tr("lobby.notready"),
                280,
                y + 39,
                18,
                LIME if r.ready[j] and active else MUTED,
                bold=True,
            )
        i = r.rules.arena
        pic(f"map{i}", 639, 278, 584, 301)
        text(tr(MAPS[i].name), 640, 238, 30, BLUE, bold=True)
        text(
            tr(
                "lobby.rules",
                rule=tr(RULES[r.rules.kind]),
                seconds=r.rules.seconds,
                target=tr("lobby.most") if r.rules.kind == 1 else tr("setup.first", n=r.rules.target),
                items=tr("lobby.items" if r.rules.pickups else "lobby.noitems"),
            ),
            640,
            194,
            21,
            FG,
            cap=578,
        )
        if link.connected:
            samples = tuple(link.samples)
            latency = sorted(samples)[len(samples) // 2] if samples else 0
            text(
                tr("lan.probe", n=latency) if latency else tr("net.connecting"),
                1223,
                146,
                19,
                LIME if latency < 130 else GOLD,
                "right",
                True,
                437,
            )
        address = "   /   ".join(link.ips[:3]) if r.host else link.ip
        text(tr("lobby.ip", address=address or tr("lobby.wifi")), 56, 148, 21, MUTED, cap=713)
        self.button(55, 36, 335, 75, tr("lobby.leave"), self.back, "danger")
        self.button(
            522,
            36,
            321,
            75,
            tr("lobby.unready") if r.ready[self.side] else tr("lobby.iamready"),
            self.ready,
            "on" if r.ready[self.side] else "primary",
        )
        if r.host:
            self.button(
                865,
                36,
                358,
                75,
                tr("match.start"),
                r.start if all(r.ready) and link.connected else None,
                "lime",
            )
        else:
            text(tr("lobby.host_starts"), 1045, 74, 21, MUTED, "center")

    def pause_screen(self):
        self.bg()
        text(
            tr("pause.paused") if not self.room else tr("pause.live"), 640, 597, 53, BLUE, "center", True
        )
        text(
            tr("pause.info") if self.room else tr(MAPS[self.game.rules.arena].name),
            640,
            532,
            22,
            MUTED,
            "center",
        )
        rows = [
            (tr("pause.resume"), lambda: self.go("play")),
            (tr("pause.settings"), lambda: self.settings("pause")),
            (tr("pause.leave"), lambda: self.confirm(tr("pause.confirm"), self.menu)),
        ]
        if not self.room:
            rows.insert(1, (tr("pause.restart"), self.restart))
        for j, (label, fn) in enumerate(rows):
            self.button(
                425,
                401 - j * 95,
                430,
                75,
                label,
                fn,
                ("primary" if not j else "danger" if j == len(rows) - 1 else ""),
            )

        self.button(425, 25, 430, 66, tr("guide.title"), lambda: self.go("guide"), "on", "book")

    def guide(self):
        self.header(tr("guide.title"), tr("guide.rule"))
        for j, key in enumerate(ITEMS):
            x = 55 + j % 2 * 594
            y = 418 - j // 2 * 186
            panel(x, y, 575, 165)
            draw_pickup(x + 53, y + 93, j, self.time)
            text(tr(key), x + 98, y + 121, 26, BLUE, bold=True)
            text(tr(f"guide.{j}"), x + 98, y + 61, 21, FG, cap=452, wrap=True)

    def results(self):
        m = self.game
        w = m.winner
        won = w == self.side
        self.bg()
        title = (
            tr("result.draw")
            if w < 0
            else (
                tr("result.player", n=w + 1)
                if self.mode == 1
                else tr("result.win")
                if won
                else tr("result.loss")
            )
        )
        color = FG if w < 0 else PALETTE[w]
        f = 1 if self.cfg["motion"] else min(1, self.since * 2.7)
        shine(640, 553, 462, color, 0.25)
        text(title, 640, 605 + 40 * (1 - f) ** 3, 78, color, "center", True)
        a, b = m.score[::-1] if mirrored() else m.score
        text(f"{a}    /    {b}", 640, 521, 31 + int(14 * f), FG, "center", True)
        text(tr("result.badges", n=sum(self.store.badges)), 640, 149, 20, GOLD, "center", True, 410)
        self.hit(55, 185, 1170, 446, lambda: setattr(self, "since", 2))
        text(tr(MAPS[m.rules.arena].name), 58, 670, 21, MUTED, bold=True)
        text(tr(RULES[m.rules.kind]), 1224, 670, 21, MUTED, "right", True)
        for i, t in enumerate(m.players):
            x = 55 + i * 593
            panel(x, 190, 575, 263, SURFACE, PALETTE[i])
            tank(t.kind, i, x + 104, 330, 192, 0.3, 0.35, self.kits[i][1])
            text(
                tr("result.tag", n=i + 1, tank=tr(t.spec.name)),
                x + 105,
                226,
                20,
                PALETTE[i],
                "center",
                True,
                192,
            )
            for j, (label, v) in enumerate(
                (
                    (tr("result.damage"), t.damage),
                    (tr("result.hits"), f"{t.hits} / {t.shots}"),
                    (tr("result.accuracy"), pct(t.hits, t.shots)),
                    (tr("result.items"), t.collected),
                    (tr("result.uses"), m.uses[i]),
                )
            ):
                y = 413 - 46 * j
                text(label, x + 225, y, 21, MUTED)
                text(v, x + 542, y, 23, FG, "right", True)
        text(
            tr("result.time", time=f"{int(m.elapsed) // 60:02d}:{int(m.elapsed) % 60:02d}"),
            56,
            148,
            20,
            MUTED,
            bold=True,
        )
        text(tr("result.xp", xp=self.earned), 1222, 148, 25, LIME, "right", True)
        self.button(55, 37, 335, 76, tr("result.menu"), self.menu)
        self.button(847, 37, 376, 76, tr("result.again"), self.rematch, "primary", "next")
        if self.room and self.room.ready[1 - self.side]:
            text(tr("result.ready"), 635, 73, 21, LIME, "center")
