"""Protocol 1. Strict flat record schemas. All simulation state flows host to guest."""

import json
from dataclasses import fields
from math import isfinite

from .game import Bolt, Command, Rules, Tank

VERSION = 1
MAX = 16384


class Invalid(ValueError):
    pass


def check(valid):
    if not valid:
        raise Invalid("Malformed LAN message")


def number(n, lo=-1e6, hi=1e6):
    check(type(n) in (int, float) and lo <= n <= hi and isfinite(n))
    return n


def integer(n, lo=0, hi=2147483647):
    check(type(n) is int and lo <= n <= hi)
    return n


def array(data, length):
    check(type(data) is list and len(data) == length)
    return data


def flag(v):
    check(type(v) is bool)
    return v


def encode(obj):
    data = json.dumps(obj, separators=(",", ":"), allow_nan=False).encode() + b"\n"
    check(len(data) <= MAX)
    return data


def decode(data):
    check(len(data) <= MAX)
    return json.loads(data)


def row(obj):
    return [round(v, 4) if type(v) is float else v for v in vars(obj).values()]


def parse_input(values):
    array(values, 7)
    return Command(*[number(n, -1, 1) for n in values[:4]], *[flag(v) for v in values[4:]])


def parse_rules(values):
    a, k, t, s, p, d, seed = array(values, 7)
    return Rules(
        integer(a, 0, 9),
        integer(k, 0, 3),
        integer(t, 1, 10),
        integer(s, 1, 600),
        flag(p),
        integer(d, 0, 3),
        integer(seed),
    )


def snapshot(m, events):
    return [
        m.tick,
        m.phase,
        m.winner,
        list(m.score),
        m.round,
        m.wait,
        m.elapsed,
        m.clock,
        m.left,
        m.ot,
        m.warning,
        m.hot,
        [row(t) for t in m.players],
        [row(b) for b in m.bolts],
        [list(v) for v in m.mines],
        list(m.items),
        [m.crates.get(b, 0) for b in m.map.crates],
        events[-24:],
    ]


def rows(values, count, length):
    check(type(values) is list and len(values) <= count)
    for line in values:
        yield array(line, length)


def load_snapshot(m, s):
    array(s, 18)
    tick = integer(s[0])
    if tick <= m.tick:
        return False
    check(s[1] in ("live", "count", "round", "done"))
    if s[1] == "done":
        integer(s[2], -1, 1)
    else:
        check(s[2] is None)
    score = [integer(v, 0, 999) for v in array(s[3], 2)]
    integer(s[4], 1, 1000)
    for v in s[5:9]:
        number(v, -2, 10000)
    for v in s[9:12]:
        flag(v)
    players = []
    for i, line in enumerate(array(s[12], 2)):
        array(line, len(fields(Tank)))
        for field, v in zip(fields(Tank), line):
            if field.name == "flag":
                flag(v)
            else:
                number(v)
        t = Tank(*line)
        integer(t.id, i, i)
        integer(t.kind, 0, 5)
        integer(t.buff, -1, 5)
        number(t.x, 0, 1000)
        number(t.y, 0, 520)
        integer(t.hp, 0, t.spec.hp)
        players.append(t)
    bolts = []
    for line in rows(s[13], 60, len(fields(Bolt))):
        for v in line:
            number(v)
        b = Bolt(*line)
        integer(b.owner, 0, 1)
        integer(b.style, 0, 6)
        integer(b.radius, 1, 8)
        bolts.append(b)
    for x, y, i, life in rows(s[14], 6, 4):
        number(x)
        number(y)
        integer(i, 0, 1)
        number(life, 0, 10)
    for x, y, i in rows(s[15], 3, 3):
        number(x)
        number(y)
        integer(i, 0, 5)
    crates = {b: integer(v, 1, 42) for b, v in zip(m.map.crates, array(s[16], len(m.map.crates))) if v}
    for name, x, y, i in rows(s[17], 24, 4):
        check(type(name) is str and len(name) <= 12)
        number(x)
        number(y)
        integer(i, 0, 1)
    (
        m.tick,
        m.phase,
        m.winner,
        _,
        m.round,
        m.wait,
        m.elapsed,
        m.clock,
        m.left,
        m.ot,
        m.warning,
        m.hot,
    ) = s[:12]
    m.score = score
    m.players = players
    m.bolts = bolts
    m.mines, m.items = s[14:16]
    m.crates = crates
    m.events = s[17]
    m.rebuild()
    return True
