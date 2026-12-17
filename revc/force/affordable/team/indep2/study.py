"""indep2: does the relaxation predictor / gated creep One-gram gain survive an independent model?

Everything here is simulation in indep2/model.py (a copy of simaudit's independent model with
the additions listed in its docstring). No bench code is used.

Run (heavy, via the queue, one job at a time):
  revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.indep2.study <job> [n]
Jobs: sanity, main_gm28, main_n20, slip_n20, slip_gm28, stiff_n20, stiff_gm28, wrongsign_n20,
      wrongsign_gm28, wear_n20, hinge_n20
Outputs: revc/out/affordable/team/indep2/<job>.json
"""
from __future__ import annotations
import json, os, sys, time
from dataclasses import replace
from pathlib import Path
import numpy as np
from scipy.optimize import nnls
from . import model as M

OUT = Path(__file__).resolve().parents[4] / "out/affordable/team/indep2"
DT = 25e-6
GF = M.GF

# ------------------------------------------------------------------ drives -----------
# GM2804-like gimbal direct drive: simaudit's GM28 constants (indep.py), unchanged.
GM28 = dict(M.GM28)
GM28_LAW = dict(M.GM28_LAW)
# N20 10:1 + 10:1 capstan + MT6701 14-bit motor encoder, from motors/drives.py n20_10x10
# (calculation, reproduced in test_indep2.test_n20_constants):
#   kt = (6 - 0.15*4)/(3300 rpm * 10 * 2pi/60) = 1.5626e-3 N m/A; n = 100; eta = 0.79*0.95
#   radius r = kt*n*eta/15 = 7.82 mm; NA = kt*n/r = 19.99 N/A
#   dry = 0.15 A * NA * 0.52 = 1.559 N; per_load = 1/eta - 1 = 0.3324; band(4.5 N) = 3.06 N
#   viscous = (0.15*NA - dry*0.79)/(free_out*r) = 6.55 N s/m; backlash 1.3e-4/10 m
_RPM = 2 * np.pi / 60
_kt = (6. - .15 * 4.) / (3300. * _RPM * 10.)
_eta = .79 * .95
_r = _kt * 100. * _eta / 15.
_NA = _kt * 100. / _r
_dry = .15 * _NA * .52
N20 = dict(R=4.0, L=.00025, kt=_kt, J=5e-9, ratio=100., radius=_r, bus=6., dry=_dry,
           per_load=1. / _eta - 1., kinetic=.79, vs=.001,
           viscous=(.15 * _NA - _dry * .79) / (3300. * _RPM / 10. * _r),
           gap=1.3e-5, counts_per_rev_out=16384. * 100., x_pre=2e-7, i_noise=.0007)
N20_LAW = dict(max_I=.75, max_speed=.09)
DRIVES = {"gm28": (GM28, GM28_LAW, .3), "n20": (N20, N20_LAW, 3.)}   # (plant, law, dither N)

# Load-cell-like sensor (Phidgets-3132-like as modelled by adversary: hysteresis total width
# 0.39 gf -> half-width 1.95 mN; station gain residual 0.5 %), bench bridge noise 1.04 mN rms
# at 4 kHz, free-air tare (zero bias).
CELL = dict(beta=1.005, hyst=.00195, noise=.00104, fs_force=4000., bias=0.)

ARMS = {
    "none": dict(),
    "relax": dict(relax=1.),
    "creep": dict(creep_ki=1600., creep_max=.001, creep_vfc=1.5, creep_vmin=.0002),
}


# ------------------------------------------------------------------ objects ----------
def power_prony(n_exp, t0, gsum, taus=None):
    """Weights (sum gsum) of exponentials approximating 1-gsum*(1-(1+t/t0)^-n) relaxation,
    NNLS fit on t in [1 ms, 30 s]. Returns (g list, tau list), 8 branches."""
    taus = np.geomspace(.003, 30., 8) if taus is None else taus
    t = np.geomspace(1e-3, 30., 200)
    target = 1. - (1. + t / t0) ** (-n_exp)          # relaxed fraction (0..1)
    A = 1. - np.exp(-t[:, None] / taus[None, :])
    w, _ = nnls(A, target)
    w = w / max(w.sum(), 1e-12) * min(1., (1. - (1. + 30. / t0) ** (-n_exp)))   # match at 30 s
    return list(gsum * w / max(1e-12, (1. - (1. + 30. / t0) ** (-n_exp)))), list(taus)


def make_object(rng, law):
    """One random object. Geometry ranges follow simaudit's 32-object population
    (pad 0.07-2.4 mm at 1 N log-uniform, power 0.35-1.0, gap 0.21-1.7 mm)."""
    o = dict(pad=float(np.exp(rng.uniform(np.log(7e-5), np.log(2.4e-3)))),
             power=float(rng.uniform(.35, 1.0)), wall=float(rng.uniform(2.1e-4, 1.7e-3)),
             g=0., t_relax=.1, gk=(0.,) * 7, tk=(1.,) * 7)
    lu = lambda a, b: float(np.exp(rng.uniform(np.log(a), np.log(b))))
    if law == "exp":
        o.update(g=float(rng.uniform(.3, .7)), t_relax=lu(.005, .5))
    elif law == "prony":
        g1 = float(rng.uniform(.15, .4)); g2 = float(rng.uniform(.15, .35))
        o.update(g=g1, t_relax=lu(.01, .1), gk=(g2,) + (0.,) * 6, tk=(lu(.3, 3.),) + (1.,) * 6)
    elif law == "power":
        g, t = power_prony(float(rng.uniform(.1, .4)), lu(.002, .02), float(rng.uniform(.3, .7)))
        o.update(g=g[0], t_relax=t[0], gk=tuple(g[1:]), tk=tuple(t[1:]))
    elif law == "stiff":       # force rises at constant deflection (object stiffens)
        o.update(g=-float(rng.uniform(.15, .4)), t_relax=lu(.05, .5))
    elif law == "mixed":       # relaxes fast, then stiffens slowly: fit window sees the wrong trend
        o.update(g=float(rng.uniform(.3, .5)), t_relax=lu(.02, .08),
                 gk=(-float(rng.uniform(.2, .4)),) + (0.,) * 6, tk=(lu(.3, 1.),) + (1.,) * 6)
    elif law != "none":
        raise ValueError(law)
    o["law"] = law
    return o


def objects(seed, per_law, laws=("none", "exp", "prony", "power")):
    """law '<name>_mild' draws <name> and scales every relaxing fraction by 0.35 (relaxed
    fraction 0.1-0.25 instead of 0.3-0.7), closer to the bench's sub-gram lags."""
    rng = np.random.default_rng(seed)
    out = []
    for law in laws:
        for _ in range(per_law):
            if law.endswith("_mild"):
                o = make_object(rng, law[:-5])
                o.update(g=o["g"] * .35, gk=tuple(x * .35 for x in o["gk"]), law=law)
            else:
                o = make_object(rng, law)
            out.append(o)
    return out


SEED_DEV = 20261216                     # design/development objects (indep2's own)
SEED_HELD = 240508073 + 160             # held out: jobs.POP['transfer'] + 160 (spirit of the rule)


def plants_for(drive, objs, spread_seed, wear=1.0, out_dry=0., **over):
    """Plant per object with device spread on friction (x U(0.85,1.15), calculated assumption) and
    the controller calibrated to the pre-wear plant (declared station constants)."""
    base, lawkw, dither_N = DRIVES[drive]
    plants, laws = [], []
    for j, o in enumerate(objs):
        s = float(np.random.default_rng([spread_seed, o.get("idx", j)]).uniform(.85, 1.15))
        p = M.Plant(**base)
        p = replace(p, dry=p.dry * s, per_load=p.per_load * s, **CELL,
                    **{k: v for k, v in o.items() if k not in ("law", "idx")})
        law = M.nominal_law(p, **lawkw, dither=dither_N / p.NA)
        p = replace(p, dry=p.dry * wear, per_load=p.per_load * wear, out_dry=out_dry, **over)
        plants.append(p); laws.append(law)
    return plants, laws


def build(drive, objs, arms=ARMS, spread_seed=1, wear=1.0, out_dry=0., law_over=None, plant_over=None):
    """Devices for every arm (arm-major), with paired noise (noise_groups = number of arms)."""
    plants, laws = plants_for(drive, objs, spread_seed, wear, out_dry, **(plant_over or {}))
    P, L, tags = [], [], []
    for a, kw in arms.items():
        P += plants
        L += [replace(l, **kw, **(law_over or {})) for l in laws]
        tags += [a] * len(plants)
    return P, L, tags


def gram(P, L, groups):
    base = M.ramp_schedule(4.5, .25, DT)
    Pn = M.steps(.2, DT); W = M.steps(.045, DT)
    res, fit = {}, None
    for s in (0, 1, -1):
        sched = np.concatenate([base, np.full(Pn, 4.5 + s * GF), np.full(Pn, 4.5)])
        b = M.Batch(P, L, DT, seed=0, noise_groups=groups)
        F, peak, _ = b.run(sched)
        if s == 0:
            fit = (b.trace_A, b.trace_tau, b.state["cr"], getattr(b, "trace_r", None))
        B = len(base)
        res[s] = np.array([F[k - W:k] for k in (B, B + Pn, B + 2 * Pn)])
    means = {s: v.mean(axis=1) for s, v in res.items()}
    rel = 0.; absol = 0.; rip = 0.; signed = {}
    for s in (0, 1, -1):
        mn = means[s]
        diff = (mn[1] - np.array([mn[0], means[0][1], mn[2]])) / GF
        signed[s] = diff - s
        rel = np.maximum(rel, np.max(np.abs(diff - s), axis=0))
        want = np.array([4.5, 4.5 + s * GF, 4.5])[:, None]
        absol = np.maximum(absol, np.max(np.abs(mn - want), axis=0))
        rip = np.maximum(rip, np.max(np.ptp(res[s], axis=1), axis=0) / GF)
    ok = (rel <= .25) & (rip <= 2.) & (absol <= .10)
    return dict(ok=ok, rel=rel, rip=rip, absol=absol, fit=fit)


def hold(P, L, groups):
    b = M.Batch(P, L, DT, seed=0, noise_groups=groups)
    F, peak, _ = b.run(M.ramp_schedule(1.0, 1.0, DT))
    return M.score_hold(F, DT)


def run(drive, objs, arms=ARMS, families=("gram", "hold"), **kw):
    # PART=i/m keeps objects with index % m == i (splits a job into light chunks; the object
    # draw is unchanged, so chunks of one job together equal the whole job)
    part = os.environ.get("PART")
    if part:
        i, m = map(int, part.split("/"))
        objs = [dict(o, idx=j) for j, o in enumerate(objs) if j % m == i]
    P, L, tags = build(drive, objs, arms, **kw)
    g = len(arms); n = len(objs)
    rows = [dict(arm=t, k=objs[i % n].get("idx", i % n), law=objs[i % n]["law"], pad=objs[i % n]["pad"],
                 power=objs[i % n]["power"]) for i, t in enumerate(tags)]
    if "gram" in families:
        r = gram(P, L, g)
        A, tau, cr, rr = r["fit"]
        for i, row in enumerate(rows):
            row.update(gram_ok=bool(r["ok"][i]), rel_gf=float(r["rel"][i]), rip_gf=float(r["rip"][i]),
                       abs_N=float(r["absol"][i]),
                       fit_A=None if A is None or not np.isfinite(A[i]) else float(A[i]),
                       fit_tau=None if tau is None or not np.isfinite(tau[i]) else float(tau[i]),
                       creep_end=float(cr[i]),
                       fit_resid=None if rr is None or not np.isfinite(rr[i]) else float(rr[i]))
    if "hold" in families:
        h = hold(P, L, g)
        for i, row in enumerate(rows):
            row.update(hold_ok=bool(h["ok"][i]), hold_worst=float(h["worst_N"][i]))
    return rows


def summarise(rows, fam="gram_ok"):
    out = {}
    arms = list(dict.fromkeys(r["arm"] for r in rows))
    laws = list(dict.fromkeys(r["law"] for r in rows))
    for law in laws + ["all"]:
        sel = lambda a: [r for r in rows if r["arm"] == a and (law == "all" or r["law"] == law)]
        base = {r["k"]: r[fam] for r in sel(arms[0])}
        d = {}
        for a in arms:
            rs = sel(a)
            gains = sum(1 for r in rs if r[fam] and not base[r["k"]])
            losses = sum(1 for r in rs if base[r["k"]] and not r[fam])
            d[a] = f"{sum(r[fam] for r in rs)}/{len(rs)} (+{gains} -{losses})"
        out[law] = d
    return out


JOBS = {}


def job(f):
    JOBS[f.__name__] = f
    return f


@job
def sanity(n=4):
    """Small dev check that both drives pass hold and the arms run (dev objects)."""
    objs = objects(SEED_DEV, n)
    return {d: run(d, objs) for d in ("gm28", "n20")}


def _main(drive, n, seed=SEED_HELD, **kw):
    objs = objects(seed, n)
    return run(drive, objs, **kw)


@job
def dev_n20(n=6): return _main("n20", n, SEED_DEV)
@job
def dev_gm28(n=6): return _main("gm28", n, SEED_DEV)
@job
def main_n20(n=12): return _main("n20", n)
@job
def main_gm28(n=12): return _main("gm28", n)
@job
def wear_n20(n=12): return _main("n20", n, wear=1.35, families=("gram",))
@job
def hinge_n20(n=12): return _main("n20", n, out_dry=.004, families=("gram",))
@job
def wear_gm28(n=12): return _main("gm28", n, wear=1.35, families=("gram",))


def _slip(drive, n):
    """Slip during the fit window: support moves by d over 5 ms at t = 0.70 s
    (request settles at 0.59 s; fit window 0.64-0.79 s). Same objects, relaxing laws only."""
    objs = objects(SEED_HELD, n, laws=("none", "exp", "prony"))
    out = {}
    vals = (-5e-5, 2e-5, 5e-5, 1e-4)
    if os.environ.get("SLIP"):                      # SLIP=k runs only the k-th value (light chunk)
        vals = (vals[int(os.environ["SLIP"])],)
    for d in vals:
        out[f"{d * 1e6:+.0f}um"] = run(drive, objs, families=("gram",),
                                      plant_over=dict(slip_d=d, slip_t=.70, slip_T=.005))
    return out


@job
def slip_n20(n=6): return _slip("n20", n)
@job
def slip_gm28(n=6): return _slip("gm28", n)


def _stiff(drive, n):
    objs = objects(SEED_HELD + 1, n, laws=("stiff", "mixed"))
    return run(drive, objs)


@job
def stiff_n20(n=12): return _stiff("n20", n)
@job
def stiff_gm28(n=12): return _stiff("gm28", n)


def _wrong(drive, n):
    objs = objects(SEED_HELD, n)
    arms = {"none": {}, "relax": dict(relax=1.), "relax_wrongsign": dict(relax=1., relax_sign=-1.)}
    return run(drive, objs, arms=arms)


@job
def wrongsign_n20(n=12): return _wrong("n20", n)
@job
def wrongsign_gm28(n=12): return _wrong("gm28", n)


def _timing(drive, n, seed=SEED_HELD):
    """Diagnostic (not a tuning run): does the feed-forward switch-on at relax_t0+relax_T = 0.20 s
    after settling (0.79 s, 5 ms before the first scored window) cost passes? Variant ends the fit
    at 0.15 s (ff on 0.74 s), learn's insensitive setting T = 0.10 s."""
    objs = objects(seed, n)
    arms = {"none": {}, "relax": dict(relax=1.), "relax_T10": dict(relax=1., relax_T=.10)}
    return run(drive, objs, arms=arms, families=("gram",))


@job
def timing_n20(n=12): return _timing("n20", n)
@job
def timing_gm28(n=12): return _timing("gm28", n)
@job
def timingdev_n20(n=6): return _timing("n20", n, SEED_DEV)


def _mild(drive, n):
    objs = objects(SEED_HELD + 2, n, laws=("exp_mild", "prony_mild", "power_mild"))
    return run(drive, objs, families=("gram",))


@job
def mild_n20(n=12): return _mild("n20", n)
@job
def mild_gm28(n=12): return _mild("gm28", n)


def _guard(drive, n, seed, slips=(0., 1e-4, 5e-5)):
    """Residual distribution of the fit with and without slip (design data for the guard)."""
    objs = objects(seed, n, laws=("none", "exp", "prony", "power"))
    out = {}
    for d in slips:
        out[f"{d * 1e6:+.0f}um"] = run(drive, objs, arms={"none": {}, "relax": dict(relax=1.)},
                                      families=("gram",), plant_over=dict(slip_d=d, slip_t=.70, slip_T=.005))
    return out


@job
def guarddev_n20(n=4): return _guard("n20", n, SEED_DEV, slips=(0., 1e-4))


def _guardtest(drive, n, g):
    objs = objects(SEED_HELD, n, laws=("none", "exp", "prony"))
    arms = {"none": {}, "relax": dict(relax=1.), "relax_guard": dict(relax=1., relax_guard=g)}
    out = {}
    vals = (0., 5e-5, 1e-4)
    if os.environ.get("SLIP"):
        vals = (vals[int(os.environ["SLIP"])],)
    for d in vals:
        out[f"{d * 1e6:+.0f}um"] = run(drive, objs, arms=arms, families=("gram",),
                                      plant_over=dict(slip_d=d, slip_t=.70, slip_T=.005))
    return out


# Guard threshold 0.10 chosen on DEVELOPMENT data (guarddev_n20.json): clean relaxing fits had
# residual fraction <= 0.037, slip-corrupted fits 0.41-0.83 (except where relaxation dominated).
GUARD = float(os.environ.get("GUARD", "0.10"))


@job
def guardmain_n20(n=12):
    objs = objects(SEED_HELD, n)
    arms = {"none": {}, "relax": dict(relax=1.), "relax_guard": dict(relax=1., relax_guard=GUARD)}
    return run("n20", objs, arms=arms, families=("gram",))


@job
def guardmain_gm28(n=12):
    objs = objects(SEED_HELD, n)
    arms = {"none": {}, "relax": dict(relax=1.), "relax_guard": dict(relax=1., relax_guard=GUARD)}
    return run("gm28", objs, arms=arms, families=("gram",))


@job
def guard_n20(n=6): return _guardtest("n20", n, GUARD)
@job
def guard_gm28(n=6): return _guardtest("gm28", n, GUARD)


def _guardmild(drive, n):
    objs = objects(SEED_HELD + 2, n, laws=("exp_mild", "prony_mild", "power_mild"))
    arms = {"none": {}, "relax": dict(relax=1.), "relax_guard": dict(relax=1., relax_guard=GUARD)}
    return run(drive, objs, arms=arms, families=("gram",))


@job
def guardmild_n20(n=12): return _guardmild("n20", n)
@job
def guardmild_gm28(n=12): return _guardmild("gm28", n)
@job
def guardstiff_n20(n=12):
    objs = objects(SEED_HELD + 1, n, laws=("stiff", "mixed"))
    arms = {"none": {}, "relax": dict(relax=1.), "relax_guard": dict(relax=1., relax_guard=GUARD)}
    return run("n20", objs, arms=arms, families=("gram",))


def _json(o):
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(type(o))


def main():
    name = sys.argv[1]
    args = [int(a) for a in sys.argv[2:]]
    t = time.time()
    res = JOBS[name](*args)
    OUT.mkdir(parents=True, exist_ok=True)
    summ = ({k: summarise(v) for k, v in res.items()} if isinstance(res, dict) else summarise(res))
    hsum = None
    try:
        hsum = summarise(res, "hold_ok") if isinstance(res, list) else None
    except KeyError:
        pass
    tag = name + ("" if not os.environ.get("PART") else "_part" + os.environ["PART"].replace("/", "of"))
    tag += "" if not os.environ.get("SLIP") else "_slip" + os.environ["SLIP"]
    (OUT / f"{tag}.json").write_text(json.dumps(dict(job=name, args=args, seconds=time.time() - t,
                                                      gram=summ, hold=hsum, rows=res),
                                                 default=_json, indent=1))
    print(json.dumps(dict(gram=summ, hold=hsum), indent=1))
    print(f"{tag}: {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
