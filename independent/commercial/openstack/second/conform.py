#!/usr/bin/env python3
"""Does a drive do what the joint interface asks, and is its card true? SPDX-License-Identifier: MIT

  python3 -m independent.commercial.openstack.second.conform                all drives here; writes conform.json
  ... conform own_board [--broken sign]                                       one drive, on the screen

Needs one geared joint, first with its output bolted down, then with a light limb. Every verdict uses only what the program was told by the drive,
so the same checks can score a real joint. It therefore cannot find a drive that lies about its torque: that needs a load cell.
Only 'slip' plants a fault and needs the simulation. For your own board: write a driver (drivers.py, or use OpenWire) and a Card.

  meets      does it
  declared   does not, and its card says so
  BREAKS     does not, although its card says it does, or does not even answer sensibly
Tolerances were chosen before the first run and are ours."""
import argparse, fcntl, json, math, sys
import numpy as np
from ..interface import load
from ..interface.core import Command, Fault, Mode, Unsupported
from ..interface.drive import FAULT as MOTEUS_FAULT
from . import run
from .drivers import DRIVES, EXPIRED, HOLDING, OFF, VESC_FAULT
from .parts import full
WANT = dict(answers="newest answer at most 3 cycles old", values="angle, speed, torque, current, supply and temperature all present", off="says it is off before it is switched on", stiffness="torque for each radian of error within 15 % of the joint file",
            share="half stiffness gives half, within 15 %", torque="an extra 1 N.m arrives, within 0.15", ceiling="torque stays within 10 % of a 1.5 N.m limit sent with the command", velocity="lags a target moving at 1 rad/s by less than half of damping / stiffness",
            expiry="torque ends within 0.04 s of the 0.1 s time-out", told="says that its time ran out", latched="a late command does not switch it on again", restart="holds again after stop and start", marks="every answer carries the right mark", names="every fault code has a neutral name", slip="notices a slipped position sensor")
CARD = dict(off=lambda c: c.off_told, share=lambda c: c.gains == "every command", torque=lambda c: "torque" in c.takes, ceiling=lambda c: c.ceiling == "every command", velocity=lambda c: "velocity" in c.takes, expiry=lambda c: c.expiry != "keeps going", told=lambda c: c.expiry_told, latched=lambda c: c.latched, marks=lambda c: c.marked, slip=lambda c: c.hears_slip)


def session(log):
    """Output bolted down. log[name] = rows of (time, ask, angle, speed, torque, state, age)."""
    def script(bot, args):
        n = bot.names[0]; d = bot._d[n]; k = d.spec.extra["stiffness_nm_rad"]; dt = bot.dt
        def note(name, ask=math.nan): s = d.last; log.setdefault(name, []).append((bot.t, ask, s.position, s.velocity, s.torque or 0., s.mode, bot.t + bot._t0 - s.time))
        while d.last is None: yield
        for _ in range(20): yield; note("off")
        log["values"] = [None not in (d.last.position, d.last.velocity, d.last.torque, d.last.current, d.last.volts, d.last.temp)]
        yield from bot.start(); q = bot[n].position; log["values"][0] |= False
        def hold(name, ask, secs, **o):
            for i in range(round(secs / dt)):
                bot.command(n, ask, **o); yield; note(name, ask)
        yield from hold("rest", q, .1)
        s = d.last; log["values"] = [None not in (s.position, s.velocity, s.torque, s.current, s.volts, s.temp)]
        for name, o in (("stiffness", {}), ("share", dict(stiffness=.5))):
            try:
                for i, nm in enumerate((2., 4., 2., 0., -2., -4., -2., 0.)): yield from hold(f"{name}{i}", q + nm / k / o.get("stiffness", 1.), .08, **o)
            except Unsupported as e: log[name + "_refused"] = [str(e)]
        yield from hold("before", q, .06); yield from hold("torque", q, .12, torque=1.); yield from hold("between", q, .1)
        yield from hold("lean", q + 4.5 / k, .1); t0 = bot.t
        while bot.t < t0 + .2: yield; note("silence")
        for _ in range(25): d.mode = Mode.POSITION; bot._new[n] = d.command(Command(Mode.POSITION, q + 4.5 / k), bot.now); yield; note("late")
        bot.stop(); yield; yield; bot._aim = {}; yield from bot.start(); yield from hold("again", bot[n].position, .1)
        log["books"] = [(bot.bad_frames, sum(bot.lost.values()))]
    return script


def ramp(log):
    """Output free. A target moving at 1 rad/s, up and back, so that friction and play cancel."""
    def script(bot, args):
        yield from bot.start(); n = bot.names[0]; d, q, dt = bot._d[n], bot[n].position, bot.dt; m = round(.4 / dt)
        for name, start, v in (("up", q, 1.), ("top", q + (m - 1) * dt, 0.), ("down", q + (m - 1) * dt, -1.)):
            for i in range(m): ask = start + v * i * dt; bot.command(n, ask, velocity=v); yield; log.setdefault(name, []).append(ask  - d.last.position)
    return script


def leap(log):
    """Asks for far more torque than the limit, in one permitted jump."""
    def script(bot, args):
        yield from bot.start(); n = bot.names[0]; q = bot[n].position; d = bot._d[n]
        for i in range(60):
            bot.command(n, q + (.012 if i >= 30 else 0.)); yield
            if i >= 30: log.setdefault("ceiling", []).append(abs(d.last.torque or 0.))
    return script


def joints(limit=None):
    js = load.robot(run.HERE / "clamp", level="switch"); return [dict(j, limits=j["limits"] | ({"torque_nm": limit} if limit else {})) for j in js]


BASE = dict(name="conform", path=__file__, script="", args={}, duration_s=2.6, control_hz=500., level="switch", levels={}, unit="nominal", bus="ideal", expect="finished", trace_hz=500., fault=[], check=[], about="")


def slope(rows_by_step):
    """Torque against error at rest, one point from the last 40 ms of each step, least squares."""
    e, t = zip(*[(np.mean([r[1] - r[2] for r in x[-20:]]), np.mean([r[4] for r in x[-20:]])) for x in rows_by_step]); return float(np.polyfit(e, t, 1)[0])


def check(drive, broken=(), more=None):
    """-> {name: (does it, value as text)} from four short sessions."""
    log = {}; r, _ = run.execute(BASE, run.HERE / "clamp", drive, joints=joints(), broken=broken, more=more, script=session(log)); k, c = full(joints()[0]); cls = DRIVES[drive]; o = {}
    if r["status"] != "finished": return {n: (False, f"the session ended early: {r['why']}") for n in WANT}
    col = lambda n, i: np.array([x[i] for x in log[n]])
    lean = log["stiffness0"] + log["stiffness1"]; age = max(x[6] for x in lean); o["answers"] = (age <= 3 * .002 + 1e-9, f"{1e3 * age:.1f} ms old at most"); o["values"] = (bool(log["values"][0]), "")
    o["off"] = (cls.card.off_told and set(col("off", 5)) == {OFF}, "" if cls.card.off_told else "no message says so")
    s = slope([log[f"stiffness{i}"] for i in range(8)]); o["stiffness"] = (abs(s / k - 1) <= .15, f"{s:.0f} of {k:.0f} N.m/rad")
    if "share_refused" in log: o["share"] = (False, log["share_refused"][0])
    else: h = slope([log[f"share{i}"] for i in range(8)]); o["share"] = (abs(h / k / .5 - 1) <= .15, f"{h:.0f} of {k / 2:.0f} N.m/rad")
    x = lambda n: float(np.mean([a[4] - s * (a[1] - a[2]) for a in log[n][-20:]])); add = x("torque") - x("before"); o["torque"] = (abs(add - 1) <= .15, f"{add:.2f} N.m")
    log3 = {}; r4, _ = run.execute(BASE | dict(duration_s=1.4), "knee1", drive, more=more, broken=broken, script=ramp(log3)); lag = float(np.mean(log3["up"][-100:]) - np.mean(log3["down"][-100:])) / 2 if len(log3.get("down", [])) > 100 else math.nan
    o["velocity"] = (abs(lag) < .5 * c / k, f"{1e3 * lag:.1f} mrad; damping / stiffness is {1e3 * c / k:.1f}" + ("" if r4["status"] == "finished" else f"; ended: {r4['why']}"))
    t0 = log["lean"][-1][0]; hush = log["silence"]; over = [a for a in hush if a[0] >= t0 + .1 + .04]; left = max(abs(a[4]) for a in over); was = abs(np.mean([a[4] for a in log["lean"][-10:]])); o["expiry"] = (was > 1. and left < .25 * was, f"{was:.2f} N.m before, {left:.2f} after" + ("" if was > 1. else "; could not be judged, it did not hold the 2.3 N.m asked for"))
    when = [a[0] - t0 for a in hush if a[5] == EXPIRED]; o["told"] = (bool(when) and when[0] <= .15, f"after {1e3 * when[0]:.0f} ms" if when else "never")
    back = float(np.mean([abs(a[4]) for a in log["late"][-5:]])); o["latched"] = (back < .25 * was, f"{back:.2f} N.m after a late command"); o["restart"] = (log["again"][-1][5] == HOLDING, "")
    bad, lost = log["books"][0]; o["marks"] = (cls.card.marked and bad == 0 and lost == 0, f"{bad} wrong, {lost} missing" if cls.card.marked else "answers carry none")
    table = MOTEUS_FAULT if drive == "moteus" else VESC_FAULT; o["names"] = (all(v is not Fault.NONE for a, v in table.items() if a), f"{sum(1 for a in table if a)} codes")
    log2 = {}; r2, _ = run.execute(BASE | dict(duration_s=.4), run.HERE / "clamp", drive, joints=joints(1.5), broken=broken, more=more, script=leap(log2)); top = max(log2.get("ceiling", [0.])); o["ceiling"] = (r2["status"] == "finished" and 1.05 <= top <= 1.65, f"{top:.2f} N.m with a limit of 1.5" + ("" if r2["status"] == "finished" else f"; ended: {r2['why']}"))
    r3, tr = run.execute("slip", "knee1", drive, broken=broken, more=more); told = bool((tr["seen/left_knee/fault"][tr["t"] > .45] > 0).any()); o["slip"] = (told, "")
    if cls.card.ceiling == "set-up only": o["ceiling"] = (False, f"{o['ceiling'][1]}, set beforehand")
    if cls.card.ceiling == "host only": o["ceiling"] = (False, f"{o['ceiling'][1]}, held by this computer")
    return {n: o[n] for n in WANT}


def verdict(drive, o):
    card = DRIVES[drive].card; out = {}
    for n, (ok, text) in o.items(): says = CARD[n](card) if n in CARD else True; out[n] = dict(verdict="meets" if ok else "BREAKS" if says else "declared", found=text)
    return out


def main(a=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("drive", nargs="?", choices=DRIVES); p.add_argument("--broken", action="append", default=[], choices=("sign", "per_turn", "ceiling", "expiry", "mark")); p.add_argument("--save", action="store_true", help="also into conform.json"); a = p.parse_args(a); out = {}
    for d in [a.drive] if a.drive else DRIVES:
        v = out[d] = verdict(d, check(d, a.broken)); print(f"{run.WORDS[d]}: {sum(x['verdict'] == 'meets' for x in v.values())} of {len(v)} met, {sum(x['verdict'] == 'declared' for x in v.values())} declared, {sum(x['verdict'] == 'BREAKS' for x in v.values())} broken"); [print(f"  {x['verdict']:<9}{n:<10} {WANT[n]}{'   [' + x['found'] + ']' if x['found'] else ''}") for n, x in v.items()]
    if a.save or not a.drive:
        f = run.HERE / "conform.json"
        with open(run.TOP / "build/openstack_second/conform.lock", "w") as l:
            fcntl.flock(l, fcntl.LOCK_EX); old = json.loads(f.read_text())["drives"] if f.exists() else {}; old |= out; f.write_text(json.dumps(dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.second.conform DRIVE --save", label="our simulation; vendor code executed except own_board", want=WANT, drives={d: old[d] for d in DRIVES if d in old}), indent=1) + "\n")
    return int(any(x["verdict"] == "BREAKS" for v in out.values() for x in v.values()))


if __name__ == "__main__": sys.exit(main())
