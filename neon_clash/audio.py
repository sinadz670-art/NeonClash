from time import monotonic

from kivy.core.audio import SoundLoader
from kivy.utils import platform


class Audio:
    def __init__(self):
        self.cache = {}
        self.times = {}
        self.loop = None
        self.focus = True
        self.config = {}

    def play(self, name, loop=False):
        if not self.focus or not self.config:
            return
        now = monotonic()
        if now - self.times.get(name, -1) < 0.075:
            return
        self.times[name] = now
        if name not in self.cache:
            if name not in (
                "menu",
                "battle",
                "intro",
                "tap",
                "arm",
                "hit",
                "shield",
                "spark",
                "boom",
                "beep",
                "break",
                "drive",
                "bank",
                "ability",
                "pickup",
                "win",
                "loss",
                *("shot" + str(i) for i in range(6)),
            ):
                return
            self.cache[name] = SoundLoader.load("assets/" + name + ".wav")
        s = self.cache[name]
        if s:
            s.loop = loop
            s.volume = 0 if loop else self.volume(name) * (0.9 + 0.09 * (now % 1))
            if s.state != "play" or not loop:
                s.play()

    def volume(self, n):
        return (
            self.config["master"]
            * self.config["music" if n in ("menu", "battle") else "effects"]
            / 10000
        )

    def update(self, config, track, drive=False):
        self.config = config
        for name in ("drive", "menu", "battle"):
            s = self.cache.get(name)
            if (name == track or (name == "drive" and drive)) and self.focus:
                if not s or s.state != "play":
                    self.play(name, True)
                else:
                    s.volume = min(self.volume(name), s.volume + 0.032)
            elif s and s.state == "play":
                s.volume = max(0, s.volume - 0.04)
                if s.volume < 0.001:
                    s.stop()

    def mute(self):
        self.focus = False
        for s in self.cache.values():
            if s:
                s.stop()

    def buzz(self):
        if platform == "android" and self.config["vibration"]:
            try:
                from jnius import autoclass

                activity = autoclass("org.kivy.android.PythonActivity").mActivity
                activity.getSystemService("vibrator").vibrate(24)
            except Exception:
                pass


if platform == "android":
    from jnius import PythonJavaClass, autoclass, java_method

    class Focus(PythonJavaClass):
        __javainterfaces__ = ["android/media/AudioManager$OnAudioFocusChangeListener"]
        __javacontext__ = "app"

        def __init__(self, audio):
            super().__init__()
            self.audio = audio
            self.manager = autoclass("org.kivy.android.PythonActivity").mActivity.getSystemService(
                "audio"
            )

        @java_method("(I)V")
        def onAudioFocusChange(self, value):
            from kivy.clock import Clock

            Clock.schedule_once(lambda dt: self.change(value > 0))

        def change(self, ok):
            if ok:
                self.audio.focus = True
            else:
                self.audio.mute()

        def resume(self):
            self.change(self.manager.requestAudioFocus(self, 3, 1) == 1)

        def release(self):
            self.manager.abandonAudioFocus(self)
            self.audio.mute()
