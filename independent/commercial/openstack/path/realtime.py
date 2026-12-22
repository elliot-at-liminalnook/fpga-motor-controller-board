#!/usr/bin/env python3
"""A rehearsal in real time: the maker's serial code, a real clock, and the simulated robot in another process. SPDX-License-Identifier: MIT

  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.path.realtime        a few seconds; writes realtime.json

The two sides are joined by a pseudo-terminal, a serial port that exists only inside the operating system. The program opens only the
one it made itself; no device is involved. The maker's FdcanusbDevice and AioSerial run unchanged. pyserial is not installed here, so
Port below stands in for its few calls. A USB cable, its driver and a real drive's timing are still untested."""
import json, multiprocessing as mp, os, select, sys, time, tty
from pathlib import Path
from unittest import mock
import numpy as np
from ..interface import load, run, world as worlds
from ..interface.core import Frame
from .live import AdapterLink, WallClock
HERE = Path(__file__).resolve().parent; DEMO = HERE.parent / "demo"; SIDE = "/dev/pts/"


class Port:
    """pyserial's calls on a pseudo-terminal."""
    def __init__(self, port=None, **k):
        if not str(port).startswith(SIDE): raise PermissionError(f"{port} is not a pseudo-terminal. This rehearsal opens nothing else")
        self.f = os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); tty.setraw(self.f)
    def fileno(self): return self.f
    def read(self, n):
        if self.f is None: return b""                    # the maker's loop may look once more after close
        try: return os.read(self.f, n)
        except BlockingIOError: return b""
    def write(self, d): return os.write(self.f, d)
    def close(self): f, self.f = self.f, None; os.close(f)


def far_side(master, folder, pipe):
    """The robot's process. Its simulated clock follows the real one. Speaks the adapter's text protocol, as path/live.py TextRobot."""
    js = load.robot(folder); w = worlds.World(js, Path(folder) / "robot.urdf", parts="openstack"); os.set_blocking(master, False); buf = b""; behind = 0.; pipe.send("ready"); t0 = time.monotonic()
    while not pipe.poll():
        select.select([master], [], [], .0002); w.advance(time.monotonic() - t0); behind = max(behind, time.monotonic() - t0 - w.t); say = []
        try: buf += os.read(master, 65536)
        except (BlockingIOError, OSError): pass
        *full, buf = buf.split(b"\n")
        for l in full:
            f = l.split()
            if f[:2] != [b"can", b"send"] or len(f) != 5: say.append(b"ERR unknown command"); continue
            i = int(f[2], 16); w.send([Frame("canfd", bytes.fromhex(f[3].decode()), i, bool(i & 0x8000), 0)]); say.append(b"OK")
        say += [f"rcv {f.id:04x} {f.data.hex().upper()} {'E' if f.id > 0x7ff else 'e'} B F".encode() for _, f in w.poll()]
        if say: os.write(master, b"\n".join(say) + b"\n")
    t, tr = w.truth(); pipe.send((behind, {n: float(np.abs(tr[f"truth/{n}/q_rad"]).max()) for n in w.names})); w.close()


def go(robot="knee1", test="step"):
    """One run against the clock on the wall. -> what happened."""
    from moteus import fdcanusb_device as fd, posix_aioserial
    folder = DEMO / "robots" / robot
    if len({j["bus"] for j in load.robot(folder)}) > 1: raise ValueError("one cable only, so at most four joints")
    master, slave = os.openpty(); tty.setraw(slave); name = os.ttyname(slave); here, there = mp.Pipe(); p = mp.get_context("fork").Process(target=far_side, args=(master, folder, there), daemon=True); p.start()
    usb = mock.Mock(device=name, vid=0x1209, pid=0x2323, serial_number="0")
    try:
        if here.recv() != "ready": raise RuntimeError("the simulated robot did not start")
        with mock.patch.object(posix_aioserial.serial, "Serial", Port, create=True), mock.patch.object(fd.serial.tools.list_ports, "comports", lambda **k: [usb], create=True):
            link = AdapterLink([lambda: fd.FdcanusbDevice(name)], WallClock()); s = load.scenario(DEMO / f"scenarios/{test}.toml")
            try: r, tr = run.execute(s, "real", link=link, out=False, parts="openstack", extra=dict(robot=str(folder)))
            finally: link.close()
        here.send("stop"); behind, far = here.recv(); p.join(5)
    finally:
        if p.is_alive(): p.kill(); p.join()
        os.close(master); os.close(slave)
    names = [j["name"] for j in load.robot(folder)]; n = len(tr["t"]); err = np.concatenate([tr[f"seen/{x}/q_rad"] - tr[f"seen/{x}/ask_rad"] for x in names]); age = np.concatenate([tr[f"seen/{x}/age_s"] for x in names]); age = age[np.isfinite(age)]
    return dict(robot=robot, test=test, joints=len(names), ended=r["status"], why=r["why"], cycles=n, late_cycles=r["late_cycles"], bad_frames=r["bad_frames"], unanswered=sum(r["unanswered"].values()), seconds=float(tr["t"][-1]), reply_age_ms=dict(median=1e3 * float(np.median(age)), worst=1e3 * float(age.max())), furthest_seen_from_target_mrad=1e3 * float(np.nanmax(np.abs(err))), furthest_rad=far, robot_behind_clock_ms=1e3 * behind)


def main():
    rows = [go(r) for r in ("knee1", "leg3")]; d = dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.path.realtime", label="our simulation in real time, through the maker's serial code and a pseudo-terminal", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), load_average=os.getloadavg()[0], runs=rows)
    (HERE / "realtime.json").write_text(json.dumps(d, indent=1) + "\n"); print(json.dumps(d, indent=1)); return 0 if all(x["ended"] == "finished" for x in rows) else 1


if __name__ == "__main__": sys.exit(main())
