"""Drive the actual app and export the live Kivy canvas. Uses an isolated QA profile."""

import os
from pathlib import Path

LANG = os.getenv("NEON_LANG", "en")
os.environ["NEON_PROFILE"] = ".work/capture-" + LANG
from time import perf_counter

from main import NeonClash
from kivy.clock import Clock
from neon_clash.game import Command


class Capture(NeonClash):
    def on_start(self):
        self.frames = self.walk()
        self.view.data["kit"] = [0] * 4
        self.view.rules.arena = 0
        self.view.random_map = False
        self.view.rules.level = 1
        self.folder = Path(os.getenv("SHOTS", "screenshots/reforged/" + LANG))
        self.folder.mkdir(exist_ok=True, parents=True)
        Clock.schedule_once(self.advance, 0.5)

    def advance(self, dt):
        try:
            name = next(self.frames)
        except StopIteration:
            self.stop()
            return

        if os.getenv("SUBSET") and name not in os.environ["SUBSET"].split(","):
            Clock.schedule_once(self.advance, 0)
            return

        def shot(dt):
            self.view.draw_scene()
            self.view.export_to_png(str(self.folder / (name + ".png")))
            Clock.schedule_once(self.advance, 0.06)

        Clock.schedule_once(shot, 0.5 if name == "arenas" else 0.29)

    def walk(self):
        import random

        random.seed(4)
        v = self.view
        v.audio.focus = False
        yield "splash"
        v.go("language")
        yield "language"
        v.set_language(LANG)
        v.menu()
        v.data["recent"][2] = 0
        yield "menu"
        v.choose(0)
        yield "setup"
        v.arenas()
        yield "arenas"
        v.use_map()
        v.select()
        v.pick(3)
        yield "tanks"
        v.pick(0)
        v.menu()
        v.garage()
        yield "garage"
        v.menu()
        v.settings("home")
        yield "settings"
        v.tab = 1
        yield "controls"
        v.tab = 3
        yield "advanced"
        v.editor(False)
        yield "editor"
        v.editor(True)
        yield "shared-editor"
        v.back()
        v.tab = 2
        yield "backup"
        from neon_clash.i18n import tr

        v.confirm(tr("backup.confirm"), lambda: v.backup(True))
        yield "dialog"
        v.back()
        v.menu()
        v.stats()
        yield "statistics"
        v.menu()
        v.choose(2)
        yield "nearby"
        v.join_setup()
        v.confirm_kit()
        v.ip = "192.168.43.1"
        yield "find"
        v.back()
        v.host_setup()
        v.select()
        v.confirm_kit()
        yield "lobby"
        v.menu()
        v.choose(1)
        yield "shared-setup"
        v.tutorial(True)
        yield "shared-tutorial"
        v.menu()
        v.choose(1)
        v.select()
        v.confirm_kit()
        v.confirm_kit()
        m = v.game
        for _ in range(300):
            m.step([Command(1, -0.35, 1, 0.1, True), Command(-1, 0.4, -1, 0.12, True)])
        yield "shared"
        v.menu()
        v.tutorial()
        yield "tutorial"
        v.menu()
        v.choose(0)
        v.select()
        v.confirm_kit()
        m = v.game
        for _ in range(321):
            m.step([Command(0.95, -0.35, 1, 0.2, True), v.bot(m)])
        yield "solo"
        v.menu()
        v.choose(0)
        v.rules.arena = 2
        v.rules.kind = 1
        v.select()
        v.pick(4)
        v.confirm_kit()
        from neon_clash.ai import Bot

        pilots = [Bot(0, 2, 7), Bot(1, 2, 7)]
        m2 = v.game
        for _ in range(2600):
            m2.step([b(m2) for b in pilots])
            v.effects(m2.events)
            v.fx.update(1 / 60)
            if any(ev[0] == "boom" for ev in m2.events):
                break
        yield "impact"
        v.menu()
        v.rules.kind = 0
        v.rules.arena = 0
        v.choose(0)
        v.select()
        v.pick(0)
        v.confirm_kit()
        m = v.game
        for _ in range(321):
            m.step([Command(0.95, -0.35, 1, 0.2, True), v.bot(m)])
        v.pause()
        yield "pause"
        v.go("guide")
        yield "guide"
        v.back()
        v.back()
        start = perf_counter()
        for _ in range(120):
            v.draw_scene()
        print("120 canvas constructions:", perf_counter() - start, flush=True)
        for _ in range(18000):
            if m.phase == "done":
                break
            a, b = m.players
            m.step([Command(0, 0, b.x - a.x, b.y - a.y, True), v.bot(m)])
        assert m.phase == "done"
        v.finish()
        yield "results"
        v.menu()
        v.stats()
        v.tab = 3
        yield "history"


if __name__ == "__main__":
    Capture().run()
