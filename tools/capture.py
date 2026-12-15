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
        self.folder = Path(os.getenv("SHOTS", "screenshots/" + LANG))
        self.folder.mkdir(exist_ok=True, parents=True)
        Clock.schedule_once(self.advance, 0.5)

    def advance(self, dt):
        try:
            name = next(self.frames)
        except StopIteration:
            self.stop()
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
        yield "menu"
        v.choose(0)
        yield "setup"
        v.arenas()
        yield "arenas"
        v.use_map()
        v.select()
        yield "tanks"
        v.menu()
        v.garage()
        yield "garage"
        v.menu()
        v.settings("home")
        yield "settings"
        v.tab = 1
        yield "controls"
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
