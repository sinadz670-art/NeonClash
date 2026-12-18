"""Record the actual Kivy canvas. Optional desktop-only imageio-ffmpeg."""

import os
import random
import subprocess
import imageio_ffmpeg

os.environ["NEON_PROFILE"] = ".work/preview110"
from main import NeonClash
from kivy.clock import Clock
from neon_clash.ai import Bot


class Preview(NeonClash):
    def on_start(self):
        random.seed(36)
        v = self.view
        v.loop.cancel()
        v.audio.mute()
        v.set_language("en")
        v.menu()
        v.rules.arena = 2
        v.rules.target = 1
        self.i = 0
        self.proc = subprocess.Popen(
            [
                imageio_ffmpeg.get_ffmpeg_exe(),
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-s",
                "1280x720",
                "-r",
                "30",
                "-i",
                "-",
                "-c:v",
                "libx264",
                "-crf",
                "19",
                "-preset",
                "veryfast",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "dist/reforged-preview.mp4",
            ],
            stdin=subprocess.PIPE,
        )
        Clock.schedule_interval(self.tick, 0)

    def start_game(self, mode):
        v = self.view
        v.menu()
        v.choose(mode)
        v.rules.arena = 2 if mode else 0
        v.rules.kind = 0 if mode else 1
        v.select()
        v.pick(4 if mode else 0)
        v.confirm_kit()
        if mode:
            v.pick(3)
            v.confirm_kit()
        v.game.phase = "live"
        pilots = [Bot(p, 2, 23) for p in (0, 1)]
        v.bot = pilots[1]
        v.controls.command = lambda m, p, *args: pilots[p](m)

    def tick(self, dt):
        v = self.view
        for _ in range(3):
            i = self.i
            if i == 78:
                v.garage()
            if i in (121, 164):
                v.pick(2 if i == 121 else 4)
            if i == 204:
                v.menu()
                v.choose(0)
                v.arenas()
            if i == 244:
                v.preview_map(3)
            if i in (285, 675):
                self.start_game(int(i == 675))
            if i > 340 and v.page == "results" and v.since > 2.5 and i < 675:
                self.i = 675
                continue
            if i == 897:
                self.start_game(1)
            if i % 30 == 0:
                print(i, v.page, v.game.uses if v.game else "", flush=True)
            v.frame(1 / 30)
            self.proc.stdin.write(v.export_as_image().texture.pixels)
            self.i += 1
            if (i >= 1020 and v.page == "results" and v.since > 2.2) or i >= 1319:
                self.proc.stdin.close()
                assert self.proc.wait() == 0
                self.stop()
                return


if __name__ == "__main__":
    Preview().run()
