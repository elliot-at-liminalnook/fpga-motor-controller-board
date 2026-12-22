"""The compiled test runner: interface/run.py's loop, one joint to a full robot, without Python in the loop. SPDX-License-Identifier: MIT

    from independent.commercial.openstack import fast
    r, trace = fast.execute("demo/scenarios/step.toml", "demo/robots/robot24")

Python still reads the files, starts the parts and scores the result, with the code of interface/. engine.cpp does everything between the
first and the last cycle. The drive model and the bodies are twin/ and robot/, compiled from the same source.
A test script runs compiled if it is one of PORTED and its file has not changed since. Any other script runs in Python on the compiled robot.
OUR SIMULATION, except that level "switch" executes the maker's control source."""
import contextlib, ctypes as C, functools, hashlib, math, os, subprocess as sp, time
from pathlib import Path
from unittest import mock
import numpy as np
from .. import robot as bodies, twin as drives
from ..interface import load, regs, run, scene as scenes, standin, world as worlds
from ..interface.bot import Bot, SEEN
from ..interface.core import Command, Frame, Limits, Mode, Spec
from ..interface.drive import Moteus

HERE = Path(__file__).resolve().parent; STACK = HERE.parent; OUT = load.TOP / "build/openstack/fast"
SOURCES = [HERE / f for f in ("engine.cpp", "drive.cpp", "body.cpp")]
READ = [*SOURCES, HERE / "fast.h", *(STACK / f for f in ("twin/twin.cpp", "twin/joint.hpp", "robot/body.cpp")), load.TOP / "studies/capstone/joint.hpp", *(load.TOP / "bench" / f for f in ("plant.hpp", "json.hpp", "bm_api.h", "bm_ext.h"))]
FLAGS = "-std=c++17 -O3 -ffp-contract=off -fno-builtin-pow -shared -fPIC -Wall -Wextra -Werror -Wno-misleading-indentation".split()      # never -ffast-math: it breaks the "not a number" tests the drive model lives by. pow() as Python calls it
# script file -> (number in engine.cpp, first 12 digits of its sha256 when it was ported)
PORTED = {"interface/scripts/hello.py": 0, "interface/scripts/hold.py": 1, "interface/scripts/swing.py": 2, "demo/scripts/move.py": 3, "fast/scripts/carry_on.py": 4}
KIND = {**drives.FAULTS, "silent": 6, "bus_lost": 7, "frame_loss": 7, "push": 8, "drive_lost": 10}
SUPPLY = dict(volts=float, r_ohm=float, c_f=float, returns=bool, clamp_v=float, clamp_ohm=float, why=str)
STATUS = "finished error stale fault refused aborted broken".split()


class FrameC(C.Structure): _fields_ = [("t", C.c_double), ("id", C.c_uint32), ("port", C.c_int32), ("len", C.c_int32), ("data", C.c_uint8 * 64)]
class CodecC(C.Structure): _fields_ = [("self", C.c_void_p), ("tags", C.c_int32)] + [(k, C.c_void_p) for k in "command stop ask read".split()]
class DriveC(C.Structure): _fields_ = [(k, C.c_void_p) for k in "self advance push pop fault truth power set_power".split()]
class BodyC(C.Structure): _fields_ = [(k, C.c_void_p) for k in "self q qd step push felt base inverse".split()]


def build(flags=(), sources=SOURCES, name="fast"):
    """One library, rebuilt when a source or a flag changes. About 20 s."""
    h = hashlib.sha256(" ".join([*FLAGS, *flags]).encode()); [h.update(p.read_bytes()) for p in dict.fromkeys([*READ, *map(Path, sources)])]; so = OUT / f"{name}-{h.hexdigest()[:12]}.so"
    if not so.exists(): OUT.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f".{os.getpid()}.tmp"); sp.run(["g++", *FLAGS, *flags, "-I", str(HERE), *map(str, sources), "-o", str(t), "-ldl"], check=True); t.rename(so)
    return so


@functools.cache
def lib(flags=()):
    L = C.CDLL(str(build(flags))); P, D, I, R = C.c_void_p, C.c_double, C.c_int, C.POINTER
    for n, r, a in [("fe_new", P, [I, D, I, P, P, I]), ("fe_free", None, [P]), ("fe_joint", None, [P, I, C.c_char_p, I, I, P, R(CodecC), R(DriveC)]), ("fe_body", None, [P, R(BodyC), R(BodyC)]), ("fe_supply", None, [P, P]), ("fe_fault", None, [P, D, I, I, I, P]), ("fe_random", None, [P, P, C.c_long]), ("fe_script", None, [P, I, P, P, P, I]),
                    ("fe_run", I, [P, D, D, I]), ("fe_why", C.c_char_p, [P]), ("fe_ended", D, [P]), ("fe_books", None, [P, P]), ("fe_data", R(D), [P, I, R(C.c_long)]), ("fe_counts", None, [P, P]), ("fe_tape", C.c_long, [P, P, P]), ("fe_now", D, [P]), ("fe_record", None, [P]), ("fe_send", None, [P, P, I]), ("fe_poll", I, [P, R(FrameC)]), ("fe_advance", I, [P, D]),
                    ("fm_drive", None, [P, I, D, D, D, D, R(DriveC)]), ("fm_drive_free", None, [R(DriveC)]), ("fm_codec", None, [P, P, R(CodecC)]), ("fm_codec_free", None, [R(CodecC)]), ("fb_body", None, [P, I, R(BodyC)])]: f = getattr(L, n); f.restype, f.argtypes = r, a
    real = bodies.lib()                                                     # the bodies are made and moved by the same library: its functions take the same arguments
    for n in "new free link ball box law q qd work set clear get step push accel inverse hits sums place".split(): a, b = getattr(L, "rb_" + n), getattr(real, "rb_" + n); a.restype, a.argtypes = b.restype, b.argtypes
    return L


@contextlib.contextmanager
def ours(L, flags):
    """twin/ and robot/ open their parts in this library while this holds."""
    with mock.patch.object(drives, "build", lambda: build(flags)), mock.patch.object(drives, "_lib", []), mock.patch.object(bodies, "_lib", [L]): yield


def scenario(path):
    """interface/load.scenario, with two more words: a [supply] table, and the fault drive_lost (one drive's connector comes off: nothing reaches it, nothing comes back)."""
    p = Path(path); p = p if p.is_absolute() or p.exists() or not (STACK / p).exists() else STACK / p
    with mock.patch.dict(load.SCENARIO, supply=dict), mock.patch.object(load, "FAULTS", [*load.FAULTS, "drive_lost"]): s = load.scenario(p)
    if "supply" in s:
        x = s["supply"]; load.typed({k: v for k, v in x.items() if k != "returns"}, SUPPLY, "supply")
        if not {"volts", "r_ohm", "c_f", "why"} <= set(x) or min(x["volts"], x["r_ohm"], x["c_f"]) <= 0 or not isinstance(x.get("returns", True), bool) or ("clamp_v" in x) != ("clamp_ohm" in x): raise load.FileError("supply: needs volts, r_ohm and c_f above 0, and why. returns = true or false. clamp_v and clamp_ohm go together")
    return s


def at_numbers(d):
    """Where the seven numbers of a position message sit."""
    where, i = {}, 0
    while i < len(d):
        k = d[i]; i += 1
        if k == 0x50 or k & 0x10: break
        n = k & 3 or d[i]; i += not k & 3; r = d[i]; i += 1
        for x in range(r, r + n): where[x] = i; i += {0: 1, 12: 4}[k & 12]
    return [where[r] for r in (0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x27)]


def words(j):
    """The maker's Python library writes one example of every message this joint will send. -> frames, places of the numbers"""
    l = j["limits"]; d = Moteus(Spec(j["id"], Limits(l["torque_nm"], l["velocity_rad_s"], l["lo_rad"], l["hi_rad"], l["timeout_s"]), torque_per_amp=j["gear"]["ratio"] * j["motor"]["kt_nm_a"], gear=j["gear"]["ratio"], sign=j["sign"]), port=j["bus"]); F = (FrameC * 12)(); at = np.zeros((4, 7), np.int32)
    for k in range(4):
        d.tag = k; m, = d._encode(Command(Mode.POSITION, .1, .2, .3, .4, .5), 0.); at[k] = at_numbers(m.data)
        for i, f in enumerate((m, d._off()[0], d.poll()[0])): F[3 * k + i] = FrameC(0., f.id, f.port, len(f.data), (C.c_uint8 * 64)(*f.data))
    return F, at


def num(x): return np.ascontiguousarray(x, float).ctypes.data_as(C.c_void_p)


class Robot:
    """A whole simulated robot in the compiled world, ready to run. Also a link for interface/bot.py: now, send, poll, wait_until."""
    def __init__(self, s, js, scene=None, h=worlds.H, flags=(), drive=None, codec=None, body=None, seed=1):
        """drive, codec: {joint name: DriveC}, {joint name: CodecC} to use instead of the moteus. body: a BodyC instead of robot/. See example/."""
        L = self.L = lib(tuple(flags)); self.s, self.js, self.names, self.p = s, js, [j["name"] for j in js], None; self.own = []; urdf = Path(s["robot"]) / "robot.urdf"
        if any(j["level"] not in ("joint", "switch") for j in js): raise load.FileError("the compiled runner has levels joint and switch")
        with ours(L, tuple(flags)): self.w = worlds.World(js, urdf, seed=seed, bus=s["bus"], trace_hz=s["trace_hz"], h=h, parts="openstack", scene=scene); self.model = worlds.body(urdf, "openstack")
        w, r, H, t = self.w, self.w.robot, self.w.host, self.w.twin.t; self.keep = []; ports = 1 + max(j["bus"] for j in js); valid = [n for n in range(65) if n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 20, 24, 32, 48, 64)]; wire = np.zeros(65); wire[valid] = [worlds.wire_s(n) for n in valid]
        self.p = L.fe_new(len(js), h, w.every, num([H.send * 1e-6, H.gap * 1e-6, H.recv * 1e-6]) if H else None, num(wire), ports); own = BodyC(); L.fb_body(r.h, bool(r.touching), own); mine = BodyC(); L.fb_body(self.model.h, 0, mine); L.fe_body(self.p, body or own, mine)
        for i, j in enumerate(js):
            a = standin.timing(load.BOARD[j["drive"]][1]); l = j["limits"]; d, c = (drive or {}).get(j["name"]), (codec or {}).get(j["name"])
            if d is None: d = DriveC(); L.fm_drive(t.h[i], j["id"], float(j["sign"]), a[0], max(0., a[1] - 1.5 * a[2]), l["timeout_s"], d); self.own.append((L.fm_drive_free, d))
            if c is None: c = CodecC(); F, at = words(j); L.fm_codec(F, at.ctypes.data, c); self.own.append((L.fm_codec_free, c))
            L.fe_joint(self.p, i, j["name"].encode(), j["bus"], j["id"], num([j["sign"], j["gear"]["ratio"], l["torque_nm"], l["velocity_rad_s"], l["lo_rad"], l["hi_rad"], l["timeout_s"], j["q0_rad"]]), c, d)
        if "supply" in s: x = s["supply"]; L.fe_supply(self.p, num([x["volts"], x["r_ohm"], x["c_f"], x.get("returns", True), x.get("clamp_v", 0.), x.get("clamp_ohm", 0.)]))
        for f, on in self.plan(s["fault"]): self._fault(f, on)
        if any(f["type"] in ("bus_lost", "frame_loss") for f in s["fault"]): x = w.rng.random(int(4 * len(js) * (s["duration_s"] * s["control_hz"] + 10))); L.fe_random(self.p, num(x), len(x))      # the numbers world.py would draw

    @staticmethod
    def plan(faults): return [x[3:] + (x[2],) for x in sorted([(f["t"], k, True, f) for k, f in enumerate(faults)] + [(f["until"], k, False, f) for k, f in enumerate(faults) if "until" in f], key=lambda x: x[:2])]

    def _fault(self, f, on):
        k, target, v = KIND.get(f["type"]), f["target"], np.zeros(7); v[0] = f.get("value", 0.)
        if f["type"] == "supply_cut" and target == "supply": k, i = 9, 0
        elif k == 7: i = int(target.split(":")[1]); v[0] = 1. if f["type"] == "bus_lost" else v[0]
        elif k == 8: i, R, p = self.w.robot.model.place[target]; v[1:4] = f["force_n"]; v[4:] = p + R @ np.array(f.get("point_m", (0., 0., 0.)), float)
        elif k == 6: i = 0
        else: i = self.names.index(target)
        self.L.fe_fault(self.p, f["t"] if on else f["until"], on, k, i, num(v))

    # --- the whole test compiled
    def run(self, taped=False):
        s, a = self.s, self.s["args"]; n = len(self.names); soft = np.ones(n); moves = [(self.names.index(k), *m) for k, ms in a.get("moves", {}).items() if k in self.names for m in ms]; k = ported(s["script"])
        for j, x in a.get("stiffness", {}).items():
            if j in self.names: soft[self.names.index(j)] = x
        v = [a.get("guard_rad", .1 if k > 2 else math.inf)] + ([a["amplitude_rad"], a["swing_hz"], a.get("feedforward", True)] if k == 2 else [a.get("own_weight", True), k == 4, 0.]); m = np.array(moves, float).reshape(-1, 4)
        self.L.fe_script(self.p, min(k, 3), num(v), num(soft), num(m), len(m)); word = STATUS[self.L.fe_run(self.p, s["control_hz"], s["duration_s"], taped)]; why = self.L.fe_why(self.p).decode()
        if word == "broken": raise RuntimeError(why)
        c = np.zeros(1 + 2 * n, np.int64); self.L.fe_counts(self.p, c.ctypes.data); self.bad, self.clamped, self.unanswered = int(c[0]), dict(zip(self.names, c[1::2].tolist())), dict(zip(self.names, c[2::2].tolist()))
        return word, why, self.data(2), self.data(3).reshape(-1, n, len(SEEN)), self.L.fe_ended(self.p)

    def data(self, k): n = C.c_long(); p = self.L.fe_data(self.p, k, n); return np.ctypeslib.as_array(p, (n.value,)).copy() if n.value else np.zeros(0)

    def truth(self):
        a = self.data(0).reshape(-1, len(self.names), 2 + len(standin.TRUTH)); b = self.data(1).reshape(-1, 9); t = np.arange(len(a)) * self.w.every * self.w.h; tr = {f"truth/{n}/{c}": a[:, i, k] for i, n in enumerate(self.names) for k, c in enumerate(["q_rad", "qd_rad_s", *standin.TRUTH])} | {f"truth/body/{c}": b[:, i] for i, c in enumerate(scenes.BODY)}
        return t, tr | ({"truth/rail/v": b[:, 7], "truth/rail/source_a": b[:, 8]} if "supply" in self.s else {})

    def tape(self): n = self.L.fe_tape(self.p, None, None); k, f = C.create_string_buffer(n), (FrameC * n)(); self.L.fe_tape(self.p, k, f); return [(chr(k.raw[i]), f[i].port, f[i].id, bytes(f[i].data[:f[i].len])) for i in range(n)]
    def books(self): o = np.zeros(4); self.L.fe_books(self.p, o.ctypes.data); return dict(source_c=o[0], drives_c=o[1], clamp_c=o[2], rail_v=o[3])

    # --- a Python script on the compiled robot
    def now(self): return self.L.fe_now(self.p)
    def send(self, fs): self.L.fe_send(self.p, (FrameC * len(fs))(*(FrameC(0., f.id, f.port, len(f.data), (C.c_uint8 * 64).from_buffer_copy(f.data.ljust(64, b"\0"))) for f in fs)), len(fs))
    def poll(self):
        out, f = [], FrameC()
        while self.L.fe_poll(self.p, f): out.append((f.t, Frame("canfd", bytes(f.data[:f.len]), f.id, False, f.port)))
        return out
    def wait_until(self, t):
        if self.L.fe_advance(self.p, t): raise RuntimeError(self.L.fe_why(self.p).decode())

    def close(self):
        if self.p: self.L.fe_free(self.p); self.p = None; [f(x) for f, x in self.own]; self.w.close()
    __enter__ = lambda s: s
    def __exit__(self, *a): self.close()


def ported(path):
    """Number of the compiled copy of a script, or None if there is none or the file has changed since."""
    for f, k in PORTED.items():
        if (STACK / f).resolve() == Path(path).resolve(): return k if load.sha(path)[:12] == SUMS[f] else None


SUMS = {"interface/scripts/hello.py": "d53ec80cc797", "interface/scripts/hold.py": "74af01c4143a", "interface/scripts/swing.py": "b1031c7af8be", "demo/scripts/move.py": "3560168338b7", "fast/scripts/carry_on.py": "1497a8bc76a6"}


def execute(path, robot=None, level=None, levels=None, *, unit=None, control=None, extra=None, joints=None, scene=None, taped=False, h=worlds.H, flags=(), more=None, **parts):
    """As interface/run.execute with parts="openstack". control: "compiled" or "python" for the test program; by default compiled if possible.
    more: a function given the Robot before it closes. -> (result, trace)"""
    s = path if isinstance(path, dict) else scenario(path); s = dict(s, **(extra or {})); wall, cpu = time.time(), time.process_time()
    if robot: s["robot"] = str(robot if Path(robot).exists() else STACK / robot)
    level = level or s["level"]; js = joints or load.robot(s["robot"], level=level, levels=s["levels"] if levels is None else levels, unit=unit or s["unit"]); names = [j["name"] for j in js]
    if "supply" in s: js = [dict(j, motor=j["motor"] | dict(vbus=s["supply"]["volts"]), bus_supply=j["bus_supply"] | dict(v=s["supply"]["volts"])) for j in js]
    if scene is None and "world" in s: scene = scenes.read(Path(s["world"]))
    control = control or ("python" if ported(s["script"]) is None else "compiled")
    if control == "compiled" and ported(s["script"]) is None: raise load.FileError(f"{s['script']} has no compiled copy, or has changed since it was made")
    with Robot(s, js, scene, h, flags, **parts) as r:
        go, spent = time.time(), time.process_time()
        if control == "compiled": word, why, times, rows, ended = r.run(taped); bad, clamped, un = r.bad, r.clamped, r.unanswered
        else: r.L.fe_record(r.p); b = Bot(js, r, s["control_hz"], model=r.model); word, why, times, rows, _ = run.cycle_loop(b, r, run.script_of(s["script"])(b, s["args"]), s); ended, bad, clamped, un = b.ended, b.bad_frames, {n: b.clamped[n] for n in names}, {n: b.lost[n] + max(0, len(q) - 2) for n, q in b._asked.items()}
        done = time.process_time(); tr = run.trace_of(names, times, rows, r.truth()); lim = r.w.limits(); out = run.finish(s, word, why, tr, ended)
        out |= dict(level=level, levels={j["name"]: j["level"] for j in js}, control=control, label=run.LABEL["switch" if any(j["level"] == "switch" for j in js) else "joint"], drive_limits=lim, outside_trusted_range=run.distrust(lim), bad_frames=bad, clamped=clamped, unanswered=un, start_s=round(go - wall, 3), run_cpu_s=done - spent, simulated_s=float(tr["t"][-1]))
        if control == "compiled": out["cycle_ns"] = dict(cpu=r.data(4), wall=r.data(5))
        if "supply" in s: out["supply"] = r.books()
        if taped and control == "compiled": out["tape"] = r.tape()
        if more: out["more"] = more(r)
    return out, tr
