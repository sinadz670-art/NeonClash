"""Bounded LAN transport. Only worker threads touch sockets."""

from collections import deque
import ipaddress
import secrets
import select
import socket
import sys
import time
from queue import Empty, Full, Queue
from threading import Event, Thread

from .wire import MAX, VERSION, array, check, decode, encode, integer

PORT = 41672
PROBE = b"NEON-CLASH/1?"
OFFER = b"NEON-CLASH/1!"
ERRORS = (ValueError, TypeError, IndexError, KeyError, OverflowError, RecursionError, OSError)


def valid_ip(ip):
    try:
        a = ipaddress.IPv4Address(ip)
        return (a.is_private or a.is_link_local) and not (
            a.is_unspecified or a.is_multicast or a.is_reserved
        )
    except ValueError:
        return False


def put(q, v):
    try:
        q.put_nowait(v)
    except Full:
        try:
            q.get_nowait()
        except Empty:
            pass
        q.put_nowait(v)


def drain(q):
    while True:
        try:
            yield q.get_nowait()
        except Empty:
            return


def addresses():
    candidates = set()
    if hasattr(sys, "getandroidapilevel") or sys.platform == "android":
        try:
            from jnius import autoclass

            net = autoclass("java.net.NetworkInterface").getNetworkInterfaces()
            while net.hasMoreElements():
                ips = net.nextElement().getInetAddresses()
                while ips.hasMoreElements():
                    candidates.add(ips.nextElement().getHostAddress())
        except Exception:
            pass
    try:
        candidates.update(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    # UDP connect selects a local interface without sending a datagram.
    for probe in ("192.168.43.2", "192.168.1.1", "10.0.0.1", "172.20.10.2"):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect((probe, PORT))
                candidates.add(s.getsockname()[0])
        except OSError:
            pass
    return sorted(
        (a for a in candidates if valid_ip(a) and not a.startswith("127.")),
        key=lambda a: (not a.startswith("192.168."), a),
    )


class Link:
    @property
    def status(self):
        """Legacy English diagnostic. Render status_key in the UI."""
        from .i18n import lookup

        return lookup("en", self.status_key)

    def __init__(self, role, ip="", port=PORT):
        self.role = role
        self.ip = ip
        self.port = port
        self.status_key = "net.open" if role == "host" else "net.connecting"
        self.ips = []
        self.found = {}
        self.connected = False
        self.rtt = 0
        self.samples = deque(maxlen=12)
        self.sid = secrets.token_hex(12) if role == "host" else ""
        self.key = secrets.token_hex(16)
        self.owner = None
        self.outbox = Queue(4)
        self.inbox = Queue(24)
        self.stop = Event()
        self.cut = Event()
        self.thread = Thread(target=self.run, daemon=True)
        self.thread.start()

    def close(self):
        self.stop.set()

    def send(self, payload):
        if self.connected:
            put(self.outbox, payload)

    def run(self):
        try:
            if self.role == "find":
                self.find()
            elif self.role == "host":
                self.host()
            else:
                self.join()
        except ERRORS as e:
            self.status_key = "net.denied" if isinstance(e, PermissionError) else "net.error"
        finally:
            self.connected = False

    def find(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
            udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            udp.settimeout(0.2)
            self.status_key = "net.scan"
            last = 0
            while not self.stop.is_set():
                now = time.monotonic()
                if now - last > 1:
                    last = now
                    for ip in ("255.255.255.255", "127.0.0.1"):
                        try:
                            udp.sendto(PROBE, (ip, self.port))
                        except OSError:
                            pass
                    self.found = {k: v for k, v in self.found.items() if now - v < 4}
                try:
                    data, addr = udp.recvfrom(64)
                    if data == OFFER and valid_ip(addr[0]) and len(self.found) < 12:
                        self.found[addr[0]] = now
                except (TimeoutError, ConnectionResetError):
                    # Windows reports a closed UDP probe port via recvfrom.
                    pass

    def host(self):
        with socket.socket() as server, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(("", self.port))
            server.listen(2)
            udp.bind(("", self.port))
            self.status_key = "net.waiting"
            self.ips = addresses()
            refresh = time.monotonic() + 6
            while not self.stop.is_set():
                if time.monotonic() > refresh:
                    self.ips = addresses()
                    refresh = time.monotonic() + 6
                for sock in select.select([udp, server], [], [], 0.12)[0]:
                    if sock is udp:
                        data, addr = udp.recvfrom(64)
                        if data == PROBE and not self.owner:
                            try:
                                udp.sendto(OFFER, addr)
                            except OSError:
                                pass
                        continue
                    conn, addr = server.accept()
                    with conn:
                        if not valid_ip(addr[0]):
                            continue
                        try:
                            self.session(conn, True)
                        except ERRORS:
                            pass
                        self.connected = False
                        if self.status_key != "net.version":
                            self.status_key = "net.dropped" if self.owner else "net.waiting"

    def join(self):
        if not valid_ip(self.ip):
            self.status_key = "net.invalid"
            return
        while not self.stop.is_set():
            try:
                with socket.create_connection((self.ip, self.port), 1.5) as conn:
                    self.session(conn, False)
            except ERRORS as e:
                if isinstance(e, PermissionError):
                    self.status_key = "net.denied"
                    return
                if isinstance(e, TimeoutError):
                    self.status_key = "net.timeout"
                    self.stop.wait(0.8)
                    continue
                if isinstance(e, ValueError):
                    if self.status_key != "net.version":
                        self.status_key = "net.changed"
                    return
            self.connected = False
            if not self.stop.is_set():
                self.status_key = "net.reconnecting" if self.sid else "net.retry"
            self.stop.wait(0.7)

    def session(self, s, host):
        s.settimeout(2)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        if not host:
            s.sendall(encode([VERSION, self.sid, self.key]))
        buf = b""
        deadline = time.monotonic() + 2
        while b"\n" not in buf:
            data = s.recv(512)
            check(data and len(buf) < 512 and time.monotonic() < deadline)
            buf += data
        hello, buf = buf.split(b"\n", 1)
        ver, sid, key = array(decode(hello), 3)
        if ver != VERSION:
            self.status_key = "net.version"
            raise ValueError()
        check(ver == VERSION and type(sid) is str and type(key) is str)
        if host:
            check(
                len(key) == 32
                and ((not self.owner and not sid) or (key == self.owner and sid == self.sid))
            )
            s.sendall(encode([VERSION, self.sid, key]))
            self.owner = key
        else:
            check(len(sid) == 24 and (not self.sid or sid == self.sid) and key == self.key)
            self.sid = sid
        list(drain(self.outbox))
        list(drain(self.inbox))
        self.cut.clear()
        self.connected = True
        self.samples.clear()
        self.status_key = "net.connected"
        sent = rx = 0
        echo = 0
        last = window = time.monotonic()
        ping = 0
        received = 0
        while not self.stop.is_set() and not self.cut.is_set():
            now = time.monotonic()
            if now - last > 4:
                break
            if now - window >= 1:
                received = 0
                window = now
            try:
                msg = self.outbox.get_nowait()
            except Empty:
                msg = None
            if msg is not None or now - ping > 0.4:
                ping = now
                sent += 1
                s.sendall(encode([self.sid, sent, int(now * 1000), echo, msg]))
            if not select.select([s], [], [], 0.008)[0] and b"\n" not in buf:
                continue
            if b"\n" not in buf:
                data = s.recv(MAX)
                if not data:
                    break
                buf += data
                check(len(buf) <= 2 * MAX and (len(buf) <= MAX or b"\n" in buf))
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                received += 1
                check(received <= 100)
                room, n, stamp, ack, obj = array(decode(line), 5)
                check(room == self.sid)
                integer(n)
                integer(stamp, 0, 10**16)
                integer(ack, 0, 10**16)
                if n <= rx:
                    continue
                last = time.monotonic()
                rx = n
                echo = stamp
                if ack:
                    self.rtt = max(1, min(999, int(last * 1000) - ack))
                if ack:
                    self.samples.append(self.rtt)
                if obj == "close":
                    self.status_key = "net.closed"
                    if host:
                        self.owner = None
                    else:
                        self.stop.set()
                    return
                if obj is not None:
                    put(self.inbox, obj)
            if host and self.owner is None:
                break
        if self.stop.is_set():
            try:
                s.sendall(encode([self.sid, sent + 1, 0, echo, "close"]))
                # Drain queued peer traffic before releasing the TCP socket. Closing
                # with unread data can reset the stream and lose the final message.
                s.shutdown(socket.SHUT_WR)
                s.settimeout(0.25)
                end = time.monotonic() + 0.25
                while time.monotonic() < end and s.recv(MAX):
                    pass
            except OSError:
                pass
