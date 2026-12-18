import os
import random
from dataclasses import replace
from math import hypot

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import PopMatrix, PushMatrix, Scale, Translate
from kivy.uix.widget import Widget
from kivy.utils import platform

from .i18n import activate, mirrored, tr
from .ai import Bot
from .arena import ArenaView, Effects
from .audio import Audio
from .content import STEP
from .controls import Controls
from .draw import BG, BLUE, FG, LIME, panel, rect, text
from .game import Command, Match, Rules
from .lan import Link, valid_ip
from .menus import Menus
from .panels import Panels
from .room import Room
from .store import DEFAULTS, OPTIONS, Store, cost


def insets():
    if platform == "android":
        try:
            from jnius import autoclass

            view = autoclass("org.kivy.android.PythonActivity").mActivity.getWindow().getDecorView()
            cut = view.getRootWindowInsets().getDisplayCutout()
            if cut:
                return (
                    max(cut.getSafeInsetLeft(), cut.getSafeInsetRight()),
                    max(cut.getSafeInsetTop(), cut.getSafeInsetBottom()),
                )
        except Exception:
            pass
    return (0, 0)


class GameView(Widget, Menus, Panels, ArenaView):
    def __init__(self, folder, **kw):
        super().__init__(**kw)
        self.store = Store(folder)
        self.first = not self.data["language"]
        activate(self.data["language"])
        self.controls = Controls()
        self.audio = Audio()
        self.audio.config = self.cfg
        self.audio.play("intro")
        arena, level, _, shuffle = self.data["recent"]
        self.rules = Rules(arena=arena, level=level)
        self.random_map = bool(shuffle)
        self.mode = self.side = self.tab = 0
        self.page = "splash"
        self.time = self.since = self.acc = self.skip = self.frame_debt = 0
        self.room = self.scanner = self.game = self.modal = self.pressed = self.pointer = None
        self.targets = []
        self.message = ""
        self.until = 0
        self.training = False
        self.joining = False
        self.kits = [self.data["kit"].copy(), [2, 0, 0, 0]]
        self.fx = Effects()
        self.safe = insets()
        self.metrics()
        self.lost = False
        self.keyboard = Window.request_keyboard(lambda: None, self) if platform != "android" else None
        Window.bind(on_key_down=self.key_down, on_key_up=self.key_up, on_focus=self.focus)
        self.loop = Clock.schedule_interval(self.frame, 0)

    @property
    def data(self):
        return self.store.data

    @property
    def cfg(self):
        return self.data["settings"]

    def metrics(self):
        pad, vert = self.safe
        w, h = Window.size
        self.scale_factor = max(0.01, min((w - 2 * pad) / 1280, (h - 2 * vert) / 720))
        self.offset = ((w - 1280 * self.scale_factor) / 2, (h - 720 * self.scale_factor) / 2)
        self.gutter = max(0, (self.offset[0] - pad) / self.scale_factor)
        self.zoom = min(1.116, (952 + 1.55 * self.gutter) / 1000)
        self.origin = (640 - 500 * self.zoom, 348 - 260 * self.zoom)

    def go(self, page):
        self.page = page
        self.since = 0
        self.acc = 0
        self.pressed = self.pointer = self.modal = None
        self.targets = []
        self.controls.reset()
        self.drag = None

    def set_language(self, code):
        if code not in ("fa", "en"):
            raise ValueError(code)
        self.data["language"] = code
        self.first = False
        activate(code, menu=True)
        self.targets.clear()
        self.save()
        if self.page == "language":
            self.menu()

    def save(self):
        if not self.store.save():
            self.notify("toast.failed")

    def notify(self, msg):
        self.message = msg
        self.until = self.time + 2

    def confirm(self, title, fn):
        self.modal = (title, fn)
        self.controls.reset()

    def accept(self):
        fn = self.modal[1]
        self.modal = None
        fn()

    def menu(self):
        self.close_lan()
        self.game = None
        self.training = False
        self.side = 0
        self.joining = False
        self.go("home")

    def quick(self):
        self.choose(0)
        self.select()
        self.confirm_kit()

    def choose(self, mode):
        self.data["recent"][2] = mode
        self.mode = mode
        self.joining = False
        self.side = 0
        self.kits = [self.data["kit"].copy(), [2, 0, 0, 0]]
        self.go("nearby" if mode == 2 else "configure")

    def cycle_rule(self, key, options):
        setattr(self.rules, key, options[(options.index(getattr(self.rules, key)) + 1) % len(options)])

    def arenas(self):
        self.preview = self.rules.arena
        self.preview_random = self.random_map
        self.go("arenas")

    def preview_map(self, j):
        self.preview = j
        self.preview_random = False

    def use_map(self):
        self.rules.arena = self.preview
        self.random_map = self.preview_random
        self.go("configure")

    def select(self, p=0):
        self.picker = p
        self.preview_kit = self.kits[p].copy()
        self.go("showroom")

    def pick(self, i):
        self.preview_kit[0] = i

    def actual_rules(self):
        return replace(
            self.rules,
            arena=random.randrange(10) if self.random_map else self.rules.arena,
            seed=random.randrange(10**8),
        )

    def confirm_kit(self):
        kit = self.preview_kit.copy()
        if self.page == "garage":
            if cost(kit) > self.data["xp"]:
                return
            self.data["kit"] = kit
            self.save()
            self.notify("toast.equipped")
            self.audio.play("pickup")
            return
        self.kits[self.picker] = kit
        if not self.picker or self.joining:
            self.data["recent"] = [self.rules.arena, self.rules.level, self.mode, int(self.random_map)]
            self.data["kit"] = kit.copy()
            self.save()
        if self.mode == 1 and not self.picker:
            self.select(1)
        elif self.mode == 2:
            if self.joining:
                self.ip = ""
                self.scanner = Link("find")
                self.go("find")
            else:
                self.room = Room(True, rules=self.actual_rules(), loadout=kit)
                self.go("lobby")
        else:
            if self.mode == 0:
                self.kits[1] = [random.randrange(6), 0, 0, 0]
            self.restart()

    def restart(self):
        if self.training:
            self.tutorial(self.mode == 1)
            return
        self.bot = Bot(1, self.rules.level, random.randrange(100000))
        self.begin(Match(self.actual_rules(), [k[0] for k in self.kits]))

    def begin(self, m):
        self.game = m
        self.fx = Effects()
        self.go("play")

    def pause(self):
        self.go("pause")

    def rematch(self):
        if self.room:
            if self.room.link.status_key == "net.closed" or (
                self.room.host and not self.room.link.owner
            ):
                self.menu()
                self.notify("toast.left")
                return
            self.room.ready[self.side] = True
            self.go("lobby")
        else:
            self.restart()

    def garage(self):
        self.picker = 0
        self.preview_kit = self.data["kit"].copy()
        self.go("garage")

    def stats(self):
        self.tab = 0
        self.go("stats")

    def settings(self, source):
        self.tab = 0
        self.source = source
        self.go("settings")

    def modify(self, k, d):
        choices = OPTIONS.get(k, (0, 1))
        self.cfg[k] = choices[(choices.index(self.cfg[k]) + d) % len(choices)]

    def reset_settings(self):
        self.data["settings"] = DEFAULTS.copy()
        self.data["layouts"] = {}
        self.save()
        self.notify("toast.reset")

    def backup(self, restore):
        success = self.store.backup(restore)
        self.notify(("toast.restored" if restore else "toast.saved") if success else "toast.unavailable")

    def tutorial(self, shared=False):
        self.mode = int(shared)
        self.side = 0
        self.training = True
        self.lesson = 0
        self.kits = [[0] * 4, [1, 0, 0, 0]]
        m = Match(Rules(seconds=600, pickups=False), (0, 1))
        m.phase = "live"
        m.players[0].x = 411
        m.players[1].x = 588
        m.players[1].guard = 0
        self.begin(m)

    def teach(self):
        m = self.game
        t, e = m.players
        m.left = 600
        if self.mode == 1:
            for actor in m.players:
                actor.hp = actor.spec.hp
            if self.lesson == 0 and all(
                abs(a.x - x) > 22 or abs(a.y - 260) > 22 for a, x in zip(m.players, (411, 588))
            ):
                self.lesson = 1
                t.shots = e.shots = 0
            elif self.lesson == 1 and t.shots and e.shots:
                self.lesson = 2
                m.uses = [0, 0]
                t.cool = e.cool = 0
            elif self.lesson == 2 and all(m.uses):
                self.menu()
                self.notify("tutorial.5")
            return
        e.hp = e.spec.hp
        e.x = 588
        e.y = 260
        if self.lesson == 0 and hypot(t.x - 411, t.y - 260) > 33:
            self.lesson = 1
            t.shots = t.hits = 0
        elif self.lesson == 1 and t.shots:
            self.lesson = 2
        elif self.lesson == 2 and t.hits:
            self.lesson = 3
            t.cool = 0
        elif self.lesson == 3 and t.cool:
            self.lesson = 4
            m.items = [(500, 260, 1)]
        elif self.lesson == 4 and t.collected:
            self.lesson = 5
            self.audio.play("win")
            self.notify("tutorial.5")
            self.menu()

    def host_setup(self):
        self.joining = False
        self.side = 0
        self.go("configure")

    def join_setup(self):
        self.joining = True
        self.side = 1
        self.kits[1] = self.data["kit"].copy()
        self.select(1)

    def keypad(self, key):
        if key == "<":
            self.ip = self.ip[:-1]
        elif len(self.ip) < 15:
            self.ip += key

    def connect(self, ip):
        if not valid_ip(ip):
            self.notify("net.invalid")
            return
        self.close_lan()
        self.room = Room(False, ip, loadout=self.kits[1])
        self.go("lobby")

    def ready(self):
        r = self.room
        r.ready[self.side] = not r.ready[self.side]

    def close_lan(self):
        if self.room:
            self.room.close()
            self.room = None
        if self.scanner:
            self.scanner.close()
            self.scanner = None

    def back(self):
        if self.modal:
            self.modal = None
            return
        page = self.page
        if page == "home":
            if platform != "android":
                self.confirm(tr("dialog.exit"), App.get_running_app().stop)
            else:
                from jnius import autoclass

                autoclass("org.kivy.android.PythonActivity").mActivity.moveTaskToBack(True)
        elif page == "language":
            return
        elif page == "guide":
            self.go("pause")
        elif page == "splash":
            if not self.first:
                self.menu()
        elif page == "editor":
            self.save()
            self.go("settings")
        elif page == "settings":
            self.save()
            self.go(self.source)
        elif page == "play":
            self.pause()
        elif page == "pause":
            self.go("play")
        elif page == "arenas":
            self.go("configure")
        elif page == "showroom":
            if self.joining:
                self.go("nearby")
            elif self.picker:
                self.select(0)
            else:
                self.go("configure")
        elif page in ("find", "lobby", "configure") and self.mode == 2:
            self.close_lan()
            self.game = None
            self.go("nearby")
        else:
            self.menu()

    def finish(self):
        self.earned = self.store.record(self.game, self.mode, self.side)
        self.save()
        self.audio.play("win" if self.game.winner == self.side or self.mode == 1 else "loss")
        self.go("results")

    def simulate(self, dt):
        if self.room:
            r = self.room
            active = (
                self.page == "play"
                and self.game
                and not self.lost
                and (not r.host or self.acc + dt >= STEP)
            )
            c = self.controls.command(self.game, self.side, False, self.cfg) if active else Command()
            r.update(dt, c)
            if (
                r.game
                and r.game.phase != "done"
                and (r.link.status_key == "net.closed" or (r.host and not r.link.owner))
            ):
                self.menu()
                self.notify("toast.left")
                return
            if r.game and r.game is not self.game:
                self.kits = r.kits
                self.begin(r.game)
            if not self.game or self.page in ("results", "lobby"):
                return
            if not r.host:
                self.effects(r.events)
                r.events = []
        if not self.game:
            return
        self.acc += dt
        while self.acc >= STEP:
            self.acc -= STEP
            if self.room:
                if self.room.host and self.room.running:
                    self.room.step(c)
                    self.effects(self.game.events)
            else:
                p = self.controls.command(self.game, 0, self.mode == 1, self.cfg)
                q = (
                    Command()
                    if self.training and not self.mode
                    else self.bot(self.game)
                    if not self.mode
                    else self.controls.command(self.game, 1, True, self.cfg)
                )
                self.game.step([p, q])
                self.effects(self.game.events)
                if self.training:
                    self.teach()
            if not self.game:
                return
            if self.game.phase == "done":
                self.finish()
                break

    def frame(self, dt):
        self.skip += dt
        if self.cfg["fps"] == 30:
            self.frame_debt += dt
            if self.frame_debt < 1 / 30 - 0.002:
                return
            self.frame_debt = min(0.015, self.frame_debt - 1 / 30)
        else:
            self.frame_debt = 0
        dt = min(0.12, self.skip)
        self.skip = 0
        self.time += dt
        self.since += dt
        if self.page == "splash" and self.since > 1.35:
            if self.first:
                self.go("language")
            else:
                self.menu()
        if self.page == "play" or self.room:
            self.simulate(dt)
        self.fx.update(dt)
        play = self.page == "play"
        self.audio.update(
            self.cfg,
            "battle" if play else "menu",
            play and any(hypot(t.vx, t.vy) > 55 for t in self.game.players),
        )
        if self.lost and self.page == "pause" and not self.room and self.since > 0.25:
            return
        self.draw_scene()

    def draw_scene(self):
        self.metrics()
        self.targets = []
        activate(self.data["language"], menu=self.page not in ("play", "splash", "language", "editor"))
        self.canvas.clear()
        with self.canvas:
            PushMatrix()
            Translate(*self.offset)
            Scale(self.scale_factor, self.scale_factor, 1)
            if mirrored():
                Translate(1280, 0)
                Scale(-1, 1, 1)
            if self.page == "play":
                self.controls.layout(
                    self.mode == 1, self.side, self.cfg, self.gutter, self.data["layouts"]
                )
            screens = dict(
                editor=self.editor_screen,
                language=self.language_screen,
                guide=self.guide,
                home=self.home,
                splash=self.splash,
                play=self.playfield,
                settings=self.settings_screen,
                stats=self.stats_screen,
                garage=self.showroom,
                showroom=self.showroom,
                configure=self.configure,
                arenas=self.arena_screen,
                nearby=self.nearby,
                find=self.find_screen,
                lobby=self.lobby,
                pause=self.pause_screen,
                results=self.results,
            )
            screens[self.page]()
            if self.since < 0.18 and not self.cfg["motion"]:
                rect(-self.gutter, 0, 1280 + 2 * self.gutter, 720, BG, (1 - self.since / 0.18) ** 2)
            if self.until > self.time:
                panel(380, 612, 520, 65, BG, LIME)
                text(tr(self.message), 640, 644, 23, FG, "center", True, 490)
            if self.modal:
                self.targets = []
                rect(-self.gutter, 0, 1280 + 2 * self.gutter, 720, BG, 0.86)
                panel(330, 228, 620, 267, edge=BLUE)
                text(self.modal[0], 640, 422, 35, FG, "center", True)
                self.button(378, 264, 246, 75, tr("dialog.cancel"), self.back)
                self.button(656, 264, 246, 75, tr("dialog.confirm"), self.accept, "primary")
            PopMatrix()

    def point(self, pos):
        return tuple((a - b) / self.scale_factor for a, b in zip(pos, self.offset))

    def world(self, x, y):
        return ((x - self.origin[0]) / self.zoom, (y - self.origin[1]) / self.zoom)

    def on_touch_down(self, touch):
        x, y = self.point(touch.pos)
        if self.page == "splash":
            self.back()
            return True
        for target in reversed(self.targets):
            a, b, w, h, fn = target
            if a <= x <= a + w and b <= y <= b + h:
                if not self.pressed:
                    self.pressed = target
                    self.pointer = touch.uid
                    touch.grab(self)
                return True
        if self.page == "editor" and not self.drag:
            for key, (a, b, r) in self.controls.zones.items():
                if hypot(x - a, y - b) <= r:
                    self.drag = (touch.uid, key)
                    touch.grab(self)
                    break
        if self.page == "play" and not self.modal:
            if self.controls.down(touch.uid, x, y):
                touch.grab(self)
            elif platform != "android" and getattr(touch, "button", None) == "left":
                self.controls.mouse = self.world(x, y)
                touch.grab(self)
        return True

    def on_touch_move(self, touch):
        x, y = self.point(touch.pos)
        if self.page == "editor" and self.drag and self.drag[0] == touch.uid:
            self.drag_pad(self.drag[1], x, y)
        self.controls.move(touch.uid, x, y)
        if self.controls.mouse and touch.uid not in self.controls.owners:
            self.controls.mouse = self.world(x, y)
        return True

    def on_touch_up(self, touch):
        if touch.grab_current is not self:
            return True
        touch.ungrab(self)
        if self.page == "editor" and self.drag and self.drag[0] == touch.uid:
            self.drag = None
        if self.pressed and touch.uid == self.pointer:
            a, b, w, h, fn = self.pressed
            self.pressed = self.pointer = None
            x, y = self.point(touch.pos)
            if a - 6 <= x <= a + w + 6 and b - 6 <= y <= b + h + 6:
                self.audio.play("tap")
                fn()
        else:
            if touch.uid not in self.controls.owners:
                self.controls.mouse = None
            self.controls.up(touch.uid)
        return True

    def key_down(self, win, key, scan, code, mods):
        from kivy.core.window import Keyboard

        name = "space" if key == 32 else Keyboard.keycode_to_string(Keyboard, key)
        if key == 27:
            self.back()
            return True
        if self.page == "find":
            if code and code in "0123456789.":
                self.keypad(code)
            if key == 8:
                self.keypad("<")
            if key == 13:
                self.connect(self.ip)
        if self.page == "play":
            self.controls.keys.add(name)
            if name == "shift":
                self.controls.keys.add("rshift")
        return True

    def key_up(self, win, key, *args):
        from kivy.core.window import Keyboard

        name = "space" if key == 32 else Keyboard.keycode_to_string(Keyboard, key)
        self.controls.keys.discard(name)
        if name == "shift":
            self.controls.keys.discard("rshift")

    def focus(self, window, active):
        self.lost = not active
        self.drag = None
        if not active:
            self.controls.reset()
            self.pressed = None
            self.audio.mute()
            if self.page == "play" and not self.room:
                self.pause()
        elif platform != "android":
            self.audio.focus = True
        elif getattr(App.get_running_app(), "manager", None):
            App.get_running_app().manager.resume()

    def shutdown(self):
        self.loop.cancel()
        self.audio.mute()
        self.close_lan()
        self.save()
        Window.unbind(on_key_down=self.key_down, on_key_up=self.key_up, on_focus=self.focus)


class NeonClash(App):
    title = "NEON CLASH"
    icon = "assets/icon.png"

    def build(self):
        self.view = GameView(os.environ.get("NEON_PROFILE") or self.user_data_dir)
        self.manager = None
        if platform == "android":
            from .audio import Focus

            self.manager = Focus(self.view.audio)
            self.manager.resume()
        return self.view

    def on_pause(self):
        self.view.focus(Window, False)
        if self.manager:
            self.manager.release()
        if self.view.room:
            self.view.room.link.cut.set()
        self.view.save()
        return True

    def on_resume(self):
        self.view.safe = insets()
        self.view.focus(Window, True)
        if self.manager:
            self.manager.resume()

    def on_stop(self):
        if self.manager:
            self.manager.release()
        self.view.shutdown()
