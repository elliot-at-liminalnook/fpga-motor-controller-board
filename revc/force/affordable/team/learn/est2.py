"""E2: correcting a cheap imperfect force sensor. Calibration versus learning.

Finger: GM2804 model with a per-device cheap sensor (gen.SENSOR: gain, offset,
square-law nonlinearity, 0.2 N-wide hysteresis loop, 0.35 s creep, temperature
offset). The station measures true force only during calibration.

Estimators (all see the same deployable signals: sensed reading history,
measured/commanded current, voltage, encoder, velocity; NO force request):
  raw         the sensor reading as delivered (nominal calibration)
  static_dev  per device a + b s + c s^2 from the station run (conventional)
  bank_pop    generic memory bank (3 play operators, 3 exponential lags) +
              static terms, coefficients fitted on the train population
  bank_dev    the same bank fitted per device on its station run
  lin_pop     ridge on bank + 32 ms lag features, population
  nn_pop      tanh network on bank + lag features, population
  nn_dev      nn_pop + per-device ridge residual on the bank (few-shot)
  nn_raw_pop  network WITHOUT the memory bank (lags only, <=32 ms): tests
              whether a short-window learner can discover slow memory itself
Usage: python3 -B -m revc.force.affordable.team.learn.est2 [select|report] [shifts]
"""
from __future__ import annotations
import json, os, sys, time
import numpy as np
from ... import learn as L
from . import est as E

PLAYS = (.05, .1, .2)         # N, half-widths of generic play operators
TAUS = (.03, .3, 1.)          # s, exponential memory time constants


def lp(a, tau):
    k = 1. - np.exp(-1. / (E.HZ * tau))
    y = np.empty_like(a); m = a[0]
    for i, v in enumerate(a):          # causal first-order filter
        m += k * (v - m); y[i] = m
    return y


def play(a, h):
    y = np.empty_like(a); r = a[0]
    for i, v in enumerate(a):          # backlash/play operator
        r = min(max(r, v - h), v + h); y[i] = r
    return y


_cache = {}


def bank(t):
    # Cache keyed by array identity; the stored reference keeps the array alive
    # so a recycled id can never return another trace's features.
    s = t["sensed"]
    hit = _cache.get(id(s))
    if hit is None or hit[0] is not s:
        cols = [s, s * s, np.ones_like(s)]
        cols += [play(s, h) - s for h in PLAYS] + [lp(s, tau) - s for tau in TAUS]
        hit = _cache[id(s)] = (s, np.column_stack(cols))
    return hit[1]


def static(t):
    s = t["sensed"]
    return np.column_stack((s, s * s, np.ones_like(s)))


def lags(t):
    cols = []
    for k in ("sensed",) + E.BASE:
        for g in E.LAGS:
            cols.append(E.lag(t[k], g))
    return np.column_stack(cols)


def full(t):
    return np.column_stack((bank(t), lags(t)))


def fit_population(train, hidden=(32, 16), cycles=16, step=4):
    m = {}
    Xb, y = E.stack(train, bank, step)
    m["bank_pop"] = E.ridge_fit(Xb, y, 1e-7)
    Xf, y = E.stack(train, full, step)
    m["lin_pop"] = E.ridge_fit(Xf, y, 1e-6)
    t0 = time.time()
    nn = L.train(Xf, y, hidden, cycles=cycles, seed=4571, batch=256, step=.004)
    m["nn_pop"] = lambda X: nn(X)[:, 0]
    Xl, y = E.stack(train, lags, step)
    nr = L.train(Xl, y, hidden, cycles=cycles, seed=4571, batch=256, step=.004)
    m["nn_raw_pop"] = lambda X: nr(X)[:, 0]
    # Learned residual on the per-device physics-structured calibration: each
    # train device is calibrated on its own station run; the network learns
    # what that calibration leaves on the device's other runs.
    Xr, yr = [], []
    by = {}
    for t in train:
        by.setdefault(t["dev"], []).append(t)
    for dev, ts in by.items():
        cal = [t for t in ts if t["kind"] == "cal"][0]
        bd = E.ridge_fit(bank(cal), cal["force"], 1e-6)
        for t in ts:
            if t["kind"] == "cal":
                continue
            b = bd(bank(t))
            Xr.append(np.column_stack((full(t), b))[::step]); yr.append((t["force"] - b)[::step])
    rr = L.train(np.concatenate(Xr), np.concatenate(yr), hidden, cycles=cycles, seed=4571,
                 batch=256, step=.004)
    m["resid"] = lambda X: rr(X)[:, 0]
    m["_s"] = time.time() - t0
    return m


def deploy(m, cal, test):
    out = {n: [] for n in ("raw", "static_dev", "bank_pop", "bank_dev", "lin_pop",
                           "nn_pop", "nn_dev", "nn_raw_pop", "bank_dev+nn")}
    sd = E.ridge_fit(static(cal), cal["force"], 1e-8)
    bd = E.ridge_fit(bank(cal), cal["force"], 1e-6)
    res = E.ridge_fit(bank(cal), cal["force"] - m["nn_pop"](full(cal)), 1e-4)
    for t in test:
        F, B = full(t), bank(t)
        nnp = m["nn_pop"](F)
        est = dict(raw=t["sensed"], static_dev=sd(static(t)), bank_pop=m["bank_pop"](B),
                   bank_dev=bd(B), lin_pop=m["lin_pop"](F), nn_pop=nnp, nn_dev=nnp + res(B),
                   nn_raw_pop=m["nn_raw_pop"](lags(t)))
        b = bd(B)
        est["bank_dev+nn"] = b + m["resid"](np.column_stack((F, b)))
        for n, e in est.items():
            out[n].append((t, np.maximum(0., e)))
    return out


def evaluate(m, traces, cals=None):
    """cals: station traces by device; pass the unshifted set for shift tests."""
    by = {}
    for t in traces:
        by.setdefault(t["dev"], []).append(t)
    cals = cals or E.cal_of(traces)
    agg = {}
    for dev, ts in by.items():
        for n, rows in deploy(m, cals[dev], [t for t in ts if t["kind"] != "cal"]).items():
            agg.setdefault(n, []).extend(rows)
    return {n: E.summarize(r) for n, r in agg.items()}, agg


def main(mode="report"):
    E.RES.mkdir(parents=True, exist_ok=True)
    MOT = os.environ.get("LEARN_SENSOR", "gm28s")
    train = E.load("train", motor=MOT)
    if mode == "select":
        tune = E.load("tune", motor=MOT)
        out = []
        for hidden, cycles in (((16,), 8), ((32, 16), 16)):
            m = fit_population(train, hidden, cycles)
            r, _ = evaluate(m, tune)
            out.append(dict(hidden=hidden, cycles=cycles, s=m["_s"], nn_pop=r["nn_pop"],
                            nn_dev=r["nn_dev"]))
            print(out[-1], flush=True)
        (E.RES / "e2_select.json").write_text(json.dumps(out, indent=1, default=str))
        return
    shifts = sys.argv[2].split(",") if len(sys.argv) > 2 else ["none"]
    m = fit_population(train, *SELECTED)
    texts = []
    cals = E.cal_of(E.load("development", "none", motor=MOT))
    for sh in shifts:
        r, agg = evaluate(m, E.load("development", sh, motor=MOT), cals)
        name = f"e2_dev_{sh}" + ("" if MOT == "gm28s" else "_" + MOT)
        (E.RES / f"{name}.json").write_text(json.dumps(r, indent=1))
        texts.append(E.table(r, name))
        print(texts[-1], flush=True)
        _cache.clear()
    (E.RES / f"e2_{'_'.join(shifts)}{'' if MOT == 'gm28s' else '_' + MOT}.md").write_text("\n\n".join(texts) + "\n")


SELECTED = ((16,), 8)   # chosen on tune by nn_dev contact RMS (e2_select.json)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "report")
