# SPDX-License-Identifier: MIT
"""Actuators, virtual units, finger tasks and scoring. All results are our simulation."""
import ctypes as C, json, math, subprocess
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent.parent
PARAMS = ROOT / "vendor/bam/bam/params"; G = 9.80665; GF = 0.00980665; LEVER = 0.035; SKIN = 0.6e-3


def struct(name, fields):
    return type(name, (C.Structure,), {"_fields_": [(f, C.c_double) for f in fields.split()]})

Act = struct("Act", "kt R V J fb fs lm le lms les lmq leq vs al visc steps qpos lever backlash current_mode umax cog cogn off noise Ts delay slew")
Cal = struct("Cal", "fscale gain sensor soff sgain snoise stau ksn skinn")
World = struct("World", "ks mf gap d1 p creep tcreep cc skin")
Law = struct("Law", "ki kp kx kd fc dith dn va thr est react")
Out = struct("Out", "ok peak e1 e2 e3 t1 detect heat")
class Task(C.Structure): _fields_ = [("T", C.c_double), ("sched", C.c_double * 24), ("n", C.c_int), ("kind", C.c_int), ("a", C.c_double * 8)]


def lib():
    so = ROOT / "build/fingers.so"; src = HERE / "finger.c"
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        so.parent.mkdir(exist_ok=True); tmp = so.with_suffix(".tmp%d" % __import__("os").getpid())
        subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(tmp), str(src), "-lm"], check=True); tmp.replace(so)
    l = C.CDLL(str(so)); l.friction.restype = l.contact.restype = C.c_double; l.contact.argtypes = [C.POINTER(World), C.c_double]; l.friction.argtypes = [C.POINTER(Act)] + [C.c_double] * 3
    l.ramp.restype = C.c_double; l.ramp.argtypes = [C.c_double] * 4
    P = C.POINTER; d = C.c_double
    l.run.argtypes = [P(Act), P(Cal), P(World), P(Law), P(Task), C.c_uint64, d, P(Out), P(d), C.c_int, P(d), P(d), C.c_int]
    return l

_L = None
def L():
    global _L
    _L = _L or lib(); return _L


SLOPE_UNIT = 1.977      # V/s per count of PWM Slope(62): 1.977 mV/ms, 1 to 255, default 140 (ROBOTIS XL330-M288 page)


def bam(name, V, counts, qpos=2 * math.pi / 4096, **k):
    """BAM m6 parameters, fitted by its authors to real servos (their logs are unpublished)."""
    p = json.loads((PARAMS / name / "m6.json").read_text())
    return dict(kt=p["kt"], R=p["R"], V=V, J=p["armature"], fb=p["friction_base"], fs=p["friction_stribeck"],
                lm=p["load_friction_motor"], le=p["load_friction_external"], lms=p["load_friction_motor_stribeck"],
                les=p["load_friction_external_stribeck"], lmq=p["load_friction_motor_quad"], leq=p["load_friction_external_quad"],
                vs=p["dtheta_stribeck"], al=p["alpha"], visc=p["friction_viscous"], qpos=qpos,
                steps=p["kt"] * V / p["R"] / counts / LEVER, **k)


def xm430():
    """Our fit to the published XM430-W350 bench logs (external/mechanics/dxl_result.json)."""
    r = json.loads((ROOT / "external/mechanics/dxl_result.json").read_text())["xm430"]; f = r["fit_all"]["extended"]
    return dict(kt=f["K"], R=r["voltage_check"]["all"]["R_ohm"], V=12, J=f["Jr"], fb=f["Fc"], fs=f["Fs"], lm=f["g"] / f["K"],
                le=0, lms=0, les=0, lmq=0, leq=0, vs=f["stribeck_rad_s"], al=2, visc=f["B"], qpos=2 * math.pi / 4096,
                current_mode=1, steps=2.69e-3 * f["K"] / LEVER, backlash=math.radians(0.25) * LEVER, umax=25, Ts=2e-3, delay=2e-3)


def volts(p): return p["kt"] / p["R"] / LEVER      # N at the pad per volt, standing still


def xl330(slope=255):
    """The maker's output ramp is on. We assume the owner raises it from 140 to its limit of 255."""
    a = bam("xl330", 5.0, 885, backlash=math.radians(0.5) * LEVER, umax=15, Ts=2e-3, delay=2e-3); a["slew"] = slope * SLOPE_UNIT * volts(a); return a


def gl30(off_ma, noise_ma, step_ma=0.0, fric=1.0):
    """GL30 gimbal motor, 8:1 cable reduction. Motor values and cable friction are the
    project's (b4a9646 revc/force/affordable/motors.py, docs/rev-c/force/ROUTING.md)."""
    N = 8.0; kt = 0.032909 * N; per_a = kt / LEVER; cog = 0.07e-3 * math.sqrt(2) * N / LEVER
    return dict(kt=kt, R=1.5 * 0.765, V=12, J=2.42e-6 * N * N, fb=0.08238 * LEVER * fric, fs=0, lm=0, le=0.0128 * fric, lms=0, les=0, lmq=0,
                leq=0, vs=1, al=1, visc=0.0005, steps=step_ma * 1e-3 * per_a, qpos=2 * math.pi / 16384 / N, backlash=0, current_mode=1, umax=20,
                cog=cog, cogn=84 * N / (2 * math.pi * LEVER), off=off_ma * 1e-3 * per_a, noise=noise_ma * 1e-3 * per_a, Ts=1e-3, delay=1e-3)

SERVOS = {
    "xl330": xl330,
    "xl330_slope140": lambda: xl330(140),
    "sts3215": lambda: bam("feetech_sts3215_12V", 12.0, 1000, backlash=math.radians(0.5) * LEVER, umax=25, Ts=2e-3, delay=2e-3),
    "xm430": xm430,
    # moteus c1 at its finest amplifier setting, 10 mA a code. Its noise is unmeasured, so three levels are run. These are
    # errors in the real current held for 1 ms. Noise that changes at every 30 kHz sample is worth 5.5 times less (static.py).
    "gl30_bought": lambda: gl30(10, 6, 10),
    "gl30_bought_n16": lambda: gl30(10, 16.5, 10),
    "gl30_bought_n47": lambda: gl30(10, 47, 10),
    "gl30_custom": lambda: gl30(1, 2),
}
CONTACTS = [(3e-3, 2.0), (1.25e-3, 2.0), (1 / 2500, 1.0), (1 / 20000, 1.0)]   # soft, ordinary, stiff, hard (rev-c TOUCH, GRIP)


def units(seed, n):
    """Virtual units. The controller gets calibrations with these errors, never the truth."""
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        d1, p = CONTACTS[i % 4]
        out.append(dict(fric=float(np.clip(np.exp(r.normal(0, 0.2)), 0.6, 1.6)), fscale=1 + float(np.clip(r.normal(0, 0.1), -.25, .25)),
                        gain=1 + r.normal(0, 0.03), off=r.normal(), soff=r.uniform(-2e-3, 2e-3), sgain=1 + r.uniform(-.005, .005),
                        ks=r.uniform(.8, 1.2), gap=r.uniform(.21e-3, 1.7e-3), d1=d1 * r.uniform(.85, 1.15), p=p, wall=r.uniform(.5e-3, 3.5e-3),
                        mu=r.uniform(.35, .7), mass=r.uniform(.1, .36), req=r.uniform(1.1, 1.3), seed=int(r.integers(1, 2**40))))
    return out


def build(kind, u, sensor, ks, over=None, sens=None, skin=SKIN, skin_true=1.0):
    a = dict(SERVOS[kind]()); a.update(over or {})
    for k in ("fb", "fs", "lm", "le", "lms", "les", "lmq", "leq"): a[k] *= u["fric"]
    a["off"] = a.get("off", 0) * u["off"]; a.setdefault("lever", LEVER)
    s = dict(soff=u["soff"], sgain=u["sgain"], snoise=2e-3, stau=1e-3); s.update({k: v * (u[k] / 2e-3 if k == "soff" else 1) for k, v in (sens or {}).items()})
    return Act(**a), Cal(fscale=u["fscale"], gain=u["gain"], sensor=float(sensor), ksn=ks, skinn=skin, **s), dict(ks=ks * u["ks"], mf=.015, gap=u["gap"], d1=u["d1"], p=u["p"], creep=0, tcreep=.3, cc=.5, skin=skin * skin_true)


def sim(a, c, w, law, T, rows, kind=0, args=(), win=(), seed=1, dt=5e-5, trace=0):
    t = Task(T=T, n=len(rows), kind=kind); t.sched[:2 * len(rows)] = [x for r in rows for x in r]; t.a[:len(args)] = list(args)
    o = Out(); n = len(win); W = (C.c_double * max(1, 2 * n))(*[x for r in win for x in r]); R = (C.c_double * max(1, 3 * n))()
    tr = np.zeros((trace, 5)) if trace else None
    rc = L().run(a, c, World(**w), law, t, seed, dt, o, W, n, R, tr.ctypes.data_as(C.POINTER(C.c_double)) if trace else None, trace)
    if rc: o.peak = 1e9; o.e1 = o.e2 = 1e9
    return o, [tuple(R[3 * i:3 * i + 3]) for i in range(n)], tr

TASKS = ("touch", "fragile", "one_gram", "hold", "squeeze", "slip", "bump", "track")
RAMP = [(q, (GF ** .45 + (4 ** .45 - GF ** .45) * (3 * q * q - 2 * q ** 3)) ** (1 / .45)) for q in (0, .25, .5, .75, 1)]


def score(task, a, c, w0, u, law, dt=5e-5):
    """(passed, badness). Limits: docs/rev-c/force/affordable/PROTOCOL.md at b4a9646."""
    w = dict(w0); S = u["seed"]; near = lambda W, f, tol: max(abs(W[1] - f), abs(W[2] - f)) / tol
    if task == "touch":
        o, W, _ = sim(a, c, w, law, .44, [(0, GF)], win=[(.395, .44)], seed=S, dt=dt)
        b = max(near(W[0], GF, .5 * GF), o.peak / (2 * GF))
    elif task == "fragile":
        o, W, _ = sim(a, c, w, law, .9, [(0, .1), (.5, .1), (.5, -1)], win=[(.455, .5)], seed=S, dt=dt)
        b = max(near(W[0], .1, .01), o.peak / .15, 1 if 0 <= o.e3 <= .85 else 3)
    elif task == "one_gram":
        m = []
        for d in (GF, 0, -GF):
            _, W, _ = sim(a, c, w, law, 1.7, [(0, .3), (.2, .3), (.8, 4.5), (1.3, 4.5), (1.3, 4.5 + d), (1.5, 4.5 + d), (1.5, 4.5), (1.7, 4.5)],
                          win=[(1.255, 1.3), (1.455, 1.5), (1.655, 1.7)], seed=S, dt=dt); m.append(W)
        b = 0
        for W, d in ((m[0], GF), (m[2], -GF)):
            for ref in (W[0][0], W[2][0], m[1][1][0]): b = max(b, abs(W[1][0] - ref - d) / (.25 * GF))
            b = max([b] + [abs(x[0] - y) / .1 for x, y in zip(W, (4.5, 4.5 + d, 4.5))] + [(x[2] - x[1]) / (2 * GF) for x in W])
    elif task == "hold":
        w.update(creep=.2); o, W, _ = sim(a, c, w, law, 1.7, [(0, .1), (.1, .1), (.4, 1), (1.7, 1)], win=[(.9, 1.7)], seed=S, dt=dt)
        b = max(near(W[0], 1, .05), abs(W[0][0] - 1) / .02)
    elif task == "squeeze":
        rows = [(0, GF), (.44, GF)] + [(.44 + .15 * q, f) for q, f in RAMP[1:]] + [(.79, 4)] + [(.79 + .15 * (1 - q), f) for q, f in RAMP[-2::-1]] + [(1.34, GF)]
        o, W, _ = sim(a, c, w, law, 1.34, rows, win=[(.395, .44), (.745, .79), (1.295, 1.34), (.44, 1.34)], seed=S, dt=dt)
        b = max(near(W[0], GF, .5 * GF), near(W[2], GF, .5 * GF), near(W[1], 4, .08), o.peak / 4.4, 0 if W[3][1] > 0 else 3)
    elif task in ("slip", "slip_firm"):
        Wt = u["mass"] * G; N0 = min(1.3 * Wt / 2 / u["mu"], 5.0); mu0 = 1.3 * Wt / 2 / N0; mu1 = Wt / 2 / (u["req"] * N0); w["gap"] = .3e-3
        firm = task == "slip_firm"; T0 = .6; rows = [(0, .3), (.15, .3), (.4, N0 * (1.4 if firm else 1))]
        o, _, _ = sim(a, c, w, law, 1.0, rows, 2, (T0, Wt, mu0, mu1), seed=S, dt=dt)
        b = max(o.e3 / 2e-3, o.peak / 7.5, 1 if o.t1 < T0 + .25 else 3)
        if not firm:
            q, _, _ = sim(a, c, w, law, 1.0, rows, 2, (T0, Wt, mu0, mu0), seed=S, dt=dt)
            b = max(b, 3 if o.detect < T0 or q.detect >= 0 or q.e3 > 1e-3 else 0)
    elif task == "bump":
        w["gap"] = u["wall"]; o, _, _ = sim(a, c, w, law, .5, [(0, 0)], 3, (.02, .004), seed=S, dt=dt)
        w["gap"] = 1; f, _, _ = sim(a, c, w, law, .3, [(0, 0)], 3, (.02, .004), seed=S, dt=dt)
        lat = o.detect - o.ok; ok = o.ok >= 0 and -1e-4 <= lat
        b = max(o.peak / 1.0, lat / .015 if ok else 4, 1 if 0 <= o.e3 <= o.ok + .15 else 3, 1 if 0 <= f.t1 <= .25 and f.detect < 0 or 0 <= f.t1 < f.detect else 3)
    elif task == "track":
        o, _, _ = sim(a, c, w, law, 1.5, [(0, .1), (.1, .1), (.35, 1)], 1, (.5, .1, 5), seed=S, dt=dt)
        b = max(o.e1 / .025, o.e2 / .075)
    b = float(b) if math.isfinite(b) else 1e9
    return b <= 1, b
