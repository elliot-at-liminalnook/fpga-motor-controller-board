# SPDX-License-Identifier: MIT
"""Joints, friction families and the C plant. Our simulation; nothing measured.

Friction sizes come from published measurements (external/mechanics/library.json):
planetary 0.37 N.m + 8.8% (AK80-9), cable under 0.4%, hobby servo about 0.08 N.m
at 0.14 N.m of load. Shapes, spreads and everything marked E are our estimates.
"""
import ctypes, hashlib, os, subprocess
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]
FS = 8000
F = ["N", "kt", "Jr", "JL", "k", "d", "bl", "grav", "gphase", "Fc", "g", "Fs", "vs", "B", "Bn", "pn"]
F2 = ["asym", "rm", "rphase", "mo", "mphase", "tr", "imax", "ibw", "kp", "kd", "ffc", "Jhat", "Ghat",
      "vmax", "amax", "qlo", "qhi", "dwell", "enc_noise", "enc_ecc", "enc_lsb", "pll_hz", "lever"]


class Joint(ctypes.Structure):
    _fields_ = [(n, ctypes.c_double) for n in F] + [("dl", ctypes.c_double * 3), ("wt", ctypes.c_double * 3)] + [(n, ctypes.c_double) for n in F2]


class Hit(ctypes.Structure):
    _fields_ = [(n, ctypes.c_double) for n in ("body_k", "body_c", "body_m", "gap", "t_wall", "delay")] + \
               [("react", ctypes.c_int64), ("retreat", ctypes.c_double), ("min_speed", ctypes.c_double), ("max_speed", ctypes.c_double)]


def lib():
    src = HERE / "plant.c"; out = TOP / "build" / "disturbance"; out.mkdir(parents=True, exist_ok=True)
    so = out / f"plant-{hashlib.sha256(src.read_bytes()).hexdigest()[:12]}.so"
    if not so.exists():
        tmp = so.with_suffix(f".{os.getpid()}")
        subprocess.run(["gcc", "-O2", "-Wall", "-Werror", "-shared", "-fPIC", "-o", tmp, src, "-lm"], check=True); os.replace(tmp, so)
    L = ctypes.CDLL(str(so)); L.run.restype = ctypes.c_int
    L.run.argtypes = [ctypes.POINTER(Joint), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int64, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_void_p]
    return L


LIB = lib()
COLS = "i q v ql ext vm aL moving aref".split()

# Motor and inertia: revb/profiles.json at the pin (P, arm, H). lsb: one converter code of the stock board,
# adapters/moteus/README.md (c1 20.1 mA, n1 and x1 80.6 mA). E: stiffness, gravity share, levers, bandwidths.
D = np.pi / 180
JOINTS = {
    "finger_spur":   dict(N=10, kt=.02, J=5e-4, k=100, bl=.25*D, grav=.03, Fc=.040, g=.30, vmax=2, amax=20, lever=.035, imax=5, lsb=.0201, f=15, span=1.0),
    "finger_tendon": dict(N=10, kt=.02, J=5e-4, k=2, bl=0, grav=.03, Fc=.0045, g=.0128, vmax=2, amax=20, lever=.035, imax=5, lsb=.0201, f=6, span=1.0),
    "arm_planetary": dict(N=8, kt=.05, J=.05, k=1614, bl=.33*D, grav=1.6, Fc=.4057, g=.0965, vmax=5, amax=50, lever=.4, imax=30, lsb=.0806, f=8, span=1.6),
    "arm_cable":     dict(N=8, kt=.05, J=.05, k=1614, bl=0, grav=1.6, Fc=.03, g=.004, vmax=5, amax=50, lever=.4, imax=30, lsb=.0806, f=8, span=1.6),
    "leg_planetary": dict(N=8, kt=.08, J=.2, k=1614, bl=.33*D, grav=5, Fc=.4057, g=.0965, vmax=12, amax=100, lever=.4, imax=60, lsb=.0806, f=8, span=2.0),
}
DEV, HELD = ("dahl", "stribeck"), ("ripple", "maxwell_asym", "power_law")
# 33 was the confirmation cohort of the first pass. An outside review tuned new filters on it, so it is spent.
# 44 was spent finding that the sensor model redrew its gain error for every recording.
COHORT = {"development": 11, "selection": 22, "confirmation": 55}


def unit(joint, family, cohort, idx, cond="cold"):
    """One physical joint. The same seed gives the same unit under every condition."""
    b = JOINTS[joint]; r = np.random.default_rng([COHORT[cohort], idx, list(JOINTS).index(joint)])
    u = lambda a, c: float(r.uniform(a, c)); ln = lambda s: float(np.exp(r.normal(0, s)))
    p = dict(N=b["N"], kt=b["kt"] * ln(.03), Jr=.1 * b["J"], JL=.9 * b["J"] * ln(.05), k=b["k"] * ln(.3), bl=b["bl"] * u(.5, 1.2),
             grav=b["grav"] * ln(.05), gphase=u(-.5, .5), Fc=b["Fc"] * ln(.25), g=b["g"] * ln(.2))
    p["d"] = 2 * .05 * np.sqrt(p["k"] * p["JL"])          # E: 5% of critical, link against a held motor
    vm = b["vmax"]; p.update(Fs=0, vs=.05 * vm, B=u(.1, .4) * p["Fc"] / vm, Bn=0, pn=1, asym=0, rm=0, mo=1, tr=0, rphase=u(0, 6.28), mphase=u(0, 6.28))
    dl, wt = [u(.002, .01), 1, 1], [1, 0, 0]
    r2 = [u(0, 1) for _ in range(8)]                      # drawn for every family so streams stay aligned
    if family == "stribeck": p.update(Fs=(.1 + .4 * r2[0]) * p["Fc"], vs=(.01 + .04 * r2[1]) * vm)
    if family == "ripple": p.update(rm=.08 + .17 * r2[0], mo=36, tr=(.1 + .3 * r2[1]) * p["Fc"], Fs=.1 * p["Fc"], vs=.02 * vm)
    if family == "maxwell_asym": p["asym"] = (.05 + .15 * r2[0]) * (1 if r2[1] > .5 else -1); dl, wt = [.0008, .006, .03], [.4, .3, .3]
    if family == "power_law": p.update(Bn=(.4 + .8 * r2[0]) * p["Fc"] / vm**.5, pn=.5, B=0, Fc=.6 * p["Fc"], Fs=.3 * p["Fc"], vs=.03 * vm)
    if cond == "warm":                                    # DLR: harmonic friction fell to 42% from 24 to 50 C at top speed
        for n, s in (("Fc", .7), ("Fs", .7), ("B", .42), ("Bn", .42)): p[n] *= s
    if cond == "worn":                                    # E: no published wear figure used
        p["Fc"] *= 1.3; p["g"] *= 1.2; p["bl"] *= 2; p["rm"] *= 1.5
    if cond == "load": p["JL"] *= 1.15; p["grav"] *= 1.15  # E: an unannounced 15% heavier link
    w = 2 * np.pi * b["f"]; J = b["J"]
    p.update(imax=b["imax"], ibw=1000, kp=J * w * w, kd=1.6 * J * w, ffc=.6 * b["Fc"], Jhat=J, Ghat=b["grav"], vmax=vm, amax=b["amax"],
             qlo=-b["span"] / 2, qhi=b["span"] / 2, dwell=.3, enc_noise=3e-4, enc_ecc=u(.001, .006), enc_lsb=2 * np.pi / 16384, pll_hz=400, lever=b["lever"])
    s = Joint(**p); s.dl[:] = dl; s.wt[:] = wt
    return s


def run(p, dur, seed, ext=None, hit=None, log=True):
    n = int(round(dur * FS)); out = np.empty((n, 9), np.float32) if log else None; imp = np.zeros(8)
    e = None if ext is None else np.ascontiguousarray(ext, float)
    if e is not None and len(e) != n: raise ValueError("ext length")
    rc = LIB.run(ctypes.byref(p), None if e is None else e.ctypes.data, None if hit is None else ctypes.addressof(hit), n, seed,
                 None if out is None else out.ctypes.data, imp.ctypes.data)
    if rc: raise RuntimeError("plant diverged")
    return (out, imp)


LIB.dahl.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_double, ctypes.c_void_p]; LIB.dahl.restype = None


def dahl(q, delta):
    q = np.ascontiguousarray(q, float); z = np.empty(len(q)); LIB.dahl(q.ctypes.data, len(q), delta, z.ctypes.data); return z
