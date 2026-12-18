"""Compose and synthesize short original PCM loops, stingers and effects."""

import wave

import numpy as np

sr = 22050
rng = np.random.default_rng(17)


def save(name, w):
    if name.startswith("shot") or name in {
        "hit",
        "boom",
        "spark",
        "ability",
        "tap",
        "bank",
        "beep",
        "break",
        "shield",
        "arm",
        "win",
        "loss",
        "pickup",
    }:
        t = np.arange(len(w)) / sr
        bass = 48 if name in ("shot1", "boom", "break") else 96 if name.startswith("shot") else 360
        w = w * 0.79 + 0.21 * np.sin(2 * np.pi * (bass * t + 2.3 * (1 - np.exp(-19 * t)))) * np.exp(
            -7 * t
        )
        w += np.pad(w[: -int(0.041 * sr)] * 0.14, (int(0.041 * sr), 0))
    with wave.open("assets/" + name + ".wav", "wb") as f:
        f.setparams((1, 2, sr, 0, "NONE", "NONE"))
        f.writeframes((np.tanh(w) * 25000).astype("<i2").tobytes())


def voice(hz, dur=0.25, fall=0, noise=0, release=5):
    t = np.arange(round(dur * sr)) / sr
    phase = 2 * np.pi * (hz * t + fall * (1 - np.exp(-24 * t)) / 24)
    return (
        (np.sin(phase) + 0.22 * np.sin(phase * 2.01) + noise * rng.normal(size=len(t)))
        * np.minimum(1, t * 280)
        * np.exp(-release * t / dur)
        * np.minimum(1, (dur - t) * 70)
    )


for i in range(6):
    save(
        "shot" + str(i),
        voice(
            [90, 54, 180, 320, 75, 230][i],
            [0.32, 0.51, 0.18, 0.32, 0.45, 0.34][i],
            [300, 190, 400, 1200, 670, 800][i],
            0.22,
        )
        * 0.6,
    )
for name, hz, d, f, n in [
    ("shield", 427, 0.37, 930, 0.08),
    ("hit", 96, 0.22, 110, 0.7),
    ("boom", 43, 0.85, 140, 1),
    ("spark", 430, 0.1, 300, 0.6),
    ("bank", 730, 0.18, 1400, 0.1),
    ("tap", 710, 0.09, -320, 0),
    ("arm", 330, 0.24, -130, 0),
    ("beep", 596, 0.25, 0, 0),
    ("break", 72, 0.45, 200, 0.9),
    ("ability", 610, 0.65, -570, 0.1),
    ("intro", 83, 1.6, 430, 0.04),
]:
    save(name, 0.47 * voice(hz, d, f, n))
for name, notes in [
    ("pickup", [740, 988, 1480]),
    ("win", [293, 440, 587, 739, 880]),
    ("loss", [330, 293, 220, 147]),
]:
    save(
        name,
        np.concatenate([voice(n, 0.085 if name == "pickup" else 0.19, 0, 0, 2) * 0.46 for n in notes]),
    )
t = np.arange(sr) / sr
save(
    "drive",
    0.15 * np.sin(2 * np.pi * 57 * t + np.sin(2 * np.pi * 8 * t))
    + 0.012 * rng.normal(size=sr)
    + 0.056 * np.sin(2 * np.pi * 114 * t) * (1 + 0.5 * np.sin(2 * np.pi * 12 * t)),
)
for mode in ("battle", "menu"):
    beat = 0.5 if mode == "battle" else 0.625
    size = round(32 * beat * sr)
    music = np.zeros(size)

    def add(i, w, level, beat=beat, music=music, size=size):
        start = round(i * beat * sr)
        np.add.at(music, (np.arange(len(w)) + start) % size, w * level)

    for i in range(32):
        root = (73.416, 58.27, 87.31, 65.41)[i // 8]
        if i % 8 == 0:
            for r in (2, 3, 4, 4.75):
                add(i, voice(root * r, beat * 9, 0, 0, 1.6), 0.082)
        add(i, voice(root, beat * 0.85, 24, 0, 2), 0.25)
        if mode == "battle" or i % 2 == 0:
            add(i, voice(48, 0.32, 145), 0.44)
        if i % 4 == 2:
            add(i, voice(185, 0.17, 50, 0.96), 0.12)
        add(i + 0.5, voice(6000, 0.045, 0, 2), 0.038)
        for j in (0, 0.5):
            ratio = (4, 6, 8, 9, 12, 9, 8, 6)[int((i + j) * 2) % 8]
            add(i + j, voice(root * ratio, 0.43, 0, 0, 4), 0.13 if mode == "battle" else 0.078)
            add(i + j + 0.75, voice(root * ratio, 0.6), 0.045)
    save(mode, music)
