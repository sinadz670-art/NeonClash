import json

from neon_clash.controls import Controls
from neon_clash.game import Match, Rules
from neon_clash.store import DEFAULTS, Store


def test_save_migration_and_recovery(tmp_path):
    path = tmp_path / "pilot.json"
    path.write_text(json.dumps({"version": 1, "experience": 120, "settings": {"fps": 77, "size": 120}}))
    store = Store(tmp_path)
    assert (
        store.data["xp"] == 120
        and store.data["settings"]["fps"] == 60
        and store.data["settings"]["size"] == 120
    )
    assert store.save()
    assert json.loads(path.read_text())["version"] == 2
    store.data["xp"] = 250
    assert store.backup()
    store.save()
    path.write_text("{broken")
    restored = Store(tmp_path)
    assert restored.data["xp"] == 120
    assert restored.backup(True)
    assert Store(tmp_path).data["xp"] == 250


def test_progression_no_quit_rewards(tmp_path):
    store = Store(tmp_path)
    m = Match(Rules())
    assert not store.record(m, 0, 0)
    assert store.data["history"] == []
    m.elapsed = 50
    m.players[0].damage = 30
    m.finish(0)
    assert store.record(m, 0, 0) == 48
    assert store.save()
    loaded = Store(tmp_path)
    assert loaded.badges[:2] == (True, True) and loaded.data["stats"][0]["wins"] == 1
    assert loaded.data["history"][0][3] == 0


def test_four_touch_ownership():
    c = Controls()
    m = Match(Rules())
    c.layout(True, 0, DEFAULTS, 0)
    for i, (p, key) in enumerate(((0, "move"), (0, "aim"), (1, "move"), (1, "aim"))):
        x, y, r = c.zones[p, key]
        assert c.down(i, x + (1 - 2 * p) * 0.7 * r, y)
        assert not c.down(i + 10, x, y)
    a, b = [c.command(m, p, True, DEFAULTS) for p in range(2)]
    assert a.x > 0 > b.x and a.ax > 0 > b.ax and a.fire and b.fire
    c.move(0, 1200, 650)
    c.up(1)
    assert c.owners[0] == (0, "move") and not c.command(m, 0, True, DEFAULTS).fire
    assert c.command(m, 1, True, DEFAULTS).fire
    c.reset()
    assert not c.owners and not c.values


def test_independent_keyboard_and_dead_zone():
    c = Controls()
    m = Match(Rules())
    c.layout(True, 0, DEFAULTS, 0)
    x, y, _ = c.zones[0, "move"]
    c.down(9, x + 2, y + 3)
    assert not c.command(m, 0, True, DEFAULTS).x
    c.keys.update(["d", "space", "left", "i", "rshift"])
    a, b = [c.command(m, p, True, DEFAULTS) for p in range(2)]
    assert a.fire and b.fire and a.x == 1 and b.x == -1 and b.ay == 1 and b.special and not a.special
