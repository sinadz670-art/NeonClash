from math import hypot

from .game import Command
from .physics import unit


class Controls:
    def __init__(self):
        self.zones = {}
        self.reset()

    def reset(self):
        self.owners = {}
        self.values = {}
        self.taps = set()
        self.keys = set()
        self.mouse = None

    def layout(self, shared: bool, side: int, cfg: dict, extra: float) -> None:
        self.zones = {}
        size = cfg["size"] / 100
        edge = 83 - min(106, extra * 0.8)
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

    def down(self, uid, x, y):
        for key, (a, b, r) in self.zones.items():
            if hypot(a - x, b - y) <= r + 9 and key not in self.values:
                self.owners[uid] = key
                self.move(uid, x, y)
                if key[1] in ("special", "mine"):
                    self.taps.add(key)
                return True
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
            self.values.pop(self.owners.pop(uid), None)

    def command(self, m, p: int, shared: bool, cfg: dict) -> Command:
        t = m.players[p]
        enemy = m.players[1 - p]
        second = shared and p == 1

        def stick(name):
            x, y = self.values.get((p, name), (0, 0))
            d = hypot(x, y)
            dead = cfg["dead"] / 100
            gain = max(0, min(1, (d - dead) * cfg["sensitivity"] / 65)) / (d or 1)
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

        def pressed(name, key):
            active = (p, name) in self.taps or key in k
            self.taps.discard((p, name))
            return active

        return Command(x, y, *unit(ax, ay), firing, pressed("special", special), pressed("mine", mine))
