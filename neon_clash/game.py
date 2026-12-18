"""Deterministic duels. No Kivy, I/O, threads or wall clock."""

from dataclasses import dataclass
from math import atan2, cos, hypot, pi, sin
from random import Random

from .content import DURATION, FLEET, MAPS, SPAWNS, STEP
from .physics import BORDER, contact, limit, slide, sweep, unit


@dataclass
class Rules:
    arena: int = 0
    kind: int = 0
    target: int = 2
    seconds: int = 90
    pickups: bool = True
    level: int = 1
    seed: int = 1


@dataclass
class Command:
    x: float = 0
    y: float = 0
    ax: float = 0
    ay: float = 0
    fire: bool = False
    special: bool = False
    mine: bool = False


@dataclass
class Tank:
    id: int
    kind: int
    x: float = 0
    y: float = 0
    vx: float = 0
    vy: float = 0
    face: float = 0
    aim: float = 0
    hp: int = 0
    guard: float = 0
    reload: float = 0
    cool: float = 0
    active: float = 0
    trap: float = 0
    buff: int = -1
    ttl: float = 0
    flash: float = 0
    dash: float = 0
    shots: int = 0
    hits: int = 0
    damage: int = 0
    collected: int = 0
    flag: bool = False
    dead: float = 0

    @property
    def spec(self):
        return FLEET[self.kind]

    @property
    def hidden(self):
        return self.buff == 5 or (self.kind == 5 and self.active > 0)

    @property
    def protected(self):
        return self.guard > 0 or self.buff == 3 or (self.kind == 1 and self.active > 0)

    @property
    def pos(self):
        return self.x, self.y

    def spawn(self):
        self.x, self.y = SPAWNS[self.id]
        self.face = self.aim = self.id * pi
        self.hp = self.spec.hp
        self.vx = self.vy = self.active = self.ttl = self.dead = self.dash = self.flash = self.reload = 0
        self.guard = 1.45
        self.buff = -1
        self.flag = False


@dataclass
class Bolt:
    owner: int
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    bounce: int
    style: int
    life: float = 3.2
    radius: int = 4


class Match:
    def __init__(self, rules: Rules, kinds=(0, 2)):
        self.rules = rules
        self.map = MAPS[rules.arena]
        self.rng = Random(rules.seed)
        self.players = [Tank(i, k) for i, k in enumerate(kinds)]
        self.teams = {t.id: t.id for t in self.players}
        self.uses = [0 for t in self.players]
        self.score = [0, 0]
        self.elapsed = 0
        self.tick = 0
        self.events = []
        self.winner = None
        self.phase = "count"
        self.round = 0
        self.reset()

    def opponents(self, actor):
        return (t for t in self.players if self.teams[t.id] != self.teams[actor])

    def reset(self):
        self.round += 1
        self.left = self.rules.seconds
        self.ot = False
        self.phase = "count"
        self.wait = 3
        self.clock = 0
        self.crates = {b: 42 for b in self.map.crates}
        self.rebuild()
        self.bolts = []
        self.mines = []
        self.items = []
        self.next_item = 3
        self.warning = False
        self.hot = False
        for t in self.players:
            t.spawn()
            t.trap = t.cool = 0
        if self.rules.pickups:
            self.drop()

    def rebuild(self):
        self.boxes = self.map.blocks + tuple(self.crates)
        self.solids = self.boxes + BORDER

    def drop(self):
        available = [p for p in self.map.pads if all(tuple(i[:2]) != p for i in self.items)]
        if available:
            self.items.append((*self.rng.choice(available), self.rng.randrange(6)))

    def event(self, name, t):
        self.events.append((name, t.x, t.y, t.id))

    def finish(self, winner):
        self.phase = "done"
        self.winner = winner

    def point(self, side):
        if side >= 0:
            self.score[side] += 1
        if self.rules.kind in (0, 2):
            if side < 0 or self.score[side] >= self.rules.target:
                self.finish(side)
            else:
                self.phase = "round"
                self.wait = 1.7
        elif self.ot or (self.rules.kind == 3 and self.score[side] >= self.rules.target):
            self.finish(side)

    def hit(self, t, damage, owner, dx=0, dy=0, direct=False):
        if t.hp > 0 and t.protected:
            self.event("shield", t)
        if t.hp <= 0 or t.protected:
            return
        if owner >= 0 and owner != t.id:
            shooter = self.players[owner]
            shooter.damage += min(t.hp, damage)
            if direct:
                shooter.hits += 1
        t.hp = max(0, t.hp - damage)
        t.vx += dx * 125
        t.vy += dy * 125
        t.flash = 0.14
        self.event("hit" if t.hp else "boom", t)
        if not t.hp:
            t.flag = False
            t.dead = 1.6

    def break_box(self, box, damage, owner):
        self.crates[box] -= damage
        if self.crates[box] <= 0:
            del self.crates[box]
            self.rebuild()
            self.events.append(("break", box[0] + 20, box[1] + 20, owner))

    def blast(self, x, y, r, damage, owner):
        for t in self.opponents(owner):
            if hypot(t.x - x, t.y - y) <= r:
                self.hit(t, damage, owner, *unit(t.x - x, t.y - y))
        for box in tuple(self.crates):
            if hypot(box[0] + 20 - x, box[1] + 20 - y) < r:
                self.break_box(box, damage, owner)

    def fire(self, t, charged=False):
        s = t.spec
        ux, uy = cos(t.aim), sin(t.aim)
        speed = 850 if charged else s.velocity
        damage = round((50 if charged else s.damage) * (1.3 if t.buff == 2 else 1))
        self.bolts.append(
            Bolt(
                t.id,
                t.x,
                t.y,
                speed * ux,
                speed * uy,
                damage,
                (1, 0, 0, 0, 0, 3)[t.kind],
                6 if charged else t.kind,
                radius=(4, 7, 3, 4, 6, 4, 6)[6 if charged else t.kind],
            )
        )
        t.shots += 1
        t.reload = s.delay * (0.5 if t.active and t.kind == 2 else 1)
        if t.kind == 5:
            t.active = 0
        if t.buff == 5:
            t.buff = -1
            t.ttl = 0
        t.guard = 0
        self.event("shot" + str(t.kind), t)

    def update_tank(self, t, c):
        dt = STEP
        if t.hp <= 0:
            t.dead -= dt
            if t.dead <= 0:
                t.spawn()
            return
        for attr in ("guard", "flash", "ttl", "trap", "dash"):
            setattr(t, attr, max(0, getattr(t, attr) - dt))
        if not t.ttl:
            t.buff = -1
        decay = dt * (1.65 if t.buff == 4 else 1)
        t.cool = max(0, t.cool - decay)
        t.reload = max(0, t.reload - decay)
        if t.active:
            t.active = max(0, t.active - dt)
            if not t.active and t.kind == 3:
                self.fire(t, True)
        if c.ax or c.ay:
            t.aim = atan2(c.ay, c.ax)
        ux, uy = limit(c.x, c.y)
        if c.special and not t.cool:
            self.uses[t.id] += 1
            self.event("ability", t)
            t.cool = t.spec.recharge
            t.active = (0, 2.4, 2.6, 0.55, 0.35, 4)[t.kind]
            if t.kind == 0:
                t.dash = 0.16
                t.vx, t.vy = [v * 700 for v in (unit(ux, uy) if ux or uy else (cos(t.aim), sin(t.aim)))]
            if t.kind == 4:
                self.blast(t.x, t.y, 155, 32, t.id)
        if c.mine and not t.trap:
            self.mines.append([t.x, t.y, t.id, 10.0])
            t.trap = 8
            self.event("arm", t)
        ice = self.rules.arena == 3 and any(hypot(x - t.x, y - t.y) < r for x, y, r in self.map.zones)
        if not t.dash:
            speed = t.spec.speed * (1.35 if t.buff == 1 else 1) * (0.86 if t.flag else 1)
            response = (0.32, 0.17, 0.29, 0.21, 0.19, 0.27)[t.kind]
            f = 0.044 if ice else response if ux or uy else response * 1.32
            t.vx += (ux * speed - t.vx) * f
            t.vy += (uy * speed - t.vy) * f
        if hypot(t.vx, t.vy) > 10:
            t.face += ((atan2(t.vy, t.vx) - t.face + pi) % (2 * pi) - pi) * (0.1 + t.spec.speed / 1200)
        slide(t, t.vx * dt, t.vy * dt, self.boxes)
        if c.fire and not t.reload and not (t.kind == 3 and t.active):
            self.fire(t)
        for item in self.items[:]:
            if hypot(item[0] - t.x, item[1] - t.y) < 33:
                t.collected += 1
                self.items.remove(item)
                k = item[2]
                if k == 0:
                    t.hp = min(t.spec.hp, t.hp + 38)
                else:
                    t.buff = k
                    t.ttl = DURATION[k]
                self.event("pickup", t)
        if self.rules.kind == 3:
            home = SPAWNS[t.id] if t.flag else SPAWNS[1 - t.id]
            if hypot(home[0] - t.x, home[1] - t.y) < 37:
                if t.flag:
                    self.point(t.id)
                t.flag = not t.flag
                self.event("pickup", t)

    def travel(self, b: Bolt, dt: float) -> bool:
        b.life -= dt
        if b.life <= 0:
            return False
        dx = b.vx * dt
        dy = b.vy * dt
        walls = self.solids if b.style != 6 else self.map.blocks + BORDER
        f, axis, index = sweep(b.x, b.y, dx, dy, walls, b.radius)
        target = self.players[1 - b.owner]
        g = contact(b.x, b.y, dx, dy, target.x, target.y, 17 + b.radius) if target.hp else 2
        step = min(1, f, g)
        b.x += dx * step
        b.y += dy * step
        if g <= min(1, f):
            self.hit(target, b.damage, b.owner, *unit(dx, dy), True)
            return False
        if f > 1:
            return True
        box = walls[index]
        if box in self.crates:
            self.break_box(box, b.damage, b.owner)
        elif b.bounce:
            b.bounce -= 1
            if axis:
                b.vy = -b.vy
            else:
                b.vx = -b.vx
            b.x -= dx * 0.002
            b.y -= dy * 0.002
            self.events.append(("bank", b.x, b.y, b.owner))
            return self.travel(b, (1 - f) * dt) if f < 1 else True
        if b.style == 4:
            self.blast(b.x, b.y, 76, 16, b.owner)
        self.events.append(("boom" if b.style == 4 else "spark", b.x, b.y, b.owner))
        return False

    def step(self, commands: list[Command]) -> None:
        self.events.clear()
        if self.phase == "done":
            return
        self.tick += 1
        if self.phase != "live":
            prev = int(self.wait)
            self.wait -= STEP
            if int(self.wait) != prev and self.phase == "count":
                self.event("beep", self.players[0])
            if self.wait <= 0:
                if self.phase == "round":
                    self.reset()
                else:
                    self.phase = "live"
            return
        self.elapsed += STEP
        self.clock += STEP
        self.left -= STEP
        self.warning = self.rules.arena != 3 and 4.5 < self.clock % 7 <= 6
        self.hot = self.rules.arena != 3 and self.clock % 7 > 6
        if self.rules.pickups and self.clock >= self.next_item:
            self.drop()
            self.next_item += 7
        a, b = self.players
        alive = [bool(t.hp) for t in self.players]
        for t, c in zip(self.players, commands):
            self.update_tank(t, c)
        if a.hp and b.hp:
            d = hypot(a.x - b.x, a.y - b.y)
            if d < 36:
                ux, uy = unit(a.x - b.x, a.y - b.y) if d else (1, 0)
                for t, s in ((a, 1), (b, -1)):
                    slide(t, ux * s * (36 - d) * 0.5, uy * s * (36 - d) * 0.5, self.boxes)
        self.bolts = [p for p in self.bolts if self.travel(p, STEP)]
        for m in self.mines[:]:
            m[3] -= STEP
            t = self.players[1 - m[2]]
            if m[3] <= 0:
                self.mines.remove(m)
            elif m[3] < 9.45 and t.hp and hypot(t.x - m[0], t.y - m[1]) < 40:
                self.blast(*m[:2], 72, 32, m[2])
                self.events.append(("boom", *m[:3]))
                self.mines.remove(m)
        for t in self.players:
            if (
                self.tick % 15 == 0
                and self.hot
                and any(hypot(x - t.x, y - t.y) < r for x, y, r in self.map.zones)
            ):
                self.hit(t, 8, -1)
            if self.rules.kind == 2 and self.tick % 30 == 0 and self.clock > self.rules.seconds * 0.4:
                if hypot(t.x - 500, t.y - 260) > self.safe_radius:
                    self.hit(t, 9, -1)
        if self.phase == "done":
            return
        kills = [i for i in (0, 1) if alive[i] and not self.players[i].hp]
        if kills and self.rules.kind != 3:
            if len(kills) == 2:
                if self.rules.kind == 1:
                    self.score = [v + 1 for v in self.score]
                else:
                    self.finish(-1)
            else:
                self.point(1 - kills[0])
        if self.phase != "live" or self.left > 1e-7:
            return
        diff = (
            (a.hp / a.spec.hp - b.hp / b.spec.hp)
            if self.rules.kind in (0, 2)
            else self.score[0] - self.score[1]
        )
        if diff:
            side = int(diff < 0)
            if self.rules.kind in (0, 2):
                self.point(side)
            else:
                self.finish(side)
        elif self.ot:
            self.finish(-1 if self.score[0] == self.score[1] else int(self.score[1] > self.score[0]))
        else:
            self.ot = True
            self.left = 15

    @property
    def safe_radius(self):
        return max(80, 570 * (1 - self.clock / self.rules.seconds) / 0.6)
