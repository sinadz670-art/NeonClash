"""Opt-in Kivy dispatch tests needing a desktop OpenGL surface."""

import pytest

pytestmark = pytest.mark.graphics


@pytest.fixture
def view(tmp_path):
    import main  # noqa: F401 -- configure Kivy before loading the window
    from kivy.core.window import Window
    from neon_clash.app import GameView

    v = GameView(tmp_path)
    Window.add_widget(v)
    v.loop.cancel()
    v.audio.focus = False
    v.menu()
    yield v
    v.shutdown()
    Window.remove_widget(v)


def touch(v, x, y):
    from kivy.tests.common import UnitTestTouch

    return UnitTestTouch(v.offset[0] + x * v.scale_factor, v.offset[1] + y * v.scale_factor)


def tap(v, x, y):
    v.draw_scene()
    t = touch(v, x, y)
    t.touch_down()
    t.touch_up()
    assert v.pressed is None


def test_arena_start_pause_and_rematch(view):
    v = view
    tap(v, 220, 348)
    assert v.page == "configure"
    tap(v, 1110, 164)
    assert v.page == "arenas"
    v.draw_scene()
    assert len(v.targets) == 13
    tap(v, 1104, 452)
    assert v.preview == 3
    tap(v, 1015, 65)
    assert v.rules.arena == 3
    tap(v, 1015, 65)
    assert v.page == "showroom"
    tap(v, 594, 402)
    assert v.preview_kit[0] == 1
    tap(v, 1015, 65)
    assert v.game.players[0].kind == 1
    tap(v, 84, 570)
    assert v.page == "pause"
    tap(v, 615, 429)
    assert v.page == "play"
    v.game.left = 0.001
    v.game.phase = "live"
    v.game.rules.target = 1
    v.game.players[1].hp = 1
    v.frame(0.04)
    assert v.page == "results"
    tap(v, 1050, 67)
    assert v.page == "play" and v.game.phase == "count"


def test_shared_multitouch_dispatch_and_focus(view):
    v = view
    for x, y in [(260, 232), (995, 68), (995, 68), (995, 68)]:
        tap(v, x, y)
    assert v.page == "play" and v.mode == 1
    v.game.phase = "live"
    v.draw_scene()
    touches = []
    for i in (0, 1):
        for control in ("move", "aim"):
            x, y, r = v.controls.zones[i, control]
            t = touch(v, x + (1 - 2 * i) * r * 0.65, y)
            t.touch_down()
            touches.append(t)
    assert len(v.controls.values) == 4
    v.frame(0.05)
    a, b = v.game.players
    assert a.vx > 0 > b.vx and a.shots == b.shots == 1
    for t in touches:
        t.touch_up()
    assert not v.controls.values
    v.key_down(None, 32, 0, " ", [])
    v.key_down(None, 13, 0, "", [])
    assert "space" in v.controls.keys and "enter" in v.controls.keys
    v.focus(None, False)
    assert v.page == "pause" and not v.controls.keys


def test_menu_garage_settings_and_tutorial(view):
    v = view
    tap(v, 118, 34)
    assert v.page == "garage"
    tap(v, 819, 482)
    tap(v, 1120, 69)
    assert v.data["kit"][1] == 2
    tap(v, 85, 660)
    tap(v, 1180, 661)
    assert v.page == "settings"
    tap(v, 358, 449)
    assert v.cfg["master"] == 70
    tap(v, 988, 60)
    tap(v, 345, 39)
    assert v.training
    v.key_down(None, 100, 0, "d", [])
    for _ in range(16):
        v.simulate(0.02)
    assert v.lesson == 1
    v.key_up(None, 100)
    v.key_down(None, 32, 0, " ", [])
    for _ in range(25):
        v.simulate(0.02)
    assert v.lesson == 3
    v.key_up(None, 32)
    v.key_down(None, 101, 0, "e", [])
    for _ in range(25):
        if v.training:
            v.simulate(0.02)
    if v.training:
        v.key_down(None, 97, 0, "a", [])
        for _ in range(60):
            if v.training:
                v.simulate(0.02)
    assert v.page == "home" and not v.training


def test_nearby_and_manual_ip(view):
    v = view
    tap(v, 189, 140)
    tap(v, 880, 298)
    tap(v, 1044, 56)
    assert v.page == "find" and v.scanner
    for n in "127.0.0.1":
        v.keypad(n)
    tap(v, 949, 71)
    assert v.page == "lobby" and not v.room.host
    tap(v, 655, 62)
    assert v.room.ready[1]
    tap(v, 244, 69)
    assert v.page == "nearby" and not v.room


def test_first_run_change_language_and_reload(view):
    from neon_clash.i18n import tr, mirrored
    from neon_clash.store import Store

    v = view
    v.go("splash")
    v.since = 1.36
    v.frame(0.04)
    assert v.page == "language" and len(v.targets) == 2
    v.back()
    assert v.page == "language"
    tap(v, 895, 270)
    assert v.page == "home" and tr("home.solo") == "نبرد تک‌نفره"
    assert Store(v.store.root).data["language"] == "fa"
    tap(v, 100, 660)
    assert v.page == "settings"
    tap(v, 620, 64)
    v.draw_scene()
    assert not mirrored() and v.page == "settings" and tr("settings.title") == "Settings"
    assert Store(v.store.root).data["language"] == "en"
    tap(v, 620, 64)
    v.draw_scene()
    assert mirrored() and v.page == "settings"
    tap(v, 220, 62)
    v.go("splash")
    v.since = 1.36
    v.frame(0.04)
    assert v.page == "home" and mirrored()


def test_reflected_navigation_and_unchanged_gameplay(view):
    from neon_clash.i18n import mirrored

    v = view
    v.set_language("fa")
    tap(v, 1050, 353)
    assert v.page == "configure"
    tap(v, 160, 160)
    assert v.page == "arenas"
    tap(v, 175, 452)
    assert v.preview == 3
    for _ in range(3):
        tap(v, 240, 67)
    assert v.page == "play" and v.game.rules.arena == 3
    v.draw_scene()
    assert not mirrored()
    zones, origin, players = v.controls.zones.copy(), v.origin, [(p.x, p.y) for p in v.game.players]
    tap(v, 84, 570)
    tap(v, 630, 52)
    assert v.page == "guide"
    tap(v, 1195, 660)
    assert v.page == "pause"
    tap(v, 635, 242)
    assert v.page == "settings"
    tap(v, 620, 62)
    v.back()
    v.back()
    v.draw_scene()
    assert v.page == "play" and v.data["language"] == "en"
    assert (zones, origin, players) == (v.controls.zones, v.origin, [(p.x, p.y) for p in v.game.players])


def test_persian_keypad_and_localized_error(view):
    v = view
    v.set_language("fa")
    v.choose(2)
    v.join_setup()
    v.confirm_kit()
    for x, y in ((156, 405), (345, 405), (156, 160)):
        tap(v, x, y)
    assert v.ip == "12."
    tap(v, 340, 73)
    assert v.page == "find" and v.message == "net.invalid"
    v.draw_scene()


def test_localized_canvas_coverage(view, monkeypatch):
    from neon_clash import draw
    from neon_clash.i18n import CATALOGS

    original = draw.text_texture
    rendered = set()

    def audit(value, size, bold, fa):
        assert value not in CATALOGS["en"], value
        tex = original(value, size, bold, fa)
        assert tex.width and tex.height
        rendered.add((value, fa))
        return tex

    monkeypatch.setattr(draw, "text_texture", audit)
    v = view
    for code in ("en", "fa"):
        v.set_language(code)
        v.menu()
        v.choose(0)
        for i in range(4):
            v.rules.kind = v.rules.level = i
            v.draw_scene()
        v.arenas()
        for i in range(10):
            v.preview_map(i)
            v.draw_scene()
        v.select()
        for i in range(6):
            v.pick(i)
            v.draw_scene()
        v.garage()
        for i in range(18):
            v.preview_kit[1:] = [i, i % 3, i % 3]
            v.draw_scene()
        v.tutorial()
        for i in range(6):
            v.lesson = i
            v.game.players[0].buff = i
            v.game.players[0].ttl = 2.5
            v.draw_scene()
    for code in ("en", "fa"):
        for i in range(10):
            assert (CATALOGS[code][f"map.{i}.info"], code == "fa") in rendered


def test_reforged_editor_dispatch_and_quick(view):
    from neon_clash.store import Store

    v = view
    v.set_language("fa")
    v.settings("home")
    v.tab = 3
    v.editor(True)
    v.draw_scene()
    t = touch(v, 86, 145)
    t.touch_down()
    assert v.drag
    t.touch_move(v.offset[0] + 185 * v.scale_factor, v.offset[1] + 143 * v.scale_factor)
    t.touch_up()
    assert not v.drag
    assert abs(v.controls.zones[1, "move"][0] - 1095) < 3
    v.back()
    assert Store(v.store.root).data["layouts"] == v.data["layouts"]
    v.menu()
    tap(v, 225, 150)
    assert v.page == "play" and v.mode == 0
    for q in (0, 1, 2):
        v.cfg.update(quality=q, flash=1, hud=120)
        v.effects([("shield", 80, 260, 0), ("boom", 300, 300, 0)])
        v.draw_scene()
    v.fx.update(4)
    assert not v.fx.live and not v.fx.impacts and len(v.fx.pool) == 180


def test_reforged_shared_lesson(view):
    v = view
    v.tutorial(True)
    for key in ("a", "right"):
        v.controls.keys.add(key)
    for _ in range(20):
        v.frame(0.02)
    assert v.lesson == 1
    v.controls.keys = {"space", "enter"}
    v.frame(0.05)
    assert v.lesson == 2
    v.controls.keys = {"e", "rshift"}
    v.frame(0.05)
    assert v.page == "home" and not v.data["history"] and not v.data["xp"]
