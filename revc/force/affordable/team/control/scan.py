"""Scorecards with heat, motion and wear proxies for control variants.

Every trial is graded by the frozen jobs.grade / jobs.adjustments. Extra
proxies come from the simulated trace (plant truth is used ONLY for
scoring, never by the controller):
  heat_J      winding energy at the end of the trial (y.heat[-1])
  rotor_rad   total absolute rotor angle travelled (sum |d raw_angle|), from the
              encoder-sampled angle, so sub-count motion is invisible
  rev_per_s   rotor direction reversals per second (brush/gear wear proxy)
  i_rms       rms of the commanded current (y.amps)
"""
from __future__ import annotations
import argparse, json, time
import numpy as np
from ... import jobs as j
from .. import common
from . import bench

HZ = j.HZ
from ... import lab
ENGINE = {"engine": bench.engine}


def frozen():
    """Use the frozen bench (lab.engine) for mode<=4 profiles given as lab.Profile."""
    ENGINE["engine"] = lab.engine


def proxies(y, mpr=None):
    a = np.asarray(y.raw_angle)
    d = np.diff(a)
    s = np.sign(d[np.abs(d) > 0])
    rev = int(np.sum(s[1:] != s[:-1])) if len(s) > 1 else 0
    t = len(a) / HZ
    return dict(heat_J=float(y.heat[-1]), rotor_rad=float(np.sum(np.abs(d))),
                rev_per_s=rev / t, i_rms=float(np.sqrt(np.mean(np.asarray(y.amps) ** 2))))


def family(p, k):
    """Return graded dict with proxies (worst/maximum over the 3 trials for job 3)."""
    if k == 3:
        ys = {s: ENGINE['engine'](p, 3, s) for s in (0, 1, -1)}
        d = j.adjustments(ys)
        px = [proxies(y) for y in ys.values()]
        d.update({key: max(q[key] for q in px) for key in px[0]})
        # quiet-window proxies on the unchanged control: last 400 ms at 4.5 N
        y = ys[0]
        tail = slice(len(y) - int(.4 * HZ), len(y))
        a = np.asarray(y.raw_angle)[tail]
        d["hold_heat_W"] = float((y.heat[-1] - y.heat[tail.start]) / .4)
        d["hold_rotor_rad_s"] = float(np.sum(np.abs(np.diff(a))) / .4)
        return d
    y = ENGINE['engine'](p, k)
    d = j.grade(k, y, p.device.gap)
    d.update(proxies(y))
    return d


def card(make, cases, families=common.FAMILIES, label=""):
    rows = []
    for c in cases:
        p = make(c)
        for k in families:
            try:
                d = family(p, k)
            except Exception as e:
                d = dict(success=0, error=str(e)[:160])
            d = {key: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v)
                 for key, v in d.items()}
            rows.append(dict(label=label, device=c.index, material=c.material, family=k) | d)
    return rows


def summary(rows):
    out = {}
    for r in rows:
        out.setdefault(r["family"], []).append(int(r["success"]))
    return {k: f"{sum(v)}/{len(v)}" for k, v in sorted(out.items())}


def reference_rows(cases, families=common.FAMILIES):
    rows = []
    for c in cases:
        q = common.reference(c)
        for k in families:
            d = common.family(q, k)
            rows.append(dict(label="reference", device=c.index, family=k, success=int(d["success"])))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pop", default="development")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--motors", default="micro,hpcb,dc25,gm28")
    ap.add_argument("--out", default="baseline")
    a = ap.parse_args()
    cases = common.devices(a.pop, a.n)
    allrows = []
    t0 = time.time()
    allrows += reference_rows(cases)
    print("reference", summary(allrows), flush=True)
    for m in a.motors.split(","):
        rows = card(lambda c: bench.wrap(common.cheap(c, m)), cases, label=m + ":mode4")
        print(m, summary(rows), f"{time.time()-t0:.0f}s", flush=True)
        allrows += rows
    common.save_csv(bench.OUT / f"{a.out}.csv", allrows)
