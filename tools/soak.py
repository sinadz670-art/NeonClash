"""Accelerated Windows Kivy lifecycle and working-set probe, separate QA profile."""

import ctypes
import os
import gc
import random

os.environ["NEON_PROFILE"] = ".work/soak"
from main import NeonClash
from kivy.clock import Clock
from neon_clash.ai import Bot


def mib():
    buf = (ctypes.c_size_t * 12)()
    assert ctypes.windll.psapi.GetProcessMemoryInfo(
        ctypes.c_void_p(-1), ctypes.byref(buf), ctypes.sizeof(buf)
    )
    return round(buf[2] / 1048576, 1)


class Soak(NeonClash):
    def on_start(self):
        self.view.loop.cancel()
        self.view.audio.mute()
        self.index = 0
        self.elapsed = 0
        random.seed(28)
        Clock.schedule_interval(self.run_cycle, 0)

    def run_cycle(self, dt):
        v = self.view
        if self.index % 40 == 0:
            gc.collect()
            print(
                "cycle",
                self.index // 40,
                "MiB",
                mib(),
                "simulation seconds",
                round(self.elapsed, 2),
                flush=True,
            )
            if self.index == 1200:
                self.stop()
                return
            v.menu()
            v.draw_scene()
            v.rules.arena = self.index // 40 % 10
            v.rules.kind = 1
            v.rules.seconds = 90
            v.quick()
            v.game.phase = "live"
            actor = Bot(0, 2, 20)
            v.controls.command = lambda m, *args: actor(m)
        for _ in range(5):
            v.frame(0.1)
            self.elapsed += 0.1
        self.index += 1


if __name__ == "__main__":
    Soak().run()
