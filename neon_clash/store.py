"""Validated, versioned local profile with a previous-good copy."""

import json
import os
from pathlib import Path

MODES = tuple(f"mode.{i}" for i in range(3))
DEFAULTS = dict(
    master=80,
    music=45,
    effects=80,
    vibration=1,
    shake=1,
    particles=2,
    quality=1,
    fps=60,
    sensitivity=100,
    size=100,
    orientation=0,
    motion=0,
    dead=15,
    assist=1,
    floating=0,
    opacity=90,
    auto=1,
    lefty=0,
    second=100,
    flash=0,
    hud=100,
)
OPTIONS = dict(
    master=range(0, 101, 10),
    music=range(0, 101, 5),
    effects=range(0, 101, 10),
    particles=(0, 1, 2),
    fps=(30, 60),
    quality=(0, 2, 1),
    opacity=(40, 55, 70, 80, 90, 100),
    second=(60, 80, 100, 120, 140),
    hud=(100, 110, 120),
    sensitivity=(60, 80, 100, 120, 140),
    size=(80, 90, 100, 110, 120),
    dead=(5, 10, 15, 20, 25),
)
BADGES = tuple(f"badge.{i}" for i in range(6))


def count(v, cap=10**9):
    return v if type(v) is int and 0 <= v <= cap else 0


def profile(data):
    if type(data) != dict:
        raise ValueError()
    version = data.get("version", 1)
    if version not in (1, 2):
        raise ValueError()
    if version == 1:
        data["xp"] = data.get("experience", data.get("xp", 0))
    config = data.get("settings", {})
    settings = DEFAULTS.copy()
    if isinstance(config, dict):
        for k in DEFAULTS:
            if type(config.get(k)) is int and config[k] in OPTIONS.get(k, (0, 1)):
                settings[k] = config[k]
    stats = []
    for i in range(3):
        old = data.get("stats")
        s = old[i] if type(old) is list and len(old) > i and type(old[i]) is dict else {}
        totals = {
            k: count(s.get(k)) for k in ("matches", "wins", "losses", "hits", "shots", "best", "items")
        }
        tanks = s.get("tanks")
        totals["tanks"] = (
            [count(v) for v in tanks] if type(tanks) is list and len(tanks) == 6 else [0] * 6
        )
        stats.append(totals)
    kit = data.get("kit")
    if type(kit) != list or len(kit) != 4:
        kit = [0] * 4
    kit = [count(v, cap) for v, cap in zip(kit, (5, 17, 2, 2))]
    history = []
    if type(data.get("history")) is list:
        for line in data["history"][:40]:
            if (
                type(line) == list
                and len(line) == 6
                and all(
                    type(n) is int and 0 <= n <= limit for n, limit in zip(line, (2, 9, 5, 2, 999, 999))
                )
            ):
                history.append(line)
    xp = count(data.get("xp"))
    if cost(kit) > xp:
        kit[1:] = [0] * 3
    language = data.get("language")
    return dict(
        version=2,
        language=language if language in ("fa", "en") else None,
        settings=settings,
        recent=[count(v, c) for v, c in zip(data["recent"], (9, 3, 2, 1))]
        if type(data.get("recent")) is list and len(data["recent"]) == 4
        else [0, 1, 0, 0],
        layouts={
            k: v
            for k, v in data.get("layouts", {}).items()
            if k in ("solo", "shared")
            and type(v) is list
            and len(v) == 4
            and all(
                type(pair) is list
                and len(pair) == 2
                and all(type(x) is int and abs(x) <= 1280 for x in pair)
                for pair in v
            )
        }
        if type(data.get("layouts")) is dict
        else {},
        xp=xp,
        kit=kit,
        stats=stats,
        history=history,
    )


def cost(kit):
    return max(0, (kit[1] - 2) * 45, kit[2] * 100, kit[3] * 120)


class Store:
    def __init__(self, folder):
        self.root = Path(folder)
        self.root.mkdir(exist_ok=True, parents=True)
        self.path = self.root / "pilot.json"
        self.previous = self.root / "previous.json"
        self.data = self.read(self.path) or self.read(self.previous) or profile({})

    def read(self, path):
        try:
            if path.stat().st_size > 262144:
                return None
            return profile(json.loads(path.read_text("utf8")))
        except (OSError, ValueError, TypeError, RecursionError):
            return None

    def write(self, path):
        tmp = path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf8") as f:
            json.dump(self.data, f, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)

    def save(self):
        try:
            if self.read(self.path):
                # Copy instead of renaming the current file before commit.
                tmp = self.previous.with_suffix(".tmp")
                tmp.write_bytes(self.path.read_bytes())
                os.replace(tmp, self.previous)
            self.write(self.path)
            if not self.previous.exists():
                self.write(self.previous)
            return True
        except OSError:
            return False

    def backup(self, restore=False):
        path = self.root / "backup.json"
        if restore:
            saved = self.read(path)
            if not saved:
                return False
            saved["language"] = self.data["language"] or saved["language"]
            self.data = saved
            return self.save()
        try:
            self.write(path)
            return True
        except OSError:
            return False

    @property
    def badges(self):
        a = self.data["stats"]
        return (
            any(s["matches"] for s in a),
            any(s["wins"] for s in a),
            any(s["hits"] >= 10 and s["hits"] * 2 >= s["shots"] for s in a),
            sum(s["items"] for s in a) >= 10,
            sum(s["matches"] for s in a) >= 20,
            bool(a[2]["matches"]),
        )

    def record(self, m, mode, index):
        if m.phase != "done":
            return 0
        t = m.players[index]
        s = self.data["stats"][mode]
        result = 2 if m.winner < 0 else int(m.winner != index)
        s["matches"] += 1
        s["wins"] += result == 0
        s["losses"] += result == 1
        s["shots"] += t.shots
        s["hits"] += t.hits
        s["best"] = max(s["best"], t.damage)
        s["items"] += t.collected
        s["tanks"][t.kind] += 1
        xp = (25 + 20 * (result == 0) + min(20, t.damage // 10)) if m.elapsed >= 4 else 0
        self.data["xp"] += xp
        self.data["history"] = (
            [[mode, m.rules.arena, t.kind, result, m.score[index], m.score[1 - index]]]
            + self.data["history"]
        )[:40]
        return xp
