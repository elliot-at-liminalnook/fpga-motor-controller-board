"""The last step to a real adapter: the maker's own serial device behind the same link the simulator uses. SPDX-License-Identifier: MIT

Nothing here was used with hardware. open_adapter() is the ONLY function that could open a port; it asks ladder.py first.
The tests run the maker's serial code against TextRobot, a simulated robot that speaks the adapter's text protocol."""
import asyncio, json
from pathlib import Path
from ..interface.core import Frame
from ..interface.live import LiveLink, WallClock, m
from . import ladder


class AdapterLink(LiveLink):
    """interface.live.LiveLink, but the devices are made INSIDE its event loop. The maker's serial class needs a running loop
    when it is created (posix_aioserial.py:50-52), so a device made beforehand raises 'no running event loop'."""
    def __init__(self, makers, clock):
        self.clock, self.loop = clock, asyncio.new_event_loop()
        async def go(): return m.Transport([f() for f in makers])
        self.tr = self.loop.run_until_complete(go()); self.dev = self.tr.devices()
    def close(self):
        async def rest(): self.tr.close(); await asyncio.sleep(0); await asyncio.sleep(0)       # lets the maker's reader task end
        self.loop.run_until_complete(rest()); self.loop.close()


def open_adapter(paths, state_file, *, device=None, clock=None):
    """paths[i] is bus i of joints.toml. Refuses unless ladder.py lets the first real joint start, with the owner's words on file."""
    ladder.start("stock", json.loads(Path(state_file).read_text()))
    from moteus.fdcanusb_device import FdcanusbDevice
    make = device or FdcanusbDevice; return AdapterLink([lambda p=p: make(p) for p in paths], clock or WallClock())


class TextRobot:
    """The far end of a fake cable: reads 'can send ID DATA FLAGS', answers OK, and reports replies as 'rcv ID DATA FLAGS'."""
    def __init__(self, world, sock, port=0, checksum=False): self.w, self.s, self.port, self.sum, self.buf, self.lines = world, sock, port, checksum, b"", []; sock.setblocking(False); asyncio.get_running_loop().add_reader(sock.fileno(), self._in)
    def _out(self, line):
        from moteus.fdcanusb_device import _append_checksum
        self.s.send((_append_checksum(line) if self.sum else line) + b"\n")
    def _in(self):
        try: self.buf += self.s.recv(65536)
        except BlockingIOError: return
        *full, self.buf = self.buf.split(b"\n")
        for l in full:
            self.lines.append(l); f = l.split()
            if f[:2] != [b"can", b"send"] or b"F" not in f[4] or self.sum != (len(f) == 6): self._out(b"ERR unknown command"); continue
            i = int(f[2], 16); self.w.send([Frame("canfd", bytes.fromhex(f[3].decode()), i, bool(i & 0x8000), self.port)]); self._out(b"OK")
    def deliver(self, f): self._out(f"rcv {f.id:04x} {f.data.hex().upper()} {'E' if f.id > 0x7ff else 'e'} B F".encode())


class TextClock:
    """Simulated time. After each step it gives the maker's reader task time to take in the text."""
    def __init__(self, world): self.w, self.far = world, {}
    def now(self): return self.w.t
    async def wait_until(self, t):
        self.w.advance(t); n = 0
        for _, f in self.w.poll(): self.far[f.port].deliver(f); n += 1
        for _ in range(6 + 4 * n): await asyncio.sleep(0)
