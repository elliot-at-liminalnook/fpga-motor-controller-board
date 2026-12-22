"""Puts any mix of drives on one simulated robot. SPDX-License-Identifier: MIT. OUR SIMULATION.

moteus       openstack/twin, level "switch": the maker's control code (or "joint", our short model)
vesc_*       vesc/vescjoint, one process a joint: the vendor's control code. GPL, reached only through a pipe
own_board    own_board.py on the short motor model
Every drive gets the same motor, gear, supply and encoder, from the same joint file."""
import contextlib, json, math, struct, subprocess, threading
from pathlib import Path
import numpy as np
from ...bench import bm
from ..interface import standin, world as worlds
from .drivers import HOST
from .own_board import OwnBoard
_Shared = standin.Shared
TOP = bm.TOP; PROGRAM = TOP / "build/openstack_second/vescjoint"; TAU = 2 * math.pi; KP, KD, DQ = "servo.pid_position.kp", "servo.pid_position.kd", "servo.pid_dq_hz"
FAULTS = {"enc_freeze": 0, "enc_jump": 1, "hang": 2, "gate_off": 3, "supply_cut": 4, "phase_sensor_dead": 5}
HELP = f"""the VESC joint program is not built yet. Once, from the repository root:
  independent/commercial/bin/fetch-vendor
  independent/commercial/bin/light independent/commercial/adapters/vesc/build.sh
  independent/commercial/bin/light independent/commercial/openstack/second/vesc/build.sh"""
# VESC settings, chosen in tune.py on development units. law_s, speed_hz: our law inside, 2 kHz. p_kd: the vendor's loop follows a moving target best with
# damping on the error at a quarter of the joint's, and none on the speed alone. rates: the most this firmware takes (adapters/vesc/README.md, "Loop rate"). latch 2: at that rate a new voltage is one half period later.
# p_kp: share of the joint file's stiffness. p_ki: integral gain over p_kp, 1/s. Both change what joint it is, so 1 and 0 here (tune.py stiff tries others). pll_rad_s: the firmware's own speed estimator, 0 as delivered.
# brake_a: the vendor's braking current after a time-out, one number or one for each joint. 0 as delivered. Used and tuned for the vendor's own position loop only.
VESC = dict(options=dict(f_zv=60000, latch_halves=2, pid_rate_hz=10000), status_s=.002, law_s=5e-4, speed_hz=1500., pll_rad_s=0., p_kp=1., p_ki=0., p_kd=.25, p_kd_proc=0., brake_a=10.)


def full(j):
    """(stiffness, damping) of a joint at the gear output, from its joint file: N.m/turn at the motor there, N.m/rad at the joint here."""
    n = j["gear"]["ratio"]**2 / TAU; return j["conf"][KP] * n, j["conf"][KD] * n


class VescProcess:
    """One VESC, one motor, one gear. kind: as in DRIVES."""
    def __init__(self, j, seed, kind, i=0, more=None):
        if not PROGRAM.exists(): raise FileNotFoundError(HELP)
        from .. import twin
        v = {**VESC, **(more or {})}; m, l = j["motor"], j["limits"]; k, d = full(j); g = twin.gear_of(j); most = l["torque_nm"] / (g["ratio"] * m["kt_nm_a"]); per = math.radians(1) / l["torque_nm"]      # VESC gains: share of full current per degree, foc_math.c:391-520
        case = dict(seed=seed * 64 + i, kind="moteus", so=str(TOP / "build/vesc/libvesc.so"), i_max_a=most, kp=0., kd=0., timeout_s=l["timeout_s"], motor=dict(pole_pairs=m["pole_pairs"], r_ohm=m["r_ohm"], l_h=m["l_h"], kt_nm_a=m["kt_nm_a"], **({"theta_e0_rad": .7} | j.get("theta", {}))),       # kind "moteus" only means: this drive library takes its own commands
                    bridge=dict(rds_ohm=m.get("path_ohm", .005), coss_f=twin._coss(j), **{a: b for a, b in j["bridge"].items() if a not in ("coss_f", "path_ohm", "deadtime_s")}), sense=dict(cal_samples=64, **{a: b for a, b in j["sense"].items() if a != "cal_samples"}), encoder=j["encoder"], config=dict(j.get("config", {}), current_bw_hz=j["conf"].get(DQ, 100.)),
                    mech=dict(rotor_j=m["rotor_j"], cogging=[], **g), bus=j["bus_supply"], options=v["options"] | ({} if kind != "vesc_position" else dict(timeout_brake_a=float(v["brake_a"].get(j["name"], 0.) if isinstance(v["brake_a"], dict) else v["brake_a"]))), board={}, extra=dict(ambient_c=j["ambient_c"], viscous=m.get("viscous", 0.), flux_half_a=m.get("flux_half_a", 0.)))
        own = kind == "vesc_position"; side = dict(q0_rad=j["q0_rad"], preload_nm=j.get("preload_nm", 0.), ang_div=g["ratio"] if own else 1., p_kp=v["p_kp"] * k * per if own else 0., p_ki=v["p_ki"] * v["p_kp"] * k * per if own else 0., p_kd=v["p_kd"] * d * per if own else 0., p_kd_proc=v["p_kd_proc"] * d * per if own else 0., status_s=v["status_s"], phase_s=v.get("phase_s", .001 + 1e-4 * i), law_s=v["law_s"] if kind == "vesc_inside" else 0., speed_hz=v["speed_hz"], pll_rad_s=v["pll_rad_s"])
        self.name, self.id, self.go = j["name"], j["id"], threading.Lock(); self.p = subprocess.Popen([str(PROGRAM)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE); self.w, self.r = self.p.stdin, self.p.stdout
        self.w.write((json.dumps(case) + "\n" + json.dumps(side) + "\n").encode()); self.w.flush(); self._in, self.got = [], []
        if self.r.read(6) != b"ready\n": self._dead()

    def _dead(self): self.p.kill(); raise RuntimeError(f"{self.name}: the VESC program ended: {self.p.stderr.read().decode().strip()}")
    def _read(self, n):
        x = self.r.read(n)
        if len(x) != n: self._dead()
        return x
    def push(self, t, id, d): self._in.append(struct.pack("<dBB8s", t, id >> 8, len(d), d))
    def ask(self, te, q, qd): self.w.write(b"A" + struct.pack("<dddB", te, q, qd, len(self._in)) + b"".join(self._in)); self.w.flush(); self._in = []
    def result(self):
        tau, n = struct.unpack("<dB", self._read(9))
        for _ in range(n): t, k, l, d = struct.unpack("<dBB8s", self._read(18)); self.got.append((t, (HOST if k == 8 else self.id) | k << 8, d[:l] if k != 8 else bytes([self.id]) + d[1:l]))
        return tau
    def pop(self): x, self.got = self.got, []; return x
    def fault(self, kind, on, v):
        self.w.write(b"F" + struct.pack("<BBd", FAULTS[kind], bool(on), v)); self.w.flush()
        if self._read(1) != b"\1": raise KeyError(f"cannot do {kind}, on={on}")
    def truth(self): self.w.write(b"T"); self.w.flush(); return np.array(struct.unpack("<11d", self._read(88)))
    def close(self):
        with contextlib.suppress(OSError, ValueError): self.w.write(b"Q"); self.w.flush(); self.w.close()
        self.p.wait(5); self.r.close(); self.p.stderr.close()


class Core:
    """The short model of openstack/twin for one joint, as own_board.py wants it."""
    def __init__(self, j, seed, broken=()):
        from .. import twin
        self.t = twin.open([dict(j, level="joint")], seed); self.x = np.zeros(1); self.b = OwnBoard(self, j["id"], *(v / TAU for v in (j["conf"][KP], j["conf"][KD])), broken); self.id = j["id"]
    def command(self, t, c): self.t.command(0, t, c)
    def report(self): return self.t.report(0)
    def push(self, t, id, d): self.b.push(t, id, d)
    def ask(self, te, q, qd): self.t.advance(te, np.array([q]), np.array([qd]), self.x)
    def result(self): return float(self.x[0])
    def pop(self): return self.b.pop()
    def fault(self, kind, on, v): self.t.fault(0, kind, on, v)
    def truth(self): return self.t.truth()[0]
    def close(self): self.t.close()


class Mixed:
    """The calls interface/world.py makes, for any mix. kinds: joint -> name in DRIVES."""
    def __init__(self, joints, seed, q0, tau0, kinds, more=None, broken=()):
        self.names = [j["name"] for j in joints]; self.sign = [j["sign"] for j in joints]; self.old = [i for i, j in enumerate(joints) if kinds[j["name"]] == "moteus"]; self.new = {}; self.part = None; self.ign = {}
        try:
            if self.old: self.part = _Shared([joints[i] for i in self.old], seed, np.asarray(q0)[self.old], np.asarray(tau0)[self.old]); self.ign = self.part.ign; self.buf = np.zeros(len(self.old)); self.t = self.part.t
            for i, j in enumerate(joints):
                if i in self.old: continue
                k = kinds[j["name"]]; s = j["sign"]; x = dict(j, q0_rad=float(q0[i]) * s, preload_nm=float(tau0[i]) * s); self.new[i] = Core(dict(x, sign=1), seed, broken) if k == "own_board" else VescProcess(x, seed, k, i, more)
        except BaseException: self.close(); raise
    def push(self, i, t, id, d):
        if i in self.new: self.new[i].push(t, id, d)
        else: self.part.push(self.old.index(i), t, id, d)
    def advance(self, te, q, qd, tau):
        for i, x in self.new.items(): x.ask(te, q[i] * self.sign[i], qd[i] * self.sign[i])
        if self.old: self.part.advance(te, q[self.old], qd[self.old], self.buf); tau[self.old] = self.buf
        for i, x in self.new.items(): tau[i] = x.result() * self.sign[i]
    def pop(self): return ([(self.old[k], *r) for k, *r in self.part.pop()] if self.old else []) + [(i, *r) for i, x in self.new.items() for r in x.pop()]
    def fault(self, i, kind, on, v): self.new[i].fault(kind, on, v) if i in self.new else self.part.fault(self.old.index(i), kind, on, v)
    def truth(self):
        o = np.zeros((len(self.names), 11))
        if self.old: o[self.old] = self.part.truth()
        for i, x in self.new.items(): o[i] = x.truth(); o[i, 4] *= self.sign[i]
        return o
    def close(self):
        if self.part: self.part.close()
        for x in self.new.values(): x.close()


class World(worlds.World):
    """interface/world.py unchanged, with Mixed where it would open openstack/twin. That file has no way in for another drive, so its name for
    the twin is swapped while it starts. A maker argument there would remove these lines."""
    def __init__(self, joints, path, *, kinds, more=None, broken=(), **k):
        if k.get("bus", "ideal") != "ideal": raise ValueError("only the ideal bus is done for a mix of drives. interface/world.py times CAN FD messages only")
        standin.Shared = lambda js, seed, q0, tau0: Mixed(js, seed, q0, tau0, kinds, more, broken)
        try: super().__init__(joints, path, parts="openstack", **k)
        finally: standin.Shared = _Shared
