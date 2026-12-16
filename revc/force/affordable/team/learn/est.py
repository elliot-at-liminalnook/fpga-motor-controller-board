"""Marginal value of learning for contact-force estimation (slug: learn).

E1: sensorless finger (GM2804 model, no force sensor in deployment). Estimate
contact force from priced signals only: measured current, current command,
applied voltage, encoder position and controller velocity, causal history.

Estimators at equal information (same deployable inputs):
  phys_nom   physics with nameplate/law constants (no data)
  phys_pop   physics regressors, coefficients fitted on the train population
  lin_pop    ridge on the full lagged feature set (same inputs as the network)
  phys_dev   physics regressors fitted per device on its 2 s station calibration
  lin_dev    ridge on lagged features fitted per device on the same calibration
  nn_pop     small tanh network on lagged features, train population
  nn_dev     nn_pop plus a per-device linear residual on physics regressors,
             fitted on the station calibration (few-shot personalization)
Variant '+req' adds the force request history (shortcut test).

Truth (station force) is used only to fit and to score.
Splits: train population fits, tune population selects, development reports.
Usage: python3 -B -m revc.force.affordable.team.learn.est [select|report]
"""
from __future__ import annotations
import json, sys, time
from pathlib import Path
import numpy as np
from ... import learn as L, prototype as P, motors
from .. import common as c

DATA = c.OUT / "learn" / "data"
RES = c.OUT / "learn" / "results"
HZ = 2000.
LAGS = (0, 1, 2, 4, 8, 16, 32, 64)          # blocks of 0.5 ms -> up to 32 ms
import os
# LEARN_BASE=plant drops the controller's command channels (icmd, volt), which in
# station data were computed by a SENSOR-based controller (shortcut ablation).
BASE = (("iq", "enc", "vel") if os.environ.get("LEARN_BASE") == "plant"
        else ("iq", "icmd", "volt", "enc", "vel"))
DETENT = 84.   # cogging periods per turn = LCM(12 slots, 14 poles), DRIVES.md GM2804 listing
VS = .002                                   # m/s friction-sign smoothing (law friction_speed)


def law_constants():
    """Nameplate/law constants the deployed controller already stores."""
    d = motors.drives()["gm28"]
    q = P.configuration(c.devices("train", 1)[0], "gm28")
    return dict(NA=q.law["newton_A"], coulomb=q.law["coulomb"], drag=q.law["drag"],
                traction=q.law["traction"], mass=q.law["mass"], guide=50.)


def load(pop, shift="none", motor="gm28"):
    files = sorted(DATA.glob(f"{motor}_{pop}_*_{shift}.npz"))
    if pop == "train":
        files = [f for f in files if not f.name.startswith(f"{motor}_train_0_32")]
    out = []
    for fn in files:
        z = np.load(fn)
        d = {k: z[k] for k in z.files}
        o = 0
        for (dev, job, m), kind, mat in zip(d["seg"], d["kinds"], d["mats"]):
            s = slice(o, o + m); o += m
            out.append(dict(dev=int(dev), job=int(job), kind=str(kind), mat=str(mat),
                            **{k: d[k][s] for k in d if k not in ("seg", "kinds", "mats")}))
    return out


def lag(a, k):
    return a if k == 0 else np.concatenate((np.full(k, a[0]), a[:-k]))


def smooth(a, n):
    """Causal mean of the current and previous n samples (start padded)."""
    p = np.concatenate((np.full(n, a[0]), a))
    cs = np.concatenate(([0.], np.cumsum(p)))
    return (cs[n + 1:] - cs[:-n - 1]) / (n + 1)


def physics(t):
    """Regressors of the rigid-body + Coulomb/viscous friction model."""
    v = t["vel"]
    vs = smooth(v, 8)                                 # 4 ms causal mean
    acc = (vs - lag(vs, 8)) * HZ / 8.                 # causal, 4 ms backward difference
    s = np.tanh(vs / VS)
    a = t["ang"] * DETENT                           # absolute encoder angle x cogging order
    return np.column_stack((t["iq"], t["enc"], v, s, acc, t["iq"] * s, np.ones_like(v),
                            np.sin(a), np.cos(a), np.sin(2 * a), np.cos(2 * a)))


def lagged(t, req=False):
    chans = [t[k] for k in BASE] + ([t["request"]] if req else [])
    cols = []
    for a in chans:
        for k in LAGS:
            cols.append(lag(a, k))
    v = t["vel"]
    a = t["ang"] * DETENT
    cols += [np.sin(a), np.cos(a), np.sin(2 * a), np.cos(2 * a)]
    cols += [np.tanh(v / VS), np.tanh(lag(v, 8) / VS), np.abs(v),
             np.concatenate(([0.], np.diff(v))) * HZ / 100.]
    return np.column_stack(cols)


def phys_nom(t, k):
    p = physics(t)
    iq, x, v, s, acc = p[:, 0], p[:, 1], p[:, 2], p[:, 3], p[:, 4]
    # nameplate model has no cogging map (amplitude/phase unknown without a station)
    f = (k["NA"] * iq - k["guide"] * x - k["drag"] * v - k["coulomb"] * s - k["mass"] * acc)
    # load-dependent friction while moving: motor force = F (1 + traction*sign)
    return np.maximum(0., f / (1. + k["traction"] * s))


def ridge_fit(X, y, lam=1e-6):
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd > 1e-12, sd, 1.)
    Z = (X - mu) / sd
    A = np.column_stack((Z, np.ones(len(Z))))
    w = np.linalg.solve(A.T @ A + lam * len(A) * np.eye(A.shape[1]), A.T @ y)
    return lambda X2: np.column_stack(((X2 - mu) / sd, np.ones(len(X2)))) @ w


def stack(traces, fn, step=1):
    X = np.concatenate([fn(t)[::step] for t in traces])
    y = np.concatenate([t["force"][::step] for t in traces])
    return X, y


# ----------------------------------------------------------------- scoring
def window_stats(t, est):
    """Task-relevant error windows (estimation only, not closed-loop success)."""
    f = t["force"]; e = est - f; out = {}
    n800, n45 = int(.8 * HZ), int(.045 * HZ)
    if t["job"] == 4:
        w = e[-n800:]
        out.update(hold_bias=float(np.mean(w)), hold_worst=float(np.max(np.abs(w))))
        on = np.flatnonzero(f > .05); oe = np.flatnonzero(est > .05)
        if len(on):
            out["onset_true_ms"] = on[0] / HZ * 1e3
            out["onset_est_ms"] = (oe[0] / HZ * 1e3) if len(oe) else np.nan
    if t["job"] == 1:
        w = e[-n45:]
        out.update(touch_worst=float(np.max(np.abs(w))))
    if t["job"] == 5:
        # Effective delay: shift (ms) that best aligns the estimate with truth
        # during the 1 gf -> 4 N -> 1 gf squeeze (positive = estimate late).
        cont = f > .005
        lags_ = range(-10, 41)
        errs = [np.mean((est[cont][d:] - f[cont][:len(f[cont]) - d]) ** 2) if d >= 0 else
                np.mean((est[cont][:d] - f[cont][-d:]) ** 2) for d in lags_]
        out["delay_ms"] = 1e3 * list(lags_)[int(np.argmin(errs))] / HZ
        top = np.argmax(t["request"])
        out.update(squeeze_err=float(np.mean(e[max(0, top - n45):top])))
    if t["job"] == 10:
        w = e[-n800:]
        out.update(track_rms=float(np.sqrt(np.mean(w * w))))
    return out


def summarize(rows):
    """rows: list of (trace, est). Returns aggregate metrics."""
    E = np.concatenate([e - t["force"] for t, e in rows])
    F = np.concatenate([t["force"] for t, _ in rows])
    contact = F > .005
    w = [window_stats(t, e) | dict(dev=t["dev"], mat=t["mat"]) for t, e in rows]
    hold = [x for x in w if "hold_bias" in x]
    touch = [x for x in w if "touch_worst" in x]
    sq = [x for x in w if "squeeze_err" in x]
    tr = [x for x in w if "track_rms" in x]
    lat = [x["onset_est_ms"] - x["onset_true_ms"] for x in hold if "onset_true_ms" in x]
    lat = np.array(lat, float)
    return dict(
        rms_all=float(np.sqrt(np.mean(E ** 2))),
        rms_contact=float(np.sqrt(np.mean(E[contact] ** 2))),
        hold_pass=f"{sum(abs(x['hold_bias']) <= .02 and x['hold_worst'] <= .05 for x in hold)}/{len(hold)}",
        hold_abs_bias_med=float(np.median([abs(x["hold_bias"]) for x in hold])) if hold else np.nan,
        touch_pass=f"{sum(x['touch_worst'] <= .5 * 0.00980665 for x in touch)}/{len(touch)}",
        touch_worst_med_gf=float(np.median([x["touch_worst"] for x in touch]) / .00980665) if touch else np.nan,
        squeeze_abs_med=float(np.median([abs(x["squeeze_err"]) for x in sq])) if sq else np.nan,
        delay_med_ms=float(np.median([x["delay_ms"] for x in sq])) if sq else np.nan,
        track_rms_med=float(np.median([x["track_rms"] for x in tr])) if tr else np.nan,
        onset_delay_med_ms=float(np.nanmedian(lat)) if len(lat) else np.nan,
        onset_early=int(np.sum(lat < 0)), onset_missed=int(np.sum(np.isnan(lat))),
    )


# ----------------------------------------------------------------- models
def fit_population(train, req=False, hidden=(32, 16), cycles=12, seed=4571, step=4):
    k = law_constants()
    models = {}
    Xp, yp = stack(train, physics, step)
    models["phys_pop"] = ridge_fit(Xp, yp)
    Xl, yl = stack(train, lambda t: lagged(t, req), step)
    models["lin_pop"] = ridge_fit(Xl, yl, 1e-5)
    t0 = time.time()
    nn = L.train(Xl, yl, hidden, cycles=cycles, seed=seed, batch=256, step=.004)
    models["nn_pop"] = lambda X: nn(X)[:, 0]
    models["_nn_seconds"] = time.time() - t0
    models["_k"] = k
    return models


def deploy(models, cal, test, req=False):
    """Return {name: [(trace, est)]} for one development device."""
    k = models["_k"]
    out = {n: [] for n in ("phys_nom", "phys_pop", "lin_pop", "phys_dev", "lin_dev",
                           "nn_pop", "nn_dev")}
    Pc = physics(cal); Lc = lagged(cal, req)
    phys_dev = ridge_fit(Pc, cal["force"], 1e-6)
    lin_dev = ridge_fit(Lc, cal["force"], 1e-4)
    res = cal["force"] - models["nn_pop"](Lc)
    nn_res = ridge_fit(Pc, res, 1e-4)
    for t in test:
        Pt, Lt = physics(t), lagged(t, req)
        nnp = models["nn_pop"](Lt)
        est = dict(phys_nom=phys_nom(t, k), phys_pop=models["phys_pop"](Pt),
                   lin_pop=models["lin_pop"](Lt), phys_dev=phys_dev(Pt), lin_dev=lin_dev(Lt),
                   nn_pop=nnp, nn_dev=nnp + nn_res(Pt))
        for n, e in est.items():
            out[n].append((t, np.maximum(0., e)))
    return out


def cal_of(traces):
    return {t["dev"]: t for t in traces if t["kind"] == "cal"}


def evaluate(models, pop_traces, req=False, kinds=("rand", "job"), cals=None):
    """cals: {dev: station trace}. Default: the device's own trace in the same
    set. For shift tests pass the UNSHIFTED station trace (stale calibration)."""
    by = {}
    for t in pop_traces:
        by.setdefault(t["dev"], []).append(t)
    cals = cals or cal_of(pop_traces)
    agg = {}
    for dev, ts in by.items():
        cal = cals[dev]
        test = [t for t in ts if t["kind"] in kinds]
        for n, rows in deploy(models, cal, test, req).items():
            agg.setdefault(n, []).extend(rows)
    return {n: summarize(r) for n, r in agg.items()}, agg


def table(res, title):
    keys = list(next(iter(res.values())).keys())
    lines = [f"### {title}", "", "| model | " + " | ".join(keys) + " |",
             "|---|" + "---:|" * len(keys)]
    for n, r in res.items():
        lines.append(f"| {n} | " + " | ".join(
            (f"{v:.4f}" if isinstance(v, float) else str(v)) for v in r.values()) + " |")
    return "\n".join(lines)


def main(mode="report"):
    RES.mkdir(parents=True, exist_ok=True)
    train = load("train")
    if mode == "select":
        tune = load("tune")
        out = []
        for hidden, cycles in (((16,), 8), ((32, 16), 8), ((32, 16), 16), ((64, 32), 12)):
            m = fit_population(train, False, hidden, cycles)
            r, _ = evaluate(m, tune)
            out.append(dict(hidden=hidden, cycles=cycles, seconds=m["_nn_seconds"]) | r["nn_pop"])
            print(out[-1], flush=True)
        (RES / "select.json").write_text(json.dumps(out, indent=1))
        return
    req = mode == "request"
    shifts = sys.argv[2].split(",") if len(sys.argv) > 2 else ["none"]
    m = fit_population(train, req, *SELECTED)
    texts = []
    cals = cal_of(load("development", "none"))
    for sh in shifts:
        dev = load("development", sh)
        r, agg = evaluate(m, dev, req, cals=cals)
        name = f"dev_{sh}{'_req' if req else ''}{'_plant' if os.environ.get('LEARN_BASE') == 'plant' else ''}"
        (RES / f"{name}.json").write_text(json.dumps(r, indent=1))
        texts.append(table(r, name))
        print(texts[-1], flush=True)
        if sh == "none" and not req:
            per_mat(agg, name)
    (RES / f"{mode}_{'_'.join(shifts)}{os.environ.get('LEARN_BASE', '')}.md").write_text("\n\n".join(texts) + "\n")


def per_mat(agg, name):
    """Contact RMS per material (unfamiliar stiffness lens)."""
    rows = []
    for n, rs in agg.items():
        mats = sorted({t["mat"] for t, _ in rs})
        for mt in mats:
            r = [(t, e) for t, e in rs if t["mat"] == mt]
            E = np.concatenate([e - t["force"] for t, e in r]); F = np.concatenate([t["force"] for t, _ in r])
            rows.append(dict(model=n, material=mt, rms_contact=float(np.sqrt(np.mean(E[F > .005] ** 2)))))
    c.save_csv(RES / f"{name}_material.csv", rows)


SELECTED = ((32, 16), 8)   # chosen on tune: lowest contact RMS (select.json, v2 with cogging inputs)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "report")
