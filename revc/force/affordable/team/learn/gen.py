"""Generate logged finger traces for estimator learning (slug: learn).

Runs the frozen C++ bench (team/common.py wrappers, read-only) with the
previous agent's staged controller on the GM2804 model ("gm28") or the
FIT0483 geared motor ("micro"). Adds a declared manufacturing spread to the
PLANT only (the controller keeps nameplate constants). Saves 2 kHz block
summaries (10 frames of 50 us) per trace into revc/out/affordable/team/learn.

Deployable columns (what a finger could log): request, sensed, estimated,
iq (mean measured current over the block), icmd (current setpoint), volt,
enc (encoder contact-equivalent position), vel (controller velocity).
Truth columns (station only, never a deployed input): force (mean actual
contact force over the block), fmax.

Usage: python3 -B -m revc.force.affordable.team.learn.gen POP N [START] [MOTOR] [SHIFT]
SHIFT in: none, hot, worn, stiff, scale (see SHIFTS).
"""
from __future__ import annotations
import sys, time
import numpy as np
from .. import common as c
from ... import lab, jobs as j
from .... import finger

OUT = c.OUT / "learn" / "data"
BLOCK = 10                       # 10 frames x 50 us = 0.5 ms -> 2 kHz
HZ = finger.FS / BLOCK

# Declared plant spread (ASSUMPTION, not measured): unit-to-unit variation of
# a cheap gimbal motor + cable drive. Multiplicative factors on world fields.
SPREAD = dict(kt=("normal", .04), r=("normal", .05), dry=("lognormal", .30),
              viscous=("lognormal", .30), per_load=("lognormal", .40))

# Distribution shifts used only on development devices at test time.
# hot: +40 K winding. Copper resistance +0.393 %/K (calculation from the
#   standard copper temperature coefficient); NdFeB torque constant -0.12 %/K
#   (typical published reversible Br coefficient, see LEARN.md); grease
#   viscosity -30 % (assumption).
# worn: dry and load-dependent friction doubled (assumption, wear-like).
# stiff: surface compliance x0.3 (3.3x stiffer surface than its material).
# scale: controller's force sensor gain error 0.8 (actual = request/0.8);
#   used to expose models that copy the request.
SHIFTS = {"none": {}, "hot": dict(kt=1 - .0012 * 40, r=1 + .00393 * 40, viscous=.7),
          "worn": dict(dry=2., per_load=2.), "stiff": dict(pad=.3), "scale": {},
          # w135: friction wear x1.35, the level at which adversary (BULLETIN 17:39)
          # found the control creep term fragile.
          "w135": dict(dry=1.35, per_load=1.35)}


def spread(case, base):
    rng = np.random.default_rng([case.seed, case.index, 4242])
    w = {}
    for k, (kind, s) in SPREAD.items():
        f = rng.normal(1, s) if kind == "normal" else rng.lognormal(0, s)
        w[k] = base[k] * float(np.clip(f, .5, 2.5))
    return w


def excitation(rng, seconds=2.0):
    """Random force request: steps, ramps, holds, small sinusoids, releases."""
    n = int(round(seconds * finger.FS))
    t = np.zeros(n)
    k = 0
    while k < n:
        d = int(rng.uniform(.05, .30) * finger.FS)
        kind = rng.choice(["step", "ramp", "sine", "zero"], p=[.4, .25, .2, .15])
        lvl = float(np.exp(rng.uniform(np.log(.005), np.log(3.5))))
        seg = np.full(min(d, n - k), lvl)
        if kind == "ramp":
            seg = np.linspace(t[k - 1] if k else 0., lvl, len(seg))
        elif kind == "sine":
            tt = np.arange(len(seg)) / finger.FS
            seg = lvl * (1 + .15 * np.sin(2 * np.pi * rng.uniform(1, 15) * tt))
        elif kind == "zero":
            seg[:] = 0.
        t[k:k + len(seg)] = seg
        k += len(seg)
    t[:int(.05 * finger.FS)] = 0.
    return t


def station():
    """Declared station calibration request (3.2 s): two slow 0-4 N-0 ramps,
    a 1 N hold with a 5 Hz +-0.1 N wobble, light steps, releases between."""
    fs = finger.FS
    seg = [np.zeros(int(.1 * fs)), np.linspace(0, 4, int(.6 * fs)), np.linspace(4, 0, int(.6 * fs)),
           np.zeros(int(.1 * fs)), np.linspace(0, 2, int(.2 * fs)), np.linspace(2, .3, int(.3 * fs)),
           1. + .1 * np.sin(2 * np.pi * 5 * np.arange(int(.4 * fs)) / fs)]
    for lv in (.01, .03, .1, .5):
        seg += [np.full(int(.15 * fs), lv)]
    seg += [np.zeros(int(.2 * fs))]
    return np.concatenate(seg)


# E2 cheap force sensor (ASSUMPTION, low-cost piezoresistive/elastomer-like
# pickup before calibration). Fields of sim/rig.def applied per device; the
# controller keeps nominal load_scale/tare, so it closes the loop on the
# distorted reading. Units: N, N per (x/sensor_range)^2, N/K.
SENSOR = dict(beta=("uniform", .8, 1.2), bias=("normal", 0., .03),
              nonlin=("normal", 0., .15), memory=("uniform", .01, .05),
              relax=("uniform", .02, .10), temp0=("normal", 0., .003))
SENSOR_SHIFTS = {"temp": dict(temperature=15.), "aged": dict(memory=2., relax=2.)}


# E2b "good" sensor (ASSUMPTION, order of the candidates' sensors: hysteresis of
# a few tenths of a gf as assumed for the Hall/steel-spring and load-cell
# candidates on the bulletin): gain +-5 %, 1/10 of the distortions above.
SENSOR_GOOD = dict(beta=("uniform", .95, 1.05), bias=("normal", 0., .01),
                   nonlin=("normal", 0., .02), memory=("uniform", .0005, .003),
                   relax=("uniform", .0, .01), temp0=("normal", 0., .0005))


def sensor(case, shift="none", good=False):
    rng = np.random.default_rng([case.seed, case.index, 5151])
    r = {}
    for k, (kind, a, b) in (SENSOR_GOOD if good else SENSOR).items():
        r[k] = float(rng.uniform(a, b) if kind == "uniform" else rng.normal(a, b))
    for k, v in SENSOR_SHIFTS.get(shift, {}).items():
        if k in r:
            r[k] *= v
    return r


def profile(case, motor="gm28", shift="none", rng=None):
    cheap_sensor = motor.endswith("s") or motor.endswith("h")
    good = motor.endswith("h")
    motor = motor[:-1] if cheap_sensor else motor
    q = c.cheap(case, motor)
    if cheap_sensor:
        q = q.modify(rig=sensor(case, shift, good))
    w = spread(case, q.world)
    sh = SHIFTS.get(shift, {})
    for k, v in sh.items():
        if k == "pad":
            w["pad"] = case.world["pad"] * v
        else:
            w[k] = w[k] * v
    law = {}
    if rng is not None:  # vary the station controller so request != force
        law = dict(load_scale=float(rng.uniform(.9, 1.1)))
    if shift == "scale":
        law = dict(load_scale=.8)
    if shift.startswith("g") and shift[1:].isdigit():   # e.g. g095: wrong/drifted gain 0.95
        law = dict(load_scale=int(shift[1:]) / 100.)
    return q.modify(world=w, law=law)


def summarize(y):
    n = len(y) // BLOCK
    def last(a): return np.asarray(a[:n * BLOCK]).reshape(n, BLOCK)[:, -1]
    def mean(a): return np.asarray(a[:n * BLOCK]).reshape(n, BLOCK).mean(1)
    return dict(request=last(y.request), sensed=last(y.sensed), estimated=last(y.estimated),
                iq=mean(y.q_adc), icmd=last(y.amps), volt=mean(y.voltage),
                enc=last(y.encoder), vel=last(y.velocity), ang=last(y.raw_angle),
                force=mean(y.actual), fmax=np.asarray(y.peak[:n * BLOCK]).reshape(n, BLOCK).max(1),
                trip=np.asarray(y.digital[:n * BLOCK]).reshape(n, BLOCK).max(1))


def traces(case, motor, shift, training):
    """Yield (kind, job, record) for one device."""
    rng = np.random.default_rng([case.seed, case.index, 99])
    vary = rng if training else None
    q = profile(case, motor, shift, vary)
    temp = SENSOR_SHIFTS.get(shift, {}).get("temperature", 0.) if motor[-1] in "sh" else 0.
    # Calibration excitation (the declared station procedure): fixed seed per
    # device index so every device sees a different but reproducible pattern.
    for r in range(2):
        tgt = station() if r == 0 else excitation(np.random.default_rng([case.index, r, 7]))
        u = finger.schedule(len(tgt) / finger.FS, target=tgt, surface=case.gap,
                            withdraw=(tgt == 0.).astype(float) * (np.arange(len(tgt)) > 1000),
                            temperature=temp)
        yield ("cal" if r == 0 else "rand", 0, summarize(lab.run(q, u)))
    temp = SENSOR_SHIFTS.get(shift, {}).get("temperature", 0.) if motor[-1] in "sh" else 0.
    col = list(finger.INPUT).index("temperature")

    def go(job, ch=0):
        u = np.array(case.inputs(job, ch))
        u[:, col] = temp           # plant-only temperature; no thermometer
        return summarize(lab.run(q, u))
    for k in (1, 2, 4, 5, 10):
        yield ("job", k, go(k))
    for ch in (0, 1):
        yield ("job", 30 + ch, go(3, ch))


def build(pop, n, start=0, motor="gm28", shift="none"):
    OUT.mkdir(parents=True, exist_ok=True)
    training = pop == "train"
    rows = {}
    meta = []
    t0 = time.time()
    for case in c.devices(pop, n, start):
        for kind, job, rec in traces(case, motor, shift, training):
            m = len(rec["force"])
            meta.append((case.index, case.material, kind, job, m))
            for k, v in rec.items():
                rows.setdefault(k, []).append(v)
    arr = {k: np.concatenate(v) for k, v in rows.items()}
    seg = np.array([[m[0], m[3], m[4]] for m in meta])
    mats = np.array([m[1] for m in meta])
    kinds = np.array([m[2] for m in meta])
    name = f"{motor}_{pop}_{start}_{n}_{shift}.npz"
    np.savez_compressed(OUT / name, seg=seg, mats=mats, kinds=kinds, **arr)
    print(name, len(arr["force"]), "rows", f"{time.time() - t0:.1f}s")


if __name__ == "__main__":
    a = sys.argv[1:]
    build(a[0], int(a[1]), int(a[2]) if len(a) > 2 else 0,
          a[3] if len(a) > 3 else "gm28", a[4] if len(a) > 4 else "none")
