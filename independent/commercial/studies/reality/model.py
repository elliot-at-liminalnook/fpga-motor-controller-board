"""The models under test, and nothing else. SPDX-License-Identifier: MIT. OUR SIMULATION of recorded joints.

Every function here gets only what a drive or a script would know beforehand. Hidden targets arrive as NaN (see study.py),
so a peek would show up as NaN in the prediction."""
import ctypes as C, functools, hashlib, os, re, subprocess as sp
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from ...openstack import robot
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; WORK = TOP / "build/reality"
CODE = [HERE / "joint.cpp", TOP / "openstack/twin/joint.hpp", TOP / "bench/plant.hpp", TOP / "bench/json.hpp"]
RATIO = 50.                    # only its products with kt and rotor inertia can be seen from outside, so any number gives the same answer (a test checks)
SPRING = 1300.                 # N.m/rad. The recorded torque IS this spring's twist times a constant; found on the first part of the development walk
NAMES = "k_nm_a zero_a f0_nm f1 drag_nm_s kgm2 damp_nm_s lead_samples".split()
SCALE = np.array([3, 1, 2, .2, 1, .16, 1, 1.]); LOW = np.array([.3, -5, 0, 0, 0, .1, 0, -4]); HIGH = np.array([3, 5, 10, 5, 20, 5, 50, 6.])
FRICTION = dict(law=None, none=(0., 0.), library=(4.25, .1))      # free, switched off, the 'harmonic' preset of bench/joints.json


@functools.cache
def lib():
    so = WORK / f"joint-{hashlib.sha256(b''.join(f.read_bytes() for f in CODE)).hexdigest()[:12]}.so"
    if not so.exists():
        WORK.mkdir(parents=True, exist_ok=True); t = so.with_suffix(f".{os.getpid()}.tmp"); sp.run(["g++", "-std=c++20", "-O2", "-shared", "-fPIC", str(CODE[0]), "-o", str(t)], check=True); t.rename(so)
    L = C.CDLL(str(so)); d = np.ctypeslib.ndpointer(float, flags="C"); L.rl_forward.argtypes = [C.c_long, C.c_double, C.c_int] + [d] * 5; L.rl_need.argtypes = [C.c_long, C.c_double, C.c_int, C.c_double] + [d] * 5; L.rl_need.restype = None
    L.rl_heat.argtypes = [C.c_long, C.c_double, d, d, C.c_double, C.c_double, d]; L.rl_heat.restype = None; return L


# --- geared joint with a spring: motor current and link angle in, torque at the output and gear twist out
def forward(x, i, q, dt=.0025, sub=10, ratio=RATIO, spring=SPRING):
    """x: NAMES. -> output torque N.m, gear side minus link side rad"""
    i, q = (np.ascontiguousarray(a, float) for a in (i, q)); T, w = np.empty(len(i)), np.empty(len(i))
    if lib().rl_forward(len(i), dt, sub, np.array([ratio, *x[:6], spring, x[6], x[7]], float), i, q, T, w): return T * 0 + 1e3, w * 0 + 1
    return T, w


def fit_joint(i, q, T, friction="law", every=3):
    """Least squares on the rows given. Hidden rows must not be passed at all."""
    if not np.isfinite(T).all(): raise ValueError("a hidden row reached the fit")
    f = FRICTION[friction]; free = [k for k in range(8) if f is None or k not in (2, 3)]
    def full(z): x = np.zeros(8); x[free] = z; x = x * SCALE; x[2:4] = x[2:4] if f is None else f; return x
    r = least_squares(lambda z: (forward(full(z), i, q)[0] - T)[::every], np.array([1, 0, .5, .3, .5, 1, 1, .5])[free], bounds=(LOW[free], HIGH[free]), loss="soft_l1", f_scale=2., diff_step=1e-3, max_nfev=25); return full(r.x)


def line(i, T): return np.linalg.lstsq(np.c_[i, np.ones_like(i)], T, rcond=None)[0]


# --- drive: the torque it is asked for, from its position law
def shift(a, n): return np.concatenate([a[:1].repeat(n), a[:len(a) - n]]) if n > 0 else np.concatenate([a[-n:], a[-1:].repeat(-n)]) if n else a


def asked(d, j, gain=1., damp=None, late=0, seen=0, off=0.):
    """kp (target - angle) + kd (target speed - speed) + feed-forward, as Short::regulate. damp None: the damping on record.
    late: samples the command takes to act. seen: samples by which the angle leads the torque."""
    q, v = shift(d["q"][:, j], seen), shift(d["v"][:, j], seen); g = lambda k: shift(d[k][:, j], late); return gain * g("kp") * (g("qc") - q) + (g("kd") if damp is None else damp) * (g("vc") - v) + g("tc") + off


def fit_drive(d, j, rows):
    """Gain, damping, offset and two delays, on rows where the walking gains are active."""
    T = d["T"][:, j]; best = None
    if not np.isfinite(T[rows]).all(): raise ValueError("a hidden row reached the fit")
    for late in range(0, 9):
        for seen in range(0, 5):
            q, v = shift(d["q"][:, j], seen), shift(d["v"][:, j], seen); X = np.c_[shift(d["kp"][:, j], late) * (shift(d["qc"][:, j], late) - q), -v, np.ones_like(v)][rows]; c, *_ = np.linalg.lstsq(X, T[rows], rcond=None); e = np.abs(X @ c - T[rows]).mean()
            if best is None or e < best[0]: best = (e, dict(gain=float(c[0]), damp=float(c[1]), off=float(c[2]), late=late, seen=seen))
    return best[1]


# --- stiff arm: commanded motion and payload in, motor current out
LINKS = "shoulder upper_arm forearm wrist_1 wrist_2 wrist_3".split()
def arm(folder, load, com=.05):
    """The UR5 body from the maker's published masses, in our own body engine."""
    p, k = ((Path(folder) / f).read_text() for f in ("physical_parameters.yaml", "default_kinematics.yaml")); S = lambda v: " ".join(repr(float(q)) for q in v)
    num = lambda s, key: float(re.search(rf"^\s*{key}:\s*(-?[\d.e-]+)", s, re.M).group(1)); blk = lambda s, name, ind: re.search(rf"^{' ' * ind}{name}:\n((?:{' ' * (ind + 1)}+.*\n)+)", s, re.M).group(1); ten, rot = blk(p, "tensor", 2), blk(p, "rotation", 2); x = ['<robot name="ur5"><link name="base"/>']
    for a, n in enumerate(LINKS):
        c, r, o = blk(p, n + "_cog", 4), blk(rot, n, 4), blk(k, n, 2); I = " ".join(f'{q}="{num(blk(ten, n, 4), q)}"' for q in "ixx ixy ixz iyy iyz izz".split()); E = lambda s: [num(s, q) for q in ("roll", "pitch", "yaw")]
        x += [f'<link name="{n}"><inertial><origin xyz="{S(num(c, q) for q in "xyz")}" rpy="{S(E(r))}"/><mass value="{num(p, n + "_mass")}"/><inertia {I}/></inertial></link>', f'<joint name="j{a + 1}" type="continuous"><origin xyz="{S(num(o, q) for q in "xyz")}" rpy="{S(E(o))}"/><parent link="{LINKS[a - 1] if a else "base"}"/><child link="{n}"/><axis xyz="0 0 1"/></joint>']
    x.append(f'<link name="load"><inertial><origin xyz="0 0 {com}"/><mass value="{load}"/><inertia ixx="0.001" iyy="0.001" izz="0.001"/></inertial></link><joint name="hold" type="fixed"><parent link="wrist_3"/><child link="load"/></joint></robot>')
    WORK.mkdir(parents=True, exist_ok=True); f = WORK / f"ur5-{load:.4f}-{com}-{os.getpid()}.urdf"; f.write_text("\n".join(x)); r = robot.open(f); f.unlink(); return r


def loads(r, q, v, a): return np.array([r.inverse(*z) for z in zip(q, v, a)])


def need(x, v, a, T, dt=.008, sub=4, ratio=100.):
    """x: k N.m/A, zero A, f0, f1, drag, reflected inertia. -> current A"""
    v, a, T = (np.ascontiguousarray(z, float) for z in (v, a, T)); i = np.empty(len(v)); lib().rl_need(len(v), dt, sub, ratio, np.array(x, float), v, a, T, i); return i


NEED = np.array([10, .1, 5, .2, 10, 1.])
def fit_need(parts, friction=True):
    """parts: [(v, a, T, i)] of one joint."""
    if not all(np.isfinite(p[3]).all() for p in parts): raise ValueError("a hidden row reached the fit")
    free = [0, 1, 2, 3, 4, 5] if friction else [0, 1, 5]
    def full(z): x = np.zeros(6); x[free] = z; return x * NEED
    r = least_squares(lambda z: np.concatenate([need(full(z), v, a, T) - i for v, a, T, i in parts]), np.array([1, 0, 1, .5, .5, .5])[free], bounds=(np.array([.2, -10, 0, 0, 0, 0])[free], np.array([5, 10, 10, 10, 20, 20.])[free]), loss="soft_l1", f_scale=.1, diff_step=1e-3, max_nfev=60); return full(r.x)


# --- heat: current squared in, housing temperature out
def heat(p, i2, T0, dt, rwc=.5, cw=30.):
    """p: K/s per A2, K/s idle, time constant s, room C. Two lumps as in Short::cool_down, housing heat capacity set to 1000 J/K, which cancels."""
    c = 1000.; o = np.empty(len(i2)); lib().rl_heat(len(i2), dt, np.array([p[0] * c, p[1] * c, rwc, cw, p[2] / c, c, p[3]], float), np.ascontiguousarray(i2, float), T0, T0, o); return o


def fit_heat(i2, T, rows, T0, dt, idle):
    """idle False: only winding heat, as in the open environment. idle True: plus a constant heat source inside the joint."""
    if not np.isfinite(T[rows]).all(): raise ValueError("a hidden row reached the fit")
    def full(z): return np.array([z[0] * 1e-3, z[1] * 1e-2 if idle else 0, z[2] * 1000, T0])
    best = None
    for tau in (.3, 1, 3):
        r = least_squares(lambda z: (heat(full(z), i2, T0, dt) - T)[rows], [1, .5, tau], bounds=([0, 0, .05], [1e3, 50, 20]), max_nfev=60)
        if best is None or r.cost < best.cost: best = r
    return full(best.x)
