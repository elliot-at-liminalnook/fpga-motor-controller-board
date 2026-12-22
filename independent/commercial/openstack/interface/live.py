"""Links: what bot talks to. The hardware one uses the maker's Python library, so only the transport changes later. SPDX-License-Identifier: MIT

    simulation            SimLink(world)
    hardware, rehearsed   LiveLink(moteus.Transport([Memory(world)]), Memory clock)      no port, no device
    hardware, later       path/live.py: the same link with the maker's serial device, made inside its event loop, and WallClock()

This file opens no device and offers no function that does. Doing so is the owner's decision (SPEC section 7, stage 4)."""
import asyncio, time
from pathlib import Path
from .core import Frame
from .drive import library, pad

m = library()
from moteus.transport_device import Frame as Wire, TransportDevice      # noqa: E402  the maker's own classes
from moteus.command import Command as Order                             # noqa: E402
MARK = object()                                                         # private: only a simulated link carries it (SPEC 4.5)


class SimLink:
    """Four calls and nothing else to hold on to: the world stays out of a script's reach."""
    __slots__ = ("now", "send", "poll", "wait_until", "mark")
    def __init__(self, world): self.now, self.send, self.poll, self.wait_until, self.mark = (lambda: world.t), world.send, world.poll, world.advance, MARK


class Memory(TransportDevice):
    """A maker's transport device with a simulated robot instead of a cable. It passes frames and does not tell anyone what is behind it."""
    def __init__(self, world, port=0): super().__init__(max_buffer_size=1000); self._w, self._port, self._out = world, port, []
    def empty_bus_tx_safe(self): return True
    async def send_frame(self, f):
        assert f.is_fd and f.bitrate_switch and f.is_extended_id == (f.arbitration_id > 0x7ff) and len(pad(f.data)) == len(f.data)
        self._w.send([Frame("canfd", bytes(f.data), f.arbitration_id, bool(f.arbitration_id & 0x8000), self._port)])
    async def deliver(self, f): await self._handle_received_frame(Wire(arbitration_id=f.id, data=f.data, dlc=len(f.data), is_extended_id=f.id > 0x7ff, is_fd=True, bitrate_switch=True, channel=self))


class MemoryClock:
    """Simulated time for Memory devices. Also hands arrived frames to the maker's receive queue, as a driver thread would."""
    def __init__(self, world, devices, late=lambda t: 0.): self.w, self.d, self.late = world, {d._port: d for d in devices}, late
    def now(self): return self.w.t
    async def wait_until(self, t):
        self.w.advance(t + self.late(t))                                # late: a computer that wakes up late, for tests
        for _, f in self.w.poll(): await self.d[f.port].deliver(f)


class WallClock:
    """Real time. Used by path/realtime.py against a simulated robot. Untried with hardware."""
    def now(self): return time.monotonic()
    async def wait_until(self, t): await asyncio.sleep(max(0., t - time.monotonic()))


class LiveLink:
    """Works with any moteus.Transport. devices[i] is bus i of joints.toml. A frame's time is when this program read it."""
    def __init__(self, transport, clock): self.tr, self.clock, self.dev, self.loop = transport, clock, transport.devices(), asyncio.new_event_loop()
    def now(self): return self.clock.now()
    def send(self, frames):
        async def go():
            for f in frames:
                c = Order(); c.raw = True; c.arbitration_id, c.data, c.channel = f.id, f.data, self.dev[f.port]; c.destination, c.source, c.reply_required = f.id & 0x7f, f.id >> 8 & 0x7f, f.reply
                await self.tr.write(c)
        self.loop.run_until_complete(go())
    def poll(self):
        async def go():
            out = []
            for i, d in enumerate(self.dev):
                while True:
                    task = asyncio.ensure_future(self.tr.read(d)); await asyncio.sleep(0)
                    if not task.done(): await asyncio.sleep(0)
                    if not task.done():
                        task.cancel()
                        try: await task
                        except asyncio.CancelledError: break
                    f = task.result(); out.append((self.now(), Frame("canfd", bytes(f.data), f.arbitration_id, False, i)))
            return out
        return self.loop.run_until_complete(go())
    def wait_until(self, t): self.loop.run_until_complete(self.clock.wait_until(t))
    def close(self): self.tr.close(); self.loop.close()


def rehearse(world, late=lambda t: 0.):
    """The hardware link with a simulated robot in memory."""
    ds = [Memory(world, p) for p in range(1 + max(j["bus"] for j in world.joints))]; return LiveLink(m.Transport(ds), MemoryClock(world, ds, late))


class Recorder:
    """Passes everything through and writes it down: T = a clock reading, S = sent, R = received. Plain text, one event per line."""
    def __init__(self, link, path): self.l, self.f = link, open(path, "w"); self.f.write("# T clock_s | S bus id data | R bus id data arrival_s\n")
    def now(self): t = self.l.now(); self.f.write(f"T {t!r}\n"); return t
    def send(self, frames):
        for f in frames: self.f.write(f"S {f.port} {f.id:x} {f.data.hex()}\n")
        self.l.send(frames)
    def poll(self):
        r = self.l.poll()
        for t, f in r: self.f.write(f"R {f.port} {f.id:x} {f.data.hex()} {t!r}\n")
        return r
    def wait_until(self, t): self.l.wait_until(t)
    def close(self): self.f.close()


def spoken(path):
    """The frames of a recording, in order, without their times."""
    return [l.split()[:4] for l in Path(path).read_text().splitlines() if l[0] in "SR"]


class Differs(Exception): "The script no longer sends what the recording holds."
class End(Exception): "The recording is over."


class Replay:
    """Answers from a recording, simulated or real. The first frame that differs from the recorded one stops it: from there on
    the recorded answers belong to a different motion and mean nothing."""
    def __init__(self, path): self.e = [l.split() for l in Path(path).read_text().splitlines() if l[0] != "#"]; self.i = 0; self.t = 0.; self.sent = 0
    def _next(self, k): return self.e[self.i] if self.i < len(self.e) and self.e[self.i][0] == k else None
    def now(self):
        x = self._next("T")
        if x is None: raise End if self.i >= len(self.e) else Differs(f"clock read out of turn, line {self.i + 2}")
        self.i += 1; self.t = float(x[1]); return self.t
    def send(self, frames):
        for f in frames:
            x = self._next("S"); mine = f"{f.port} {f.id:x} {f.data.hex()}"
            if x is None or " ".join(x[1:]) != mine: raise Differs(f"at {self.t:.6f} s, frame {self.sent + 1}: recorded {' '.join(x[1:]) if x else 'nothing'}, now {mine}")
            self.i += 1; self.sent += 1
    def poll(self):
        out = []
        while (x := self._next("R")): out.append((float(x[4]), Frame("canfd", bytes.fromhex(x[3]), int(x[2], 16), False, int(x[1])))); self.i += 1
        return out
    def wait_until(self, t): pass
