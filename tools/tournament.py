import sys
from collections import Counter
from time import perf_counter

from neon_clash.i18n import tr
from neon_clash.ai import Bot
from neon_clash.game import Match, Rules


def run(count):
    start = perf_counter()
    ticks = 0
    wins = Counter()
    draws = 0
    for i in range(count):
        first = i // 10 % 6
        kinds = (first, (first + 1 + i // 60 % 5) % 6)
        m = Match(Rules(i % 10, 0, 1, 45, True, 2, i + 1), kinds)
        bots = [Bot(j, 2, i + 2) for j in range(2)]
        while m.phase != "done" and m.tick < 4000:
            m.step([b(m) for b in bots])
        assert m.phase == "done"
        ticks += m.tick
        if m.winner < 0:
            draws += 1
        else:
            wins[kinds[m.winner]] += 1
        print(
            i,
            tr(m.map.name),
            kinds,
            m.score,
            round(m.elapsed, 2),
            [t.damage for t in m.players],
            [b.escapes for b in bots],
            flush=True,
        )
    print(ticks, "ticks", round(perf_counter() - start, 3), "seconds", wins, "draws", draws)


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
