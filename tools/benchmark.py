"""Sample real Kivy frame callbacks over two live, unattended desktop games."""

import os
import statistics
import time

os.environ["NEON_PROFILE"] = ".work/benchmark"
from main import NeonClash
from kivy.clock import Clock
from kivy.core.window import Window
from neon_clash.ai import Bot


class Bench(NeonClash):
    def on_start(self):
        self.view.loop.cancel()
        self.rates = iter((60, 30))
        self.view.audio.focus = False
        self.next_run()
        Clock.schedule_interval(self.measure, 0)

    def next_run(self):
        self.rate = next(self.rates, None)
        if not self.rate:
            self.stop()
            return
        v = self.view
        v.menu()
        v.choose(0)
        v.select()
        v.confirm_kit()
        v.cfg["fps"] = self.rate
        v.game.phase = "live"
        v.game.rules.kind = 1
        v.game.rules.seconds = 180
        actor = Bot(0, 2)
        v.controls.command = lambda m, *args: actor(m)
        self.start = time.perf_counter()
        self.times = []

    def measure(self, dt):
        v = self.view
        before = v.time
        v.frame(dt)
        now = time.perf_counter()
        if v.time != before and now - self.start > 1:
            self.times.append(now)
        if now - self.start > 8:
            delta = [(b - a) * 1000 for a, b in zip(self.times, self.times[1:])]
            print(
                "Kivy",
                Window.size,
                "cap",
                self.rate,
                "frames",
                len(delta),
                "fps",
                round(1000 / statistics.mean(delta), 2),
                "p95_ms",
                round(statistics.quantiles(delta, n=20)[18], 2),
                flush=True,
            )
            self.next_run()


if __name__ == "__main__":
    Bench().run()
