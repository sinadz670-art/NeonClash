import gc
import weakref

import pytest

from neon_clash.ai import Bot, route, visible
from neon_clash.content import SPAWNS, STEP
from neon_clash.game import Bolt, Command, Match, Rules
from neon_clash.physics import clear, sweep

IDLE = Command()


def live(kind=0, tanks=(0, 1), arena=0):
    m = Match(Rules(arena=arena, kind=kind, pickups=False), tanks)
    m.phase = "live"
    for t in m.players:
        t.guard = 0
    return m


def step(m, n, c=IDLE, b=IDLE):
    for _ in range(n):
        m.step([c, b])


@pytest.mark.parametrize("arena", range(10))
def test_map_routes_and_spawns(arena):
    m = Match(Rules(arena))
    for p in (*SPAWNS, *m.map.pads):
        assert clear(*p, m.boxes)
        for goal in SPAWNS:
            path = route(p, goal, m.boxes)
            assert path and all(visible(a, b, m.boxes, 16.9) for a, b in zip(path, path[1:]))
    for p in m.players:
        m.hit(p, 200, 1 - p.id)
        assert p.hp == p.spec.hp
    for box in m.boxes:
        a, b, w, h = box
        assert (1000 - a - w, 520 - b - h, w, h) in m.boxes


def test_accel_brake_and_walls():
    m = live()
    t = m.players[0]
    step(m, 1, Command(1))
    assert 0 < t.vx < t.spec.speed
    step(m, 90, Command(1))
    assert t.x == 183 and clear(t.x, t.y, m.boxes)
    step(m, 150, Command(-1))
    assert t.x == 17
    step(m, 30)
    assert abs(t.vx) < 1


def test_swept_collision_and_ricochet():
    assert sweep(0, 5, 1000, 0, [(200, 1, 0.1, 10)], 1) == (0.199, 0, 0)
    m = live()
    b = Bolt(0, 80, 260, 10000, 0, 25, 1, 0)
    assert m.travel(b, STEP)
    assert b.vx < 0 and b.bounce == 0 and 120 < b.x < 196
    assert not m.travel(b, STEP)


def test_direct_and_cooldown():
    m = live()
    a, b = m.players
    a.x = 420
    b.x = 540
    step(m, 21, Command(ax=1, fire=True))
    assert a.hits == a.shots == 1 and b.hp == b.spec.hp - a.spec.damage
    step(m, 15, Command(ax=1, fire=True))
    assert a.shots == 2 and a.reload > 0


def test_crates_and_splash():
    m = live()
    box = m.map.crates[0]
    m.break_box(box, 22, 0)
    assert box in m.boxes
    m.break_box(box, 22, 0)
    assert box not in m.solids
    m.blast(890, 260, 70, 12, 0)
    assert m.players[0].damage == 12


@pytest.mark.parametrize("item", range(6))
def test_items_expire_and_replace(item):
    m = live()
    a = m.players[0]
    a.hp = 35
    m.items = [(*a.pos, item)]
    step(m, 1)
    assert a.collected == 1 and not m.items
    if item == 0:
        assert a.hp == 73
    else:
        assert a.buff == item and a.ttl > 0
    step(m, 361)
    assert a.buff == -1 and a.ttl == 0


@pytest.mark.parametrize("kind", range(6))
def test_ability(kind):
    m = live(tanks=(kind, 1))
    a, b = m.players
    a.x = 424
    b.x = 557
    step(m, 1, Command(1, 0, 1, 0, special=True))
    assert a.cool > 0
    if kind == 0:
        assert a.vx > 500
    if kind == 1:
        m.hit(a, 100, 1)
        assert a.hp == a.spec.hp
    if kind == 2:
        step(m, 21, Command(ax=1, fire=True))
        assert a.shots == 3
    if kind == 3:
        step(m, 50)
        assert b.hp == b.spec.hp - 50
    if kind == 4:
        assert b.hp == b.spec.hp - 32
    if kind == 5:
        assert a.hidden
        step(m, 1, Command(fire=True))
        assert not a.hidden


def test_mine_arming_and_cooldown():
    m = live()
    a, b = m.players
    a.x = 433
    b.x = 471
    step(m, 20, Command(mine=True))
    assert len(m.mines) == 1 and not a.damage
    step(m, 19)
    assert a.damage == 32 and not m.mines


@pytest.mark.parametrize("kind", [0, 1, 2, 3])
def test_draw_overtime(kind):
    m = live(kind)
    m.left = 0.01
    if kind == 2:
        for t in m.players:
            t.guard = 99
    step(m, 1)
    assert m.ot and m.left == 15
    step(m, 901)
    assert m.phase == "done" and m.winner == -1


@pytest.mark.parametrize("kind", [0, 2])
def test_best_of(kind):
    m = live(kind)
    m.players[1].hp = 40
    m.left = 0.005
    step(m, 1)
    assert m.phase == "round" and m.score == [1, 0]
    step(m, 300)
    assert m.phase == "live" and m.round == 2
    m.players[1].hp = 5
    m.left = 0.005
    step(m, 1)
    assert m.winner == 0


def test_timed_respawn():
    m = live(1)
    a, b = m.players
    a.x = 408
    b.x = 520
    b.hp = 1
    step(m, 30, Command(fire=True))
    assert m.score == [1, 0] and b.dead > 0
    step(m, 100)
    assert b.hp == b.spec.hp and b.protected
    m.left = 0.01
    step(m, 1)
    assert m.winner == 0


def test_flag_and_death():
    m = live(3)
    a, b = m.players
    a.x = 920
    b.x = 600
    step(m, 1)
    assert a.flag
    m.hit(a, 1000, 1)
    assert not a.flag
    step(m, 110)
    m.rules.target = 1
    a.x = 920
    step(m, 1)
    a.x = 80
    step(m, 1)
    assert m.winner == 0


def test_foundry_warning_then_damage():
    m = live(arena=2)
    t = m.players[0]
    t.x = 330
    t.y = 220
    m.clock = 4.8
    step(m, 20)
    assert m.warning and t.hp == 90
    m.clock = 6
    step(m, 15)
    assert m.hot and t.hp == 82


def test_bot_stuck_and_hidden():
    m = live()
    bot = Bot(0, 3)
    m.players[1].buff = 5
    for i in range(65):
        m.tick += 1
        cmd = bot(m)
        assert not cmd.fire
    assert bot.escapes > 0 and bot.escape_until > m.tick and (cmd.x or cmd.y)


@pytest.mark.parametrize("kind", range(4))
def test_deterministic_bot_match(kind):
    def simulate():
        m = Match(Rules(4, kind, 1, 20, True, 2, 17), (2, 4))
        bots = [Bot(0, 1), Bot(1, 3)]
        for _ in range(2500):
            m.step([b(m) for b in bots])
            if m.phase == "done":
                break
        assert m.phase == "done" and sum(t.shots for t in m.players) > 0
        return m.winner, m.tick, m.score

    assert simulate() == simulate()


def test_repeated_match_cleanup():
    refs = []
    for i in range(300):
        m = live(arena=i % 10)
        step(m, 6, Command(fire=True))
        refs.extend([weakref.ref(m), weakref.ref(m.players[0]), weakref.ref(m.bolts[0])])
    del m
    gc.collect()
    assert not any(r() for r in refs)
