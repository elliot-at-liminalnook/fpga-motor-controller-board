"""Offline feasibility: can a per-contact first-order (one-term Prony) fit of
the encoder drift, using only priced signals recorded BEFORE the One-gram step,
predict the drift in the later step windows?

Data: gm28 development runs of job 3 with change 0 (frozen mode-4 law, no
creep term), 24 devices. The 4.5 N request is steady from 0.59 s; the step
windows end at 0.84 s (W1), 1.04 s (W2) and 1.24 s (W3), each 45 ms long.
Mode-4 lag (calculation from motion.inc): error = v / (omega * comp), with
omega = 95 /s and comp(4.5 N) = 6.78e-4 m/N, so 1 gf of lag needs v = 0.63 mm/s.
Fit window: 0.64-0.79 s (ends before W1). Model v(t) = A exp(-(t - 0.64)/tau),
tau on a log grid 0.02-5 s, A by least squares; also 'hold last' (v = mean of
the last 20 ms) and 'zero'. Output: predicted vs actual mean drift in W2 and W3,
expressed as mode-4 lag in gf.
Usage: python3 -B -m revc.force.affordable.team.learn.relax"""
import numpy as np
from . import est as E
from .. import common as c

GF = .00980665
OMEGA, COMP = 95., 6.78e-4
HZ = E.HZ


def win(t1):
    return slice(int((t1 - .045) * HZ), int(t1 * HZ))


def main():
    tr = [t for t in E.load("development", "none") if t["job"] == 30]
    rows = []
    for t in tr:
        x = E.smooth(t["enc"], 39)              # 20 ms causal mean of position
        v = np.gradient(x) * HZ                 # offline analysis only
        tt = np.arange(len(x)) / HZ
        fit = slice(int(.64 * HZ), int(.79 * HZ))
        best = None
        for tau in np.geomspace(.02, 5., 60):
            b = np.exp(-(tt[fit] - .64) / tau)
            A = float(b @ v[fit] / (b @ b))
            r = float(np.mean((v[fit] - A * b) ** 2))
            if best is None or r < best[0]:
                best = (r, tau, A)
        _, tau, A = best
        last = float(np.mean(v[int(.77 * HZ):int(.79 * HZ)]))
        lag = lambda vel: vel / (OMEGA * COMP) / GF
        row = dict(dev=t["dev"], material=t["mat"], tau_s=tau)
        for name, t1 in (("W1", .84), ("W2", 1.04), ("W3", 1.24)):
            w = win(t1)
            act = float(np.mean(v[w]))
            pred = float(np.mean(A * np.exp(-(tt[w] - .64) / tau)))
            row[f"{name}_lag_gf"] = lag(act)
            row[f"{name}_prony_err_gf"] = lag(pred - act)
            row[f"{name}_hold_err_gf"] = lag(last - act)
        # The One-gram test compares window means; what matters is the CHANGE of
        # lag between windows (W1->W2, W2->W3), which a static correction misses.
        row["change_W1W2_gf"] = row["W2_lag_gf"] - row["W1_lag_gf"]
        row["prony_change_err_gf"] = row["W2_prony_err_gf"] - row["W1_prony_err_gf"]
        rows.append(row)
        print({k: (round(v_, 3) if isinstance(v_, float) else v_) for k, v_ in row.items()})
    c.save_csv(E.RES / "relax.csv", rows)
    d = [r for r in rows if r["material"] == "delayed"]
    o = [r for r in rows if r["material"] != "delayed"]
    for name, g in (("delayed", d), ("other", o)):
        print(name, len(g), "median |lag change W1->W2| %.3f gf" % np.median([abs(r["change_W1W2_gf"]) for r in g]),
              " median |prony change err| %.3f gf" % np.median([abs(r["prony_change_err_gf"]) for r in g]))


if __name__ == "__main__":
    main()
