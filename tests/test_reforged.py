"""REFORGED input, tactical, persistence, media and transport regressions."""

from random import Random
import wave
from pathlib import Path
from array import array
import pytest
from neon_clash.ai import Bot, TACTICS
from neon_clash.controls import Controls
from neon_clash.game import Command, Match, Rules, Bolt
from neon_clash.store import DEFAULTS, Store, profile
from neon_clash.wire import encode, decode, snapshot, load_snapshot, row
from neon_clash.i18n import lookup


@pytest.mark.parametrize("size", [80, 100, 120])
@pytest.mark.parametrize("shared", [True, False])
@pytest.mark.parametrize("orientation", [0, 1])
def test_fit_and_symmetry(size, shared, orientation):
    c = Controls()
    cfg = dict(DEFAULTS, size=size, orientation=orientation)
    for extra in (0, 80, 160):
        c.layout(shared, 0, cfg, extra)
        assert c.valid()
        if shared:
            for name in ("move", "aim", "special", "mine"):
                x, y, r = c.zones[0, name]
                assert c.zones[1, name] == (1280 - x, 666 - y if orientation else y, r)


def test_reposition_and_reject():
    c = Controls()
    pads = [[165, 170], [1170, 135], [1160, 310], [1160, 445]]
    cfg = dict(DEFAULTS, lefty=1)
    c.layout(False, 1, cfg, 0, {"solo": pads})
    assert c.zones[1, "move"][:2] == (1115, 170)
    for bad in ([20, 1], pads[1], [680, 200]):
        c.layout(False, 1, cfg, 0, {"solo": [bad, *pads[1:]]})
        assert c.valid() and c.zones[1, "move"][0] == 1194


def test_drag_fire_release_and_cancel():
    cfg = dict(DEFAULTS, floating=1, auto=0, assist=0)
    m = Match(Rules())
    c = Controls()
    c.layout(False, 0, cfg, 0)
    assert c.down("a", 185, 158)
    assert not c.down("a", 1194, 151)
    assert not c.down("b", 185, 158)
    assert c.command(m, 0, False, cfg).x == 0
    c.move("a", 245, 158)
    assert c.down("b", 1194, 151)
    c.move("b", 1194, 206)
    cmd = c.command(m, 0, False, cfg)
    assert cmd.x > 0 and cmd.ay > 0 and not cmd.fire
    c.up("b")
    assert c.command(m, 0, False, cfg).fire
    assert not c.command(m, 0, False, cfg).fire
    c.reset()
    assert c.command(m, 0, False, cfg) == Command()


def test_shared_independent_gain():
    c = Controls()
    cfg = dict(DEFAULTS, second=60, sensitivity=140)
    c.layout(True, 0, cfg, 0)
    for i in range(2):
        for name in ("aim", "move"):
            x, y, r = c.zones[i, name]
            assert c.down((i, name), x + r * 0.5, y)
    m = Match(Rules())
    a, b = [c.command(m, i, True, cfg) for i in range(2)]
    assert a.fire and b.fire and a.x > b.x > 0
    c.move((0, "move"), 1194, 145)
    assert c.owners[0, "move"] == (0, "move")
    c.reset()
    assert not c.values and not c.owners


@pytest.mark.parametrize("lang", [None, "fa", "en"])
def test_profile_upgrade_and_backup(tmp_path, lang):
    s = Store(tmp_path)
    s.data = profile(
        dict(
            version=2,
            xp=500,
            kit=[3, 6, 1, 1],
            language=lang,
            settings=dict(quality=1, music=20),
            history=[[0, 1, 3, 0, 1, 0]],
        )
    )
    assert s.data["history"] and s.data["settings"]["quality"] == 1
    s.data["recent"] = [8, 3, 1, 0]
    s.data["settings"].update(quality=2, auto=0, flash=1)
    s.data["layouts"]["solo"] = [[135, 160], [1160, 150], [1150, 310], [1150, 442]]
    assert s.save() and s.backup()
    old = Store(tmp_path).data
    assert old == s.data
    s.data["xp"] = 0
    assert s.backup(True) and s.data == old
    for key in ("dual.0", "dual.1", "dual.2", "layout.title", "net.version", "settings.more"):
        assert lookup("en", key) != lookup("fa", key)


def test_tactical_threat_and_reaction():
    assert len({Bot(0, 2, s).profile.name for s in range(6)}) == len(TACTICS) == 6
    m = Match(Rules(pickups=False))
    m.phase = "live"
    a, b = m.players
    a.x, a.y = 411, 260
    b.x, b.y = 588, 260
    a.cool = 4
    m.bolts = [Bolt(1, 480, 260, -450, 0, 18, 0, 0)]
    hard, easy = Bot(0, 3), Bot(0, 0)
    cmd = hard(m)
    easy(m)
    assert hard.state == "Dodge" and abs(cmd.y) > 0.45 and hard.next < easy.next
    b.buff = 5
    assert hard(m) == cmd
    m.tick = hard.next
    assert not hard(m).fire


def test_team_guard_and_mass():
    m = Match(Rules(), (0, 1))
    a, b = m.players
    a.x, b.x = 411, 588
    m.update_tank(a, Command(y=1, special=False))
    m.update_tank(b, Command(y=1))
    assert a.vy > b.vy
    m.hit(b, 50, 0)
    assert b.hp == b.spec.hp and m.events[-1][0] == "shield"
    m.teams[1] = 0
    b.guard = 0
    m.blast(*b.pos, 45, 20, 0)
    assert b.hp == b.spec.hp
    m.update_tank(b, Command(special=True))
    assert m.uses == [0, 1]


def test_snapshot_loss_jitter_and_duplicates():
    rng = Random(7)
    host, guest = Match(Rules()), Match(Rules())
    packets = []
    for i in range(440):
        host.step([Command(x=0.5, fire=True), Command(x=-0.5)])
        if i % 2 == 0 and rng.random() < 0.25 or 145 < i < 295:
            continue
        blob = encode(snapshot(host, host.events))
        for _ in range(1 + int(rng.random() < 0.24)):
            packets.append((i + rng.randint(4, 27), blob))
    dropped = 0
    for _, packet in sorted(packets):
        prev = guest.tick
        dropped += not load_snapshot(guest, decode(packet))
        assert guest.tick >= prev
    assert (
        dropped > 30
        and guest.tick == host.tick
        and list(map(row, guest.players)) == list(map(row, host.players))
    )


def test_audio_levels():
    for path in Path("assets").glob("*.wav"):
        with wave.open(str(path), "rb") as f:
            assert f.getframerate() == 22050
            assert 0 < max(map(abs, array("h", f.readframes(f.getnframes())))) <= 25000
