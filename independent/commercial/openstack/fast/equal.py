#!/usr/bin/env python3
"""Runs every existing scenario twice, in Python and compiled, and compares everything. SPDX-License-Identifier: MIT

  independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.equal [part]      writes equal/part.json
  parts: small (one joint, 3 joints), robot (24), big (48), switch, mixed, cable, units, safety (refusals, clamps, drive faults, a reversed joint); no part: puts the pieces together into equal.json

Compared: every message on the bus byte by byte and in order, every number the program saw, every hidden number of the simulation,
how and when the test ended, the reason given, and each check's value and verdict. Tolerance: messages identical, numbers within 1e-9
of the larger of 1 and the signal's own peak."""
import contextlib, ctypes as C, json, sys, time
from pathlib import Path
from unittest import mock
import numpy as np
from .. import fast
from ..demo import run as demo, scene as demos
from ..interface import live, load, run, world as worlds

HERE = Path(__file__).resolve().parent; TOL = 1e-9; OUT = HERE / "equal"
D = "demo/robots/"


class Taped(live.SimLink):
    """interface's own link, writing down what passes."""
    __slots__ = ("tape",)
    def __init__(self, w):
        super().__init__(w); self.tape = []; send, poll = self.send, self.poll
        def s(fs): self.tape.extend(("S", f.port, f.id, f.data) for f in fs); send(fs)
        def p(): r = poll(); self.tape.extend(("R", f.port, f.id, f.data) for _, f in r); return r
        self.send, self.poll = s, p


def poke(d, regs):
    """A drive's answer with some of its one-byte registers changed, say 0 (mode) or 15 (fault code)."""
    d, i = bytearray(d), 0
    while i < len(d):
        k = d[i]; i += 1
        if k == 0x50: continue
        n = k & 3
        if not n: n = d[i]; i += 1
        r = d[i]; i += 1
        for x in range(r, r + n):
            if x in regs and not k & 0xc: d[i] = regs[x] & 255
            i += {0: 1, 12: 4}[k & 0xc]
    return bytes(d)


@contextlib.contextmanager
def altered(tweak=None, spoil=None):
    """Both runners see the same altered robot and the same altered answers, whatever is under test.
    tweak: {joint: {"limits.torque_nm": 1.}}. spoil: dict(joint, t, regs, source): from t on, what this joint's drive says."""
    was, keep, order, nth = load.robot, [], [], []
    def robot(*a, **k):
        js = was(*a, **k); order[:] = [j["name"] for j in js]
        for j in js:
            for key, v in (tweak or {}).get(j["name"], {}).items(): (p, _, q) = key.partition("."); j[p] = dict(j[p], **{q: v}) if q else v
        return js
    class World(worlds.World):
        def __init__(self, *a, **k):
            super().__init__(*a, **k); pop = self.twin.pop; who = self.names.index(spoil["joint"])
            self.twin.pop = lambda: [(j, t, spoil["source"] << 8 | i & 255 if "source" in spoil else i, poke(d, spoil.get("regs", {}))) if j == who and t >= spoil["t"] else (j, t, i, d) for j, t, i, d in pop()]
    L = fast.lib(()); make = L.fm_drive; T = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_double, C.POINTER(fast.FrameC))
    def drive(h, id, sign, a, b, to, d):
        make(h, id, sign, a, b, to, d)
        nth.append(id)
        if order[(len(nth) - 1) % len(order)] != spoil["joint"]: return
        true = T(d.pop)
        def pop(me, now, f):
            got = true(me, now, f)
            if got and f[0].t >= spoil["t"]:
                x = poke(bytes(f[0].data[:f[0].len]), spoil.get("regs", {})); C.memmove(f[0].data, x, len(x))
                if "source" in spoil: f[0].id = spoil["source"] << 8 | f[0].id & 255
            return got
        c = T(pop); keep.append(c); d.pop = C.cast(c, C.c_void_p).value
    with mock.patch.object(load, "robot", robot):
        if not spoil: yield; return
        with mock.patch.object(run.worlds, "World", World), mock.patch.object(L, "fm_drive", drive): yield


def python(path, robot=None, level=None, levels=None, unit=None, extra=None):
    """The reference: interface/run.execute, untouched, with openstack/twin and openstack/robot."""
    s = load.scenario(fast.STACK / path); more = dict(extra or {}) | (dict(robot=str(fast.STACK / robot)) if robot else {}) | (dict(levels=levels) if levels else {}); kept = []
    def link(w): kept.append(Taped(w)); return kept[0]
    c = time.process_time()
    with mock.patch.object(run.live, "SimLink", link): r, tr = run.execute(s, level, unit=unit, out=False, parts="openstack", extra=more)
    return r, tr, kept[0].tape, time.process_time() - c


def both(path, robot=None, level=None, levels=None, unit=None, extra=None, tweak=None, spoil=None, note=""):
    if tweak or spoil:
        with altered(tweak, spoil): return both(path, robot, level, levels, unit, extra, note=note)
    a, x, tape, cpu = python(path, robot, level, levels, unit, extra); c = time.process_time(); b, y = fast.execute(path, robot, level, levels, unit=unit, extra=extra, taped=True, control="compiled"); cpu2 = time.process_time() - c
    worst, where = 0., ""
    for k in x:
        if k not in y or x[k].shape != y[k].shape or (np.isnan(x[k]) != np.isnan(y[k])).any(): worst, where = float("inf"), k; break
        inf = np.isinf(x[k]); d = 0. if (x[k][inf] == y[k][inf]).all() else float("inf"); ok = np.isfinite(x[k])
        if ok.any(): d = max(d, float(np.abs(x[k][ok] - y[k][ok]).max() / max(1., np.abs(x[k][ok]).max())))
        if d > worst: worst, where = d, k
    checks = [(p["name"], p["verdict"], q["verdict"], p["value"], q["value"]) for p, q in zip(a["checks"], b["checks"])]; same = lambda p, q: p == q or (isinstance(p, float) and isinstance(q, float) and abs(p - q) <= TOL * max(1., abs(p)))
    ok = dict(messages=tape == b["tape"], numbers=worst <= TOL and set(x) == set(y), ending=(a["status"], a["why"], a["ended_s"]) == (b["status"], b["why"], b["ended_s"]), checks=len(a["checks"]) == len(b["checks"]) and all(v == w and same(p, q) for _, v, w, p, q in checks), verdict=a["verdict"] == b["verdict"], counts=(a["bad_frames"], a["unanswered"], {k: v for k, v in a["clamped"].items() if v}) == (b["bad_frames"], b["unanswered"], {k: v for k, v in b["clamped"].items() if v}), limits=a["drive_limits"] == b["drive_limits"])
    return dict(test=Path(path).stem, note=note, why=a["why"], robot=Path(robot or load.scenario(fast.STACK / path)["robot"]).name, level="mixed" if levels else level or a["level"], unit=unit or "nominal", extra=extra or {}, joints=len(a["levels"]), equal=all(ok.values()), ok=ok, messages=len(tape), signals=len(x), numbers=int(sum(v.size for v in x.values())), largest_difference=worst, where=where, verdict=a["verdict"], ended=a["status"], python_cpu_s=round(cpu, 3), compiled_cpu_s=round(cpu2, 3), simulated_s=float(x["t"][-1]))


ONE = "interface/scenarios/"; MANY = "demo/scenarios/"
def go(m, **k): return dict(args=dict(moves=dict(left_knee=m), **k), check=[], duration_s=.9)
KNEE = "left_knee"
EASY = [[.1, .5, .5]]
def cases_safety():
    """What the 49 ordinary runs never reach. Each names the piece of safety code that it exercises. An outside reviewer removed 14 such pieces unseen."""
    for level in ("joint", "switch"):
        yield dict(note="reversed joint", level=level, tweak=dict(left_knee={"sign": -1}), extra=go(EASY))
    J = dict(level="joint")
    yield dict(J, note="target passes the end stop", extra=go([[.1, 1.4, 3.]]) | dict(duration_s=1.6))
    yield dict(J, note="target moves too fast", extra=go([[.1, .05, 1.]]))
    yield dict(J, note="target far off, in degrees by mistake", extra=go([[.1, .0005, 20.]]))
    yield dict(J, note="speed clamped", extra=go([[.1, .5, .5]]), tweak=dict(left_knee={"limits.velocity_rad_s": 1.875 * .5 / .5 / 1.0004}))
    yield dict(J, note="torque clamped", extra=go(EASY), tweak=dict(left_knee={"limits.torque_nm": .5}))
    yield dict(J, note="negative stiffness", extra=go(EASY, stiffness=dict(left_knee=-.5)))
    yield dict(J, note="target is not a number", extra=go([[.1, .5, float("nan")]]))
    yield dict(J, note="target is infinite", extra=go([[.1, .5, float("inf")]]))
    for code, word in ((38, "overtemperature"), (40, "voltage"), (32, "encoder"), (99, "unknown")): yield dict(J, note=f"drive reports a fault: {word}", extra=go(EASY), spoil=dict(joint=KNEE, t=.3, regs={0: 1, 15: code}))
    yield dict(J, note="drive timed out by itself", extra=go(EASY), spoil=dict(joint=KNEE, t=.3, regs={0: 11}))
    yield dict(J, note="drive switched itself off", extra=go(EASY), spoil=dict(joint=KNEE, t=.3, regs={0: 0}))
    yield dict(J, note="drive never switches on", extra=go(EASY), spoil=dict(joint=KNEE, t=0., regs={0: 0}))
    yield dict(J, note="answers under a wrong address", extra=go(EASY), spoil=dict(joint=KNEE, t=.3, regs={}, source=77))
    yield dict(J, note="one joint of three switched itself off", robot="leg3", extra=go(EASY), spoil=dict(joint=KNEE, t=.3, regs={0: 0}))
    yield dict(J, note="carry on without a drive that switched itself off", robot="leg3", extra=go(EASY) | dict(script=str(fast.STACK / "fast/scripts/carry_on.py")), spoil=dict(joint=KNEE, t=.3, regs={0: 0}))
    yield dict(J, note="too far from its target", extra=go([[.1, .3, .8]], guard_rad=.002))
SAFETY = list(cases_safety())
def cases(part):
    if part == "small": return [dict(path=f"{ONE}{n}.toml", level="joint") for n in run.NAMES] + [dict(path=f"{MANY}{t}.toml", robot=D + r, level="joint") for r in ("knee1", "leg3") for t in demo.TESTS]
    if part == "robot": return [dict(path=f"{MANY}{t}.toml", robot=D + "robot24", level="joint") for t in demo.TESTS] + [dict(path=f"{MANY}stand.toml", level="joint")]
    if part == "big": return [dict(path=f"{MANY}{t}.toml", robot="fast/robots/robot48", level="joint") for t in ("step", "slip")]
    if part == "switch": return [dict(path=f"{ONE}{n}.toml", level="switch") for n in run.NAMES] + [dict(path=f"{MANY}{t}.toml", robot=D + r, level="switch") for r, ts in (("knee1", demo.TESTS), ("leg3", ("slip",))) for t in ts]
    if part == "mixed": return [dict(path=f"{MANY}{t}.toml", robot=D + "robot24", level="joint", levels=demo.MIXED) for t in demo.TESTS]
    if part == "cable": return [dict(path=f"{MANY}{t}.toml", robot=D + r, level="joint", extra=dict(bus=b)) for r, t, b in (("leg3", "step", "mjcanfd"), ("leg3", "slip", "pcie"), ("robot24", "slip", "mjcanfd"))] + [dict(path=f"{MANY}step.toml", robot=D + "leg3", level="joint", extra=dict(fault=[dict(t=.2, until=.5, target="bus:0", type="frame_loss", value=.3)])), dict(path=f"{MANY}step.toml", robot=D + "leg3", level="joint", extra=dict(fault=[dict(t=.3, target="bus:0", type="bus_lost")])), dict(path=f"{MANY}step.toml", robot=D + "leg3", level="joint", extra=dict(fault=[dict(t=.3, target="left_knee", type="gate_off")]))]
    if part == "units": return [dict(path=f"{MANY}{t}.toml", robot=D + "leg3" if t != "stand" else None, level="joint", unit=f"development:{u}") for t in ("step", "touch", "stand") for u in (0, 1)]
    if part == "safety": return [dict(c, path=MANY + "step.toml", robot=D + c.get("robot", "knee1")) for c in SAFETY]
    raise SystemExit(f"no part {part}")


PARTS = "small robot big switch mixed cable units safety".split()
def main(a):
    OUT.mkdir(exist_ok=True)
    if a:
        out = [both(**c) for c in cases(a[0])]
        for x in out: print("same" if x["equal"] else "DIFFERS", x["test"], x["robot"], x["level"], x["unit"], x["note"] or x["extra"] or "", x["why"] if x["note"] else "", f"{x['messages']} messages, worst {x['largest_difference']:.2g} {x['where']}", x["ended"], f"python {x['python_cpu_s']} s, compiled {x['compiled_cpu_s']} s", {k: v for k, v in x["ok"].items() if not v} or "")
        (OUT / f"{a[0]}.json").write_text(json.dumps(out, indent=1) + "\n"); return 0 if all(x["equal"] for x in out) else 1
    r = [x for p in PARTS for x in json.loads((OUT / f"{p}.json").read_text())]; d = dict(command="independent/commercial/bin/light python3 -B -m independent.commercial.openstack.fast.equal PART, for each of " + " ".join(PARTS) + ", then without PART", label="our simulation; level switch also executes the maker's control source", made_utc=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), tolerance=TOL, library=fast.build().name, runs=len(r), equal=sum(x["equal"] for x in r), messages=sum(x["messages"] for x in r), numbers=sum(x["numbers"] for x in r), largest_difference=max(x["largest_difference"] for x in r), all=r)
    (HERE / "equal.json").write_text(json.dumps(d, indent=1) + "\n"); print({k: v for k, v in d.items() if k != "all"}); return 0 if d["runs"] == d["equal"] else 1


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
