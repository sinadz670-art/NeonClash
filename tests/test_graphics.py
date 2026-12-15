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
