import os

os.environ.setdefault("KIVY_NO_ARGS", "1")
os.environ.setdefault("KIVY_AUDIO", "sdl2")
from kivy.config import Config
from kivy.utils import platform

Config.set("graphics", "maxfps", "60")
Config.set("kivy", "exit_on_escape", "0")
if platform != "android":
    Config.set("graphics", "width", os.getenv("NEON_WIDTH", "1280"))
    Config.set("graphics", "height", os.getenv("NEON_HEIGHT", "720"))
    Config.set("input", "mouse", "mouse,disable_multitouch")
from neon_clash.app import NeonClash

if __name__ == "__main__":
    NeonClash().run()
