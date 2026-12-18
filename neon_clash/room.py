"""Menu-facing room state. Snapshots converge even when queue entries are dropped."""

from copy import copy
from math import hypot

from .game import Command, Match, Rules
from .lan import ERRORS, PORT, Link, drain
from .physics import slide
from .wire import array, flag, integer, load_snapshot, parse_input, parse_rules, row, snapshot


def parse_loadout(data):
    return [integer(i, 0, limit) for i, limit in zip(array(data, 4), (5, 17, 2, 2))]


class Room:
    def __init__(self, host, ip="", rules=None, loadout=None, port=PORT):
        self.host = host
        self.rules = rules or Rules()
        self.kits = [[0] * 4, [0] * 4]
        self.kits[int(not host)] = loadout or [0] * 4
        self.ready = [False, False]
        self.game = None
        self.serial = 0
        self.seq = 0
        self.ack = 0
        self.pending = []
        self.events = []
        self.remote = Command()
        self.tx = 0
        self.age = 100
        self.render = []
        self.target = []
        self.held = Command()
        self.link = Link("host" if host else "guest", ip, port)

    def close(self):
        self.link.close()

    def start(self):
        if not self.host or not (all(self.ready) and self.link.connected):
            return
        self.serial += 1
        self.game = Match(self.rules, [k[0] for k in self.kits])
        self.ready = [False, False]
        self.remote = Command()
        self.events = []
        self.tx = 0

    def receive(self, msg):
        if self.host:
            serial, seq, kit, ready, data = array(msg, 5)
            if integer(serial) != self.serial or integer(seq) <= self.ack:
                return
            cmd = parse_input(data)
            if not self.game or self.game.phase == "done":
                self.ready[1] = flag(ready)
                self.kits[1] = parse_loadout(kit)
            self.ack = seq
            self.remote = cmd
        else:
            serial, ack, kits, ready, rules, state = array(msg, 6)
            if integer(serial) < self.serial or integer(ack) < self.ack:
                return
            self.rules = parse_rules(rules)
            self.kits[0] = parse_loadout(array(kits, 2)[0])
            self.ready[0] = flag(array(ready, 2)[0])
            self.ack = ack
            if serial > self.serial:
                self.game = Match(self.rules, [k[0] for k in self.kits])
                self.serial = serial
                self.ready[1] = False
                self.render = []
                self.pending = []
            if state is not None and self.game and load_snapshot(self.game, state):
                if self.game.events and self.game.events[-1][0] == "uses":
                    self.game.uses = [integer(n, 0, 10000) for n in self.game.events.pop()[1:3]]
                self.events.extend(self.game.events)
                self.pending = [p for p in self.pending if p[0] > ack]
                self.target = [copy(t) for t in self.game.players]
                if self.game.phase == "live":
                    for _, c, dt in self.pending:
                        self.predict(self.target[1], c, dt)
                if not self.render:
                    self.render = [copy(t) for t in self.target]
        self.age = 0

    def predict(self, t, c, dt):
        if t.hp:
            slide(t, c.x * t.spec.speed * dt, c.y * t.spec.speed * dt, self.game.boxes)

    def update(self, dt: float, c: Command) -> None:
        self.age += dt
        self.tx -= dt
        if not self.link.connected:
            self.remote = Command()
            self.held = Command()
            self.pending.clear()
            self.age = 100
            if self.host and not self.link.owner:
                self.ready[1] = False
            return
        for msg in drain(self.link.inbox):
            try:
                self.receive(msg)
            except ERRORS:
                self.link.cut.set()
                return
        if not self.host:
            if self.game and self.game.phase == "live" and self.render and self.age < 0.3:
                self.predict(self.target[1], c, min(0.04, dt))
            for t, d in zip(self.render, self.target):
                f = 1 if hypot(t.x - d.x, t.y - d.y) > 80 else min(1, dt * (16 if t.id == 0 else 25))
                t.x += (d.x - t.x) * f
                t.y += (d.y - t.y) * f
            self.held = Command(
                c.x,
                c.y,
                self.held.ax if self.held.fire and not c.fire else c.ax,
                self.held.ay if self.held.fire and not c.fire else c.ay,
                c.fire or self.held.fire,
                c.special or self.held.special,
                c.mine or self.held.mine,
            )
        if self.tx > 0:
            return
        interval = 1 / 30 if self.game else 0.1
        self.tx = max(0, self.tx + interval)
        if self.host:
            state = (
                snapshot(self.game, self.events + [("uses", *self.game.uses, 0)]) if self.game else None
            )
            self.link.send([self.serial, self.ack, self.kits, self.ready, row(self.rules), state])
            self.events = []
        else:
            self.seq += 1
            self.pending.append((self.seq, self.held, interval))
            self.pending = self.pending[-5:]
            self.link.send([self.serial, self.seq, self.kits[1], self.ready[1], row(self.held)])
            self.held = Command()

    @property
    def running(self):
        return self.link.connected and self.age < 0.55 and self.link.status_key == "net.connected"

    def step(self, c):
        if self.host and self.running and self.game:
            self.game.step([c, self.remote])
            self.events.extend(self.game.events)
