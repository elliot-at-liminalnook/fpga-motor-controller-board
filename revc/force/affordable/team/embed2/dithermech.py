"""What the 3 N / 239 Hz dither does to the N20 drive during a hold (simulation).

For P_priced on a few development devices, in the Hold family (1 N) and the
One-gram hold at 4.5 N (job 3, change 0, window before the first pulse), with
dither as frozen, with the duty-cycled gate (dg_hold 0.3 s) and with no dither:
  copper_W      simulated copper heat rate over the window (readout heat, J)
  joint_min_N   least force carried through the transmission (readout joint);
                < 0 means the gear flanks unload and reverse (backlash crossing)
  x_osc_um      contact-referred motor-side oscillation, peak to peak, after
                removing a one-dither-period moving average (readout x)
  motor_deg     the same as motor-shaft degrees (x / mpr)
Usage: python3 -B -m revc.force.affordable.team.embed2.dithermech N
"""
from __future__ import annotations
import json, sys
import numpy as np
from ... import jobs as J
from .... import finger as f
from . import bench as B
from .evalx import candidate

ARMS = ("frozen", "dg_0.3", "nodither")


def window_stats(y, lo, hi, mpr):
    h = np.asarray(y.heat)
    sec = (hi - lo) / f.FS
    x = np.asarray(y.x[lo:hi])
    n = int(round(f.FS / 239.))
    avg = np.convolve(x, np.ones(n) / n, mode="same")
    osc = (x - avg)[n:-n]
    p2p = float(np.percentile(osc, 99) - np.percentile(osc, 1))
    return dict(copper_W=float(h[hi - 1] - h[lo]) / sec, joint_min_N=float(np.min(y.joint[lo:hi])),
                joint_mean_N=float(np.mean(y.joint[lo:hi])), x_osc_um=1e6 * p2p,
                motor_deg=float(np.degrees(p2p / mpr)), force_mean_N=float(np.mean(y.actual[lo:hi])))


def run(n=4):
    rows = []
    for i in range(n):
        case = J.sample(J.POP["development"], i)
        for arm in ARMS:
            q = candidate(case, arm)
            mpr = q.law["mpr"]
            y4 = B.engine(q, 4)
            L = len(y4)
            rows.append(dict(device=i, arm=arm, job="hold_1N",
                             **window_stats(y4, L - int(.5 * f.FS), L - int(.05 * f.FS), mpr)))
            y3 = B.engine(q, 3, 0)
            b = J.BASE
            rows.append(dict(device=i, arm=arm, job="onegram_4.5N",
                             **window_stats(y3, b - int(.3 * f.FS), b, mpr)))
    return rows



def gate_shift(n=8, arms=("dg_0.05", "dg_0.1", "dg_0.3", "nodither", "dg_0.1r0.3", "dg_0.1r1.0")):
    """Force shift caused by switching the dither off in a hold (simulation):
    mean force over the last 0.4 s of the One-gram change-0 run (no pulse; job 3,
    after BASE+2*PULSE the request is still 4.5 N) and of Hold, arm minus frozen, gf."""
    out = []
    for i in range(n):
        case = J.sample(J.POP["development"], i)
        ref3 = B.engine(candidate(case, "frozen"), 3, 0)
        ref4 = B.engine(candidate(case, "frozen"), 4)
        row = dict(device=i)
        for a in arms:
            q = candidate(case, a)
            y3 = B.engine(q, 3, 0)
            y4 = B.engine(q, 4)
            w = int(.4 * f.FS)
            row[a + "_onegram_gf"] = float(np.mean(y3.actual[-w:]) - np.mean(ref3.actual[-w:])) / .00980665
            row[a + "_hold_gf"] = float(np.mean(y4.actual[-w:]) - np.mean(ref4.actual[-w:])) / .00980665
        out.append(row)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "shift":
        rows = gate_shift(int(sys.argv[2]) if len(sys.argv) > 2 else 8)
        (B.OUT / "gate_shift.json").write_text(json.dumps(rows, indent=1))
    else:
        rows = run(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
        (B.OUT / "dithermech.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
