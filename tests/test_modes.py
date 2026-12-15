"""All arenas use the same world data under each controller and LAN replay."""

import pytest
from neon_clash.game import Match, Rules, Command
from neon_clash.ai import Bot
from neon_clash.physics import clear
from neon_clash.wire import encode, decode, snapshot, load_snapshot, parse_input, row


@pytest.mark.parametrize("arena", range(10))
def test_mode_consistency(arena):
    rules = Rules(arena=arena, kind=arena % 4, seed=arena + 8)
    solo, shared, authority, guest = (Match(rules, (arena % 6, (arena + 3) % 6)) for _ in range(4))
    bot = Bot(1, arena % 4)
    for i in range(530):
        p = Command(x=int(i < 380), y=int(i >= 380), ax=1, fire=True, special=i == 235, mine=i == 290)
        q = bot(solo)
        solo.step([p, q])
        shared.step([p, q])
        authority.step([p, parse_input(decode(encode(row(q))))])
        if i % 8 == 0 or i == 529:
            load_snapshot(guest, decode(encode(snapshot(authority, authority.events))))
            assert guest.tick == authority.tick
            assert guest.score == authority.score
            assert guest.players[0].pos == pytest.approx(authority.players[0].pos, abs=0.001)
            assert guest.players[1].hp == authority.players[1].hp
            assert guest.crates == authority.crates
        for m in (solo, shared, authority):
            assert all(clear(t.x, t.y, m.boxes) for t in m.players)
    assert solo.players[0].shots > 0
    assert snapshot(solo, []) == snapshot(shared, [])
