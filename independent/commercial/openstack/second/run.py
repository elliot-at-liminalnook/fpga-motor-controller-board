#!/usr/bin/env python3
"""The same scenario files and scoring on unlike drives. SPDX-License-Identifier: MIT

  python3 -m independent.commercial.openstack.second.run step --robot leg3 --drive vesc_position       one run, on the screen
All of them, into results.json and report.md: report.py.
Files: step, touch and slip are openstack/demo's own, unchanged. lost and oneway are in scenarios/ here."""
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np
from ..demo import scene as demo
from ..interface import bot as bots, live, load, run as one, world as worlds
from ..interface.core import BadFrame
from .drivers import DRIVES
from .parts import TOP, World, full
HERE = Path(__file__).resolve().parent; KNEE = "left_knee"
TESTS = ("step", "touch", "slip", "lost", "oneway"); ROBOTS = ("knee1", "leg3")
WORDS = dict(moteus="moteus", vesc_position="VESC, its own position loop", vesc_host="VESC, torque worked out by the computer", vesc_inside="VESC with our law added", own_board="example own board (short model)")
LABEL = dict(moteus="vendor code executed, our simulation", vesc_position="vendor code executed, our simulation", vesc_host="vendor code executed, our simulation; stiffness law ours", vesc_inside="vendor code executed, our simulation; stiffness law ours, inside the drive", own_board="our simulation")


class Bot(bots.Bot):
    """interface/bot.py with any driver of drivers.py. Two moteus habits are replaced: who sent a message, and what its age is. A drive that marks its
    answers is aged from the question. One that broadcasts can only be aged from the arrival: its card says so."""
    def __init__(self, joints, link, hz, model=None, kinds=None):
        super().__init__(joints, link, hz, model)
        for j in joints: k, c = full(j); s = self._d[j["name"]].spec; s.extra = dict(stiffness_nm_rad=k, damping_nm_s_rad=c, pole_pairs=j["motor"]["pole_pairs"]); self._d[j["name"]] = DRIVES[kinds[j["name"]]](s, port=j["bus"])
    def _tick(self):
        t = self._link.now() - self._t0
        for d in self._d.values():
            if hasattr(d, "heard"): d.clock = self._t0 + t; d.heard = d.clock if d.heard is None else d.heard                 # the wait for the first answer counts from the start
        self._span = min(max(t - self.t, self.dt), 10 * self.dt); self.t = t
        for when, f in self._link.poll():
            n = next((n for n, d in self._d.items() if d.mine(f)), None)
            if n is None: self.bad_frames += 1; continue
            d, q, old = self._d[n], self._asked[n], self._d[n].last
            try: s = d.receive(f, when)
            except BadFrame: self.bad_frames += 1; d.last = old; continue
            if s is None: continue                                                         # part of an answer
            if s.position is None or s.velocity is None: self.bad_frames += 1; d.last = old; continue
            if d.card.marked:
                if all(x[1] != s.tag for x in q): self.bad_frames += 1; d.last = old; continue
                while q[0][1] != s.tag: q.popleft(); self.lost[n] += 1
                s.time = q.popleft()[0]
            if s.mode == 10: self._up.add(n)
    def age(self, name):
        """Of the last answer. A drive that talks unasked is as old as the last question it ANSWERED once that is beyond the time-out, however fresh its readings."""
        d = self._d[name]; a = super().age(name); h = getattr(d, "heard", None); quiet = 0. if h is None else self.now - h
        return max(a, quiet) if quiet > d.spec.limits.timeout else a
    def _flush(self):
        super()._flush()
        for n, d in self._d.items():
            if not d.card.marked: self._asked[n].clear()


def scenario(name): p = HERE / f"scenarios/{name}.toml"; return load.scenario(p if p.exists() else demo.HERE / f"scenarios/{name}.toml")


def execute(test, robot="knee1", drive="moteus", *, unit="nominal", level="switch", more=None, broken=(), change=None, joints=None, script=None, world=None):
    """drive: one name for all joints, or a dictionary by joint. more: VESC settings to replace (parts.VESC). change: scenario entries to replace. -> (result, trace)"""
    s = dict(scenario(test) if isinstance(test, str) else test, robot=str(demo.HERE / "robots" / robot), unit=unit) | (change or {}); wall = time.time()
    js = joints or load.robot(s["robot"], level=level, unit=unit); names = [j["name"] for j in js]; kinds = drive if isinstance(drive, dict) else dict.fromkeys(names, drive); urdf = Path(s["robot"]) / "robot.urdf"
    view = world if world is not None else demo.read(Path(s["world"]).stem) if "world" in s else None
    w = World(js, urdf, seed=1, bus="ideal", faults=s["fault"], trace_hz=s["trace_hz"], kinds=kinds, more=more, broken=broken, scene=view); count = [0, 0]; raw_send = w.send
    def send(fs): count[0] += len(fs); raw_send(fs)
    w.send = send
    try:
        b = Bot(js, live.SimLink(w), s["control_hz"], model=worlds.body(urdf, "openstack"), kinds=kinds); status, why, times, rows, _ = one.cycle_loop(b, live.SimLink(w), (script or one.script_of(s["script"]))(b, s["args"]), s); tr = one.trace_of(names, times, rows, w.truth())
    finally: w.close()
    r = one.finish(s, status, why, tr, b.ended) | dict(test=s["name"], robot=robot, drives=kinds, unit=unit, label=LABEL[drive] if isinstance(drive, str) else "see drives", bad_messages=b.bad_frames, messages_sent=count[0], dropped={n: d.dropped for n, d in b._d.items() if hasattr(d, "dropped") and any(d.dropped.values())}, wall_s=round(time.time() - wall, 1))
    return r, tr


def facts(r, tr):
    """What differs between drives, in one line."""
    t, q, a, g, v = tr["t"], tr[f"truth/{KNEE}/q_rad"], tr[f"seen/{KNEE}/ask_rad"], tr[f"truth/{KNEE}/gear_nm"], tr[f"truth/{KNEE}/qd_rad_s"]; m = (t > .1) & (t <= min(r["ended_s"], 9e9)); o = dict(peak_gear_nm=float(np.abs(g[t > .1]).max()))
    x = g[m]; k = np.ones(50) / 50; o["shake_nm"] = float(np.sqrt(np.mean((x - np.convolve(x, k, "same"))[50:-50]**2))) if len(x) > 200 else math.nan      # gear torque faster than about 20 Hz
    if r["test"] in ("step", "touch"): e = (q - a)[m]; o |= dict(error_rms_mrad=1e3 * float(np.sqrt(np.mean(e**2))), error_peak_mrad=1e3 * float(np.abs(e).max()))
    if r["test"] == "step": o["worst_joint_rms_mrad"] = 1e3 * max(float(np.sqrt(np.mean((tr[f"truth/{n}/q_rad"] - tr[f"seen/{n}/ask_rad"])[m]**2))) for n in r["drives"])
    if r["test"] == "touch" and "truth/body/push_x_n" in tr: f = tr["truth/body/push_x_n"]; h = (t >= 1.) & (t <= 1.18); o |= dict(steady_push_n=float(f[h].mean()), peak_push_n=float(f.max()))
    if r["test"] == "slip": o |= dict(noticed_after_ms=1e3 * (r["ended_s"] - .45), furthest_rad=float(q.max()), fastest_rad_s=float(np.abs(v[t > .45]).max()))
    if r["test"] in ("lost", "oneway"): cut = .4 if r["test"] == "lost" else .7; after = t > cut; late = t > cut + .15; o |= dict(noticed_after_ms=1e3 * (r["ended_s"] - cut), furthest_rad=float(q[after].max()), at_end_rad=float(q[-1]), fastest_after_expiry_rad_s=float(np.abs(v[late]).max()), torque_at_90ms_nm=float(np.abs(g[(t > cut + .08) & (t < cut + .09)]).mean()))
    return o


def main(a=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("test", nargs="?", choices=TESTS); p.add_argument("--robot", choices=ROBOTS, default="knee1"); p.add_argument("--drive", choices=DRIVES, default="moteus"); p.add_argument("--unit", default="nominal"); a = p.parse_args(a)
    if a.test: r, tr = execute(a.test, a.robot, a.drive, unit=a.unit); one.show(r | dict(level=a.drive)); print("  " + ", ".join(f"{k} {v:.4g}" for k, v in facts(r, tr).items())); return 0 if r["verdict"] == "pass" else 1
    p.error("name a test, or use report.py for all of them")


if __name__ == "__main__": sys.exit(main())
