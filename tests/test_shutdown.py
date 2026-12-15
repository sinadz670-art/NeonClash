"""The final control frame must survive concurrent outbound traffic."""

import socket
import time
import pytest
from neon_clash.lan import Link


@pytest.mark.parametrize("initiator", ["host", "guest"])
def test_clean_close_during_traffic(initiator):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    host = Link("host", port=port)
    guest = Link("guest", "127.0.0.1", port)
    try:
        end = time.monotonic() + 4
        while not (guest.connected and host.connected) and time.monotonic() < end:
            time.sleep(0.01)
        assert guest.connected and host.connected
        for _ in range(4):
            guest.send([1] * 256)
            host.send([2] * 256)
        (host if initiator == "host" else guest).close()
        end = time.monotonic() + 3
        while time.monotonic() < end:
            if initiator == "host" and guest.status == "Room closed":
                break
            if initiator == "guest" and not host.owner and not host.connected:
                break
            time.sleep(0.01)
        if initiator == "host":
            assert guest.status == "Room closed"
        else:
            assert not host.owner and not host.connected
    finally:
        host.close()
        guest.close()
        for link in (host, guest):
            link.thread.join(3)
    assert not host.thread.is_alive() and not guest.thread.is_alive()
