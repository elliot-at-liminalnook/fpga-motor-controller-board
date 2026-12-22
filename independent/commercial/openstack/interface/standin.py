"""Simple stand-ins for openstack/twin and openstack/robot, so the interface can be built and tested without them (SPEC section 5).
SPDX-License-Identifier: MIT. OUR SIMULATION, except the maker's code inside Bench and Chip.

  Stub   level "joint"    our short model of drive, motor and gear. Numbers from it are only for checking the plumbing.
  Bench  level "switch"   the maker's control source on our switched motor (studies/capstone/joint.hpp)
  Chip   level "chip"     the maker's compiled firmware in the maker's emulator (the probe of SPEC's appendix)
"""
import ctypes, functools, json, math, os, shutil, subprocess as sp, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from ...bench import bm
from .. import built
from .core import BadFrame
from .load import BOARD, TOP
from .regs import Regs, T

OUT = TOP / "build/openstack/interface"; PROBE = TOP / "build/openstack/probe/target/release/fwnode"
TRUTH = "rotor_rad rotor_rad_s iq_a motor_nm gear_nm bus_v bus_a winding_c fet_c enabled fault".split()
KP, KD = "servo.pid_position.kp", "servo.pid_position.kd"; DQ, PLL = "servo.pid_dq_hz", "motor_position.sources.0.pll_filter_hz"
CONF = {KP: 4., KD: .05, "servo.pid_position.ki": 1., "servo.pid_position.ilimit": 0., DQ: 100., PLL: 400.}      # defaults: fw/bldc_servo_structs.h:711-714, 599 ff.; fw/motor_position.h:76


@functools.cache
def timing(board):
    """Median request-to-reply and request-to-new-voltage times from the maker's emulator, in seconds (vendor code executed)."""
    for l in (TOP / "emulator/results/latency.jsonl").read_text().splitlines():
        r = json.loads(l)
        if r["firmware"] == "pinned" and r["pwm_arg"] == 0 and r["board"] == "moteus-" + board: return r["frame_to_reply"]["p50"] / 170e6, r["frame_to_duty_effect"]["p50"] / 170e6, r["period_cycles"] / 170e6
    raise KeyError(board)


def conf(j): return CONF | j["conf"]


FIX = "N K D lash f0 f1 J kt R L pp tmax kp kd wc wn".split(); LIVE = "th w p v cur sum goal vel ff ks ds cap dog heard jump held hung gear motor mode frozen hang dead wake".split()
class One(ctypes.Structure): _fields_ = [(k, ctypes.c_double) for k in FIX + LIVE] + [("line", ctypes.c_double * 4)]


class Stub:
    """Rotor-side bookkeeping for stub.c, one struct per joint. wake: 256 samples of the current sensors, plus about 5 ms that the emulated firmware also takes."""
    def __init__(self, js, q0, tau0, seed):
        self.js, self.t, self.todo, self.s = js, 0., [], []; L = ctypes.CDLL(str(build("stub.c"))); self.f = L.stub_step; self.f.restype = None; d = ctypes.c_double; self.wake = [256 * timing(BOARD[j["drive"]][1])[2] + .005 for j in js]; self.f.argtypes = [ctypes.POINTER(One), d, d, d, d, d, ctypes.POINTER(d)]; self.one = d()
        for j, q, x in zip(js, q0, tau0):
            g, m, c = j["gear"], j["motor"], conf(j); th = g["ratio"] * (q + x / g["k_nm_rad"] + np.sign(x) * g["backlash_rad"] / 2); most = m["kt_nm_a"] * m["i_max_a"]
            self.s.append(One(N=g["ratio"], K=g["k_nm_rad"], D=g["d_nm_s_rad"], lash=g["backlash_rad"], f0=g["fric_fixed_nm"], f1=g["fric_load"], J=m["rotor_j"], kt=m["kt_nm_a"], R=m["r_ohm"] + m["path_ohm"], L=m["l_h"], pp=m["pole_pairs"], tmax=most, kp=c[KP] / T, kd=c[KD] / T, wc=T * c[DQ], wn=T * c[PLL] / 2.48, th=th, p=th, held=th, cap=most, dog=.1))
    ignored = property(lambda s: {j["name"]: sorted(k for k in j["conf"] if k not in (KP, KD, DQ, PLL) and not (k.endswith(".ki") and j["conf"][k] == 0)) for j in s.js})
    def command(self, j, t, c): self.todo.append((t, j, c))
    def _take(self, t, j, c):
        s = self.s[j]
        if s.dead or s.hang: return
        if c["mode"] == "stop": s.mode = 0; return
        free = math.isnan(c["pos_rad"]); most = c["max_torque_nm"]; s.goal = s.p if free else c["pos_rad"]; s.ks = 0 if free else c["kp_scale"]; s.ds, s.vel, s.ff, s.dog, s.heard = c["kd_scale"], c["vel_rad_s"], c["ff_nm"], c["timeout_s"], t; s.cap = min(s.tmax, most) if most == most else s.tmax
        if s.mode == 0: s.mode = 3; s.wake = t + self.wake[j]
        elif s.mode not in (3, 11): s.mode = 10                                                                   # a timed-out drive wants a stop first (docs/protocol/registers.md, mode 0)
    def advance(self, te, q, qd, tau):
        n = max(1, round((te - self.t) / 25e-6)); dt = (te - self.t) / n; f, one, ref = self.f, self.one, ctypes.byref(self.one); out = [0.] * len(self.s)
        for k in range(n):
            t = self.t + k * dt
            while self.todo and self.todo[0][0] <= t + dt: self._take(*self.todo.pop(0))
            for i, s in enumerate(self.s): one.value = 0.; f(s, t, dt, q[i] + k * dt * qd[i], qd[i], 1 / n, ref); out[i] += one.value
        for s, x in zip(self.s, out): s.gear = x
        tau[:] = out; self.t = te
    def report(self, j):
        s = self.s[j]
        if s.hang or s.dead: return None
        return dict(mode=int(s.mode), fault=0, pos_rad=s.p, vel_rad_s=s.v, torque_nm=s.kt * s.cur, iq_a=s.cur, bus_v=self.js[j]["motor"]["vbus"], fet_c=25.)
    def fault(self, j, kind, on, value):
        s = self.s[j]
        if kind == "enc_freeze": s.frozen = on; s.held = s.th
        elif kind == "enc_jump": s.jump = value if on else 0.
        elif kind == "hang" and on: s.hang = 1; s.held = s.th; s.hung = s.kt * s.cur
        elif kind in ("gate_off", "supply_cut") and on: s.dead = 1
        else: raise KeyError(f"level joint (stand-in) cannot do {kind}" + ("" if on else " and then undo it"))
    def truth(self): return np.array([[s.th, s.w, s.motor / s.kt, s.motor, s.gear, j["motor"]["vbus"], math.nan, math.nan, math.nan, s.mode in (10, 11) and not s.dead, 0.] for s, j in zip(self.s, self.js)])
    def close(self): pass


def build(name):
    """Compile one source once per change of its inputs. Safe when two runs build at the same time."""
    here = TOP / "openstack/interface"; cpp = name == "bench.cpp"; src = [here / name] + ([TOP / "studies/capstone/joint.hpp"] + [bm.HERE / f for f in ("plant.hpp", "json.hpp", "bm_api.h", "bm_ext.h")] if cpp else []); so = OUT / f"{Path(name).stem}.so"; OUT.mkdir(parents=True, exist_ok=True)
    if not so.exists() or so.stat().st_mtime < max(p.stat().st_mtime for p in src):
        t = OUT / f"{name}.{os.getpid()}.tmp"; sp.run([*(["g++", "-std=c++17"] if cpp else ["gcc"]), "-O2", "-ffp-contract=off", "-shared", "-fPIC", str(src[0]), "-o", str(t), "-ldl", "-lm"], check=True); t.rename(so)
    return so


class Bench:
    FAULT = dict(enc_freeze=0, enc_jump=1, hang=2, gate_off=3, supply_cut=4, phase_sensor_dead=5)
    def __init__(self, js, q0, tau0, seed):
        d, D, P = ctypes.c_double, ctypes.POINTER(ctypes.c_double), ctypes.c_void_p; L = self.L = ctypes.CDLL(str(build("bench.cpp"))); L.bx_new.restype = P; L.bx_error.restype = ctypes.c_char_p; L.bx_error.argtypes = L.bx_free.argtypes = [P]
        L.bx_load.argtypes = [P, ctypes.c_char_p, ctypes.c_uint64, d, d]; L.bx_command.argtypes = [P, d, ctypes.c_int] + [d] * 6; L.bx_advance.argtypes = [P, d, d, d, D]; L.bx_report.argtypes = L.bx_truth.argtypes = [P, D]; L.bx_fault.argtypes = [P, ctypes.c_int, ctypes.c_int, d, d]
        self.js, self.h, self.o, self.t = js, [], (d * 11)(), 0.; self.one = d(); self.tmp = tempfile.TemporaryDirectory(dir=OUT)
        for i, j in enumerate(js):
            lib, _, _, dead = BOARD[j["drive"]]; so = f"{self.tmp.name}/j{i}.so"; shutil.copy(built.adapter(lib), so); m, g = j["motor"], j["gear"]      # one file per joint: the maker's code keeps its state in file-scope variables
            opt = {k: v for k, v in (CONF | {"servo.fet_junction_hot_start": 0} | j["conf"]).items()}
            c = dict(kind="moteus", so=so, i_max_a=m["i_max_a"], timeout_s=j["limits"]["timeout_s"], options=opt, motor=dict(pole_pairs=m["pole_pairs"], r_ohm=m["r_ohm"], l_h=m["l_h"], kt_nm_a=m["kt_nm_a"], **j["theta"]), bridge=dict(rds_ohm=m["path_ohm"], deadtime_s=dead, **j["bridge"]),
                     sense=j["sense"], encoder=j["encoder"], config=dict(current_bw_hz=1100., **j["config"]), bus=j["bus_supply"], mech=dict(rotor_j=m["rotor_j"], ratio=g["ratio"], k_nm_rad=g["k_nm_rad"], d_nm_s_rad=g["d_nm_s_rad"], backlash_rad=g["backlash_rad"], fric_fixed_nm=g["fric_fixed_nm"], fric_load=g["fric_load"]))
            h = P(L.bx_new()); self.h.append(h); self._ok(i, L.bx_load(h, json.dumps(c).encode(), seed * 64 + i, q0[i], tau0[i]))
    ignored = property(lambda s: {j["name"]: [k for k in j["conf"] if k.endswith(".ki") and j["conf"][k]] for j in s.js})      # the adapter's stiffness command drops the integral term
    def _ok(self, j, rc):
        if rc: raise RuntimeError(f"{self.js[j]['name']}: {self.L.bx_error(self.h[j]).decode()}")
    def command(self, j, t, c):
        x = self.js[j]; stop = c["mode"] == "stop"
        if stop: self.L.bx_command(self.h[j], t, 0, 0, 0, 0, 0, 0, 0); return
        if abs(c["timeout_s"] - x["limits"]["timeout_s"]) > 1e-6: raise BadFrame("level switch fixes the time-out when it starts")
        free = math.isnan(c["pos_rad"]); most = c["max_torque_nm"]; most = 0. if most != most else most
        if free and (c["kp_scale"] or c["kd_scale"]): raise BadFrame("no position target, but stiffness or damping")
        self.L.bx_command(self.h[j], t, 2 if free else 4, 0. if free else c["pos_rad"], c["vel_rad_s"], c["ff_nm"], c["kp_scale"] * conf(x)[KP] / T, c["kd_scale"] * conf(x)[KD] / T, most)
    def advance(self, te, q, qd, tau):
        for j, h in enumerate(self.h): self._ok(j, self.L.bx_advance(h, te, q[j], qd[j], ctypes.byref(self.one))); tau[j] = self.one.value
        self.t = te
    def report(self, j):
        o = self.o
        if not self.L.bx_report(self.h[j], o): return None
        return dict(mode=int(o[0]), fault=int(o[1]), pos_rad=o[2], vel_rad_s=o[3], torque_nm=o[4], iq_a=o[5], bus_v=o[6], fet_c=o[7])
    def fault(self, j, kind, on, value):
        if self.L.bx_fault(self.h[j], self.FAULT.get(kind, 99), int(on), value, self.t): raise KeyError(f"level switch cannot do {kind}" + ("" if on else " and then undo it"))
    def truth(self):
        x = np.zeros((len(self.h), 11))
        for j, h in enumerate(self.h): self.L.bx_truth(h, self.o); x[j] = self.o[:]
        return x
    def close(self):
        for h in self.h: self.L.bx_free(h)
        self.h = []; self.tmp.cleanup()


class Chip:
    """The real firmware answers the frames itself. Its motor is fixed by the maker. No gear friction here."""
    def __init__(self, js, q0, tau0, seed):
        if not PROBE.exists(): raise FileNotFoundError(f"{PROBE}: build it once with the commands in openstack/SPEC.md, appendix")
        self.js, self.t, self.todo, self.got = js, 0., [[] for _ in js], []; self.p = []; g = lambda k: np.array([j["gear"][k] for j in js]); self.N, self.K, self.D, self.lash = map(g, ("ratio", "k_nm_rad", "d_nm_s_rad", "backlash_rad")); self.at = q0 + tau0 / self.K + np.sign(tau0) * self.lash / 2; self.x = np.zeros((len(js), 3)); self.f = tau0.copy()
        for j in js:
            if j["library"]["motor"] != "mj5208": raise KeyError("level chip has the maker's one motor. Use mj5208")
            self.p.append(sp.Popen([str(PROBE), str(TOP / "build/firmware/moteus.elf"), BOARD[j["drive"]][1], *(f"{k} {v}" for k, v in j["conf"].items())], stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.DEVNULL, text=True))
        for p in self.p:
            if p.stdout.readline() != "ready\n": raise RuntimeError("firmware did not start, or refused a setting")
    ignored = property(lambda s: {j["name"]: ["gear friction"] for j in s.js if j["gear"]["fric_fixed_nm"] or j["gear"]["fric_load"]})
    def push(self, j, t, id, data): self.todo[j].append(f"{id:x}:{data.hex()}")
    def advance(self, te, q, qd, tau):
        th, w = self.x[:, 0] * T / self.N + self.at, self.x[:, 1] * T / self.N; tw = th - q; s = tw - np.clip(tw, -self.lash / 2, self.lash / 2); f = self.K * s + self.D * (w - qd); self.f = np.where(f * s > 0, f, 0.); tau[:] = self.f
        for j, p in enumerate(self.p): p.stdin.write(" ".join([f"run {te * 1e6:.3f} {-self.f[j] / self.N[j]:.9g}", *self.todo[j]]) + "\n"); p.stdin.flush(); self.todo[j] = []
        for j, p in enumerate(self.p):
            r = p.stdout.readline().split(); self.x[j] = [float(v) for v in r[1:4]]
            for y in r[4:]: t, i, d = y.split(":"); self.got.append((j, float(t) * 1e-6, int(i, 16), bytes.fromhex(d)))
    def pop(self): x, self.got = self.got, []; return x
    def fault(self, j, kind, on, value): raise KeyError(f"level chip (stand-in) cannot do {kind}")
    def truth(self): x = np.full((len(self.js), 11), np.nan); x[:, 0], x[:, 1], x[:, 3], x[:, 4] = self.x[:, 0] * T + self.at * self.N, self.x[:, 1] * T, self.x[:, 2], self.f; return x
    def close(self):
        for p in self.p: p.stdin.close(); p.wait(); p.stdout.close()


class Twin:
    """SPEC 4.3. Any mix of levels. Signs are handled here: inside, every rotor turns the way its joint does."""
    def __init__(self, joints, seed, q0, tau0):
        self.names = [j["name"] for j in joints]; self.sign = np.array([float(j["sign"]) for j in joints]); self.parts = []; self.where = {}; q0, tau0 = self.sign * q0, self.sign * tau0
        for level, kind in (("joint", Stub), ("switch", Bench), ("chip", Chip)):
            i = np.array([k for k, j in enumerate(joints) if j["level"] == level], int); js = [joints[k] for k in i]
            if not js: continue
            p = kind(js, q0[i], tau0[i], seed); self.ign = getattr(self, "ign", {}) | p.ignored
            if kind is not Chip: a = [timing(BOARD[j["drive"]][1]) for j in js]; p = Regs(p, js, [x[0] for x in a], [max(0., x[1] - 1.5 * x[2]) for x in a])
            self.where.update({int(k): (len(self.parts), n) for n, k in enumerate(i)}); self.parts.append((i, p, np.zeros(len(i))))
    def advance(self, t, q, qd, tau):
        for i, p, x in self.parts: p.advance(t, self.sign[i] * q[i], self.sign[i] * qd[i], x); tau[i] = self.sign[i] * x
    def push(self, j, t, id, data): a, n = self.where[j]; self.parts[a][1].push(n, t, id, data)
    def pop(self): return [(int(i[j]), t, d, b) for i, p, _ in self.parts for j, t, d, b in p.pop()]
    def fault(self, j, kind, on, value): a, n = self.where[j]; self.parts[a][1].fault(n, kind, on, value * self.sign[j])
    def truth(self):
        x = np.zeros((len(self.names), len(TRUTH)))
        for i, p, _ in self.parts: x[i] = p.truth()
        x[:, 4] *= self.sign; return x
    def close(self):
        for _, p, _ in self.parts: p.close()


class Shared:
    """openstack/twin behind the same calls as Twin above: regs.py speaks frames for its levels switch and joint."""
    def __init__(self, joints, seed, q0, tau0):
        from .. import twin
        still = dict(fric_fixed_nm=0., fric_load=0.); rubs = [j["name"] for j in joints if j["level"] == "chip" and any(j["gear"][k] for k in still)]; joints = [dict(j, gear=j["gear"] | still) if j["name"] in rubs else j for j in joints]
        self.t = twin.open([dict(j, preload_nm=float(x), q0_rad=float(q)) for j, x, q in zip(joints, tau0, q0)], seed); a = [timing(BOARD[j["drive"]][1]) for j in joints]; self.names, self.ign = self.t.names, {n: list(self.t.ignored.get(n, [])) + ["gear friction"] * (n in rubs) for n in self.t.names}
        self.regs = Regs(self.t, joints, [x[0] for x in a], [max(0., x[1] - 1.5 * x[2]) for x in a]); self.chip = {i for i, j in enumerate(joints) if j["level"] == "chip"}; self.advance, self.fault, self.truth, self.close = self.regs.advance, self.t.fault, self.t.truth, self.t.close
    def push(self, j, t, id, data): (self.t if j in self.chip else self.regs).push(j, t, id, data)
    def pop(self): return self.t.pop() + self.regs.pop()


class Robot:
    """Separate hinged links on a fixed frame, from a URDF. Chains are refused: they need openstack/robot. End stops are stiff springs."""
    def __init__(self, path):
        x = ET.parse(path).getroot(); links = {l.get("name"): l for l in x.findall("link")}; js = [j for j in x.findall("joint") if j.get("type") != "fixed"]; parents = {j.find("parent").get("link") for j in js}; v = lambda e, k, d="0 0 0": np.array([float(s) for s in ((e.get(k) if e is not None else None) or d).split()])
        if parents & {j.find("child").get("link") for j in js} or len(js) != len(x.findall("joint")): raise ValueError("the stand-in robot takes only hinges on one fixed frame")
        self.names = [j.get("name") for j in js]; n = len(js); self.J, self.A, self.B, self.lo, self.hi, self.Pa, self.Pb = (np.zeros(n) for _ in range(7)); self.q, self.qd, self.hit = (np.zeros(n) for _ in range(3)); self.axis = np.zeros((n, 3)); self.link = {j.find("child").get("link"): i for i, j in enumerate(js)}
        for i, j in enumerate(js):
            if j.get("type") != "revolute" or v(j.find("origin"), "rpy").any(): raise ValueError(f"{j.get('name')}: the stand-in robot takes only unrotated revolute joints")
            a = v(j.find("axis"), "xyz", "1 0 0"); a /= np.linalg.norm(a); self.axis[i] = a; I = links[j.find("child").get("link")].find("inertial"); m = float(I.find("mass").get("value")); c = v(I.find("origin"), "xyz"); e = I.find("inertia"); g = lambda k: float(e.get(k, 0)); M = np.array([[g("ixx"), g("ixy"), g("ixz")], [g("ixy"), g("iyy"), g("iyz")], [g("ixz"), g("iyz"), g("izz")]])
            r = c - a * (a @ c); F = np.array([0, 0, -9.81 * m]); self.J[i] = a @ M @ a + m * r @ r; self.A[i] = a @ np.cross(r, F); self.B[i] = a @ np.cross(np.cross(a, r), F); l = j.find("limit"); self.lo[i], self.hi[i] = float(l.get("lower")), float(l.get("upper"))
        self.ks = 2000. * self.J / .02; self.cs = .6 * np.sqrt(self.ks * self.J)                          # stop: natural frequency 316 rad/s whatever the link, our choice
    def reset(self, q, qd=None): self.q[:] = q; self.qd[:] = 0 if qd is None else qd
    def gravity(self, q): return self.A * np.cos(q) + self.B * np.sin(q)
    def step(self, h, tau):
        d = np.maximum(self.q - self.hi, 0) + np.minimum(self.q - self.lo, 0); f = -(self.ks * d + self.cs * self.qd * (d != 0)); self.hit = np.where(f * d < 0, f, 0.)
        self.qd += h * (tau + self.gravity(self.q) + self.Pa * np.cos(self.q) + self.Pb * np.sin(self.q) + self.hit) / self.J; self.q += h * self.qd
    def push(self, link, force, point=(0, 0, 0)):
        i = self.link[link]; a, r, F = self.axis[i], np.asarray(point, float), np.asarray(force, float); r = r - a * (a @ r); self.Pa[i] = a @ np.cross(r, F); self.Pb[i] = a @ np.cross(np.cross(a, r), F)
    def inverse(self, q, qd, qdd): return self.J * np.asarray(qdd, float) - self.gravity(np.asarray(q, float))
    def energy(self): return float((.5 * self.J * self.qd**2 - self.A * np.sin(self.q) + self.B * np.cos(self.q)).sum())
