from math import hypot

from .game import Command
from .physics import unit


class Controls:
    def __init__(self):
        self.zones = {}
        self.reset()

    def reset(self):
        self.origins = {}
        self.release = {}
        self.owners = {}
        self.values = {}
        self.taps = set()
        self.keys = set()
        self.mouse = None

    def layout(self, shared: bool, side: int, cfg: dict, extra: float, layouts=None) -> None:
        self.zones = {}
        self.cfg = cfg
        self.shared = shared
        self.extra = extra
        size = cfg["size"] / 100 * (0.93 if shared else 1)
        edge = 86 - min(106, extra * 0.8)
        for p in [0, 1] if shared else [side]:
            if shared:
                x = edge if p == 0 else 1280 - edge
                flip = cfg["orientation"] and p == 1
                for key, y, r in [
                    ("move", 145, 62),
                    ("aim", 521, 62),
                    ("special", 370, 41),
                    ("mine", 269, 33),
                ]:
                    self.zones[p, key] = (x, 666 - y if flip else y, r * size)
            else:
                for key, x, y, r in [
                    ("move", edge, 151, 66),
                    ("aim", 1280 - edge, 151, 66),
                    ("special", 1280 - edge, 316, 45),
                    ("mine", 1280 - edge, 440, 34),
                ]:
                    self.zones[p, key] = (x, y, r * size)

        default = self.zones.copy()
        custom = (layouts or {}).get("shared" if shared else "solo")
        if custom:
            for j, key in enumerate(self.zones):
                x, y = custom[j % 4]
                if shared and key[0]:
                    x = 1280 - x
                    if cfg["orientation"]:
                        y = 666 - y
                self.zones[key] = (x, y, self.zones[key][2])
            if not self.valid():
                self.zones = default
        if cfg.get("lefty") and not shared:
            self.zones = {key: (1280 - x, y, r) for key, (x, y, r) in self.zones.items()}
        for key, (x, y) in self.origins.items():
            if key in self.zones:
                self.zones[key] = (x, y, self.zones[key][2])

    def valid(self):
        seen = []
        for (p, name), (x, y, r) in self.zones.items():
            if not (r + 5 - self.extra <= x <= 1275 + self.extra - r and r + 42 <= y <= 628 - r):
                return False
            if self.shared and (
                (self.cfg["orientation"] and 666 - y < r + 42) or (1280 - x if p else x) > 350 - r
            ):
                return False
            if not self.shared and (350 - r < x < 930 + r or y + r > 508):
                return False
            if any(hypot(a - x, b - y) < r + s + 10 for a, b, s in seen):
                return False
            seen.append((x, y, r))
        return True

    def down(self, uid, x, y):
        if uid in self.owners:
            return False
        for key, (a, b, r) in self.zones.items():
            if hypot(a - x, b - y) <= r + 6:
                if key in self.values:
                    return False
                if key[1] == "move" and self.cfg.get("floating"):
                    self.zones[key] = (x, y, r)
                    if self.valid():
                        self.origins[key] = (x, y)
                    else:
                        self.zones[key] = (a, b, r)
                self.owners[uid] = key
                self.move(uid, x, y)
                if key[1] in ("special", "mine"):
                    self.taps.add(key)
                return True
        if self.cfg.get("floating"):
            for key, (a, b, r) in self.zones.items():
                if key[1] != "move" or key in self.values or hypot(a - x, b - y) > r * 2.7:
                    continue
                self.zones[key] = (x, y, r)
                if self.valid():
                    self.origins[key] = (x, y)
                    self.owners[uid] = key
                    self.move(uid, x, y)
                    return True
                self.zones[key] = (a, b, r)
        return False

    def move(self, uid, x, y):
        if uid in self.owners:
            key = self.owners[uid]
            if key not in self.zones:
                return
            a, b, r = self.zones[key]
            self.values[key] = ((x - a) / r, (y - b) / r)

    def up(self, uid):
        if uid in self.owners:
            key = self.owners.pop(uid)
            self.origins.pop(key, None)
            value = self.values.pop(key, None)
            if key[1] == "aim" and not self.cfg.get("auto", 1) and value:
                self.release[key] = value

    def command(self, m, p: int, shared: bool, cfg: dict) -> Command:
        t = m.players[p]
        enemy = m.players[1 - p]
        second = shared and p == 1

        def stick(name):
            x, y = self.release.get((p, name), self.values.get((p, name), (0, 0)))
            d = hypot(x, y)
            dead = cfg["dead"] / 100
            gain = max(
                0, min(1, (d - dead) * (cfg.get("second", 100) if second else cfg["sensitivity"]) / 65)
            ) / (d or 1)
            return x * gain, y * gain

        x, y = stick("move")
        ax, ay = stick("aim")
        left, right, up, down, fire, special, mine = (
            ("left", "right", "up", "down", "enter", "rshift", "/")
            if second
            else ("a", "d", "w", "s", "space", "e", "q")
        )
        k = self.keys
        x += int(right in k) - int(left in k)
        y += int(up in k) - int(down in k)
        if hypot(x, y) > 1:
            x, y = unit(x, y)
        firing = bool(ax or ay)
        if second and k.intersection("ijkl"):
            ax = int("l" in k) - int("j" in k)
            ay = int("i" in k) - int("k" in k)
            firing = True
        if not second and self.mouse:
            ax, ay = self.mouse[0] - t.x, self.mouse[1] - t.y
            firing = True
        if not firing and (fire in k or ((p, "aim") in self.values and cfg["assist"])):
            if not enemy.hidden:
                ax, ay = enemy.x - t.x, enemy.y - t.y
            firing = True

        if not cfg.get("auto", 1) and (p, "aim") in self.values and fire not in k:
            firing = False
        if (
            self.release.pop((p, "aim"), None) is not None
            and not firing
            and cfg["assist"]
            and not enemy.hidden
        ):
            ax, ay = enemy.x - t.x, enemy.y - t.y
            firing = True

        def pressed(name, key):
            active = (p, name) in self.taps or key in k
            self.taps.discard((p, name))
            return active

        return Command(x, y, *unit(ax, ay), firing, pressed("special", special), pressed("mine", mine))
