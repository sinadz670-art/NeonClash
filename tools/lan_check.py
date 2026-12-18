"""Launch two independent graphical loopback clients and drive both through rematch."""

import os
import subprocess
import sys
from pathlib import Path
from time import monotonic


def check(role):
    os.environ["NEON_PROFILE"] = ".work/ui-" + role
    from main import NeonClash
    from kivy.clock import Clock
    from neon_clash.ai import Bot

    host = role == "host"

    class Client(NeonClash):
        def on_start(self):
            self.start = monotonic()
            self.caps = set()
            v = self.view
            language = ("fa" if host else "en") if os.getenv("REVERSE_LAN") else ("en" if host else "fa")
            v.set_language(language)
            v.menu()
            v.choose(2)
            v.audio.mute()
            if host:
                v.host_setup()
                v.rules.arena = 2
                v.rules.target = 1
                v.rules.seconds = 30
                v.select()
                v.pick(4)
                v.confirm_kit()
            else:
                v.join_setup()
                v.pick(3)
                v.confirm_kit()
                v.connect("127.0.0.1")
            v.ready()
            bot = Bot(v.side, 2, 23)
            self.pilot = bot
            v.controls.command = lambda m, *args: self.pilot(m)
            Clock.schedule_interval(self.verify, 0.04)

        def capture(self, name):
            if name in self.caps:
                return
            self.caps.add(name)
            self.view.draw_scene()
            from neon_clash.i18n import rtl, tr, lookup

            language = self.view.data["language"]
            assert rtl() == (language == "fa") and tr("lobby.title") == lookup(language, "lobby.title")
            self.view.export_to_png(".work/" + role + "-" + name + ".png")

        def verify(self, dt):
            v = self.view
            r = v.room
            # Both automated desktop windows must keep generating commands.
            v.lost = False
            assert monotonic() - self.start < 58, (role, v.page, r.link.status if r else "")
            if "rematch" in self.caps:
                if all(Path(".work/" + name + ".second").exists() for name in ("host", "guest")):
                    self.stop()
                return
            assert r, (v.page, v.message)
            if v.page == "lobby" and all(r.ready) and v.since > 0.55:
                self.capture("lobby")
                if host and v.since > 1.1:
                    r.start()
            if v.page == "play":
                assert r.serial == 1 or "results" in self.caps
                if v.game.elapsed > 3:
                    self.capture("match")
            if v.page == "results" and v.since > 0.6:
                self.capture("results" if r.serial == 1 else "results2")
                m = v.game
                print(role, m.winner, m.score, m.tick, [p.shots for p in m.players], flush=True)
                assert all(p.shots for p in m.players)
                Path(".work/" + role + str(r.serial) + ".result").write_text(
                    str([m.winner, m.score, m.tick, m.uses])
                )
                if r.serial == 1:
                    self.pilot = Bot(v.side, 2, 47)
                    v.rematch()
                else:
                    self.caps.add("rematch")
                    Path(".work/" + role + ".second").write_text(str(r.serial))

    Client().run()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        check(sys.argv[1])
    else:
        for role in ("host", "guest"):
            Path(".work/" + role + ".second").unlink(missing_ok=True)
        children = [
            subprocess.Popen([sys.executable, "-m", "tools.lan_check", r]) for r in ("host", "guest")
        ]
        codes = [child.wait(timeout=65) for child in children]
        assert codes == [0, 0], codes
        for n in (1, 2):
            assert (
                Path(f".work/host{n}.result").read_text() == Path(f".work/guest{n}.result").read_text()
            )
