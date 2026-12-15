from .content import FLEET, MAPS, RULES
from .draw import (
    BLUE,
    EDGE,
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
        ("master", "Master volume"),
        ("music", "Music volume"),
        ("effects", "Effects volume"),
        ("vibration", "Vibration"),
        ("shake", "Screen shake"),
        ("particles", "Particles"),
        ("quality", "Graphics"),
        ("fps", "FPS limit"),
    ),
    (
        ("sensitivity", "Sensitivity"),
        ("size", "Joystick size"),
        ("orientation", "Shared controls"),
        ("dead", "Dead zone"),
        ("assist", "Tap to auto-aim"),
        ("motion", "Reduced motion"),
    ),
]
LABELS = dict(
    orientation=("Mirrored", "Face to face"), quality=("Low", "High"), particles=("Off", "Low", "Full")
)


def pct(a, b):
    return f"{round(a * 100 / max(1, b))}%"


class Panels:
    def settings_screen(self):
        self.header("Settings", "Local profile")
        for i, name in enumerate(("Sound & display", "Controls", "Save data")):
            self.button(
                55 + i * 396,
                522,
                378,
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
                    value = LABELS[k][value]
                elif k in ("master", "music", "effects", "sensitivity", "size", "dead"):
                    value = f"{value}%"
                elif k != "fps":
                    value = ("Off", "On")[value]
                panel(x, y, 574, 77)
                text(label, x + 22, y + 39, 22, FG, bold=True)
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
            if self.tab == 1:
                text(
                    "Drag to aim and fire. Tap the aim pad for assisted fire. Face to face swaps the right pads.",
                    58,
                    167,
                    22,
                    MUTED,
                )
                text(
                    "Desktop    WASD + mouse / Space    E skill    Q mine     |     Arrows + IJKL / Enter    Shift skill    / mine",
                    58,
                    121,
                    20,
                    MUTED,
                )
        else:
            text("LOCAL BACKUP", 55, 448, 31, BLUE, bold=True)
            text(
                "Keep one copy of settings, unlocks and match history in this app’s private storage.",
                55,
                394,
                23,
            )
            text(
                "Uninstalling the app removes this copy. Restoring replaces the current profile.",
                55,
                349,
                22,
                MUTED,
            )
            self.button(55, 225, 340, 75, "BACK UP NOW", lambda: self.backup(False))
            self.button(
                420,
                225,
                340,
                75,
                "RESTORE",
                lambda: self.confirm("Restore backup?", lambda: self.backup(True)),
                "danger",
            )
        self.button(
            55,
            30,
            350,
            70,
            "RESET SETTINGS",
            lambda: self.confirm("Reset settings?", self.reset_settings),
            "danger",
        )
        self.button(857, 30, 365, 70, "DONE", self.back, "primary", "check")

    def stats_screen(self):
        self.header("Statistics", f"Level {1 + self.data['xp'] // 150}   /   {self.data['xp']} XP")
        for j, name in enumerate((*MODES, "History")):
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
                text("Complete a duel to start your match history.", 640, 320, 27, MUTED, "center")
            for j, (mode, arena, kind, result, a, b) in enumerate(self.data["history"][:7]):
                y = 466 - j * 63
                panel(55, y - 26, 1168, 53)
                for x, val in zip(
                    (81, 324, 641, 883, 1100),
                    (
                        MODES[mode],
                        MAPS[arena].name,
                        FLEET[kind].name,
                        ("Victory", "Defeat", "Draw")[result],
                        f"{a}  /  {b}",
                    ),
                ):
                    text(val, x, y, 22, FG if x != 883 else (LIME, RED, MUTED)[result], bold=True)
            return
        s = self.data["stats"][self.tab]
        favorite = FLEET[s["tanks"].index(max(s["tanks"]))].name if s["matches"] else "—"
        for j, (label, value) in enumerate(
            (
                ("MATCHES", s["matches"]),
                ("VICTORIES", s["wins"]),
                ("DEFEATS", s["losses"]),
                ("WIN RATE", pct(s["wins"], s["matches"])),
                ("FAVORITE", favorite),
                ("ACCURACY", pct(s["hits"], s["shots"])),
                ("BEST DAMAGE", s["best"]),
                ("PICKUPS", s["items"]),
            )
        ):
            x = 55 + j % 4 * 296
            y = 359 - j // 4 * 139
            panel(x, y, 281, 122)
            text(label, x + 21, y + 89, 19, MUTED, bold=True)
            text(value, x + 21, y + 44, 38, BLUE if j in (1, 4) else FG, bold=True)
        text("ACHIEVEMENTS", 56, 172, 21, MUTED, bold=True)
        for j, name in enumerate(BADGES):
            x = 55 + j * 197
            done = self.store.badges[j]
            panel(x, 44, 184, 96, PANEL, LIME if done else EDGE)
            icon("check" if done else "rank", x + 92, 108, 26, LIME if done else MUTED)
            text(name, x + 92, 74, 19, FG if done else MUTED, "center", True)

    def nearby(self):
        self.header("Nearby multiplayer", "Offline   /   LAN")
        for i, (title, symbol, action, caption) in enumerate(
            (
                ("CREATE ROOM", "lan", self.host_setup, "Choose the arena and rules."),
                ("FIND GAMES", "dual", self.join_setup, "Discover rooms or enter an IP."),
            )
        ):
            x = 55 + 596 * i
            panel(x, 230, 573, 350)
            shine(x + 286, 468, 170, BLUE, 0.21)
            icon(symbol, x + 286, 465, 89, BLUE)
            text(caption, x + 286, 375, 23, FG, "center")
            self.button(x + 35, 256, 503, 78, title, action, "primary" if not i else "on", size=26)
        text(
            "01   Connect both devices to the same Wi-Fi, or start a hotspot and connect the other phone.",
            60,
            169,
            22,
            FG,
        )
        text(
            "02   Create a room on one device. Find it on the other. If discovery fails, enter the host’s local IP.",
            60,
            118,
            22,
            FG,
        )
        text(
            "03   Both players tap Ready. The host starts the match. Use trusted local networks.",
            60,
            67,
            22,
            MUTED,
        )

    def find_screen(self):
        self.header("Find games", "Wi-Fi or hotspot")
        panel(55, 93, 555, 488)
        text("NEARBY ROOMS", 86, 539, 24, BLUE, bold=True)
        found = list(self.scanner.found)
        if not found:
            icon("lan", 333, 375, 66, MUTED)
            text(self.scanner.status + "." * (1 + int(self.time * 2) % 3), 333, 295, 23, MUTED, "center")
            text("Try the IP shown in the host lobby.", 333, 220, 21, FG, "center")
        for i, addr in enumerate(found[:5]):
            self.button(81, 426 - i * 76, 502, 66, addr, lambda ip=addr: self.connect(ip), "on", "lan")
        text("MANUAL IP", 663, 557, 23, FG, bold=True)
        panel(660, 454, 562, 74)
        text(self.ip or "Host IPv4 address", 685, 491, 30, BLUE if self.ip else MUTED, bold=True)
        for i, key in enumerate("123456789.0<"):
            self.button(
                660 + i % 3 * 191,
                368 - i // 3 * 80,
                180,
                68,
                key if key != "<" else "DEL",
                lambda key=key: self.keypad(key),
            )
        self.button(
            660,
            39,
            562,
            73,
            "JOIN ROOM",
            lambda: self.connect(self.ip),
            "primary" if valid_ip(self.ip) else "",
        )

    def lobby(self):
        r = self.room
        link = r.link
        self.header(
            "Match lobby",
            ("Host" if r.host else "Guest")
            + "   /   "
            + (f"{link.rtt} ms" if link.connected else link.status),
        )
        for j, role in enumerate(("HOST", "GUEST")):
            y = 397 - 196 * j
            active = link.connected or j == self.side
            panel(55, y, 549, 182, SURFACE, PALETTE[j] if active else EDGE)
            if active and (r.host or r.serial or r.age < 1 or j == 1):
                kit = r.kits[j]
                tank(kit[0], j, 164, y + 90, 190, 0.18, 0.22, kit[1])
                text(FLEET[kit[0]].name, 280, y + 91, 33, FG, bold=True)
            else:
                text("Waiting...", 280, y + 91, 28, MUTED)
            text(role + ("  /  YOU" if j == self.side else ""), 280, y + 141, 19, PALETTE[j], bold=True)
            text(
                "READY" if r.ready[j] and active else "NOT READY",
                280,
                y + 39,
                18,
                LIME if r.ready[j] and active else MUTED,
                bold=True,
            )
        i = r.rules.arena
        pic(f"map{i}", 639, 278, 584, 301)
        text(MAPS[i].name, 640, 238, 30, BLUE, bold=True)
        text(
            f"{RULES[r.rules.kind]}    /    {r.rules.seconds}s    /    "
            + ("Most KOs" if r.rules.kind == 1 else f"First to {r.rules.target}")
            + ("    /    Items" if r.rules.pickups else "    /    No items"),
            640,
            194,
            21,
            FG,
            cap=578,
        )
        address = "   /   ".join(link.ips[:3]) if r.host else link.ip
        text(
            "HOST IP    " + (address or "Check Wi-Fi or hotspot settings"), 56, 148, 21, MUTED, cap=1160
        )
        self.button(55, 36, 335, 75, "LEAVE ROOM", self.back, "danger")
        self.button(
            522,
            36,
            321,
            75,
            "UNREADY" if r.ready[self.side] else "READY",
            self.ready,
            "on" if r.ready[self.side] else "primary",
        )
        if r.host:
            self.button(
                865,
                36,
                358,
                75,
                "START MATCH",
                r.start if all(r.ready) and link.connected else None,
                "lime",
            )
        else:
            text("Host starts the match", 1045, 74, 21, MUTED, "center")

    def pause_screen(self):
        self.bg()
        text("PAUSED" if not self.room else "MATCH LIVE", 640, 597, 53, BLUE, "center", True)
        text(
            "LAN play continues while this menu is open."
            if self.room
            else MAPS[self.game.rules.arena].name,
            640,
            532,
            22,
            MUTED,
            "center",
        )
        rows = [
            ("RESUME", lambda: self.go("play")),
            ("SETTINGS", lambda: self.settings("pause")),
            ("LEAVE MATCH", lambda: self.confirm("Leave match?", self.menu)),
        ]
        if not self.room:
            rows.insert(1, ("RESTART", self.restart))
        for j, (label, fn) in enumerate(rows):
            self.button(
                425,
                401 - j * 95,
                430,
                75,
                label,
                fn,
                ("primary" if not j else "danger" if label == "LEAVE MATCH" else ""),
            )

    def results(self):
        m = self.game
        w = m.winner
        won = w == self.side
        self.bg()
        title = (
            "DRAW"
            if w < 0
            else (f"PLAYER {w + 1} WINS" if self.mode == 1 else "VICTORY" if won else "DEFEAT")
        )
        color = FG if w < 0 else PALETTE[w]
        f = 1 if self.cfg["motion"] else min(1, self.since * 2.7)
        shine(640, 553, 462, color, 0.25)
        text(title, 640, 605 + 40 * (1 - f) ** 3, 78, color, "center", True)
        text(f"{m.score[0]}    /    {m.score[1]}", 640, 521, 39, FG, "center", True)
        text(MAPS[m.rules.arena].name, 58, 670, 21, MUTED, bold=True)
        text(RULES[m.rules.kind], 1224, 670, 21, MUTED, "right", True)
        for i, t in enumerate(m.players):
            x = 55 + i * 593
            panel(x, 190, 575, 263, SURFACE, PALETTE[i])
            tank(t.kind, i, x + 104, 330, 192, 0.3, 0.35, self.kits[i][1])
            text(f"P{i + 1}  /  {t.spec.name}", x + 105, 226, 20, PALETTE[i], "center", True)
            for j, (label, v) in enumerate(
                (
                    ("Damage", t.damage),
                    ("Hits / shots", f"{t.hits} / {t.shots}"),
                    ("Accuracy", pct(t.hits, t.shots)),
                    ("Power-ups", t.collected),
                )
            ):
                y = 402 - 53 * j
                text(label, x + 225, y, 21, MUTED)
                text(v, x + 542, y, 26, FG, "right", True)
        text(
            f"{int(m.elapsed) // 60:02d}:{int(m.elapsed) % 60:02d}    /    MATCH TIME",
            56,
            148,
            20,
            MUTED,
            bold=True,
        )
        text(f"+{self.earned} XP", 1222, 148, 25, LIME, "right", True)
        self.button(55, 37, 335, 76, "MAIN MENU", self.menu)
        self.button(847, 37, 376, 76, "REMATCH", self.rematch, "primary", "next")
        if self.room and self.room.ready[1 - self.side]:
            text("Rival ready", 635, 73, 21, LIME, "center")
