import multiprocessing as mp
import socket
import time

import pytest

from neon_clash.ai import Bot
from neon_clash.game import Command, Match, Rules
from neon_clash.lan import Link, valid_ip
from neon_clash.room import Room
from neon_clash.wire import MAX, VERSION, decode, encode, load_snapshot, parse_input, row, snapshot


def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait(fn, limit=4):
    deadline = time.monotonic() + limit
    while time.monotonic() < deadline:
        if fn():
            return True
        time.sleep(0.015)
    return False


def test_local_scope_and_size():
    assert valid_ip("192.168.43.1") and valid_ip("127.0.0.1")
    for s in ("0.0.0.0", "1.1.1.1", "example.com", "255.255.255.255", "::1"):
        assert not valid_ip(s)
    with pytest.raises(ValueError):
        encode("x" * MAX)
    with pytest.raises(ValueError):
        decode(b" " * MAX + b"[]")


@pytest.mark.parametrize(
    "bad",
    [
        [2, 0, 0, 0, True, True, True],
        [0, 1, float("nan"), 0, True, True, True],
        [0, 0, 1, 0, 1, 0, 0],
        {},
        [],
    ],
)
def test_invalid_input(bad):
    with pytest.raises(ValueError):
        parse_input(bad)


def test_dropped_duplicate_delayed_and_reordered_snapshots():
    src = Match(Rules())
    dst = Match(Rules())
    frames = []
    for i in range(240):
        src.step([Command(y=1), Command(x=-1)])
        if i % 10 == 9:
            frames.append(encode(snapshot(src, src.events)))
    for idx in [0, 2, 18, 21]:
        assert load_snapshot(dst, decode(frames[idx]))
    assert not load_snapshot(dst, decode(frames[21]))
    time.sleep(0.045)
    assert not load_snapshot(dst, decode(frames[19]))
    assert load_snapshot(dst, decode(frames[-1]))
    assert (
        dst.score == src.score
        and dst.tick == src.tick
        and dst.players[0].y == pytest.approx(src.players[0].y, abs=0.001)
    )
    bad = decode(frames[-1])
    bad[0] += 1
    bad[12][1][1] = 1000
    with pytest.raises(ValueError):
        load_snapshot(dst, bad)
    assert dst.tick == src.tick and dst.players[1].kind == src.players[1].kind


def test_host_authority_and_stale_input():
    r = Room(True, port=port())
    try:
        r.game = Match(Rules())
        r.serial = 1
        state = snapshot(r.game, [])
        with pytest.raises(ValueError):
            r.receive([1, 1, [0] * 4, True, {"score": [20, 0]}])
        r.receive([1, 4, [4, 0, 0, 0], True, row(Command(x=1))])
        r.receive([1, 3, [3, 0, 0, 0], True, row(Command(x=-1))])
        assert r.remote.x == 1 and r.ack == 4 and r.kits[1][0] == 0 and snapshot(r.game, []) == state
    finally:
        r.close()
        r.link.thread.join(3)
    assert not r.link.thread.is_alive()


def test_discovery_and_incompatible_version():
    p = port()
    host = Link("host", port=p)
    finder = Link("find", port=p)
    try:
        assert wait(lambda: "127.0.0.1" in finder.found), host.status
        with socket.create_connection(("127.0.0.1", p), 2) as conn:
            conn.sendall(encode([VERSION + 1, "", "k" * 32]))
            assert conn.recv(1) == b""
        assert not host.connected and not host.owner
    finally:
        for link in (finder, host):
            link.close()
            link.thread.join(3)
    assert not finder.thread.is_alive() and not host.thread.is_alive()


def guest_worker(p, queue):
    guest = Room(False, "127.0.0.1", loadout=[2, 0, 0, 0], port=p)
    guest.ready[1] = True
    last_game = None
    seen = 0
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            game = guest.game
            if game is not last_game:
                bot = Bot(1, 2)
                last_game = game
            cmd = bot(game) if game else Command()
            # Exercise firing across the link even before line of sight opens.
            if game and game.phase == "live" and game.elapsed < 1.5:
                cmd = Command(-1, 0, -1, 0, True)
            guest.update(0.01, cmd)
            game = guest.game
            if game and game.phase == "done" and seen != guest.serial:
                seen = guest.serial
                queue.put(
                    (seen, game.winner, game.score, game.tick, game.players[1].shots, guest.link.sid)
                )
                guest.ready[1] = True
            if seen == 2 and guest.link.status == "Room closed":
                break
            time.sleep(0.009)
    finally:
        guest.close()
        guest.link.thread.join(3)


def test_two_process_match_reconnect_and_rematch():
    p = port()
    ctx = mp.get_context("spawn")
    queue = ctx.Queue()
    host = Room(True, rules=Rules(0, 0, 1, 30, True, 2, 45), port=p)
    proc = ctx.Process(target=guest_worker, args=(p, queue))
    proc.start()
    try:
        host.ready[0] = True
        deadline = time.monotonic() + 19
        done = 0
        cut = False
        dropped = False
        while time.monotonic() < deadline:
            host.update(0.01, Command())
            if all(host.ready) and host.link.connected:
                host.start()
                bot = Bot(0, 1)
            game = host.game
            if game and host.running and game.phase != "done":
                for _ in range(6):
                    cmd = Command(1, 0, 1, 0, True) if game.elapsed < 1.5 else bot(game)
                    host.step(cmd)
                if not cut and game.tick > 225:
                    key = host.link.owner
                    cut = True
                    host.link.cut.set()
                    dropped = wait(lambda: not host.link.connected, 0.55)
                    assert wait(lambda: host.link.connected, 4) and host.link.owner == key
            if game and game.phase == "done" and done != host.serial:
                done = host.serial
                host.update(0.05, Command())
                result = queue.get(timeout=4)
                assert result == (
                    done,
                    game.winner,
                    game.score,
                    game.tick,
                    game.players[1].shots,
                    host.link.sid,
                )
                assert game.players[1].shots > 0 and game.players[0].shots > 0
                if done == 2:
                    break
                host.ready[0] = True
            time.sleep(0.009)
        assert done == 2 and cut and dropped
    finally:
        host.close()
        host.link.thread.join(3)
        proc.join(4)
        if proc.is_alive():
            proc.terminate()
            proc.join(2)
    assert proc.exitcode == 0 and not host.link.thread.is_alive()
