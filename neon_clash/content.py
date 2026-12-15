"""Balance and arena topology. World coordinates are in arena units."""

from typing import NamedTuple

W, H, R = 1000, 520, 17
STEP = 1 / 60
SPAWNS = ((80, 260), (920, 260))
RULES = ("Classic Duel", "Timed Battle", "Survival Duel", "Capture the Flag")
LEVELS = ("Rookie", "Skilled", "Veteran", "Nightmare")
ITEMS = ("Repair", "Boost", "Power", "Shield", "Recharge", "Cloak")
DURATION = (0, 6, 6, 3, 5, 4)
PALETTE = ("42D9FF", "FF536D")
SKINS = (
    "Factory",
    "Glacier",
    "Solar",
    "Violet",
    "Toxic",
    "Ember",
    "Rose",
    "Jade",
    "Chrome",
    "Carbon",
    "Coral",
    "Cobalt",
    "Gold",
    "Frost",
    "Acid",
    "Plasma",
    "Ivory",
    "Copper",
)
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
TRAILS = ("Ion", "Dust", "Prism")
ROUNDS = ("Pulse", "Comet", "Star")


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
    Class("Phantom", "Dash", "Surge along your movement vector.", "Cannon", 90, 204, 22, 0.46, 475, 5),
    Class(
        "Titan",
        "Bulwark",
        "Block incoming damage for 2.4 seconds.",
        "Heavy",
        148,
        131,
        34,
        0.88,
        345,
        12,
    ),
    Class(
        "Viper",
        "Overdrive",
        "Double your fire rate for 2.6 seconds.",
        "Rapid",
        106,
        190,
        14,
        0.23,
        505,
        10,
    ),
    Class(
        "Sentinel",
        "Rail charge",
        "Charge a piercing bolt for 0.55 seconds.",
        "Energy",
        102,
        157,
        28,
        0.75,
        640,
        9,
    ),
    Class(
        "Nova",
        "Shockwave",
        "Blast rivals and crates within 155 units.",
        "Explosive",
        109,
        153,
        24,
        0.76,
        375,
        10,
    ),
    Class(
        "Mirage", "Cloak", "Vanish for 4 seconds or until firing.", "Ricochet", 98, 180, 19, 0.44, 450, 9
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
        "Neon Core",
        "36D4F9",
        "Split the central lane or flank through the docks.",
        [(4, 2, 4, 1), (5, 5, 1, 3), (9, 4, 2, 1), (12, 0, 1, 3), (8, 9, 2, 2)],
        [(7, 6), (11, 8)],
        (260, 380),
    ),
    arena(
        "Cyber Grid",
        "987BFF",
        "Thread shots between staggered pylons.",
        [(4, 1, 2, 2), (4, 5, 2, 2), (4, 9, 2, 2), (9, 2, 1, 3), (9, 7, 1, 3), (12, 4, 1, 1)],
        [(7, 4), (7, 8)],
        (300, 260),
    ),
    arena(
        "The Foundry",
        "FF914E",
        "Furnace vents flash amber before erupting.",
        [(3, 3, 4, 1), (6, 6, 2, 1), (9, 1, 2, 3), (3, 9, 2, 2), (12, 8, 1, 2)],
        [(8, 8), (10, 6)],
        (260, 460),
        ((330, 220, 65), (670, 300, 65)),
    ),
    arena(
        "Frost Circuit",
        "9AE9FF",
        "Blue ice reduces traction across the bends.",
        [(4, 4, 1, 5), (8, 2, 4, 1), (8, 6, 1, 4), (11, 5, 1, 1)],
        [(6, 3), (10, 9)],
        (260, 260),
        ((400, 180, 89), (600, 340, 89)),
    ),
    arena(
        "Reactor Zero",
        "ADFA57",
        "A pulsing central core punishes long stops.",
        [(4, 2, 2, 3), (4, 8, 2, 3), (8, 4, 2, 1), (9, 7, 1, 2), (11, 1, 3, 1)],
        [(7, 6), (12, 3)],
        (280, 380),
        ((500, 260, 99),),
    ),
    arena(
        "Dust Protocol",
        "F4BE75",
        "Long sightlines cut through the ruined outpost.",
        [(3, 9, 4, 1), (6, 2, 1, 4), (9, 8, 3, 1), (11, 3, 1, 2), (1, 2, 2, 1)],
        [(5, 7), (8, 3), (10, 6)],
        (320, 260),
    ),
    arena(
        "Overgrowth",
        "45D6A1",
        "Break through overgrown service courtyards.",
        [(4, 3, 1, 5), (5, 3, 3, 1), (8, 8, 1, 4), (9, 8, 2, 1), (12, 2, 1, 2)],
        [(7, 5), (6, 9), (10, 1)],
        (260, 260),
    ),
    arena(
        "Orbital Station",
        "638EFF",
        "Bank shots around the orbital docking ring.",
        [(5, 1, 1, 3), (5, 9, 1, 3), (8, 5, 1, 3), (10, 3, 5, 1), (2, 4, 2, 1)],
        [(6, 6), (12, 4)],
        (440, 260),
    ),
    arena(
        "Blacksite",
        "D881FF",
        "Use narrow gaps to ambush the opposite lane.",
        [(4, 0, 1, 5), (4, 7, 1, 4), (8, 2, 1, 7), (11, 4, 3, 1), (1, 9, 2, 1)],
        [(6, 6), (10, 9)],
        (260, 420),
    ),
    arena(
        "The Labyrinth",
        "FF6E89",
        "Switch lanes through gaps in the outer maze.",
        [(3, 2, 5, 1), (5, 3, 1, 5), (2, 9, 4, 1), (8, 5, 2, 1), (9, 6, 1, 5), (12, 0, 1, 3)],
        [(7, 8), (11, 4)],
        (300, 180),
    ),
)
