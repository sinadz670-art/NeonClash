"""Reaction-limited opponent with cached clearance grid and line-of-sight steering."""

from functools import lru_cache
from heapq import heappop, heappush
from math import atan2, cos, hypot, sin
from random import Random
from typing import NamedTuple

from .content import SPAWNS, H, R, W
from .game import Command
from .physics import clear, sweep, unit


@lru_cache(64)
def graph(boxes):
    nodes = {(x, y) for x in range(20, W, 40) for y in range(20, H, 40) if clear(x, y, boxes)}
    return {
        (x, y): [
            (a, b) for a, b in ((x + 40, y), (x - 40, y), (x, y + 40), (x, y - 40)) if (a, b) in nodes
        ]
        for x, y in nodes
    }


def route(src, dest, boxes):
    grid = graph(boxes)

    def nearest(p):
        c = (int(p[0] // 40) * 40 + 20, int(p[1] // 40) * 40 + 20)
        return c if c in grid else min(grid, key=lambda z: hypot(p[0] - z[0], p[1] - z[1]))

    start, end = nearest(src), nearest(dest)
    queue = [(0, 0, start)]
    parents = {start: None}
    costs = {start: 0}
    while queue:
        _, cost, node = heappop(queue)
        if node == end:
            path = []
            while node:
                path.append(node)
                node = parents[node]
            return path[::-1]
        if cost > costs[node]:
            continue
        for n in grid[node]:
            if cost + 40 < costs.get(n, 1e6):
                costs[n] = cost + 40
                parents[n] = node
                heappush(queue, (cost + 40 + abs(n[0] - end[0]) + abs(n[1] - end[1]), cost + 40, n))
    return []


def visible(src, dest, boxes, r=4):
    return sweep(*src, dest[0] - src[0], dest[1] - src[1], boxes, r)[2] == -1


def bank(t, p, boxes):
    # Reflect the target about arena edges. Check both legs.
    for axis, length in ((0, W), (1, H)):
        for edge in (4, length - 4):
            mirror = list(p)
            mirror[axis] = 2 * edge - p[axis]
            diff = mirror[axis] - t.pos[axis]
            if abs(diff) < 1:
                continue
            f = (edge - t.pos[axis]) / diff
            q = tuple(a + (b - a) * f for a, b in zip(t.pos, mirror))
            if 0 < f < 1 and visible(t.pos, q, boxes) and visible(q, p, boxes):
                return mirror
    return None


class Tactic(NamedTuple):
    name: str
    distance: int
    retreat: float
    pickup: int
    lead: float


TACTICS = (
    Tactic("attacker", -48, 0.19, -30, 0.94),
    Tactic("controller", 35, 0.48, 5, 1),
    Tactic("flanker", 18, 0.32, 10, 1.04),
    Tactic("precision", 65, 0.36, -10, 1.13),
    Tactic("collector", 0, 0.38, 93, 1),
    Tactic("balanced", 0, 0.30, 0, 1),
)


class Bot:
    def __init__(self, side, level, seed=42):
        self.side = side
        self.level = level
        self.profile = TACTICS[(seed + side * 3) % len(TACTICS)]
        self.next = 0
        self.cmd = Command()
        self.rng = Random(seed * 2 + side)
        self.memory = SPAWNS[1 - side]
        self.state = "Search"
        self.last = SPAWNS[side]
        self.stuck = 0
        self.escapes = 0
        self.escape_until = 0
        self.escape = (0, 0)

    def __call__(self, m) -> Command:
        if m.phase != "live":
            return Command()
        if self.next > m.tick:
            return self.cmd
        level = self.level
        delay = (24, 14, 9, 6)[level] + self.rng.randrange(3)
        self.next = m.tick + delay
        t = m.players[self.side]
        e = next(m.opponents(self.side))
        style = self.profile
        if not t.hp:
            return Command()
        seen = not e.hidden and e.hp > 0
        if seen:
            self.memory = e.pos
        if not seen and hypot(self.memory[0] - t.x, self.memory[1] - t.y) < 75:
            self.memory = self.rng.choice(m.map.pads)
        x, y = self.memory
        dx = x - t.x
        dy = y - t.y
        dist = hypot(dx, dy)
        lead = (
            min(0.55, style.lead * dist / t.spec.velocity) * (0, 0.35, 0.72, 0.92)[level] if seen else 0
        )
        aim = (x + lead * e.vx, y + lead * e.vy)
        los = seen and visible(t.pos, (x, y), m.boxes)
        shoot = los or (seen and visible(t.pos, (x, y), m.map.blocks))
        if not shoot and seen and level >= 2 and t.kind in (0, 5):
            mirror = bank(t, aim, m.boxes)
            if mirror:
                aim = mirror
                shoot = True
        theta = atan2(aim[1] - t.y, aim[0] - t.x) + self.rng.gauss(
            0, (0.235, 0.107, 0.063, 0.036)[level]
        )
        self.state = "Pursue" if seen else "Search"
        goal = self.memory
        ux, uy = unit(dx, dy)
        if los and dist < (160, 210, 240, 280)[level] + style.distance:
            self.state = "Attack"
            sign = 1 if (m.tick // 76 + self.side) % 2 else -1
            back = dist < 95 or t.hp < t.spec.hp * style.retreat
            if back:
                self.state = "Retreat"
            goal = (t.x - sign * uy * 115 - ux * back * 85, t.y + sign * ux * 115 - uy * back * 85)
        if level >= 2 and seen and not los and style.name == "flanker" and dist < 490:
            flank = [
                p
                for p in m.map.pads
                if visible(p, self.memory, m.boxes) and visible(t.pos, p, m.boxes, R)
            ]
            if flank:
                goal = min(flank, key=lambda p: hypot(t.x - p[0], t.y - p[1]))
                self.state = "Flank"
        if level and t.reload > 0.4 and t.hp < 0.45 * t.spec.hp and los:
            cover = [p for p in m.map.pads if not visible(p, self.memory, m.boxes)]
            if cover:
                goal = min(cover, key=lambda p: hypot(t.x - p[0], t.y - p[1]))
                self.state = "Seek cover"
        if level and m.items:

            def utility(p):
                return (
                    style.pickup
                    + (330 if p[2] == 0 and t.hp < t.spec.hp * 0.72 else 120 + 30 * level)
                    - hypot(p[0] - t.x, p[1] - t.y)
                )

            pickup = max(m.items, key=utility)
            if utility(pickup) > 0 and (not los or utility(pickup) > 85):
                self.state = "Collect"
                goal = pickup[:2]
        if m.rules.kind == 3:
            goal = SPAWNS[self.side if t.flag else 1 - self.side]
            self.state = "Return" if t.flag else "Capture"
        if m.rules.kind == 2 and hypot(t.x - 500, t.y - 260) > m.safe_radius - 32:
            goal = (500, 260)
            self.state = "Reposition"
        if level and (m.warning or m.hot):
            for zx, zy, r in m.map.zones:
                if hypot(zx - t.x, zy - t.y) < r + 15:
                    nx, ny = unit(t.x - zx, t.y - zy)
                    goal = (zx + nx * (r + 55), zy + ny * (r + 55))
                    self.state = "Dodge"
        if level >= 2:
            for b in m.bolts:
                if b.owner == self.side:
                    continue
                nx, ny = unit(b.vx, b.vy)
                along = (t.x - b.x) * nx + (t.y - b.y) * ny
                off = (t.y - b.y) * nx - (t.x - b.x) * ny
                if (
                    0 < along < hypot(b.vx, b.vy) * 0.34
                    and abs(off) < 34
                    and visible((b.x, b.y), t.pos, m.boxes)
                ):
                    s = 90 if off > 0 else -90
                    if not visible(t.pos, (t.x - ny * s, t.y + nx * s), m.boxes, R):
                        s = -s
                    goal = t.x - ny * s, t.y + nx * s
                    self.state = "Dodge"
                    break
        if hypot(t.x - self.last[0], t.y - self.last[1]) < 6:
            self.stuck += delay
        else:
            self.stuck = 0
            self.last = t.pos
        if self.stuck > 45:
            self.escapes += 1
            self.stuck = 0
            self.escape_until = m.tick + 54
            self.escape = self.rng.choice(m.map.pads)
        if m.tick < self.escape_until:
            goal = self.escape
            self.state = "Reposition"
        if not visible(t.pos, goal, m.boxes, R - 0.1):
            path = route(t.pos, goal, m.boxes)
            goal = next((p for p in reversed(path) if visible(t.pos, p, m.boxes, R - 0.1)), goal)
        mx, my = unit(goal[0] - t.x, goal[1] - t.y)
        special = (
            not t.cool
            and (dist < 150 if t.kind == 4 else (not los if t.kind == 0 else bool(los)))
            and self.rng.random() < (0.22, 0.45, 0.65, 0.8)[level]
        )
        if special:
            self.state = "Ability"
        speed = (0.65, 0.83, 0.96, 1)[level]
        self.cmd = Command(
            mx * speed,
            my * speed,
            cos(theta),
            sin(theta),
            bool(
                shoot
                and self.rng.random() < (0.65, 0.86, 0.96, 1)[level]
                and not (special and t.kind == 5)
            ),
            special,
            level >= 1 and dist < 125,
        )
        return self.cmd
