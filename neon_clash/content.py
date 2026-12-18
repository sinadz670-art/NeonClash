"""Balance and arena topology. World coordinates are in arena units."""

from typing import NamedTuple

W, H, R = 1000, 520, 17
STEP = 1 / 60
SPAWNS = ((80, 260), (920, 260))
RULES = tuple(f"rule.{i}" for i in range(4))
LEVELS = tuple(f"difficulty.{i}" for i in range(4))
ITEMS = tuple(f"item.{i}" for i in range(6))
DURATION = (0, 6, 6, 3, 5, 4)
PALETTE = ("42D9FF", "FF536D")
SKINS = tuple(f"skin.{i}" for i in range(18))
PAINT = (
    "FFFFFF",
    "80FBFF",
    "FFD156",
    "B797FF",
    "98F756",
    "FC6E38",
    "FF97D2",
    "28D6B4",
    "A3BBD0",
    "536882",
    "FF7361",
    "5182FF",
    "EEAC3D",
    "CEF2FF",
    "E3FF55",
    "F944FF",
    "FFEFD3",
    "CB8352",
)
TRAILS = tuple(f"trail.{i}" for i in range(3))
ROUNDS = tuple(f"shot.{i}" for i in range(3))


class Class(NamedTuple):
    name: str
    ability: str
    summary: str
    weapon: str
    hp: int
    speed: int
    damage: int
    delay: float
    velocity: int
    recharge: int


FLEET = (
    Class(
        "fleet.0.name", "fleet.0.ability", "fleet.0.summary", "fleet.0.weapon", 90, 204, 22, 0.46, 475, 5
    ),
    Class(
        "fleet.1.name",
        "fleet.1.ability",
        "fleet.1.summary",
        "fleet.1.weapon",
        148,
        131,
        34,
        0.88,
        345,
        12,
    ),
    Class(
        "fleet.2.name",
        "fleet.2.ability",
        "fleet.2.summary",
        "fleet.2.weapon",
        106,
        190,
        14,
        0.265,
        505,
        10,
    ),
    Class(
        "fleet.3.name",
        "fleet.3.ability",
        "fleet.3.summary",
        "fleet.3.weapon",
        102,
        157,
        28,
        0.69,
        640,
        9,
    ),
    Class(
        "fleet.4.name",
        "fleet.4.ability",
        "fleet.4.summary",
        "fleet.4.weapon",
        109,
        153,
        24,
        0.69,
        375,
        10,
    ),
    Class(
        "fleet.5.name", "fleet.5.ability", "fleet.5.summary", "fleet.5.weapon", 98, 180, 19, 0.44, 450, 9
    ),
)


class Arena(NamedTuple):
    name: str
    tint: str
    info: str
    blocks: tuple
    crates: tuple
    pads: tuple
    zones: tuple


def arena(name, tint, info, blocks, crates, pad, zones=()):
    def mirror(rows):
        return tuple(dict.fromkeys(rows + [(25 - x - w, 13 - y - h, w, h) for x, y, w, h in rows]))

    walls = tuple((x * 40, y * 40, w * 40, h * 40) for x, y, w, h in mirror(blocks))
    boxes = tuple((x * 40, y * 40, 40, 40) for x, y, w, h in mirror([(x, y, 1, 1) for x, y in crates]))
    return Arena(name, tint, info, walls, boxes, (pad, (W - pad[0], H - pad[1]), (500, 260)), zones)


MAPS = (
    arena(
        "map.0.name",
        "36D4F9",
        "map.0.info",
        [(4, 2, 4, 1), (5, 5, 1, 3), (9, 4, 2, 1), (12, 0, 1, 3), (8, 9, 2, 2)],
        [(7, 6), (11, 8)],
        (260, 380),
    ),
    arena(
        "map.1.name",
        "987BFF",
        "map.1.info",
        [(4, 1, 2, 2), (4, 5, 2, 2), (4, 9, 2, 2), (9, 2, 1, 3), (9, 7, 1, 3), (12, 4, 1, 1)],
        [(7, 4), (7, 8)],
        (300, 260),
    ),
    arena(
        "map.2.name",
        "FF914E",
        "map.2.info",
        [(3, 3, 4, 1), (6, 6, 2, 1), (9, 1, 2, 3), (3, 9, 2, 2), (12, 8, 1, 2)],
        [(8, 8), (10, 6)],
        (260, 460),
        ((330, 220, 65), (670, 300, 65)),
    ),
    arena(
        "map.3.name",
        "9AE9FF",
        "map.3.info",
        [(4, 4, 1, 5), (8, 2, 4, 1), (8, 6, 1, 4), (11, 5, 1, 1)],
        [(6, 3), (10, 9)],
        (260, 260),
        ((400, 180, 89), (600, 340, 89)),
    ),
    arena(
        "map.4.name",
        "ADFA57",
        "map.4.info",
        [(4, 2, 2, 3), (4, 8, 2, 3), (8, 4, 2, 1), (9, 7, 1, 2), (11, 1, 3, 1)],
        [(7, 6), (12, 3)],
        (280, 380),
        ((500, 260, 99),),
    ),
    arena(
        "map.5.name",
        "F4BE75",
        "map.5.info",
        [(3, 9, 4, 1), (6, 2, 1, 4), (9, 8, 3, 1), (11, 3, 1, 2), (1, 2, 2, 1)],
        [(5, 7), (8, 3), (10, 6)],
        (320, 260),
    ),
    arena(
        "map.6.name",
        "45D6A1",
        "map.6.info",
        [(4, 3, 1, 5), (5, 3, 3, 1), (8, 8, 1, 4), (9, 8, 2, 1), (12, 2, 1, 2)],
        [(7, 5), (6, 9), (10, 1)],
        (260, 260),
    ),
    arena(
        "map.7.name",
        "638EFF",
        "map.7.info",
        [(5, 1, 1, 3), (5, 9, 1, 3), (8, 5, 1, 3), (10, 3, 5, 1), (2, 4, 2, 1)],
        [(6, 6), (12, 4)],
        (440, 260),
    ),
    arena(
        "map.8.name",
        "D881FF",
        "map.8.info",
        [(4, 0, 1, 5), (4, 7, 1, 4), (8, 2, 1, 7), (11, 4, 3, 1), (1, 9, 2, 1)],
        [(6, 6), (10, 9)],
        (260, 420),
    ),
    arena(
        "map.9.name",
        "FF6E89",
        "map.9.info",
        [(3, 2, 5, 1), (5, 3, 1, 5), (2, 9, 4, 1), (8, 5, 2, 1), (9, 6, 1, 5), (12, 0, 1, 3)],
        [(7, 8), (11, 4)],
        (300, 180),
    ),
)
